#pragma once
// One push button: debounced, short and long presses. Pure; host-tested in test/test_button.

#include <stdint.h>

namespace button {

enum class Press : uint8_t { kNone, kShort, kLong };

class Debounce {
 public:
  Debounce(uint32_t debounce_ms, uint32_t long_ms) : debounce_ms_(debounce_ms), long_ms_(long_ms) {}

  // Once a loop with the raw level (true = pressed). A change counts once it has held debounce_ms.
  // kLong fires once, as soon as the press has lasted long_ms; kShort on a release before that.
  Press update(bool down, uint32_t now_ms) {
    if (down != raw_) {
      raw_ = down;
      raw_since_ms_ = now_ms;
    }
    if (raw_ != stable_ && now_ms - raw_since_ms_ >= debounce_ms_) {
      stable_ = raw_;
      if (stable_) {
        down_since_ms_ = raw_since_ms_;
        long_sent_ = false;
      } else if (!long_sent_) {
        held_ms_ = raw_since_ms_ - down_since_ms_;
        return Press::kShort;
      }
    }
    if (stable_ && !long_sent_ && now_ms - down_since_ms_ >= long_ms_) {
      long_sent_ = true;
      held_ms_ = now_ms - down_since_ms_;
      return Press::kLong;
    }
    return Press::kNone;
  }

  // How long the last reported press had lasted when it was reported.
  uint32_t held_ms() const { return held_ms_; }

 private:
  uint32_t debounce_ms_;
  uint32_t long_ms_;
  bool raw_ = false;
  bool stable_ = false;
  bool long_sent_ = false;
  uint32_t raw_since_ms_ = 0;
  uint32_t down_since_ms_ = 0;
  uint32_t held_ms_ = 0;
};

}  // namespace button
