// SPDX-License-Identifier: MIT
#include <cstring>
#include <string>

#include "frame.h"
#include "hex.h"
#include "test.h"

using namespace eq3max;

// Python: encode_frame(build_ack(1, 0x123456, 0x654321, b"\x00"))
static const char ACK_HEX[] = "0B0102021234566543210000";

TEST(hex_roundtrip) {
  uint8_t b[32];
  size_t len = 0;
  CHECK(from_hex(ACK_HEX, std::strlen(ACK_HEX), b, sizeof b, len));
  CHECK(len == 12);
  std::string out;
  to_hex(b, len, out);
  CHECK(out == ACK_HEX);
  CHECK(from_hex("0b01", 4, b, sizeof b, len) && len == 2 && b[0] == 0x0B);
  CHECK(!from_hex("0G", 2, b, sizeof b, len));
  CHECK(!from_hex("ABC", 3, b, sizeof b, len));
  CHECK(!from_hex("AABBCC", 6, b, 2, len));  // does not fit
}

TEST(parse_frame_ack) {
  uint8_t b[32];
  size_t len = 0;
  from_hex(ACK_HEX, std::strlen(ACK_HEX), b, sizeof b, len);
  Frame f;
  CHECK(parse_frame(b, len, f));
  CHECK(f.counter == 1);
  CHECK(f.flags == 2);
  CHECK(f.type == 2);
  CHECK(f.src == 0x123456);
  CHECK(f.dst == 0x654321);
  CHECK(f.group == 0);
  CHECK(f.payload_len == 1 && f.payload[0] == 0x00);
}

TEST(parse_frame_rejects_bad_length) {
  uint8_t b[32];
  size_t len = 0;
  from_hex(ACK_HEX, std::strlen(ACK_HEX), b, sizeof b, len);
  Frame f;
  CHECK(!parse_frame(b, len - 1, f));  // length byte no longer n-1
  uint8_t shortb[10] = {9, 1, 0, 3, 0x12, 0x34, 0x56, 0x65, 0x43, 0x21};
  CHECK(!parse_frame(shortb, sizeof shortb, f));
  // Time request 0x03 without payload: 11 bytes.
  uint8_t req[11] = {10, 1, 0, 3, 0x12, 0x34, 0x56, 0x65, 0x43, 0x21, 0x00};
  CHECK(parse_frame(req, sizeof req, f));
  CHECK(f.payload_len == 0 && f.type == 3);
}

TEST(build_frame_roundtrip) {
  uint8_t b[32];
  size_t len = 0;
  from_hex(ACK_HEX, std::strlen(ACK_HEX), b, sizeof b, len);
  Frame f;
  parse_frame(b, len, f);
  uint8_t out[64];
  size_t n = build_frame(f, out, sizeof out);
  CHECK(n == len);
  CHECK(std::memcmp(out, b, len) == 0);
  CHECK(build_frame(f, out, 5) == 0);  // does not fit
}

TEST(make_ack_swaps) {
  Frame f{};
  f.counter = 0x2A;
  f.flags = 0x06;
  f.type = 0x30;
  f.src = 0x123456;
  f.dst = 0x654321;
  f.group = 0;
  f.payload[0] = 0x12;
  f.payload_len = 1;
  const uint8_t p[] = {0x00};
  Frame a = make_ack(f, p, 1);
  CHECK(a.src == 0x654321);
  CHECK(a.dst == 0x123456);
  CHECK(a.counter == 0x2A);
  CHECK(a.flags == 0x02);
  CHECK(a.type == 0x02);
  CHECK(a.group == 0);
  CHECK(a.payload_len == 1 && a.payload[0] == 0x00);
}

TEST(cost_values) {
  CHECK(airtime_cost(11, false) == 9);
  CHECK(airtime_cost(11, true) == 109);
  CHECK(airtime_cost(20, true) == 116);
}
