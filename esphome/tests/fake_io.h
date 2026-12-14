// SPDX-License-Identifier: MIT
#pragma once
#include <string>
#include <vector>

#include "controller.h"
#include "frame.h"
#include "hex.h"

struct Sent {
  std::vector<uint8_t> bytes;
  bool wake;
};

struct FakeIo : eq3max::RadioIo {
  std::vector<std::string> lines;
  std::vector<Sent> sent;
  bool accept = true;  // false: the send queue is full
  bool transmit(const uint8_t *b, size_t n, bool wake) override {
    if (!accept)
      return false;
    sent.push_back({std::vector<uint8_t>(b, b + n), wake});
    return true;
  }
  void write_line(const std::string &line) override { lines.push_back(line); }
};

// A telegram as bytes (length byte included).
inline std::vector<uint8_t> telegram(uint8_t counter, uint8_t type, uint32_t src, uint32_t dst,
                                     std::vector<uint8_t> payload) {
  eq3max::Frame f{};
  f.counter = counter;
  f.flags = 0x06;
  f.type = type;
  f.src = src;
  f.dst = dst;
  f.payload_len = payload.size();
  for (size_t i = 0; i < payload.size(); i++)
    f.payload[i] = payload[i];
  uint8_t out[64];
  size_t n = eq3max::build_frame(f, out, sizeof out);
  return std::vector<uint8_t>(out, out + n);
}

// Payload of the acknowledgement that was sent last.
inline std::vector<uint8_t> ack_payload(const Sent &s) {
  return std::vector<uint8_t>(s.bytes.begin() + eq3max::FRAME_HEADER, s.bytes.end());
}

inline std::string hex(const std::vector<uint8_t> &b) {
  std::string s;
  eq3max::to_hex(b.data(), b.size(), s);
  return s;
}
