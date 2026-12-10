#include <Arduino.h>
#include <FastLED.h>
#include <driver/gpio.h>
#include <esp_rom_gpio.h>
#include <hal/spi_types.h>
#include <soc/gpio_sig_map.h>
#include <soc/gpio_struct.h>
#include <soc/spi_periph.h>

#include "button.h"
#include "cell.h"
#include "config.h"
#include "demo.h"
#include "lab_checks.h"
#include "lab_clocked.h"
#include "lab_core.h"
#include "lab_fx.h"
#include "ring.h"
#include "schedule.h"
#include "wall_clock.h"

// WiFi, OTA and the clock come up only with include/secrets.h present.
#if WIFI_ENABLED && __has_include("secrets.h")
#include "lab_net.h"
#include "secrets.h"
#define LAB_NET_ON 1
#else
#define LAB_NET_ON 0
#endif

namespace {
CRGB leds[NUM_LEDS];
constexpr uint16_t kRing[] = {NUM_LEDS};
const lab::Layout layout = lab::Layout::rings(kRing);
constexpr uint32_t kFpsPeriodMs = 5000;
constexpr uint32_t kBootFadeMs = 2000;
constexpr uint32_t kNoCellsPeriodMs = 5000;
constexpr int kCellReads = 16;

ring::Cutoff cutoff(RING_SETTLE_MS, RING_HOLD_MS);
cell::Guard cells({CELL_NONE_V, CELL_CUT_V, CELL_WARN_V, CELL_HYST_V, 2});
button::Debounce press(BUTTON_DEBOUNCE_MS, BUTTON_LONG_MS);
bool lines_checked = false;  // FastLED's SPI comes up on the first frame; checked right after
bool lines_managed = false;  // DI and CI found on that SPI, so we may move them

constexpr gpio_num_t kData = static_cast<gpio_num_t>(LED_DATA_PIN);
constexpr gpio_num_t kClock = static_cast<gpio_num_t>(LED_CLOCK_PIN);

// FastLED's ESP-IDF SPI backend drives the ring on SPI2 through the GPIO matrix.
bool lines_on_spi() {
  return GPIO.func_out_sel_cfg[kData].func_sel == spi_periph_signal[SPI2_HOST].spid_out &&
         GPIO.func_out_sel_cfg[kClock].func_sel == spi_periph_signal[SPI2_HOST].spiclk_out;
}

// DI and CI on the SPI, or held low: low whenever the ring has no power, so the S3 never feeds it
// through its data pins' protection diodes (and noise cannot clock in a frame). Before the first
// frame they are plain GPIOs, held low; the first frame's SPI set-up takes them over.
void ring_lines(bool spi) {
  if (spi) {
    if (!lines_managed) return;
    esp_rom_gpio_connect_out_signal(kData, spi_periph_signal[SPI2_HOST].spid_out, false, false);
    esp_rom_gpio_connect_out_signal(kClock, spi_periph_signal[SPI2_HOST].spiclk_out, false, false);
    return;
  }
  if (lines_checked && !lines_managed) return;  // FastLED drives them some other way: hands off
  gpio_set_level(kData, 0);  // before the switch over, so neither pin glitches high
  gpio_set_level(kClock, 0);
  gpio_set_direction(kData, GPIO_MODE_OUTPUT);
  gpio_set_direction(kClock, GPIO_MODE_OUTPUT);
  esp_rom_gpio_connect_out_signal(kData, SIG_GPIO_OUT_IDX, false, false);
  esp_rom_gpio_connect_out_signal(kClock, SIG_GPIO_OUT_IDX, false, false);
}

// Once, after the first frame: are DI and CI where ring_lines() expects them?
void check_lines() {
  if (lines_checked) return;
  lines_checked = true;
  lines_managed = lines_on_spi();
  gpio_set_drive_capability(kData, GPIO_DRIVE_CAP_0);  // the weakest drive is plenty at 1 MHz
  gpio_set_drive_capability(kClock, GPIO_DRIVE_CAP_0);
  if (!lines_managed) {
    lab_core::Event("err")
        .str("code", "ring_lines")
        .str("why", "DI/CI not on SPI2 via the GPIO matrix: cannot hold them low")
        .num("data_sel", GPIO.func_out_sel_cfg[kData].func_sel)
        .num("clk_sel", GPIO.func_out_sel_cfg[kClock].func_sel)
        .emit();
  }
}

// Moves the pins with the cutoff: power before data on the way up, data before power down.
void ring_apply(ring::State to) {
  if (to == ring::State::kRising) digitalWrite(RING_EN_PIN, HIGH);
  if (to == ring::State::kOn) ring_lines(true);
  if (to == ring::State::kOff) {
    ring_lines(false);
    digitalWrite(RING_EN_PIN, LOW);
  }
  if (to != ring::State::kRising) lab_core::Event("ring").str("state", ring::name(to)).emit();
}

// Millivolts at the divider, averaged, with the ring powered so the bus is loaded (a dark ring,
// ~10-14 mA): real cells hold, D1's leakage on USB alone collapses.
uint32_t cell_mv() {
  const bool pulse = !cutoff.power();
  if (pulse) {
    digitalWrite(RING_EN_PIN, HIGH);  // DI and CI stay low: the ring stays dark
    delay(CELL_LOAD_MS);
  }
  uint32_t sum = 0;
  for (int i = 0; i < kCellReads; ++i) sum += analogReadMilliVolts(CELL_PIN);
  if (pulse) digitalWrite(RING_EN_PIN, LOW);
  return sum / kCellReads;
}

// A reading when due; a `cell` event when the level changes or a period has passed.
void read_cells(uint32_t now_ms, bool force) {
  static uint32_t last_read = 0;
  static uint32_t last_emit = 0;
  const uint32_t period =
      cells.level() == cell::Level::kNone ? kNoCellsPeriodMs : CELL_PERIOD_S * 1000UL;
  if (!force && now_ms - last_read < period) return;
  last_read = now_ms;
  const cell::Level before = cells.level();
  const uint32_t mv = cell_mv();
  const float v = cell::volts(mv, CELL_DIVIDER, CELL_CAL);
  const cell::Level level = cells.update(v);
  if (!force && level == before && now_ms - last_emit < CELL_PERIOD_S * 1000UL) return;
  last_emit = now_ms;
  lab_core::Event("cell")
      .real("v", v)
      .num("mv", mv)
      .str("level", cell::name(level))
      .flag("wired", CELL_WIRED)
      .flag("cal", CELL_CAL != 1.0f)
      .emit();
}

// Whether the frame may light the ring at all.
bool ring_allowed() {
  bool ok = true;
#if CELL_WIRED
  ok = ok && cells.level() != cell::Level::kNone;  // no cells: nothing powers the ring
#endif
#if CELL_GUARD
  ok = ok && cells.level() != cell::Level::kCut;
#endif
  return ok;
}

#if DEMO_MODE
// gain: the pattern's own brightness (0..255). Patterns that light the whole ring sit near the
// POWER_MAX_MA cap (tuned at 200 mA); sparse ones run brighter. FastLED's limiter caps the total.
struct Pattern {
  const char* name;
  lab_fx::Fn fn;
  uint8_t gain;
};
const Pattern kPatterns[] = {
    {"glow", lab_fx::glow, GLOW_BRIGHTNESS},
    {"breathe", lab_fx::breathe, 96},
    {"ember", lab_fx::ember, 146},
    {"orbit", lab_fx::orbit, 255},
    {"tide", lab_fx::tide, 255},
    {"lava", lab_fx::lava, 146},
    {"aurora", lab_fx::aurora, 160},
    {"twinkle", lab_fx::twinkle, 255},
    {"drift", lab_fx::drift, 80},
};
constexpr uint8_t kPatternCount = sizeof(kPatterns) / sizeof(kPatterns[0]);
CRGB incoming[NUM_LEDS];

void render_pattern(const Pattern& p, CRGB* out, uint32_t now_ms) {
  p.fn(out, layout, lab::AudioFrame{}, now_ms);
  for (uint16_t i = 0; i < NUM_LEDS; ++i) out[i] = lab::scale(out[i], p.gain / 255.0f);
}

// The demo frame at now_ms, crossfading between turns; logs `pattern` when a turn starts.
void render_demo(uint32_t now_ms) {
  const demo::Slot slot =
      demo::at(now_ms, kPatternCount, DEMO_PATTERN_S * 1000UL, DEMO_FADE_S * 1000UL);
  render_pattern(kPatterns[slot.from], leds, now_ms);
  if (slot.mix > 0) {
    render_pattern(kPatterns[slot.to], incoming, now_ms);
    for (uint16_t i = 0; i < NUM_LEDS; ++i) leds[i] = lab::blend(leds[i], incoming[i], slot.mix);
  }
  static int shown = -1;
  if (slot.from != shown) {
    shown = slot.from;
    lab_core::Event("pattern")
        .num("i", slot.from + 1)
        .num("of", kPatternCount)
        .str("name", kPatterns[slot.from].name)
        .num("gain", kPatterns[slot.from].gain)
        .emit();
  }
}
#else
// 0..1: the schedule once the time is known, or the boot glow if that is brighter.
float glow_level(uint32_t now_ms) {
  const float boot = schedule::boot_level(now_ms, BOOT_GLOW_S * 1000UL, kBootFadeMs);
  uint32_t second = 0;
  if (!wall_clock::now_s(&second)) return boot;
  const float timed = schedule::level(second, GLOW_ON_S, GLOW_OFF_S, GLOW_FADE_S);
  return timed > boot ? timed : boot;
}
#endif
}  // namespace

