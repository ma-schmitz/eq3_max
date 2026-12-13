// SPDX-License-Identifier: MIT
// Which telegrams the module acknowledges itself, and with what.
//
// eq3_max keeps a table of its virtual devices on the module ("Zv"): their
// acknowledgement must be on air about 20 ms after the telegram, and a network
// connection is too slow for that. The central's own address ("Za") is answered
// like a-culfw does.
#pragma once
#include <cstddef>
#include <cstdint>

#include "frame.h"

namespace eq3max {

static constexpr size_t ACK_PAYLOAD_MAX = 8;

class AckTable {
 public:
  static constexpr size_t CAPACITY = 32;
  struct Entry {
    uint32_t addr;
    // A wall thermostat answers a setpoint with that setpoint (see decide_ack).
    bool wall;
    uint8_t payload[ACK_PAYLOAD_MAX];
    size_t len;
  };
  // Adds or replaces; false if full, or the payload is empty or too long.
  bool set(uint32_t addr, bool wall, const uint8_t *p, size_t n);
  void erase(uint32_t addr);
  void clear() { size_ = 0; }
  const Entry *find(uint32_t addr) const;
  size_t size() const { return size_; }

 private:
  Entry entries_[CAPACITY];
  size_t size_{0};
};

// True if `f` is to be acknowledged; the payload goes to `payload` (room for
// ACK_PAYLOAD_MAX bytes). `central` 0: the central's address is not answered.
//
// - Acknowledgements are never acknowledged.
// - A table address answers everything but telegrams from the central or from
//   another table address (virtual devices talk among themselves through eq3_max).
//   A wall thermostat answers a setpoint (0x40) with mode and target of the
//   telegram, as eq3_max does: the thermostat retries otherwise. The target comes
//   from the table for a boost, automatic mode without a target, or a target
//   outside 4.5-30.5 degrees (then the table payload is the answer as it is).
// - The central answers 0x30, 0x40, 0x50 and a time information with payload.
bool decide_ack(const Frame &f, uint32_t central, const AckTable &t, uint8_t *payload, size_t &len);

}  // namespace eq3max
