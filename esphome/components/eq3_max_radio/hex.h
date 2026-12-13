// SPDX-License-Identifier: MIT
// Hex text <-> bytes, as the culfw text protocol writes telegrams.
#pragma once
#include <cstddef>
#include <cstdint>
#include <string>

namespace eq3max {

// False on odd length, a non-hex character, or more bytes than `cap`.
bool from_hex(const char *s, size_t n, uint8_t *out, size_t cap, size_t &len);
// Appends upper-case hex.
void to_hex(const uint8_t *b, size_t n, std::string &out);

}  // namespace eq3max
