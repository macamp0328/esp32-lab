#pragma once
// The cells, read through the R4/R5 divider: volts, and what they allow. Pure; host-tested in
// test/test_cell.

#include <stdint.h>

namespace cell {

// Volts at the + bus from the ADC's millivolts at the divider's middle. divider: (R4 + R5) / R5;
// cal: meter / reading, measured once near 3.6 V (1 = uncalibrated, ~±100 mV).
inline float volts(uint32_t adc_mv, float divider, float cal) {
  return static_cast<float>(adc_mv) * divider * cal / 1000.0f;
}

// kNone: no cells on the bus (switch off or cells out; USB keeps the S3 running and the bus floats
// on D1's leakage). The reading is taken with the ring cutoff on (a dark ring loads the bus), so
// leakage collapses below none_v while real cells hold.
enum class Level : uint8_t { kNone, kOk, kWarn, kCut };

inline const char* name(Level l) {
  switch (l) {
    case Level::kNone:
      return "none";
    case Level::kOk:
      return "ok";
    case Level::kWarn:
      return "warn";
    case Level::kCut:
      return "cut";
  }
  return "?";
}

struct Limits {
  float none_v;  // below: no cells
  float cut_v;   // below, `confirm` readings in a row: cut, until the cells go away (switch off)
  float warn_v;  // below: warn
  float hyst_v;  // warn clears only this far above warn_v
  uint8_t confirm;
};

class Guard {
 public:
  explicit Guard(const Limits& limits) : limits_(limits) {}

  // One reading, in volts at the bus. A cut holds until a reading of no cells: switching off and
  // on again is how the cells are swapped, and the bus recovers once the ring is dark.
  Level update(float v) {
    if (v < limits_.none_v) {
      level_ = Level::kNone;
      low_ = 0;
      return level_;
    }
    if (level_ == Level::kCut) return level_;
    low_ = v < limits_.cut_v ? low_ + 1 : 0;
    if (low_ >= limits_.confirm) {
      level_ = Level::kCut;
    } else if (v < limits_.warn_v ||
               (level_ == Level::kWarn && v < limits_.warn_v + limits_.hyst_v)) {
      level_ = Level::kWarn;
    } else {
      level_ = Level::kOk;
    }
    return level_;
  }

  Level level() const { return level_; }

 private:
  Limits limits_;
  Level level_ = Level::kNone;
  uint8_t low_ = 0;
};

}  // namespace cell