void setup() {
  lab_core::begin({LAB_PROJECT, LAB_FW, POWER_VOLTS, POWER_MAX_MA});  // applies the power cap
  lab_board::begin();
  pinMode(RING_EN_PIN, OUTPUT);  // R3 has held it low since reset; the ring has no power
  digitalWrite(RING_EN_PIN, LOW);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  lab_core::add_clocked_leds<LED_TYPE, LED_DATA_PIN, LED_CLOCK_PIN, LED_ORDER,
                             DATA_RATE_MHZ(LED_RATE_MHZ)>(leds, NUM_LEDS);
  ring_lines(false);                                         // low until the ring has power
  FastLED.setBrightness(DEMO_MODE ? 255 : GLOW_BRIGHTNESS);  // demo: each pattern has a gain
  lab_core::Event("leds")
      .num("n", NUM_LEDS)
      .num("pin", LED_DATA_PIN)
      .num("clk", LED_CLOCK_PIN)
      .str("driver", "SPI")
      .num("cap_ma", POWER_MAX_MA)
      .num("ring_en", RING_EN_PIN)
      .emit();
  read_cells(millis(), true);  // first, before the boot glow and WiFi
#if LAB_NET_ON
  lab_net::begin({MDNS_NAME, WIFI_SSID, WIFI_PASSWORD, OTA_ENABLED, OTA_PASSWORD});
#else
  lab_core::Event("wifi").str("state", "off").str("why", "no include/secrets.h").emit();
#endif
}

