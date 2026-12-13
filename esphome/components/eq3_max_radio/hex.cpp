// SPDX-License-Identifier: MIT
#include "hex.h"

namespace eq3max {

static int nibble(char c) {
  if (c >= '0' && c <= '9')
    return c - '0';
  if (c >= 'A' && c <= 'F')
    return c - 'A' + 10;
  if (c >= 'a' && c <= 'f')
    return c - 'a' + 10;
  return -1;
}

bool from_hex(const char *s, size_t n, uint8_t *out, size_t cap, size_t &len) {
  if (n % 2 != 0 || n / 2 > cap)
    return false;
  for (size_t i = 0; i < n; i += 2) {
    int hi = nibble(s[i]), lo = nibble(s[i + 1]);
    if (hi < 0 || lo < 0)
      return false;
    out[i / 2] = static_cast<uint8_t>(hi << 4 | lo);
  }
  len = n / 2;
  return true;
}

void to_hex(const uint8_t *b, size_t n, std::string &out) {
  static const char DIGITS[] = "0123456789ABCDEF";
  for (size_t i = 0; i < n; i++) {
    out += DIGITS[b[i] >> 4];
    out += DIGITS[b[i] & 0x0F];
  }
}

}  // namespace eq3max
