// SPDX-License-Identifier: MIT
#include "controller.h"
#include "fake_io.h"
#include "test.h"

using namespace eq3max;

static const uint32_t CENTRAL = 0x654321;
static const uint32_t WALL = 0x1A2B3C;
static const uint32_t DEVICE = 0x123456;

struct Rig {
  FakeIo io;
  Controller c{io, "0.13.0"};
  uint32_t now = 1000;
  void line(const std::string &l) { c.on_line(l, now); }
  // Receives a telegram at `now` and runs the loop 20 ms later.
  void receive(const std::vector<uint8_t> &b, uint8_t rssi = 0x4A) {
    c.on_received(b.data(), b.size(), rssi, now);
    now += 20;
    c.loop(now);
  }
};

TEST(version_line) {
  Rig r;
  r.line("V");
  CHECK(r.io.lines.size() == 1);
  CHECK(r.io.lines[0].rfind("V ", 0) == 0);
  CHECK(r.io.lines[0].find(" caps=zv") != std::string::npos);
  CHECK(r.io.lines[0] == "V 0.13.0 eq3_max_radio caps=zv");
}

TEST(x_answer_format) {
  Rig r;
  r.line("X");
  r.line("X21");
  r.line("X");
  CHECK(r.io.lines.size() == 2);
  CHECK(r.io.lines[0] == "00 1800");
  CHECK(r.io.lines[1] == "21 1800");
}

TEST(zs_sends_with_wake_and_books) {
  Rig r;
  r.line("Zs" + hex(telegram(1, 0x40, CENTRAL, DEVICE, {0x6A})));
  CHECK(r.io.sent.size() == 1 && r.io.sent[0].wake);
  CHECK(r.c.credit() == 1800 - airtime_cost(12, true));
  r.line("Zf" + hex(telegram(2, 0x40, CENTRAL, DEVICE, {0x6A})));
  CHECK(r.io.sent.size() == 2 && !r.io.sent[1].wake);
}

TEST(zs_lovf) {
  Rig r;
  // 16 wake-up sends of 110 units (12 bytes) leave 1800 - 16*110 = 40.
  CHECK(airtime_cost(12, true) == 110);
  for (int i = 0; i < 16; i++)
    r.line("Zs" + hex(telegram(i, 0x40, CENTRAL, DEVICE, {0x6A})));
  CHECK(r.c.credit() == 40);
  r.io.lines.clear();
  r.line("Zs" + hex(telegram(99, 0x40, CENTRAL, DEVICE, {0x6A})));
  CHECK(r.io.lines.size() == 1 && r.io.lines[0] == "LOVF");
  CHECK(r.io.sent.size() == 16);
  CHECK(r.c.credit() == 40);
}

TEST(za_ack_types) {
  Rig r;
  r.line("Za654321");
  CHECK(r.c.central() == CENTRAL);
  auto b = telegram(7, 0x30, DEVICE, CENTRAL, {0x12});
  r.c.on_received(b.data(), b.size(), 0x4A, r.now);
  r.c.loop(r.now + 19);
  CHECK(r.io.sent.empty());
  r.c.loop(r.now + 20);
  CHECK(r.io.sent.size() == 1 && !r.io.sent[0].wake);
  Frame a;
  CHECK(parse_frame(r.io.sent[0].bytes.data(), r.io.sent[0].bytes.size(), a));
  CHECK(a.type == 0x02 && a.flags == 0x02 && a.counter == 7 && a.src == CENTRAL && a.dst == DEVICE);
  CHECK(ack_payload(r.io.sent[0]) == std::vector<uint8_t>{0x00});
  r.now += 100;
  r.receive(telegram(8, 0x40, DEVICE, CENTRAL, {0x6A}));
  r.receive(telegram(9, 0x50, DEVICE, CENTRAL, {0x00}));
  r.receive(telegram(10, 0x60, DEVICE, CENTRAL, {0x00}));
  CHECK(r.io.sent.size() == 3);
  r.receive(telegram(11, 0x03, DEVICE, CENTRAL, {0x18, 0x0C, 0x0E, 0x16, 0x1E}));
  r.receive(telegram(12, 0x03, DEVICE, CENTRAL, {}));
  CHECK(r.io.sent.size() == 4);
}

TEST(table_contact) {
  Rig r;
  r.line("Za654321");
  r.line("Zv1A2B3C00");
  r.receive(telegram(1, 0x70, DEVICE, WALL, {0x01}));
  CHECK(r.io.sent.size() == 1 && ack_payload(r.io.sent[0]) == std::vector<uint8_t>{0x00});
  r.receive(telegram(2, 0x02, DEVICE, WALL, {0x00}));  // an acknowledgement
  r.receive(telegram(3, 0x40, CENTRAL, WALL, {0x6A}));  // from the central
  r.line("Zv11111100");
  r.receive(telegram(4, 0x30, 0x111111, WALL, {0x00}));  // from another table address
  CHECK(r.io.sent.size() == 1);
}

