// SPDX-License-Identifier: MIT
#include <set>

#include "cc1101_regs.h"
#include "test.h"

using namespace eq3max;

static int reg(const RegValue *r, size_t n, uint8_t addr) {
  for (size_t i = 0; i < n; i++)
    if (r[i].addr == addr)
      return r[i].value;
  return -1;
}

TEST(freq_868_3) { CHECK(freq_word(868300000) == 0x21656A); }

TEST(drate_10k) {
  uint8_t e = 0, m = 0;
  drate(10000, e, m);
  CHECK(e == 8);
  CHECK(m == 147);
}

TEST(deviation_19k) {
  uint8_t e = 0, m = 0;
  deviation(19000, e, m);
  CHECK(e == 3);
  CHECK(m == 4);
}

TEST(register_list) {
  RegValue r[64];
  size_t n = max_registers(0, r, 64);
  CHECK(n > 0);
  CHECK(reg(r, n, 0x08) == 0x45);  // PKTCTRL0: whitening, CRC, variable length
  CHECK(reg(r, n, 0x12) == 0x03);  // MDMCFG2: 2-FSK, 30/32 sync bits
  CHECK(reg(r, n, 0x04) == 0xC6);
  CHECK(reg(r, n, 0x05) == 0x26);
  CHECK(reg(r, n, 0x0D) == 0x21 && reg(r, n, 0x0E) == 0x65 && reg(r, n, 0x0F) == 0x6A);
  CHECK(reg(r, n, 0x11) == 0x93);           // MDMCFG3: DRATE_M
  CHECK((reg(r, n, 0x10) & 0x0F) == 8);     // MDMCFG4: DRATE_E
  CHECK(reg(r, n, 0x15) == 0x34);           // DEVIATN
  CHECK(reg(r, n, 0x02) == 0x07);           // GDO0: packet with good CRC
  CHECK(reg(r, n, 0x07) == 0x0C);           // PKTCTRL1: CRC autoflush, status bytes
  std::set<uint8_t> seen;
  for (size_t i = 0; i < n; i++)
    CHECK(seen.insert(r[i].addr).second);  // every register once
  CHECK(max_registers(0, r, 3) == 0);      // does not fit
}

TEST(freq_offset) {
  RegValue r[64];
  size_t n = max_registers(20000, r, 64);
  uint32_t w = uint32_t(reg(r, n, 0x0D)) << 16 | uint32_t(reg(r, n, 0x0E)) << 8 | uint32_t(reg(r, n, 0x0F));
  CHECK(w == freq_word(868320000));
}