void loop() {
  static uint32_t frames = 0;
  static uint32_t window_start = millis();
  const uint32_t now = millis();

#if DEMO_MODE
  const float level = 1;
  render_demo(now);
#else
  const float level = glow_level(now);
  lab_fx::glow(leds, layout, lab::AudioFrame{}, now);
  for (CRGB& px : leds) px = lab::scale(px, level);
#endif
  const bool lit = level > 0 && ring_allowed();
  if (!lit) fill_solid(leds, NUM_LEDS, CRGB::Black);
  const ring::State was = cutoff.state();
  const ring::State state = cutoff.update(lit, now);
  if (state != was) ring_apply(state);
  if (cutoff.data()) {
    FastLED.show();
    check_lines();
  }
  ++frames;

  if (now - window_start >= kFpsPeriodMs) {
    // Brightness after FastLED's power limiter, and the current that implies.
    const uint8_t shown = calculate_max_brightness_for_power_vmA(
        leds, NUM_LEDS, FastLED.getBrightness(), POWER_VOLTS, POWER_MAX_MA);
    lab_core::Event event("fps");
    event.num("fps", frames * 1000 / (now - window_start))
        .num("heap", ESP.getFreeHeap())
        .num("bright", shown)
        .num("ma_est", lab::estimate_ma(leds, NUM_LEDS, shown))
        .real("level", level)
        .str("ring", ring::name(state));
#if LAB_NET_ON
    event.num("rssi", lab_net::rssi());
#endif
    event.emit();
    frames = 0;
    window_start = now;
  }
#if LAB_NET_ON
  lab_net::handle();
  static bool clock_started = false;
  if (!clock_started && lab_net::connected()) {
    clock_started = true;
    wall_clock::begin(CLOCK_TZ, CLOCK_SERVER);
  }
  wall_clock::poll();
#endif
  read_cells(now, false);
  const button::Press p = press.update(digitalRead(BUTTON_PIN) == LOW, now);
  if (p != button::Press::kNone) {
    lab_core::Event("button")
        .str("press", p == button::Press::kLong ? "long" : "short")
        .num("ms", press.held_ms())
        .emit();
  }
  delay(10);
}
