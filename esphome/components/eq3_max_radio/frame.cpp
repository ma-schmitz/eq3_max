// SPDX-License-Identifier: MIT
#include "frame.h"

#include <cstring>

namespace eq3max {

static uint32_t addr(const uint8_t *b) { return uint32_t(b[0]) << 16 | uint32_t(b[1]) << 8 | b[2]; }

static void put_addr(uint8_t *b, uint32_t a) {
  b[0] = a >> 16;
  b[1] = a >> 8;
  b[2] = a;
}

bool parse_frame(const uint8_t *b, size_t n, Frame &f) {
  if (n < FRAME_HEADER || b[0] != n - 1 || n - FRAME_HEADER > MAX_PAYLOAD)
    return false;
  f.counter = b[1];
  f.flags = b[2];
  f.type = b[3];
  f.src = addr(b + 4);
  f.dst = addr(b + 7);
  f.group = b[FRAME_HEADER - 1];
  f.payload_len = n - FRAME_HEADER;
  std::memcpy(f.payload, b + FRAME_HEADER, f.payload_len);
  return true;
}

size_t build_frame(const Frame &f, uint8_t *out, size_t cap) {
  size_t n = FRAME_HEADER + f.payload_len;
  if (f.payload_len > MAX_PAYLOAD || n > cap)
    return 0;
  out[0] = static_cast<uint8_t>(n - 1);
  out[1] = f.counter;
  out[2] = f.flags;
  out[3] = f.type;
  put_addr(out + 4, f.src);
  put_addr(out + 7, f.dst);
  out[FRAME_HEADER - 1] = f.group;
  std::memcpy(out + FRAME_HEADER, f.payload, f.payload_len);
  return n;
}

Frame make_ack(const Frame &received, const uint8_t *payload, size_t len) {
  Frame a{};
  a.counter = received.counter;
  a.flags = 0x02;
  a.type = TYPE_ACK;
  a.src = received.dst;
  a.dst = received.src;
  a.group = 0;
  a.payload_len = len > MAX_PAYLOAD ? MAX_PAYLOAD : len;
  std::memcpy(a.payload, payload, a.payload_len);
  return a;
}

uint16_t airtime_cost(size_t bytes, bool wake) {
  // 8 ms per byte = 0.8 units of 10 ms.
  return static_cast<uint16_t>((wake ? 100 : 0) + (bytes * 8 + 9) / 10);
}

}  // namespace eq3max