TEST(table_wall_echo) {
  Rig r;
  r.line("ZvW1A2B3C0119042A");  // manual 21.0
  r.receive(telegram(1, 0x40, DEVICE, WALL, {0x6A}));  // manual 21.0
  CHECK(ack_payload(r.io.sent.back()) == (std::vector<uint8_t>{0x01, 0x19, 0x04, 0x2A}));
  r.receive(telegram(2, 0x40, DEVICE, WALL, {(1 << 6) | 44}));  // manual 22.0: echoed
  CHECK(ack_payload(r.io.sent.back()) == (std::vector<uint8_t>{0x01, 0x19, 0x04, 0x2C}));
}

TEST(table_wall_fallbacks) {
  Rig r;
  r.line("ZvW1A2B3C0118042A");  // auto 21.0
  r.receive(telegram(1, 0x40, DEVICE, WALL, {(3 << 6) | 40}));  // boost
  CHECK(ack_payload(r.io.sent.back()) == (std::vector<uint8_t>{0x01, 0x1B, 0x04, 0x2A}));
  r.receive(telegram(2, 0x40, DEVICE, WALL, {0x00}));  // auto without target
  CHECK(ack_payload(r.io.sent.back()) == (std::vector<uint8_t>{0x01, 0x18, 0x04, 0x2A}));
  r.receive(telegram(3, 0x40, DEVICE, WALL, {(1 << 6) | 63}));  // 31.5: not a setpoint
  CHECK(ack_payload(r.io.sent.back()) == (std::vector<uint8_t>{0x01, 0x18, 0x04, 0x2A}));
  r.receive(telegram(4, 0x42, DEVICE, WALL, {0x2A, 0x00, 0xD2}));  // other type: table
  CHECK(ack_payload(r.io.sent.back()) == (std::vector<uint8_t>{0x01, 0x18, 0x04, 0x2A}));
  r.line("ZvW1A2B3C00");  // no usable target
  r.receive(telegram(5, 0x40, DEVICE, WALL, {(3 << 6) | 40}));
  CHECK(ack_payload(r.io.sent.back()) == std::vector<uint8_t>{0x00});
  r.receive(telegram(6, 0x40, DEVICE, WALL, {(1 << 6) | 42}));  // a real setpoint is still echoed
  CHECK(ack_payload(r.io.sent.back()) == (std::vector<uint8_t>{0x01, 0x19, 0x04, 0x2A}));
}

TEST(za_and_table_same_address_one_ack) {
  Rig r;
  r.line("Za1A2B3C");
  r.line("Zv1A2B3C00");
  r.receive(telegram(1, 0x30, DEVICE, WALL, {0x12}));
  r.now += 100;
  r.c.loop(r.now);
  CHECK(r.io.sent.size() == 1);
}

TEST(zv_malformed_ignored) {
  Rig r;
  for (const char *l : {"Zv1A2B3", "Zv1A2B3C0", "ZvXYZ", "Zv1A2B3C", "Zv1A2B3C000000000000000000", "ZvW1A2B3",
                        "Zv-1A2B", "Za12345", "Zs0", "Q", "Zw1234"})
    r.line(l);
  CHECK(r.c.table().size() == 0);
  CHECK(r.io.lines.empty());
  CHECK(r.io.sent.empty());
  CHECK(r.c.central() == 0);
}

TEST(zv_delete) {
  Rig r;
  r.line("Zv1A2B3C00");
  r.line("Zv12345600");
  r.line("Zv-1A2B3C");
  CHECK(r.c.table().size() == 1 && r.c.table().find(DEVICE) != nullptr);
  r.line("Zv-");
  CHECK(r.c.table().size() == 0);
}

TEST(ack_with_zero_credit_is_sent) {
  Rig r;
  r.line("Za654321");
  for (int i = 0; i < 16; i++)
    r.line("Zs" + hex(telegram(i, 0x40, CENTRAL, DEVICE, {0x6A})));  // 40 left
  CHECK(airtime_cost(44, false) == 36);
  r.line("Zf" + hex(telegram(20, 0x40, CENTRAL, DEVICE, std::vector<uint8_t>(33, 0))));  // 44 bytes
  CHECK(r.c.credit() == 4);  // less than an acknowledgement costs (10)
  size_t before = r.io.sent.size();
  r.receive(telegram(1, 0x30, DEVICE, CENTRAL, {0x12}));
  CHECK(r.io.sent.size() == before + 1);
  CHECK(r.c.credit() == 0);
  r.io.lines.clear();
  r.line("Zf" + hex(telegram(23, 0x40, CENTRAL, DEVICE, {0x6A})));
  CHECK(r.io.lines.size() == 1 && r.io.lines[0] == "LOVF");
}

