// SPDX-License-Identifier: MIT
#include "ack.h"

#include <cstring>

namespace eq3max {

namespace {

constexpr uint8_t TYPE_TIME_INFORMATION = 0x03;
constexpr uint8_t TYPE_SHUTTER_CONTACT_STATE = 0x30;
constexpr uint8_t TYPE_SET_TEMPERATURE = 0x40;
constexpr uint8_t TYPE_PUSH_BUTTON_STATE = 0x50;

constexpr uint8_t MODE_AUTO = 0;
constexpr uint8_t MODE_BOOST = 3;
// Setpoints in half degrees: off is 4.5, on is 30.5.
constexpr uint8_t TARGET_MIN = 9;
constexpr uint8_t TARGET_MAX = 61;

// Wall thermostat acknowledgement: ok marker, status bits with the mode, 0x04,
// target in half degrees (eq3_max messages.encode_wall_ack).
size_t wall_ack(uint8_t mode, uint8_t target, uint8_t *out) {
  out[0] = 0x01;
  out[1] = 0x18 | mode;
  out[2] = 0x04;
  out[3] = target;
  return 4;
}

bool is_wall_form(const AckTable::Entry &e) { return e.len == 4 && e.payload[0] == 0x01; }

size_t copy_entry(const AckTable::Entry &e, uint8_t *out) {
  std::memcpy(out, e.payload, e.len);
  return e.len;
}

size_t wall_setpoint_answer(const AckTable::Entry &e, const Frame &f, uint8_t *out) {
  uint8_t mode = f.payload[0] >> 6;
  uint8_t target = f.payload[0] & 0x3F;
  bool own_target = mode != MODE_BOOST && !(mode == MODE_AUTO && target == 0);
  if (own_target && target >= TARGET_MIN && target <= TARGET_MAX)
    return wall_ack(mode, target, out);
  if (own_target)
    return copy_entry(e, out);  // not a setpoint: the room stays as it is
  if (!is_wall_form(e))
    return copy_entry(e, out);  // no target known
  return wall_ack(mode, e.payload[3], out);
}

}  // namespace

bool AckTable::set(uint32_t addr, bool wall, const uint8_t *p, size_t n) {
  if (n == 0 || n > ACK_PAYLOAD_MAX)
    return false;
  Entry *e = const_cast<Entry *>(find(addr));
  if (e == nullptr) {
    if (size_ == CAPACITY)
      return false;
    e = &entries_[size_++];
  }
  e->addr = addr;
  e->wall = wall;
  std::memcpy(e->payload, p, n);
  e->len = n;
  return true;
}

void AckTable::erase(uint32_t addr) {
  for (size_t i = 0; i < size_; i++) {
    if (entries_[i].addr == addr) {
      entries_[i] = entries_[--size_];
      return;
    }
  }
}

const AckTable::Entry *AckTable::find(uint32_t addr) const {
  for (size_t i = 0; i < size_; i++) {
    if (entries_[i].addr == addr)
      return &entries_[i];
  }
  return nullptr;
}

bool decide_ack(const Frame &f, uint32_t central, const AckTable &t, uint8_t *payload, size_t &len) {
  if (f.type == TYPE_ACK)
    return false;
  if (const AckTable::Entry *e = t.find(f.dst)) {
    if ((central != 0 && f.src == central) || t.find(f.src) != nullptr)
      return false;
    if (e->wall && f.type == TYPE_SET_TEMPERATURE && f.payload_len >= 1)
      len = wall_setpoint_answer(*e, f, payload);
    else
      len = copy_entry(*e, payload);
    return true;
  }
  if (central == 0 || f.dst != central || f.src == central)
    return false;
  bool wanted = f.type == TYPE_SHUTTER_CONTACT_STATE || f.type == TYPE_SET_TEMPERATURE ||
                f.type == TYPE_PUSH_BUTTON_STATE || (f.type == TYPE_TIME_INFORMATION && f.payload_len > 0);
  if (!wanted)
    return false;
  payload[0] = 0x00;
  len = 1;
  return true;
}

}  // namespace eq3max
