// SPDX-License-Identifier: MIT
#include "eq3_max_radio.h"

#include <cerrno>
#include <cmath>
#include <cstring>

#include <esp_timer.h>
#include <fcntl.h>
#include <lwip/sockets.h>
#include <unistd.h>

#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

#include "cc1101_regs.h"
#include "frame.h"
#include "hex.h"

namespace esphome::eq3_max_radio {

static const char *const TAG = "eq3_max_radio";

// CC1101 command strobes and status registers (data sheet section 10.4 and 29.3).
static constexpr uint8_t SRES = 0x30, SCAL = 0x33, SRX = 0x34, STX = 0x35, SIDLE = 0x36, SFRX = 0x3A, SFTX = 0x3B;
static constexpr uint8_t PARTNUM = 0x30, VERSION_REG = 0x31, FREQEST = 0x32, MARCSTATE = 0x35, RXBYTES = 0x3B;
static constexpr uint8_t REG_PATABLE = 0x3E, REG_FIFO = 0x3F;
static constexpr uint8_t SPI_READ = 0x80, SPI_BURST = 0x40;
static constexpr uint8_t MARCSTATE_IDLE = 0x01, MARCSTATE_RX = 0x0D, MARCSTATE_RXFIFO_OVERFLOW = 0x11,
                         MARCSTATE_TXFIFO_UNDERFLOW = 0x16;
static constexpr uint32_t RADIO_CHECK_MS = 250;

static constexpr uint32_t PREAMBLE_MS = 1000;
static constexpr uint32_t TX_TIMEOUT_MS = 300;
static constexpr size_t MAX_LINE_LEN = 200;

static float rssi_dbm(uint8_t raw) {
  // Data sheet section 17.3: RSSI offset 74 dB at 868 MHz.
  int v = raw >= 128 ? int(raw) - 256 : int(raw);
  return v / 2.0f - 74.0f;
}

void IRAM_ATTR Eq3MaxRadio::gdo0_isr(Eq3MaxRadio *self) {
  self->rx_time_us_ = esp_timer_get_time();
  self->rx_flag_ = true;
}

// --- CC1101 access ---------------------------------------------------------------

void Eq3MaxRadio::strobe_(uint8_t cmd) {
  this->enable();
  this->write_byte(cmd);
  this->disable();
}

void Eq3MaxRadio::write_reg_(uint8_t addr, uint8_t value) {
  this->enable();
  this->write_byte(addr);
  this->write_byte(value);
  this->disable();
}

uint8_t Eq3MaxRadio::read_reg_(uint8_t addr) {
  this->enable();
  this->write_byte(addr | SPI_READ);
  uint8_t v = this->read_byte();
  this->disable();
  return v;
}

uint8_t Eq3MaxRadio::read_status_(uint8_t addr) {
  // Status registers are read with the burst bit set.
  this->enable();
  this->write_byte(addr | SPI_READ | SPI_BURST);
  uint8_t v = this->read_byte();
  this->disable();
  return v;
}

void Eq3MaxRadio::write_burst_(uint8_t addr, const uint8_t *b, size_t n) {
  this->enable();
  this->write_byte(addr | SPI_BURST);
  this->write_array(b, n);
  this->disable();
}

void Eq3MaxRadio::read_burst_(uint8_t addr, uint8_t *b, size_t n) {
  this->enable();
  this->write_byte(addr | SPI_READ | SPI_BURST);
  this->read_array(b, n);
  this->disable();
}

bool Eq3MaxRadio::init_radio_() {
  this->strobe_(SRES);
  delay(2);
  uint8_t part = this->read_status_(PARTNUM);
  this->chip_version_ = this->read_status_(VERSION_REG);
  if (part != 0x00 || (this->chip_version_ != 0x04 && this->chip_version_ != 0x14)) {
    ESP_LOGE(TAG, "CC1101 antwortet nicht (Teil 0x%02X, Version 0x%02X) - Verkabelung und 3,3 V prüfen", part,
             this->chip_version_);
    return false;
  }
  eq3max::RegValue regs[64];
  size_t n = eq3max::max_registers(this->frequency_offset_, regs, 64);
  for (size_t i = 0; i < n; i++)
    this->write_reg_(regs[i].addr, regs[i].value);
  uint8_t pa = eq3max::max_pa_value();
  this->write_burst_(REG_PATABLE, &pa, 1);
  this->strobe_(SIDLE);
  this->strobe_(SCAL);
  delay(1);
  this->enter_rx_();
  return true;
}

void Eq3MaxRadio::enter_rx_() {
  this->strobe_(SIDLE);
  this->strobe_(SFRX);
  this->strobe_(SRX);
}

// --- ESPHome -----------------------------------------------------------------------

void Eq3MaxRadio::setup() {
  this->spi_setup();
  if (!this->init_radio_()) {
    this->mark_failed();
    return;
  }
  this->gdo0_pin_->setup();
  this->gdo0_pin_->attach_interrupt(&Eq3MaxRadio::gdo0_isr, this, gpio::INTERRUPT_RISING_EDGE);
  this->high_freq_.start();
  this->open_server_();
  this->set_interval("diagnostics", 10000, [this]() { this->publish_(); });
  if (this->connected_sensor_ != nullptr)
    this->connected_sensor_->publish_state(false);
}

void Eq3MaxRadio::dump_config() {
  ESP_LOGCONFIG(TAG, "eq3_max_radio %s:", VERSION);
  LOG_PIN("  CS: ", this->cs_);
  LOG_PIN("  GDO0: ", this->gdo0_pin_);
  ESP_LOGCONFIG(TAG, "  Port: %u", this->port_);
  ESP_LOGCONFIG(TAG, "  CC1101-Version: 0x%02X", this->chip_version_);
  ESP_LOGCONFIG(TAG, "  Frequenzversatz: %d Hz", (int) this->frequency_offset_);
  if (this->is_failed())
    ESP_LOGE(TAG, "  CC1101 antwortet nicht");
}

void Eq3MaxRadio::loop() {
  if (this->rx_flag_)
    this->handle_rx_();
  this->check_radio_(millis());
  this->controller_.loop(millis());
  this->run_tx_();
  this->server_loop_();
}

// --- Receiving ---------------------------------------------------------------------

void Eq3MaxRadio::handle_rx_() {
  this->rx_flag_ = false;
  // GDO0 rises once per good telegram and falls when its first byte is read, so a second
  // telegram that completed in the meantime brings no edge of its own: take all of them.
  bool first = true;
  while (this->read_one_rx_(first))
    first = false;
  if (this->gdo0_pin_->digital_read())
    this->rx_flag_ = true;  // one more completed while reading
  if (this->read_status_(MARCSTATE) != MARCSTATE_RX && this->tx_state_ == TxState::IDLE)
    this->enter_rx_();
}

// One telegram from the RX FIFO; false when none (whole) is left. `first`: this one raised
// GDO0, so it is complete - anything implausible at the head is rubbish and is flushed.
// Later ones may still be coming in and are left alone.
bool Eq3MaxRadio::read_one_rx_(bool first) {
  int64_t rx_us;
  {
    // Written by the GDO0 interrupt; 64 bit are two loads on the ESP32, so not torn here.
    esphome::InterruptLock lock;
    rx_us = this->rx_time_us_;
  }
  uint32_t end_ms = static_cast<uint32_t>(rx_us / 1000);
  uint8_t avail = this->read_status_(RXBYTES);
  if (avail & 0x80) {  // overflow
    ESP_LOGW(TAG, "Empfangspuffer übergelaufen");
    this->enter_rx_();
    return false;
  }
  avail &= 0x7F;
  if (avail == 0)
    return false;
  if (avail < eq3max::FRAME_HEADER + 2) {
    if (first)
      this->enter_rx_();  // a telegram too short for MAX!: rubbish
    return false;
  }
  uint8_t buf[64];
  this->read_burst_(REG_FIFO, buf, 1);
  size_t len = size_t(buf[0]) + 1;  // with the length byte
  if (len < eq3max::FRAME_HEADER || len + 2 > sizeof buf || len + 2 > avail) {
    // The length byte is read now, so what follows cannot be framed any more.
    this->enter_rx_();
    return false;
  }
  this->read_burst_(REG_FIFO, buf + 1, len + 1);  // rest of the telegram + RSSI + LQI/CRC
  uint8_t rssi_raw = buf[len];
  int8_t freqest = static_cast<int8_t>(this->read_status_(FREQEST));
  this->last_rx_ms_ = end_ms;
  this->received_++;
  this->last_rssi_ = rssi_dbm(rssi_raw);
  this->controller_.on_received(buf, len, rssi_raw, end_ms);
  eq3max::Frame f;
  if (eq3max::parse_frame(buf, len, f)) {
    // FREQEST: f_xosc / 2^14 per step (section 29.3).
    ESP_LOGD(TAG, "%06X -> %06X Typ %02X, %.1f dBm, Abweichung %+.1f kHz", (unsigned) f.src, (unsigned) f.dst,
             f.type, this->last_rssi_, freqest * (eq3max::XOSC_HZ / 16384.0f) / 1000.0f);
  }
  return true;
}

// A chip that overflowed or fell out of RX gives no GDO0 edge any more: look every 250 ms.
void Eq3MaxRadio::check_radio_(uint32_t now) {
  if (now - this->radio_check_ms_ < RADIO_CHECK_MS || this->tx_state_ != TxState::IDLE || this->rx_flag_)
    return;
  this->radio_check_ms_ = now;
  uint8_t state = this->read_status_(MARCSTATE) & 0x1F;
  if (state == MARCSTATE_RXFIFO_OVERFLOW || state == MARCSTATE_TXFIFO_UNDERFLOW || state == MARCSTATE_IDLE) {
    ESP_LOGW(TAG, "Funkchip nicht auf Empfang (Zustand 0x%02X), zurückgesetzt", state);
    this->enter_rx_();
  }
}

// --- Sending -----------------------------------------------------------------------

bool Eq3MaxRadio::transmit(const uint8_t *b, size_t n, bool wake) {
  if (n > sizeof(TxItem::bytes) || this->tx_count_ == TX_QUEUE) {
    ESP_LOGW(TAG, "Sendewarteschlange voll, Telegramm verworfen");
    return false;
  }
  TxItem &item = this->tx_queue_[(this->tx_head_ + this->tx_count_) % TX_QUEUE];
  std::memcpy(item.bytes, b, n);
  item.len = n;
  item.wake = wake;
  this->tx_count_++;
  if (this->tx_state_ == TxState::IDLE)
    this->run_tx_();  // an acknowledgement goes out now, not with the next loop
  return true;
}

void Eq3MaxRadio::start_tx_() {
  // Take telegrams that are complete first; a reception the transmission cuts off would
  // otherwise stay in the RX FIFO and spoil the framing of the next one.
  if (this->rx_flag_ || this->gdo0_pin_->digital_read())
    this->handle_rx_();
  TxItem &item = this->tx_queue_[this->tx_head_];
  this->strobe_(SIDLE);
  this->strobe_(SFRX);
  this->strobe_(SFTX);
  if (item.wake) {
    // With an empty TX REG_FIFO the modulator sends preamble until data arrives
    // (data sheet section 15.4): that is the 1 s wake-up preamble.
    this->strobe_(STX);
    this->tx_state_ = TxState::PREAMBLE;
  } else {
    this->write_burst_(REG_FIFO, item.bytes, item.len);
    this->strobe_(STX);
    this->tx_state_ = TxState::SENDING;
    if (millis() - this->last_rx_ms_ < 200)
      ESP_LOGD(TAG, "gesendet %u ms nach dem letzten Empfang", (unsigned) (millis() - this->last_rx_ms_));
  }
  this->tx_since_ms_ = millis();
  this->book_airtime_(eq3max::airtime_cost(item.len, item.wake));
}

void Eq3MaxRadio::run_tx_() {
  uint32_t now = millis();
  switch (this->tx_state_) {
    case TxState::IDLE:
      if (this->tx_count_ > 0)
        this->start_tx_();
      break;
    case TxState::PREAMBLE:
      if (now - this->tx_since_ms_ >= PREAMBLE_MS) {
        TxItem &item = this->tx_queue_[this->tx_head_];
        this->write_burst_(REG_FIFO, item.bytes, item.len);
        this->tx_state_ = TxState::SENDING;
        this->tx_since_ms_ = now;
      }
      break;
    case TxState::SENDING:
      // After TX the radio returns to RX by itself (MCSM1.TXOFF_MODE).
      if (this->read_status_(MARCSTATE) == MARCSTATE_RX || now - this->tx_since_ms_ > TX_TIMEOUT_MS) {
        if (now - this->tx_since_ms_ > TX_TIMEOUT_MS) {
          ESP_LOGW(TAG, "Senden hängt, Funkchip zurück auf Empfang");
          this->enter_rx_();
        }
        this->tx_head_ = (this->tx_head_ + 1) % TX_QUEUE;
        this->tx_count_--;
        this->sent_++;
        this->tx_state_ = TxState::IDLE;
      }
      break;
  }
}

void Eq3MaxRadio::book_airtime_(uint16_t units) {
  uint32_t minute = millis() / 60000;
  if (minute != this->airtime_minute_) {
    uint32_t gap = minute - this->airtime_minute_;
    for (uint32_t i = 1; i <= gap && i <= 60; i++)
      this->airtime_buckets_[(this->airtime_minute_ + i) % 60] = 0;
    this->airtime_minute_ = minute;
  }
  this->airtime_buckets_[minute % 60] += units;
}

// --- TCP ---------------------------------------------------------------------------

void Eq3MaxRadio::open_server_() {
  this->server_fd_ = socket(AF_INET, SOCK_STREAM, 0);
  if (this->server_fd_ < 0)
    return;
  int one = 1;
  setsockopt(this->server_fd_, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
  struct sockaddr_in addr {};
  addr.sin_family = AF_INET;
  addr.sin_port = htons(this->port_);
  addr.sin_addr.s_addr = htonl(INADDR_ANY);
  if (bind(this->server_fd_, reinterpret_cast<struct sockaddr *>(&addr), sizeof addr) != 0 ||
      listen(this->server_fd_, 1) != 0) {
    ESP_LOGW(TAG, "Port %u nicht verfügbar (errno %d), neuer Versuch", this->port_, errno);
    close(this->server_fd_);
    this->server_fd_ = -1;
    return;
  }
  fcntl(this->server_fd_, F_SETFL, fcntl(this->server_fd_, F_GETFL, 0) | O_NONBLOCK);
  ESP_LOGI(TAG, "wartet auf eq3_max an Port %u", this->port_);
}

void Eq3MaxRadio::close_client_() {
  if (this->client_fd_ < 0)
    return;
  close(this->client_fd_);
  this->client_fd_ = -1;
  this->rx_line_.clear();
  if (this->connected_sensor_ != nullptr)
    this->connected_sensor_->publish_state(false);
}

void Eq3MaxRadio::server_loop_() {
  uint32_t now = millis();
  if (this->server_fd_ < 0) {
    if (now - this->server_retry_ms_ > 5000) {
      this->server_retry_ms_ = now;
      this->open_server_();
    }
    return;
  }
  int fd = accept(this->server_fd_, nullptr, nullptr);
  if (fd >= 0) {
    // One client at a time: a new one replaces the old (eq3_max reconnects after a restart).
    if (this->client_fd_ >= 0)
      ESP_LOGI(TAG, "neue Verbindung ersetzt die alte");
    this->close_client_();
    fcntl(fd, F_SETFL, fcntl(fd, F_GETFL, 0) | O_NONBLOCK);
    int one = 1;
    setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
    this->client_fd_ = fd;
    this->controller_.on_session_start();
    if (this->connected_sensor_ != nullptr)
      this->connected_sensor_->publish_state(true);
  }
  if (this->client_fd_ < 0)
    return;
  char buf[128];
  ssize_t n = recv(this->client_fd_, buf, sizeof buf, MSG_DONTWAIT);
  if (n == 0 || (n < 0 && errno != EAGAIN && errno != EWOULDBLOCK)) {
    ESP_LOGI(TAG, "eq3_max getrennt");
    this->close_client_();
    return;
  }
  for (ssize_t i = 0; i < n; i++) {
    char c = buf[i];
    if (c == '\r')
      continue;
    if (c != '\n') {
      if (this->rx_line_.size() < MAX_LINE_LEN)
        this->rx_line_ += c;
      else
        this->rx_line_ = std::string(1, '\x01');  // too long: dropped at the line end
      continue;
    }
    if (!this->rx_line_.empty() && this->rx_line_[0] != '\x01')
      this->controller_.on_line(this->rx_line_, millis());
    this->rx_line_.clear();
  }
}

void Eq3MaxRadio::write_line(const std::string &line) {
  if (this->client_fd_ < 0)
    return;
  std::string out = line + "\r\n";
  ssize_t n = send(this->client_fd_, out.data(), out.size(), MSG_DONTWAIT);
  if (n != static_cast<ssize_t>(out.size())) {
    ESP_LOGW(TAG, "Zeile an eq3_max nicht gesendet, Verbindung wird geschlossen");
    this->close_client_();
  }
}

// --- Diagnostics -------------------------------------------------------------------

void Eq3MaxRadio::publish_() {
  this->book_airtime_(0);  // rolls the buckets forward
  uint32_t units = 0;
  for (uint32_t b : this->airtime_buckets_)
    units += b;
  if (this->airtime_sensor_ != nullptr)
    this->airtime_sensor_->publish_state(units / 100.0f);
  if (this->credit_sensor_ != nullptr)
    this->credit_sensor_->publish_state(this->controller_.credit() / 100.0f);
  if (this->received_sensor_ != nullptr)
    this->received_sensor_->publish_state(this->received_);
  if (this->sent_sensor_ != nullptr)
    this->sent_sensor_->publish_state(this->sent_);
  if (this->rssi_sensor_ != nullptr && !std::isnan(this->last_rssi_))
    this->rssi_sensor_->publish_state(this->last_rssi_);
  if (this->chip_version_sensor_ != nullptr)
    this->chip_version_sensor_->publish_state(this->chip_version_);
}

}  // namespace esphome::eq3_max_radio
