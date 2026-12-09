#pragma once
// The ring cutoff: when the ring gets power (Q1, switched by Q2 on the ring-on pin) and when it
// gets data. Pure; host-tested in test/test_ring.

#include <stdint.h>

namespace ring {

// kOff: no power, DI and CI held low (so nothing feeds an unpowered ring through its data pins).
// kRising: power on, DI and CI still low while the ring's 5V comes up. kOn: power and data.
enum class State : uint8_t { kOff, kRising, kOn };

inline const char* name(State s) {
  switch (s) {
    case State::kOff:
      return "off";
    case State::kRising:
      return "rising";
    case State::kOn:
      return "on";
  }
  return "?";
}

class Cutoff {
 public:
  Cutoff(uint32_t settle_ms, uint32_t hold_ms) : settle_ms_(settle_ms), hold_ms_(hold_ms) {}

  // Once a frame; lit: the frame has light in it. Light turns the power on at once; data follows
  // settle_ms later. Dark turns it off after hold_ms, so the dark frames in between reach the ring
  // first and it is black when its power goes (and a dip of under hold_ms does not cycle Q1).
  State update(bool lit, uint32_t now_ms) {
    switch (state_) {
      case State::kOff:
        if (lit) {
          state_ = State::kRising;
          since_ms_ = now_ms;
        }
        break;
      case State::kRising:
        if (now_ms - since_ms_ >= settle_ms_) {
          state_ = State::kOn;
          since_ms_ = now_ms;
        }
        break;
      case State::kOn:
        if (lit) {
          since_ms_ = now_ms;
        } else if (now_ms - since_ms_ >= hold_ms_) {
          state_ = State::kOff;
        }
        break;
    }
    return state_;
  }

  State state() const { return state_; }
  bool power() const { return state_ != State::kOff; }
  bool data() const { return state_ == State::kOn; }

 private:
  uint32_t settle_ms_;
  uint32_t hold_ms_;
  State state_ = State::kOff;
  uint32_t since_ms_ = 0;  // kRising: when the power went on; kOn: the last lit frame
};

}  // namespace ring
