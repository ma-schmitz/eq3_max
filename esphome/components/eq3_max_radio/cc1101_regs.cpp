// SPDX-License-Identifier: MIT
//
// Every value below is derived here from the CC1101 data sheet (TI SWRS061I, register
// descriptions in section 29) and the MAX! radio parameters: 868.3 MHz, 2-FSK,
// 10 kBaud, +-19 kHz deviation, sync word C6 26, data whitening, CRC-16, variable
// packet length. Values that are not protocol specific are the data sheet's
// recommendations, named as such.
#include "cc1101_regs.h"

#include <cmath>

namespace eq3max {

uint32_t freq_word(uint32_t hz) {
  return static_cast<uint32_t>(std::lround(double(hz) * 65536.0 / XOSC_HZ));
}

void drate(uint32_t baud, uint8_t &e, uint8_t &m) {
  // The largest exponent whose mantissa fits 0..255 gives the finest resolution.
  for (int ex = 15; ex >= 0; ex--) {
    double mant = double(baud) * 268435456.0 / (double(XOSC_HZ) * double(1u << ex)) - 256.0;
    long rounded = std::lround(mant);
    if (rounded >= 0 && rounded <= 255) {
      e = static_cast<uint8_t>(ex);
      m = static_cast<uint8_t>(rounded);
      return;
    }
  }
  e = 0;
  m = 0;
}

void deviation(uint32_t hz, uint8_t &e, uint8_t &m) {
  // Closest of all 8 x 8 settings.
  double best = 1e12;
  for (int ex = 0; ex < 8; ex++) {
    for (int mt = 0; mt < 8; mt++) {
      double dev = double(XOSC_HZ) / 131072.0 * (8 + mt) * double(1u << ex);
      double diff = std::fabs(dev - double(hz));
      if (diff < best) {
        best = diff;
        e = static_cast<uint8_t>(ex);
        m = static_cast<uint8_t>(mt);
      }
    }
  }
}

uint8_t max_pa_value() {
  // PATABLE: the highest setting of the 868 MHz output power table (section 24),
  // about +11 dBm, below the 25 mW the band allows.
  return 0xC0;
}

size_t max_registers(int32_t freq_offset_hz, RegValue *out, size_t cap) {
  uint32_t freq = freq_word(static_cast<uint32_t>(int64_t(MAX_FREQUENCY_HZ) + freq_offset_hz));
  uint8_t drate_e, drate_m, dev_e, dev_m;
  drate(MAX_BAUD, drate_e, drate_m);
  deviation(MAX_DEVIATION_HZ, dev_e, dev_m);

  // Receiver bandwidth: BW = f_xosc / (8 * (4 + CHANBW_M) * 2^CHANBW_E). E = 3, M = 0
  // gives 101.6 kHz: 2 x deviation + data rate + crystal tolerance of both ends.
  const uint8_t chanbw = 3 << 6 | 0 << 4;

  const RegValue regs[] = {
      {0x00, 0x2E},  // IOCFG2: GDO2 high impedance (unused)
      {0x02, 0x07},  // IOCFG0: asserts when a packet with good CRC is in the RX FIFO
      {0x04, 0xC6},  // SYNC1 \ MAX! sync word
      {0x05, 0x26},  // SYNC0 /
      {0x06, 0x3D},  // PKTLEN: 61, the longest packet that fits the 64-byte FIFO with 2 status bytes
      {0x07, 0x0C},  // PKTCTRL1: CRC_AUTOFLUSH (bit 3) | APPEND_STATUS (bit 2), no address check
      {0x08, 0x45},  // PKTCTRL0: WHITE_DATA (bit 6) | CRC_EN (bit 2) | variable length (01)
      {0x0B, 0x06},  // FSCTRL1: IF = f_xosc / 2^10 * 6 = 152 kHz, the data sheet's value for this bandwidth
      {0x0C, 0x00},  // FSCTRL0: no frequency offset here (it goes into FREQ)
      {0x0D, static_cast<uint8_t>(freq >> 16)},  // FREQ2
      {0x0E, static_cast<uint8_t>(freq >> 8)},   // FREQ1
      {0x0F, static_cast<uint8_t>(freq)},        // FREQ0
      {0x10, static_cast<uint8_t>(chanbw | drate_e)},  // MDMCFG4: bandwidth, DRATE_E
      {0x11, drate_m},                                // MDMCFG3: DRATE_M
      {0x12, 0x03},  // MDMCFG2: 2-FSK (MOD_FORMAT 000), no Manchester, SYNC_MODE 011 (30/32 bits)
      {0x13, 0x22},  // MDMCFG1: no FEC, 4 preamble bytes (NUM_PREAMBLE 010), CHANSPC_E 2
      {0x15, static_cast<uint8_t>(dev_e << 4 | dev_m)},  // DEVIATN
      {0x17, 0x0F},  // MCSM1: send without channel check (an acknowledgement must not wait), stay in RX after RX, RX after TX
      {0x18, 0x18},  // MCSM0: calibrate when leaving IDLE (FS_AUTOCAL 01), PO_TIMEOUT 10
      {0x19, 0x16},  // FOCCFG: frequency offset compensation, data sheet recommendation
      {0x1A, 0x6C},  // BSCFG: data sheet reset value
      {0x1B, 0x43},  // AGCCTRL2 \ automatic gain control,
      {0x1C, 0x40},  // AGCCTRL1 | data sheet recommendation for
      {0x1D, 0x91},  // AGCCTRL0 / data rates up to 100 kBaud
      {0x21, 0x56},  // FREND1: reset value
      {0x22, 0x10},  // FREND0: PATABLE index 0
      {0x23, 0xE9},  // FSCAL3 \ frequency synthesizer calibration,
      {0x24, 0x2A},  // FSCAL2 | VCO_CORE_H_EN for the 868 MHz band,
      {0x25, 0x00},  // FSCAL1 | values from the data sheet's
      {0x26, 0x1F},  // FSCAL0 / register descriptions
      {0x2C, 0x81},  // TEST2: data sheet value for RX bandwidths up to 325 kHz
      {0x2D, 0x35},  // TEST1: likewise
      {0x2E, 0x09},  // TEST0: VCO selection calibration off, as the data sheet recommends
  };
  const size_t n = sizeof regs / sizeof regs[0];
  if (n > cap)
    return 0;
  for (size_t i = 0; i < n; i++)
    out[i] = regs[i];
  return n;
}

}  // namespace eq3max
