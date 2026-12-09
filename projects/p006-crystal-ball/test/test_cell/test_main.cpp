// The cells: volts from the divider, and none / ok / warn / cut with hysteresis and a latch.
#include <unity.h>

#include "cell.h"

using cell::Guard;
using cell::Level;

const cell::Limits kLimits{2.5f, 3.5f, 3.65f, 0.1f, 2};

void setUp() {}
void tearDown() {}

static void test_volts_through_the_divider() {
  TEST_ASSERT_FLOAT_WITHIN(0.001f, 3.7f, cell::volts(1850, 2.0f, 1.0f));
  TEST_ASSERT_FLOAT_WITHIN(0.001f, 4.2f, cell::volts(2100, 2.0f, 1.0f));
  TEST_ASSERT_FLOAT_WITHIN(0.001f, 3.774f, cell::volts(1850, 2.0f, 1.02f));  // calibrated
  TEST_ASSERT_EQUAL_FLOAT(0, cell::volts(0, 2.0f, 1.0f));
}

static void test_levels_on_the_way_down() {
  Guard g(kLimits);
  TEST_ASSERT_TRUE(g.level() == Level::kNone);  // nothing read yet
  TEST_ASSERT_TRUE(g.update(4.1f) == Level::kOk);
  TEST_ASSERT_TRUE(g.update(3.66f) == Level::kOk);
  TEST_ASSERT_TRUE(g.update(3.64f) == Level::kWarn);
  TEST_ASSERT_TRUE(g.update(3.49f) == Level::kWarn);  // one low reading is not a cut
  TEST_ASSERT_TRUE(g.update(3.48f) == Level::kCut);
}

static void test_warn_clears_only_past_the_hysteresis() {
  Guard g(kLimits);
  g.update(3.6f);
  TEST_ASSERT_TRUE(g.update(3.7f) == Level::kWarn);  // the bus recovers a little when idle
  TEST_ASSERT_TRUE(g.update(3.74f) == Level::kWarn);
  TEST_ASSERT_TRUE(g.update(3.76f) == Level::kOk);  // charged cells
}

static void test_a_lone_dip_does_not_cut() {
  Guard g(kLimits);
  g.update(3.6f);
  g.update(3.4f);
  TEST_ASSERT_TRUE(g.update(3.55f) == Level::kWarn);
  TEST_ASSERT_TRUE(g.update(3.4f) == Level::kWarn);  // the count started again
  TEST_ASSERT_TRUE(g.update(3.4f) == Level::kCut);
}

static void test_cut_holds_until_the_cells_go_away() {
  Guard g(kLimits);
  g.update(3.4f);
  g.update(3.4f);
  TEST_ASSERT_TRUE(g.update(3.62f) == Level::kCut);  // dark ring, bus recovered: still cut
  TEST_ASSERT_TRUE(g.update(4.1f) == Level::kCut);
  TEST_ASSERT_TRUE(g.update(0.2f) == Level::kNone);  // switch off
  TEST_ASSERT_TRUE(g.update(4.15f) == Level::kOk);   // charged cells, switch on
}

static void test_no_cells_when_the_loaded_bus_collapses() {
  Guard g(kLimits);
  TEST_ASSERT_TRUE(g.update(0.0f) == Level::kNone);
  TEST_ASSERT_TRUE(g.update(2.49f) == Level::kNone);
  TEST_ASSERT_TRUE(g.update(2.5f) == Level::kWarn);  // a cell this low still counts as cells
  TEST_ASSERT_TRUE(g.update(3.9f) == Level::kOk);    // two low readings needed to cut
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_volts_through_the_divider);
  RUN_TEST(test_levels_on_the_way_down);
  RUN_TEST(test_warn_clears_only_past_the_hysteresis);
  RUN_TEST(test_a_lone_dip_does_not_cut);
  RUN_TEST(test_cut_holds_until_the_cells_go_away);
  RUN_TEST(test_no_cells_when_the_loaded_bus_collapses);
  return UNITY_END();
}
