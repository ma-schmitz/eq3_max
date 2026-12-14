// SPDX-License-Identifier: MIT
// Send credit in 10 ms units, kept like a-culfw on the Cube: at most 36 s, one unit
// back per second, half of it after a restart.
#pragma once
#include <cstdint>

namespace eq3max {

class Credit {
 public:
  static constexpr uint16_t MAX = 3600;
  explicit Credit(uint16_t start = MAX / 2) : value_(start) {}
  // Monotonic time in ms; the first call only sets the reference.
  void advance_ms(uint32_t now_ms);
  // Takes `cost` if there is enough, otherwise leaves the credit alone.
  bool take(uint16_t cost);
  // Books `cost` whatever is left (acknowledgements are never refused); stops at 0.
  void book(uint16_t cost);
  // Gives `cost` back (a send that did not go out after all); stops at MAX.
  void give(uint16_t cost);
  uint16_t value() const { return value_; }

 private:
  uint16_t value_;
  uint32_t last_ms_{0};
  bool started_{false};
};

}  // namespace eq3max
