// SPDX-License-Identifier: MIT
#include "ack.h"
#include "fake_io.h"
#include "test.h"

using namespace eq3max;

static Frame frame_of(const std::vector<uint8_t> &b) {
  Frame f;
  parse_frame(b.data(), b.size(), f);
  return f;
}

static std::vector<uint8_t> decide(const Frame &f, uint32_t central, const AckTable &t, bool &sent) {
  uint8_t p[8];
  size_t n = 0;
  sent = decide_ack(f, central, t, p, n);
  return std::vector<uint8_t>(p, p + (sent ? n : 0));
}

TEST(table_set_erase) {
  AckTable t;
  const uint8_t p[] = {0x00};
  CHECK(t.set(0x1A2B3C, false, p, 1));
  CHECK(t.size() == 1);
  CHECK(t.set(0x1A2B3C, true, p, 1));  // overwrites
  CHECK(t.size() == 1 && t.find(0x1A2B3C)->wall);
  CHECK(!t.set(0x123456, false, p, 0));
  const uint8_t nine[9] = {};
  CHECK(!t.set(0x123456, false, nine, 9));
  t.erase(0x1A2B3C);
  CHECK(t.find(0x1A2B3C) == nullptr);
}

TEST(zv_capacity) {
  AckTable t;
  const uint8_t p[] = {0x00};
  for (uint32_t a = 1; a <= 33; a++)
    t.set(a, false, p, 1);
  CHECK(t.size() == AckTable::CAPACITY);
  CHECK(AckTable::CAPACITY == 32);
}

TEST(decide_central_types) {
  AckTable t;
  bool sent;
  for (uint8_t type : {0x30, 0x40, 0x50}) {
    auto p = decide(frame_of(telegram(1, type, 0x123456, 0x654321, {0x12})), 0x654321, t, sent);
    CHECK(sent && p == std::vector<uint8_t>{0x00});
  }
  decide(frame_of(telegram(1, 0x60, 0x123456, 0x654321, {0x12})), 0x654321, t, sent);
  CHECK(!sent);
  decide(frame_of(telegram(1, 0x03, 0x123456, 0x654321, {0x18, 0x0C, 0x0E, 0x16, 0x1E})), 0x654321, t, sent);
  CHECK(sent);
  decide(frame_of(telegram(1, 0x03, 0x123456, 0x654321, {})), 0x654321, t, sent);
  CHECK(!sent);
  decide(frame_of(telegram(1, 0x30, 0x123456, 0x654321, {0x12})), 0, t, sent);  // Za000000
  CHECK(!sent);
}
