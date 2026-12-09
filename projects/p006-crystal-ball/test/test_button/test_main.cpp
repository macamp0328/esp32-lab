// The button: bounce ignored, one short or one long per press.
#include <unity.h>

#include "button.h"

using button::Debounce;
using button::Press;

constexpr uint32_t kDebounce = 30, kLong = 1000;

void setUp() {}
void tearDown() {}

// Feeds `down` every 5 ms over [from, to); returns the presses seen.
static int feed(Debounce& b, bool down, uint32_t from, uint32_t to, Press* last) {
  int n = 0;
  for (uint32_t t = from; t < to; t += 5) {
    const Press p = b.update(down, t);
    if (p != Press::kNone) {
      ++n;
      *last = p;
    }
  }
  return n;
}

static void test_short_press_on_release() {
  Debounce b(kDebounce, kLong);
  Press last = Press::kNone;
  TEST_ASSERT_EQUAL(0, feed(b, false, 0, 100, &last));
  TEST_ASSERT_EQUAL(0, feed(b, true, 100, 300, &last));  // nothing while held
  TEST_ASSERT_EQUAL(1, feed(b, false, 300, 500, &last));
  TEST_ASSERT_TRUE(last == Press::kShort);
  TEST_ASSERT_EQUAL_UINT32(200, b.held_ms());
}

static void test_long_press_fires_once_while_held() {
  Debounce b(kDebounce, kLong);
  Press last = Press::kNone;
  TEST_ASSERT_EQUAL(1, feed(b, true, 0, 3000, &last));
  TEST_ASSERT_TRUE(last == Press::kLong);
  TEST_ASSERT_EQUAL_UINT32(kLong, b.held_ms());
  TEST_ASSERT_EQUAL(0, feed(b, false, 3000, 3200, &last));  // no short after a long
}

static void test_bounce_is_ignored() {
  Debounce b(kDebounce, kLong);
  int presses = 0;
  // Contact bounce: 2 ms flips for 20 ms on press and on release, a clean 150 ms in between.
  for (uint32_t t = 0; t < 20; t += 2) presses += b.update(t % 4 == 0, t) != Press::kNone;
  for (uint32_t t = 20; t < 170; t += 5) presses += b.update(true, t) != Press::kNone;
  for (uint32_t t = 170; t < 190; t += 2) presses += b.update(t % 4 != 0, t) != Press::kNone;
  for (uint32_t t = 190; t < 400; t += 5) presses += b.update(false, t) != Press::kNone;
  TEST_ASSERT_EQUAL(1, presses);
}

static void test_a_glitch_shorter_than_the_debounce_is_not_a_press() {
  Debounce b(kDebounce, kLong);
  Press last = Press::kNone;
  TEST_ASSERT_EQUAL(0, feed(b, true, 0, 25, &last));
  TEST_ASSERT_EQUAL(0, feed(b, false, 25, 500, &last));
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_short_press_on_release);
  RUN_TEST(test_long_press_fires_once_while_held);
  RUN_TEST(test_bounce_is_ignored);
  RUN_TEST(test_a_glitch_shorter_than_the_debounce_is_not_a_press);
  return UNITY_END();
}
