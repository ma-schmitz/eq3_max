// SPDX-License-Identifier: MIT
#include "test.h"

std::vector<TestCase> &test_registry() {
  static std::vector<TestCase> tests;
  return tests;
}
int g_failures = 0;

int main() {
  for (const auto &t : test_registry()) {
    int before = g_failures;
    t.fn();
    if (g_failures != before)
      std::printf("FAIL %s\n", t.name);
  }
  if (g_failures) {
    std::printf("%d check(s) failed\n", g_failures);
    return 1;
  }
  std::printf("%zu tests\nOK\n", test_registry().size());
  return 0;
}
