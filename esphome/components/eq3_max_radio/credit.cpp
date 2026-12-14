// SPDX-License-Identifier: MIT
#include "credit.h"

namespace eq3max {

void Credit::advance_ms(uint32_t now_ms) {
  if (!started_) {
    started_ = true;
    last_ms_ = now_ms;
    return;
  }
  uint32_t seconds = (now_ms - last_ms_) / 1000;  // wraps correctly
  if (seconds == 0)
    return;
  last_ms_ += seconds * 1000;  // the remainder carries over
  uint32_t v = value_ + seconds;
  value_ = v > MAX ? MAX : static_cast<uint16_t>(v);
}

bool Credit::take(uint16_t cost) {
  if (cost > value_)
    return false;
  value_ -= cost;
  return true;
}

void Credit::book(uint16_t cost) { value_ = cost > value_ ? 0 : value_ - cost; }

void Credit::give(uint16_t cost) {
  uint32_t v = uint32_t(value_) + cost;
  value_ = v > MAX ? MAX : static_cast<uint16_t>(v);
}

}  // namespace eq3max
