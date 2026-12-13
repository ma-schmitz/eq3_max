// SPDX-License-Identifier: MIT
// Minimal test harness for the host tests of the eq3_max_radio core.
#pragma once
#include <cstdio>
#include <vector>

struct TestCase {
  const char *name;
  void (*fn)();
};
std::vector<TestCase> &test_registry();
extern int g_failures;
struct TestReg {
  TestReg(const char *name, void (*fn)()) { test_registry().push_back({name, fn}); }
};

#define TEST(name) \
  static void name(); \
  static TestReg reg_##name(#name, name); \
  static void name()

#define CHECK(cond) \
  do { \
    if (!(cond)) { \
      std::printf("%s:%d: CHECK(%s) failed\n", __FILE__, __LINE__, #cond); \
      ++g_failures; \
    } \
  } while (0)
