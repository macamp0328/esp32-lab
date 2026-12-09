#pragma once
// Waveshare ESP32-S3 Mini: ESP32-S3FH4R2 (4 MB quad flash, 2 MB quad PSRAM), native USB-C.
// Chip, memory, USB and onboard LED measured 2026-10-21 (pinout.md); safe pins from datasheet.
// Every value here is read by projects; changing one is a stop-and-ask (AGENTS.md).

#define BOARD_NAME     "s3mini"
#define BOARD_CHIP     "esp32s3"  // esptool --chip
#define BOARD_FLASH_MB 4
#define BOARD_PSRAM_MB 2  // not BOARD_HAS_PSRAM: Arduino-ESP32 reserves that macro

#define BOARD_LED_PIN           4    // default data pin for external strips
#define BOARD_LED_CLOCK_PIN     5    // clock for LEDs with a clock wire (APA102), beside the data
#define BOARD_ONBOARD_RGB       21   // onboard WS2812, if present
#define BOARD_ONBOARD_RGB_ORDER RGB  // color order of that LED (GRB swapped red and green)
#define BOARD_I2S_WS            7
#define BOARD_I2S_SD            8
#define BOARD_I2S_CLK           6

// Lab choices for a battery-powered build (p006 phase 2, Miles ok 2026-12-09); pinout.md rows.
#define BOARD_CELL_SENSE_PIN 1  // ADC1_CH0: middle of a 100k/100k divider from the cells
#define BOARD_LOAD_EN_PIN    2  // high = a load switch on (p006: 2N7000 gate, 100k to ground)
#define BOARD_BUTTON_PIN     9  // button to ground, internal pull-up; RTC GPIO, can wake deep sleep

#define BOARD_HAS_PDM_MIC 0
#define BOARD_HAS_TFT     0
#define BOARD_HAS_IMU     0
#define BOARD_HAS_PMIC    0
#define BOARD_HAS_RTC     0

#define BOARD_SAFE_PINS \
  {1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13}  // datasheet; confirm with a wired strip
#define BOARD_VERIFIED 1  // p000 confirmed chip, memory, USB and onboard LED (pinout.md)
