// SPDX-License-Identifier: MIT
#include "credit.h"
#include "test.h"

using namespace eq3max;

TEST(credit_rules) {
  Credit c;
  CHECK(c.value() == 1800);
  c.advance_ms(0);
  c.advance_ms(10000);
  CHECK(c.value() == 1810);
  c.advance_ms(10500);
  c.advance_ms(11000);  // the half seconds add up
  CHECK(c.value() == 1811);
  c.advance_ms(11000 + 4000u * 1000u);
  CHECK(c.value() == Credit::MAX);

  Credit low(50);
  CHECK(!low.take(100));
  CHECK(low.value() == 50);
  CHECK(low.take(30));
  CHECK(low.value() == 20);
  low.book(80);
  CHECK(low.value() == 0);
}

TEST(give_caps_at_max) {
  Credit c(3590);
  c.give(50);
  CHECK(c.value() == 3600);
  Credit d(100);
  d.give(30);
  CHECK(d.value() == 130);
}
