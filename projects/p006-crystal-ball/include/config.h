#pragma once
// p006-crystal-ball: a LuMini ring under a glass orb, glowing warm from 18:00 to 22:00 by NTP time.
#include "lab_board.h"

#define LAB_PROJECT "p006-crystal-ball"

// LEDs: SparkFun LuMini 1 in ring, 20 x APA102-2020, clocked (two signal wires).
#define LED_TYPE          APA102
#define LED_ORDER         BGR  // SparkFun's LuMini ring test; confirm on the first light
#define LED_RGBW          0
#define NUM_LEDS          20
#define LED_DATA_PIN      BOARD_LED_PIN        // ring DI, green
#define LED_CLOCK_PIN     BOARD_LED_CLOCK_PIN  // ring CI, yellow
#define LED_RATE_MHZ      1                    // ~30 cm of loose wire: slow is safe
#define MATRIX_W          0
#define MATRIX_H          0
#define MATRIX_SERPENTINE 0

// Power: the ring runs off the s3mini's 3V3 pin, so the regulator carries it plus the chip and
// WiFi. POWER_VOLTS stays 5: FastLED's milliwatts per channel assume 5 V, so 5 makes
// POWER_MAX_MA the real current cap. Full white at full brightness damages the ring (SparkFun).
// FastLED counts ~16 mA per channel; the APA102-2020 takes ~10, so real draw is ~2/3 of `ma_est`.
#define POWER_VOLTS     5
#define POWER_MAX_MA    200  // 2026-11-26: 150 too dim, 200 brighter and cool, 300 warm (Miles)
#define GLOW_BRIGHTNESS 96   // 0..255; 48 too dim (2026-11-22), 72 met the 150 mA cap, 96 meets 200

// Phase 2 (README "Wiring", bench/stage2.md): the ring cutoff, cell sense and the button. The same
// firmware runs on the phase 1b bench, where GPIO 1, 2 and 9 are not wired yet: keep CELL_WIRED 0.
#define RING_EN_PIN        BOARD_LOAD_EN_PIN  // high: Q2 on, Q1 on, the ring powered
#define RING_SETTLE_MS     20                 // power on, then data: the ring's 5V comes up first
#define RING_HOLD_MS       2000  // dark this long: power off (black frames go out first)
#define CELL_PIN           BOARD_CELL_SENSE_PIN
#define CELL_DIVIDER       2.0f   // (R4 + R5) / R5, both 100k
#define CELL_CAL           1.0f   // meter / reading near 3.6 V (stage 2, N5); 1 = uncalibrated
#define CELL_NONE_V        2.5f   // the loaded bus below this: no cells (switch off, USB in)
#define CELL_CUT_V         3.50f  // two readings in a row below: cut (README: Over-discharge)
#define CELL_WARN_V        3.65f
#define CELL_HYST_V        0.10f
#define CELL_PERIOD_S      60  // a reading (and a `cell` event); every 5 s while no cells
#define CELL_LOAD_MS       20  // ring on, dark, before a reading: 4 x the 100 nF time constant
#define CELL_WIRED         0   // 1 with the phase 2 circuit: no cells keeps the ring off
#define CELL_GUARD         0   // 1 once calibrated: a cut keeps the ring off (warn: logged only)
#define BUTTON_PIN         BOARD_BUTTON_PIN
#define BUTTON_DEBOUNCE_MS 30
#define BUTTON_LONG_MS     1000

#define AUDIO_MODE 0

// Connectivity
#define WIFI_ENABLED 1  // credentials in secrets.h, never here
#define OTA_ENABLED  1
#define MDNS_NAME    "p006-crystal-ball"

// Clock and schedule: local time, from NTP once WiFi is up (the board has no RTC).
#define CLOCK_TZ     "EST5EDT,M3.2.0,M11.1.0"
#define CLOCK_SERVER "pool.ntp.org"
#define GLOW_ON_S    (18 * 3600)
#define GLOW_OFF_S   (22 * 3600)
#define GLOW_FADE_S  300
#define BOOT_GLOW_S  60  // glows this long after power-up whatever the time; 0 turns it off

// Demo: 1 rotates every pattern below all day (the schedule and boot glow are ignored), to pick
// one on the real ring; 0 is the evening glow by the clock.
#define DEMO_MODE      0
#define DEMO_PATTERN_S 30  // each pattern's turn
#define DEMO_FADE_S    3   // crossfade into the next, at the end of a turn
