// SPDX-License-Identifier: MIT
// A MAX! telegram as it is on air after the CC1101 removed preamble, sync word,
// whitening and CRC: length, counter, flags, type, source, destination, group, payload.
#pragma once
#include <cstddef>
#include <cstdint>

namespace eq3max {

// Length byte + counter + flags + type + 3 + 3 address bytes + group.
static constexpr size_t FRAME_HEADER = 11;
static constexpr size_t MAX_PAYLOAD = 48;

static constexpr uint8_t TYPE_ACK = 0x02;

struct Frame {
  uint8_t counter;
  uint8_t flags;
  uint8_t type;
  uint32_t src;
  uint32_t dst;
  uint8_t group;
  uint8_t payload[MAX_PAYLOAD];
  size_t payload_len;
};

// `b[0]` is the length byte and must be n - 1; at least FRAME_HEADER bytes.
bool parse_frame(const uint8_t *b, size_t n, Frame &f);
// Bytes written (with the length byte), 0 if `cap` is too small.
size_t build_frame(const Frame &f, uint8_t *out, size_t cap);
// The acknowledgement of a received telegram: flags 0x02, its counter, from its
// destination back to its source, group 0.
Frame make_ack(const Frame &received, const uint8_t *payload, size_t len);
// Airtime in 10 ms units as eq3_max books it: 1 s wake-up preamble if `wake`, plus
// 8 ms per byte (length byte included), rounded up.
uint16_t airtime_cost(size_t bytes, bool wake);

}  // namespace eq3max
