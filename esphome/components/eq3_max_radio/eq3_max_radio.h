// SPDX-License-Identifier: MIT
// ESPHome shell around the eq3_max_radio core: CC1101 over SPI, GDO0 interrupt,
// TCP server for eq3_max, diagnostics. The protocol logic is in core/.
#pragma once

#include <string>

#include "esphome/components/binary_sensor/binary_sensor.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/spi/spi.h"
#include "esphome/core/component.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"

#include "controller.h"

namespace esphome::eq3_max_radio {

// Reported in the version line ("V <version> eq3_max_radio caps=zv"); keep in step
// with eq3_max's manifest.json when releasing.
static constexpr const char *VERSION = "0.13.0";

class Eq3MaxRadio : public Component,
                    public spi::SPIDevice<spi::BIT_ORDER_MSB_FIRST, spi::CLOCK_POLARITY_LOW,
                                          spi::CLOCK_PHASE_LEADING, spi::DATA_RATE_1MHZ>,
                    public eq3max::RadioIo {
 public:
  void set_gdo0_pin(InternalGPIOPin *pin) { this->gdo0_pin_ = pin; }
  void set_port(uint16_t port) { this->port_ = port; }
  void set_frequency_offset(int32_t hz) { this->frequency_offset_ = hz; }
  void set_airtime_last_hour_sensor(sensor::Sensor *s) { this->airtime_sensor_ = s; }
  void set_credit_sensor(sensor::Sensor *s) { this->credit_sensor_ = s; }
  void set_received_sensor(sensor::Sensor *s) { this->received_sensor_ = s; }
  void set_sent_sensor(sensor::Sensor *s) { this->sent_sensor_ = s; }
  void set_rssi_sensor(sensor::Sensor *s) { this->rssi_sensor_ = s; }
  void set_chip_version_sensor(sensor::Sensor *s) { this->chip_version_sensor_ = s; }
  void set_connected_binary_sensor(binary_sensor::BinarySensor *s) { this->connected_sensor_ = s; }

  void setup() override;
  void loop() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::AFTER_WIFI; }

  // eq3max::RadioIo
  bool transmit(const uint8_t *b, size_t n, bool wake) override;
  void write_line(const std::string &line) override;

 protected:
  enum class TxState : uint8_t { IDLE, PREAMBLE, SENDING };
  struct TxItem {
    uint8_t bytes[64];
    size_t len;
    bool wake;
  };
  static constexpr size_t TX_QUEUE = 8;

  static void gdo0_isr(Eq3MaxRadio *self);

  // CC1101 access.
  void strobe_(uint8_t cmd);
  void write_reg_(uint8_t addr, uint8_t value);
  uint8_t read_reg_(uint8_t addr);
  uint8_t read_status_(uint8_t addr);
  void write_burst_(uint8_t addr, const uint8_t *b, size_t n);
  void read_burst_(uint8_t addr, uint8_t *b, size_t n);
  bool init_radio_();
  void enter_rx_();

  void handle_rx_();
  bool read_one_rx_(bool first);
  void check_radio_(uint32_t now);
  void run_tx_();
  void start_tx_();
  void server_loop_();
  void open_server_();
  void close_client_();
  void publish_();
  void book_airtime_(uint16_t units);

  InternalGPIOPin *gdo0_pin_{nullptr};
  uint16_t port_{2323};
  int32_t frequency_offset_{0};
  eq3max::Controller controller_{*this, VERSION};
  HighFrequencyLoopRequester high_freq_;

  volatile bool rx_flag_{false};
  volatile int64_t rx_time_us_{0};
  uint32_t last_rx_ms_{0};

  TxItem tx_queue_[TX_QUEUE];
  size_t tx_head_{0}, tx_count_{0};
  TxState tx_state_{TxState::IDLE};
  uint32_t tx_since_ms_{0};
  uint32_t radio_check_ms_{0};

  int server_fd_{-1};
  int client_fd_{-1};
  uint32_t server_retry_ms_{0};
  std::string rx_line_;

  // Airtime of the last hour in 10 ms units, one bucket per minute.
  uint32_t airtime_buckets_[60]{};
  uint32_t airtime_minute_{0};
  uint32_t received_{0}, sent_{0};
  float last_rssi_{NAN};
  uint8_t chip_version_{0};

  sensor::Sensor *airtime_sensor_{nullptr};
  sensor::Sensor *credit_sensor_{nullptr};
  sensor::Sensor *received_sensor_{nullptr};
  sensor::Sensor *sent_sensor_{nullptr};
  sensor::Sensor *rssi_sensor_{nullptr};
  sensor::Sensor *chip_version_sensor_{nullptr};
  binary_sensor::BinarySensor *connected_sensor_{nullptr};
};

}  // namespace esphome::eq3_max_radio
