// SPDX-License-Identifier: MIT
// CC1101 configuration for MAX!, computed from the formulas of the CC1101 data sheet
// (TI SWRS061) and the protocol's radio parameters.
#pragma once
#include <cstddef>
#include <cstdint>

namespace eq3max {

static constexpr uint32_t XOSC_HZ = 26000000;

// MAX! radio parameters.
static constexpr uint32_t MAX_FREQUENCY_HZ = 868300000;
static constexpr uint32_t MAX_BAUD = 10000;
static constexpr uint32_t MAX_DEVIATION_HZ = 19000;

struct RegValue {
  uint8_t addr;
  uint8_t value;
};

// FREQ2..FREQ0: f_carrier = f_xosc / 2^16 * FREQ (section 21).
uint32_t freq_word(uint32_t hz);
// MDMCFG4/3: R_data = (256 + DRATE_M) * 2^DRATE_E / 2^28 * f_xosc (section 12).
void drate(uint32_t baud, uint8_t &e, uint8_t &m);
// DEVIATN: f_dev = f_xosc / 2^17 * (8 + DEVIATION_M) * 2^DEVIATION_E (section 16.1).
void deviation(uint32_t hz, uint8_t &e, uint8_t &m);
// The register list to write after a reset; 0 if `cap` is too small.
size_t max_registers(int32_t freq_offset_hz, RegValue *out, size_t cap);
// PATABLE entry for the transmit power.
uint8_t max_pa_value();

}  // namespace eq3max
