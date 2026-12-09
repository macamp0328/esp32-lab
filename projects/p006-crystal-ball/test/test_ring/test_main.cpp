// The ring cutoff: power before data, a hold before the power goes, no data while unpowered.
#include <unity.h>

#include "ring.h"

using ring::Cutoff;
using ring::State;

constexpr uint32_t kSettle = 20, kHold = 2000;

void setUp() {}
void tearDown() {}

static void test_starts_off_and_stays_off_while_dark() {
  Cutoff c(kSettle, kHold);
  TEST_ASSERT_FALSE(c.power());
  TEST_ASSERT_FALSE(c.data());
  for (uint32_t t = 0; t < 10000; t += 13) TEST_ASSERT_TRUE(c.update(false, t) == State::kOff);
}

static void test_power_comes_before_data() {
  Cutoff c(kSettle, kHold);
  TEST_ASSERT_TRUE(c.update(true, 1000) == State::kRising);
  TEST_ASSERT_TRUE(c.power());
  TEST_ASSERT_FALSE(c.data());  // DI and CI still low
  TEST_ASSERT_TRUE(c.update(true, 1019) == State::kRising);
  TEST_ASSERT_TRUE(c.update(true, 1020) == State::kOn);
  TEST_ASSERT_TRUE(c.data());
}

static void test_dark_frames_reach_the_ring_before_the_power_goes() {
  Cutoff c(kSettle, kHold);
  c.update(true, 0);
  c.update(true, 20);
  c.update(true, 500);  // last lit frame
  for (uint32_t t = 513; t < 500 + kHold; t += 13) {
    TEST_ASSERT_TRUE(c.update(false, t) == State::kOn);  // data on: the black frames go out
  }
  TEST_ASSERT_TRUE(c.update(false, 500 + kHold) == State::kOff);
  TEST_ASSERT_FALSE(c.power());
}

static void test_a_short_dip_does_not_cycle_the_power() {
  Cutoff c(kSettle, kHold);
  c.update(true, 0);
  c.update(true, 20);
  c.update(false, 100);
  c.update(false, 1900);
  TEST_ASSERT_TRUE(c.update(true, 2000) == State::kOn);
  TEST_ASSERT_TRUE(c.update(false, 3999) == State::kOn);  // the hold restarts at the last light
  TEST_ASSERT_TRUE(c.update(false, 4000) == State::kOff);
}

static void test_light_while_rising_still_waits_for_the_settle() {
  Cutoff c(kSettle, kHold);
  c.update(true, 0);
  TEST_ASSERT_TRUE(c.update(false, 5) == State::kRising);  // dark: finishes rising, then holds
  TEST_ASSERT_TRUE(c.update(false, 20) == State::kOn);
  TEST_ASSERT_TRUE(c.update(false, 2019) == State::kOn);
  TEST_ASSERT_TRUE(c.update(false, 2020) == State::kOff);
}

static void test_millis_wrap() {
  Cutoff c(kSettle, kHold);
  const uint32_t t0 = 0xFFFFFFF0U;
  c.update(true, t0);
  TEST_ASSERT_TRUE(c.update(true, t0 + 10) == State::kRising);
  TEST_ASSERT_TRUE(c.update(true, t0 + 20) == State::kOn);  // wraps past 0
  TEST_ASSERT_TRUE(c.update(false, t0 + 20 + kHold) == State::kOff);
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_starts_off_and_stays_off_while_dark);
  RUN_TEST(test_power_comes_before_data);
  RUN_TEST(test_dark_frames_reach_the_ring_before_the_power_goes);
  RUN_TEST(test_a_short_dip_does_not_cycle_the_power);
  RUN_TEST(test_light_while_rising_still_waits_for_the_settle);
  RUN_TEST(test_millis_wrap);
  return UNITY_END();
}
