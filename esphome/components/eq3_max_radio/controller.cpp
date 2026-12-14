// SPDX-License-Identifier: MIT
#include "controller.h"

#include <cstdio>
#include <cstring>

#include "hex.h"

namespace eq3max {

namespace {

bool parse_addr(const std::string &s, size_t pos, uint32_t &addr) {
  uint8_t b[3];
  size_t len = 0;
  if (s.size() < pos + 6 || !from_hex(s.data() + pos, 6, b, sizeof b, len))
    return false;
  addr = uint32_t(b[0]) << 16 | uint32_t(b[1]) << 8 | b[2];
  return true;
}

}  // namespace

void Controller::on_line(const std::string &line, uint32_t now_ms) {
  credit_.advance_ms(now_ms);
  if (line == "V") {
    io_.write_line(std::string("V ") + version_ + " eq3_max_radio caps=zv");
  } else if (line == "X") {
    char buf[16];
    std::snprintf(buf, sizeof buf, "%02X%5u", report_flags_, unsigned(credit_.value()));
    io_.write_line(buf);
  } else if (line.size() == 3 && line[0] == 'X') {
    uint8_t flags;
    size_t len;
    if (from_hex(line.data() + 1, 2, &flags, 1, len))
      report_flags_ = flags;
  } else if (line.rfind("Za", 0) == 0) {
    uint32_t addr;
    if (line.size() == 8 && parse_addr(line, 2, addr))
      central_ = addr;
  } else if (line.rfind("Zs", 0) == 0 || line.rfind("Zf", 0) == 0) {
    send_line_(line.substr(2), line[1] == 's');
  } else if (line.rfind("Zv", 0) == 0) {
    table_line_(line);
  }
  // "Zr" and anything else: nothing to do.
}

void Controller::send_line_(const std::string &hex, bool wake) {
  uint8_t b[FRAME_HEADER + MAX_PAYLOAD];
  size_t len = 0;
  if (hex.empty() || !from_hex(hex.data(), hex.size(), b, sizeof b, len))
    return;
  // The length byte must match what came: anything else is not a telegram.
  if (len < FRAME_HEADER || size_t(b[0]) + 1 != len)
    return;
  if (!credit_.take(airtime_cost(len, wake))) {
    io_.write_line("LOVF");
    return;
  }
  if (pending_count_ > 0 && held_count_ < HELD_MAX) {
    HeldSend &h = held_[held_count_++];
    std::memcpy(h.bytes, b, len);
    h.len = len;
    h.wake = wake;
    return;
  }
  if (!io_.transmit(b, len, wake))
    credit_.give(airtime_cost(len, wake));  // not sent: the credit stays
}

void Controller::table_line_(const std::string &line) {
  if (line == "Zv-") {
    table_.clear();
    return;
  }
  uint32_t addr;
  if (line.rfind("Zv-", 0) == 0) {
    if (line.size() == 9 && parse_addr(line, 3, addr))
      table_.erase(addr);
    return;
  }
  bool wall = line.size() > 2 && line[2] == 'W';
  size_t pos = wall ? 3 : 2;
  uint8_t p[ACK_PAYLOAD_MAX];
  size_t len = 0;
  if (!parse_addr(line, pos, addr) || line.size() == pos + 6)
    return;
  if (!from_hex(line.data() + pos + 6, line.size() - pos - 6, p, sizeof p, len))
    return;
  table_.set(addr, wall, p, len);
}

void Controller::on_received(const uint8_t *b, size_t n, uint8_t rssi_raw, uint32_t now_ms) {
  Frame f;
  if (!parse_frame(b, n, f))
    return;
  uint8_t payload[ACK_PAYLOAD_MAX];
  size_t len = 0;
  if (pending_count_ < PENDING_MAX && decide_ack(f, central_, table_, payload, len)) {
    PendingAck &p = pending_[pending_count_];
    p.len = build_frame(make_ack(f, payload, len), p.bytes, sizeof p.bytes);
    p.due_ms = now_ms + ACK_DELAY_MS;
    if (p.len > 0)
      pending_count_++;
  }
  if (report_flags_ != 0) {
    std::string line = "Z";
    to_hex(b, n, line);
    to_hex(&rssi_raw, 1, line);
    io_.write_line(line);
  }
}

void Controller::loop(uint32_t now_ms) {
  credit_.advance_ms(now_ms);
  size_t i = 0;
  while (i < pending_count_) {
    PendingAck &p = pending_[i];
    if (int32_t(now_ms - p.due_ms) < 0) {
      i++;
      continue;
    }
    io_.transmit(p.bytes, p.len, false);
    credit_.book(airtime_cost(p.len, false));  // booked, never refused
    pending_[i] = pending_[--pending_count_];
  }
  if (pending_count_ == 0 && held_count_ > 0) {
    for (size_t k = 0; k < held_count_; k++) {
      if (!io_.transmit(held_[k].bytes, held_[k].len, held_[k].wake))
        credit_.give(airtime_cost(held_[k].len, held_[k].wake));
    }
    held_count_ = 0;
  }
}

}  // namespace eq3max