TEST(new_session_keeps_table) {
  Rig r;
  r.line("X21");
  r.line("Za654321");
  r.line("Zv1A2B3C00");
  r.c.on_session_start();
  r.io.lines.clear();
  r.receive(telegram(1, 0x30, DEVICE, WALL, {0x12}));
  CHECK(r.io.lines.empty());  // no report before X21
  CHECK(r.io.sent.size() == 1);
  CHECK(r.c.central() == CENTRAL);
}

TEST(rx_line_format) {
  Rig r;
  auto b = telegram(1, 0x02, 0x123456, 0x654321, {0x00});
  r.receive(b);
  CHECK(r.io.lines.empty());  // reporting is off before X21
  r.line("X21");
  r.receive(b, 0x4A);
  // Python: decode_frame("Z0B0102021234566543210000" + "4A") reads it (rssi byte last).
  CHECK(r.io.lines.size() == 1);
  CHECK(r.io.lines[0] == "Z0B01060212345665432100004A");
}

TEST(credit_grows_over_time) {
  Rig r;
  r.c.loop(0);
  r.c.loop(60000);
  CHECK(r.c.credit() == 1860);
}

TEST(host_send_waits_for_due_ack) {
  // A "Zs" that arrives while an acknowledgement waits its 20 ms must not go first: its
  // 1 s wake-up preamble would hold the acknowledgement back and the device would repeat.
  Rig r;
  r.line("Za" + hex(std::vector<uint8_t>{0x65, 0x43, 0x21}));
  auto t = telegram(7, 0x30, DEVICE, CENTRAL, {0x12});
  r.c.on_received(t.data(), t.size(), 0x4A, r.now);
  r.now += 5;
  r.line("Zs" + hex(telegram(1, 0x40, CENTRAL, DEVICE, {0x6A})));
  r.c.loop(r.now);
  CHECK(r.io.sent.empty());  // neither yet: the acknowledgement is not due
  r.now += 15;
  r.c.loop(r.now);
  CHECK(r.io.sent.size() == 2);
  CHECK(!r.io.sent[0].wake && r.io.sent[0].bytes[3] == 0x02);  // the acknowledgement first
  CHECK(r.io.sent[1].wake);                                       // then the command
}
TEST(zs_refunds_credit_when_queue_full) {
  Rig r;
  r.io.accept = false;
  r.line("Zs" + hex(telegram(1, 0x40, CENTRAL, DEVICE, {0x6A})));
  CHECK(r.c.credit() == 1800);
  CHECK(r.io.lines.empty());
}

TEST(zs_wrong_length_ignored) {
  Rig r;
  auto t = telegram(1, 0x40, CENTRAL, DEVICE, {0x6A});
  std::string h = hex(t);
  r.line("Zs" + h.substr(0, h.size() - 4));  // length byte says more than there is
  r.line("Zs" + h + "00");                   // more than the length byte says
  r.line("Zs" + h.substr(0, h.size() - 1));  // odd hex length
  CHECK(r.io.sent.empty());
  CHECK(r.io.lines.empty());
  CHECK(r.c.credit() == 1800);
}

TEST(zs_shorter_than_a_header_ignored) {
  // Length byte and length agree, but there is no room for counter, flags, type and
  // both addresses: not a telegram (review 0.13.1).
  Rig r;
  r.line("Zs09" + std::string(18, '0'));  // 10 bytes, length byte 9
  r.line("Zs00");                          // just the length byte
  CHECK(r.io.sent.empty());
  CHECK(r.io.lines.empty());
  CHECK(r.c.credit() == 1800);
}

TEST(held_send_refunded_when_queue_full) {
  Rig r;
  r.line("Za" + hex(std::vector<uint8_t>{0x65, 0x43, 0x21}));
  auto t = telegram(7, 0x30, DEVICE, CENTRAL, {0x12});
  r.c.on_received(t.data(), t.size(), 0x4A, r.now);
  r.line("Zs" + hex(telegram(1, 0x40, CENTRAL, DEVICE, {0x6A})));
  CHECK(r.c.credit() == 1800 - airtime_cost(12, true));  // taken when held
  r.io.accept = false;
  r.now += 20;
  r.c.loop(r.now);
  CHECK(r.io.sent.empty());
  // the acknowledgement is booked regardless, the held command comes back
  CHECK(r.c.credit() == 1800 - airtime_cost(12, false));  // 11 header + 1 payload
}
