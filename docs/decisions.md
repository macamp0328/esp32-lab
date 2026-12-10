# Decisions

Newest first. Five lines each: date and title, what, instead of, why, revisit when.
Read before changing anything an entry covers. A version bump is a new entry plus a green CI.

## 2026-12-09 · s3mini: GPIO 1 cell sense, GPIO 2 load switch, GPIO 9 button; DI/CI held low off
- What: `BOARD_CELL_SENSE_PIN` 1 (ADC1_CH0, a 100k/100k divider), `BOARD_LOAD_EN_PIN` 2 (high = on, 100k pull-down), `BOARD_BUTTON_PIN` 9 (to ground, internal pull-up) in boards/s3mini/board.h (Miles ok). p006 powers its ring through that switch and, while it is off, takes DI and CI off FastLED's SPI2 in the GPIO matrix and holds them low; it checks the routing after the first frame (FastLED sets up its SPI then, not in addLeds) and logs `err` `ring_lines` if FastLED moved
- Instead of: leaving DI and CI on the SPI (the S3's MOSI idle level is not low by default) or ending and restarting FastLED's SPI bus each time
- Why: an unpowered ring fed through its data pins' protection diodes; ADC1 works with WiFi on; GPIO 2 has no strapping role, so the pull-down keeps the ring off through reset; GPIO 9 is an RTC pin, so the button can wake deep sleep later
- Revisit when: FastLED changes its ESP32 SPI backend (the boot check fails), or a board needs ADC2 or more buttons

## 2026-12-02 · The lab's 4-wire LED lead: JST SM 4-pin, 1 + · 2 clock · 3 data · 4 ground
- What: leads for clocked LEDs end in a JST SM 4-pin connector, pin 1 + (red), 2 clock (yellow), 3 data (green), 4 ground (black); the source (a box, a controller) has the half with hidden contacts, the LEDs the half with pins, and every half carries a tag. p006's box is the first source: its + is the raw cells (3.0–4.2 V) behind a 0.5 A resettable fuse, and 100 Ω in series on clock and data. Pin 1 is a supply output: never plug in LEDs that have their own supply (they would feed the source back). Plug and unplug only with the source switched off (2026-12-03 review)
- Instead of: a Dupont plug, each project's own order, or a bought strip's 4-pin order (it differs by seller)
- Why: p006's box is meant to be reused with new firmware and other LEDs (Miles, 2026-12-02). Latching, polarized, ~3 A. A fixed order keeps a strip wired another way from putting + on a 3.3 V GPIO; the 3-pin JST SM on hand stays the WS2812 lead and cannot mate with it by mistake
- Revisit when: a lead needs more than ~3 A, or 5 V LEDs need a level shifter on the source side

## 2026-11-24 · Printed parts are OpenSCAD source in the project's `cad/`; Fusion only by script
- What: p006's box, lid, plug and post are one parametric `.scad` with asserts, exported headless by `cad/export.sh` to STL and PNG; `cad-fusion/` keeps a Fusion Python port of the same parts as a template (Miles ok)
- Instead of: a Fusion design as the source, saved in Autodesk's cloud
- Why: built both on 2026-11-24, parts match within 10 mm³; OpenSCAD rebuilds everything in 2.3 s without a GUI, stops a bad measurement at once, diffs in git and needs no account or one of the Personal plan's 10 document slots
- Revisit when: a part needs fillets, shells or freeform shapes that are painful in CSG, or Miles wants to model by hand

## 2026-11-22 · Clocked LEDs go through `lab_core::add_clocked_leds`, not `FastLED.addLeds<APA102, ...>`
- What: `shared/lab_core/src/lab_clocked.h` builds FastLED's own SPI controller for the chip and registers it; the template's `LED_CLOCK_PIN` branch and p006 call it
- Instead of: `addLeds<CHIP, DATA, CLOCK, ...>` (FastLED 3.10.7's default on the S3: the LCD peripheral), or building all of FastLED with `FASTLED_SPI_USES_CHANNEL_API=0`
- Why: the LCD driver cannot make 1 MHz (each frame blocked ~2 s, fps 0) and drives GPIO 0 and 21 besides the two named pins, against the safe-pins rule; hardware SPI gives fps 76 at 1 MHz (p006 on 720c, rung 4)
- Revisit when: a FastLED bump changes the default driver, or a project needs several clocked strips in parallel

## 2026-11-22 · s3mini: GPIO 5 is `BOARD_LED_CLOCK_PIN`
- What: `boards/s3mini/board.h` names GPIO 5 as the clock for LEDs with a clock wire (APA102 and kin); data stays on GPIO 4 (`BOARD_LED_PIN`)
- Instead of: a project picking its own clock pin, or GPIO 6-8 (taken by I2S)
- Why: p006 (LuMini ring) is the first project with clocked LEDs; 5 is in `BOARD_SAFE_PINS`, unused by any project, and next to the data pin (Miles ok, 2026-11-22). The template reads `LED_CLOCK_PIN` (clocked LEDs, driver `SPI`); p006 sets WiFi on for NTP time (Miles ok)
- Revisit when: a wired ring shows GPIO 5 misbehaving (safe pins are still from the datasheet), or a second board needs the name

## 2026-10-26 · p005's edges follow RSSI, not CSI; CSI stays on and logged
- What: `LINK_CSI 1` keeps broadcasts at OFDM 6 Mb/s and logs each link's CSI shape change (`m0`, `m1`), but `trio::Link` (RSSI against its own calm) lights the edges
- Instead of: CSI shape change driving the edges
- Why: HIL step 7, a hand in the 3-inch gap between the S3s for 16 s: RSSI left its ~2 dB calm for 7-20 dB the whole time; CSI only spiked 2-4x on fast movement and fell back between (it sees motion, RSSI sees the hand)
- Revisit when: the boards sit far enough apart that a hand no longer shadows the link

## 2026-10-26 · On native USB, `lab_core` drops serial lines nobody reads instead of waiting
- What: before `Serial.begin`, HWCDC boards (the S3) get a 4 KB TX buffer and a 0 ms TX timeout; `write_line` sends each line in one write, so a dropped line goes whole
- Instead of: HWCDC's defaults (256 B, 100 ms, up to 20 retries a write)
- Why: measured in p005: with the cable in and no host reading, each event cost up to 2 s and the S3s sent 1-4 radio packets per 5 s instead of ~110; any S3 project that logs more than a line every few seconds stalls once the watcher closes
- Revisit when: a project must not lose a line while a host reads in bursts larger than 4 KB

## 2026-10-26 · `shared/lab_link`: boards talk over ESP-NOW broadcast, no router, no master
- What: framed broadcast packets on one channel (`LINK_CHANNEL`), another project's traffic dropped by a hash of `LAB_PROJECT`; a peer table with loss from sequence gaps, RSSI and ping/pong RTT; `radio` and `link` events; the receive callback only stamps and queues, `poll()` runs in loop()
- Instead of: WiFi + UDP through the router (lab_net), the Arduino `ESP_NOW` peer classes, or unicast peers
- Why: works anywhere the boards are, ~4 ms RTT and <1.5% loss on the dock; broadcast needs no pairing, so the same firmware runs on every unit; the raw IDF callback hands over RSSI per packet, which p005 uses as a sensor
- Revisit when: a project needs encryption or more than 8 peers (`kMaxPeers`)

## 2026-10-26 · p005-trio: one law at three tempos; the M5 carries commands but leads nothing
- What: Kuramoto coupling (`dx/dt = ν + K Σ sin 2π(xj − x)`) on flash phase (K ±0.3, Miles flips the sign), on hue (K from the room: link disturbance + claps), and a loom that records both; identity by role and MAC, no master; the M5 only relays button presses and claps, S3s act on new commands only
- Instead of: a master clock, scenes and a curator (rejected in planning as a playlist), hue springs (they cannot reach a triad from agreement, nor leave one)
- Why: one rule read three ways is the piece; for three oscillators the only stable dissent is exactly a third of a turn, so unison/waltz and analogous/triad need no special cases
- Revisit when: a fourth board joins (dissent becomes a quarter turn; `Trio` holds two others)

## 2026-10-26 · `--all` flashes and watches every plugged-in board; units told apart by USB serial
- What: `ports.all_ports_for(project)` maps each port to the one supported board whose chip fits it (a tie goes to the board whose USB matches its chip); `just flash <p> --all` flashes them in turn, `just watch <p> --all` captures all at once into `.hil/last-run-<board>-<tag>.jsonl` (tag = end of the USB serial: the MAC on an S3) and asks each to name the others as `link` peers when the project has a link
- Instead of: a serial-number table per unit in `boards/` or inventory, or `--port` on every call
- Why: two S3 Minis and the M5 now share the dock (the 2026-10-22 entry's revisit); every unit of a kind runs the same firmware, so a unit only needs a name in file names, and the USB serial is already that name
- Revisit when: two units of one kind need different firmware (then pick by tag)

## 2026-10-23 · `AUDIO_MODE 2` reads the board's PDM mic before M3: level and onsets only
- What: `lab_board::mic_begin/mic_read` (M5Unified `M5.Mic`, I2S0 in PDM mode) feed `lab_audio::Level`, which fills `AudioFrame.level` and `.beat` (adaptive noise floor, onset = sharp rise over the recent average); `lab_checks.h` allows 2 only with `BOARD_HAS_PDM_MIC`, still refuses 1
- Instead of: keeping every mic out until M3's INMP441 on the S3
- Why: Miles' call for p004: sound is the only no-motion sensor on the M5 that answers within a frame; onboard mic pins are PCB-wired, so `BOARD_SAFE_PINS` does not apply (like `BOARD_ONBOARD_RGB`)
- Revisit when: M3 starts (bands and beat tracking join `lab_audio`; FastLED's audio input may replace `M5.Mic`)

## 2026-10-23 · Power chip and RTC through `lab_board`, gated by `BOARD_HAS_PMIC` / `BOARD_HAS_RTC`
- What: new required flags (1 on m5stickc-plus11, 0 elsewhere); `power()` (USB/battery V and mA, chip temperature), `ext_power()`, `imu_temp()`, `rtc_now()`/`rtc_set()`; `begin()` turns on the AXP192's USB ADCs, which power up off
- Instead of: projects calling `M5.Power`/`M5.Rtc` directly, or gating on the M5 build flag alone
- Why: same rule as `BOARD_HAS_IMU` (decision below); readings come back as plain structs with `ok`, so p004's logic stays host-testable
- Revisit when: a non-M5 board has a PMIC or RTC (add its branch in lab_board.cpp)

## 2026-10-22 · With several boards plugged in, the port comes from the board's chip
- What: `ports.pick_port_for(project, board)`: native-USB chips (ESP32-S3 and newer) take Espressif's 303a port, the classic ESP32 a bridge (FTDI/WCH/SiLabs); watch and bench take an optional board like flash
- Instead of: `--port`/`LAB_PORT` on every command once the USB-C dock holds both boards
- Why: the chip is already in board.h, so no new per-board data (no boards/ edit); a port name moves with the dock socket
- Revisit when: two boards of the same kind are plugged in at once (then match a serial number per unit)

## 2026-10-21 · Benchmarks run on demand over serial (`just bench`), not at boot
- What: p003 boots into its showcase; the line `bench` on USB serial runs the suite (`bench_start`, a `bench` event per test, `bench_done`), then the showcase resumes; `tools/bench.py` sends it after `leds`, writes `results/<board>.json` and rebuilds `RESULTS.md`
- Instead of: running the suite at boot, before or inside the normal loop
- Why: a suite that blocks for minutes breaks the serial contract's `fps` every 5 s, so `just watch` would fail; on demand keeps p003 a normal project and a rerun is one host command
- Revisit when: a board cannot take USB serial input (then trigger it from a button)

## 2026-10-21 · p002 plays two sets; a B hold switches 1 → 2 → all
- What: each playlist entry carries a set id; A and auto-advance stay inside the current set; `DEMO_BOOT_SET`/`DEMO_BOOT_FX` pick the start
- Instead of: one 29-effect playlist (a 7 minute cycle)
- Why: Miles' call; the sets have different moods (set 1 abstract, set 2 scenes, games and sims)
- Revisit when: a third kind of effect arrives (sets is a count, so add set 3)

## 2026-10-21 · IMU through `lab_board::accel()`, gated by `BOARD_HAS_IMU`
- What: new required capability flag (1 on m5stickc-plus11, 0 elsewhere); `accel(&x, &y, &z)` in g on the chip's own axes; `Buttons` gains `b_hold`
- Instead of: projects calling `M5.Imu` directly, or a project-level IMU flag
- Why: AGENTS' board rule: capability flags gate features; raw chip axes keep lab_board free of any one project's mounting
- Revisit when: a board's IMU is not reachable through M5Unified (add its branch in lab_board.cpp)

## 2026-10-21 · Simulations live in `shared/lab_sim` with caller-owned state; `lab_fx` stays time-only
- What: Life, Ant, Snake, Tetris, Sand, Marble as structs with `reset(seed, layout)`, `step(Input)`, `draw(px, layout)`; fixed 16x16 grids, seeded `lab_sim::Rng`, no heap, no globals
- Instead of: stateful effects inside `lab_fx`, or each project keeping its own copies
- Why: the time-only entry below said to revisit when an effect needs memory; explicit state keeps sims host-testable with fixed seeds and keeps `lab_fx` crossfade-safe
- Revisit when: a sim needs more than 16x16 cells or heap-sized state

## 2026-10-21 · p002 is the matrix demo on the M5; effects are functions of time only
- What: p002-matrix-demo (M5StickC Plus + matrix-8x8-01 on Grove G33, 400 mA cap); 12 new `lab_fx` effects, each `f(t)` with no state
- Instead of: renumbering it p001 under the creation-order rule (below), which landed on main mid-build; stateful effects (life, snake)
- Why: numbered while SPEC still reserved p001, and renumbering a HIL-verified project churns docs; p001 stays unused. Pure `f(t)` effects host-test deterministically, crossfade freely and restart from frame 0
- Revisit when: an effect needs memory (then keep its state in the project, not in `lab_fx`)

## 2026-10-21 · `Layout::matrix` takes `by_columns`, not rotate/flip options
- What: one flag for matrices wired down columns; the origin stays top-left (LED 0)
- Instead of: a general rotation/mirror transform
- Why: matrix-8x8-01 measured as column-wired from the top-left; YAGNI for the other seven orientations
- Revisit when: a panel's LED 0 is not in a corner we can hold at top-left

## 2026-10-21 · Buttons go through `lab_board::buttons()` (M5Unified's debounce)
- What: `{a_click, a_hold, b_click}` per loop, from `M5.BtnA`/`BtnB`; all false on boards without buttons
- Instead of: `digitalRead(BOARD_BUTTON_A)` and our own debounce in each project
- Why: M5Unified is already linked and knows each M5 model's buttons (polarity, hold timing); projects stay board-agnostic
- Revisit when: a non-M5 board with buttons joins (add its branch in lab_board.cpp)

## 2026-10-21 · 400 mA LED cap for the M5 Grove port on laptop USB
- What: `POWER_MAX_MA 400` in p002; measured `ma_max` about 300 mA at brightness 40
- Instead of: the template's 500 mA
- Why: the M5 itself takes ~100 mA; 400 + 100 stays inside a 500 mA USB 2.0 port, well under the 800 mA rule
- Revisit when: the matrix gets its own 5 V supply

## 2026-10-21 · CI: every main push runs; least-privilege tokens; caches keyed on the platform pin
- What: cancel only PR runs; `packages: write` only for the image job; `persist-credentials: false`; `/pio` cache keyed on platformio.common.ini with restore-keys; 30 min timeouts; a `template` job runs `just template-check`
- Instead of: cancel-in-progress on main, write tokens everywhere, keys on every board.ini, templates only linted
- Why: review found a main run cancelled (no result for that commit), 12.8 GB of caches against a 10 GB quota, and a template that never compiled in CI
- Revisit when: PRs from forks are used (the image push needs a guard)

## 2026-10-21 · The template ignores `lab_net` until WiFi is turned on
- What: templates/project/platformio.ini has `lib_ignore = lab_net`; `lab_checks.h` stops a `WIFI_ENABLED 1` build until that line is deleted
- Instead of: `lib_ldf_mode = chain+` (evaluates `#if`), or compiling lab_net into every project
- Why: measured on a fresh template: chain links ~150 KB of dead WiFi code (508 vs 446 KB); chain+ took 244 s instead of 37 s per build
- Revisit when: PlatformIO's chain+ gets fast, or most projects use WiFi

## 2026-10-21 · Image pins: base and uv by digest, binaries by sha256; apt and Unity float
- What: Debian packages float within trixie point releases; Unity resolves PlatformIO's `^2.6.1`; wokwi-cli/actionlint checked by sha256
- Instead of: snapshot.debian.org sources and a pinned Unity
- Why: point releases only carry fixes and two arches already differ in bytes; a cppcheck or gcc change shows up as a `just check` diff, not silently
- Revisit when: a toolchain float breaks a build or makes local and CI checks disagree

## 2026-10-21 · Project numbers come in creation order; none are reserved
- What: next project = one above the highest pNNN ever committed (`just new` refuses numbers in git history)
- Instead of: reserving SPEC's p001-matrix-audio / p002 numbers
- Why: SPEC's numbers were examples; M3's project takes whatever number is next when it starts
- Revisit when: never

## 2026-10-21 · SPEC items not built yet
- What: no `release.yml` (pNNN/vX.Y tags) and no `wokwi.yml`; inventory `type` is the category key (a `type:` field is also accepted); SPEC's `lab_core::log` is `lab_core::Event`
- Instead of: building them before anything needs them
- Why: no firmware is installed on a real piece yet (release.yml); Wokwi needs a token from Miles
- Revisit when: the first piece is installed (release.yml), a Wokwi token exists (wokwi.yml, `just sim`)

## 2026-10-21 · hil_assert also checks fields and the fps cadence
- What: every contract event must carry its fields; consecutive `fps` events at most 7 s apart; enough `fps` for the capture length
- Instead of: presence checks only
- Why: review found a stalled loop and a boot missing fields both passed
- Revisit when: a project legitimately pauses its loop (then it must still emit `fps`)

## 2026-10-21 · M4 (p002-wheel-chandelier) is shelved; p002 was an example idea
- What: no p002 project or scaffold; SPEC's M4 is not on the roadmap. Next milestone is M3 once its parts arrive
- Instead of: SPEC's M4 "p002 scaffold" milestone
- Why: Miles' call: the wheel chandelier is not planned and may never be built
- Revisit when: Miles decides to build it (then `just new` it like any other idea)

## 2026-10-21 · Effects take `lab::Pixel` (CRGB on the board, plain RGB on the host)
- What: `lab_pixel.h` aliases CRGB under Arduino and defines a 3-byte `{r,g,b}` natively; color math (`lab::hsv`) is ours
- Instead of: SPEC's "CRGB and CRGBPalette16 are available in FastLED's stub build" for host tests
- Why: spec bug: FastLED 3.10.7's stub platform does not compile under PlatformIO native (gcc 14 `std::chrono`, `sleep_for`)
- Revisit when: FastLED's host build works under PlatformIO, or an effect needs FastLED palettes

## 2026-10-21 · `Layout` does its own index math instead of wrapping FastLED's XYMap
- What: strip, serpentine/progressive matrix and rings with index/column/row/ring/angle/position, all host-tested
- Instead of: SPEC's "Layout wraps XYMap and a ring map"
- Why: XYMap lives in FastLED, which cannot be built on the host (entry above); the math is a dozen lines
- Revisit when: an effect needs FastLED's 2D helpers (add `to_xymap()` on the board only)

## 2026-10-21 · Shared libraries are tested in `shared/tests`, a native-only PlatformIO project
- What: `shared/tests/test/test_{layout,power,fx}`, run by `just test-all`; `lib_ignore = tests` stops LDF treating it as a lib
- Instead of: testing shared code only through each project's tests
- Why: one place for library tests, two folders deep so the `../../` paths match projects
- Revisit when: never

## 2026-10-21 · `lab_core::begin(Setup)` applies the power cap; `lab_checks.h` holds compile-time rules
- What: `begin({LAB_PROJECT, LAB_FW, POWER_VOLTS, POWER_MAX_MA})`; `lab_checks.h` has the power, matrix and pin asserts
- Instead of: each main.cpp calling `setMaxPowerInVoltsAndMilliamps` and repeating the `#error` lines
- Why: SPEC: "project code cannot forget it"; begin() will not compile without the cap
- Revisit when: a project needs per-strip caps

## 2026-10-21 · Inventory board entries name their `board:`; `just new` without `--board` lists them
- What: `board: s3mini` on inventory boards; `just new p` with no board prints what is on hand and exits 1
- Instead of: an interactive prompt in the CLI
- Why: the agent asks Miles (new-project skill) and the CLI stays scriptable; the list comes from stock truth
- Revisit when: two board types share a boards/ folder

## 2026-10-21 · The agent maintains inventory/stock.yaml
- What: the agent edits stock.yaml when Miles asks (from an order, breakage or assignment), then `just inventory`
- Instead of: SPEC's "Miles edits it; the agent proposes diffs"
- Why: Miles' call: he will mostly prompt the agent ("look at this order and update stock") rather than edit YAML
- Revisit when: never, unless stock drifts from reality

## 2026-10-21 · M1 open questions closed: stock S3 board JSON, M5Unified on the M5
- What: s3mini stays `esp32-s3-devkitc-1` + overrides; the M5 uses M5Unified 0.2.27 for AXP192 and TFT
- Instead of: a committed custom board JSON; a bare M5 with only LED and mic
- Why: measured 4 MB flash / 2 MB PSRAM match the overrides; M5Unified lit the TFT on the first try
- Revisit when: a board needs flash/PSRAM modes the overrides cannot express, or M5Unified costs too much flash

## 2026-10-21 · On the M5, p000 proves life with the red LED and the TFT
- What: boards without `BOARD_ONBOARD_RGB` drive 8 px on `BOARD_LED_PIN` (Grove) and blink `BOARD_STATUS_LED`
- Instead of: SPEC's "onboard LED via FastLED on RMT" on both boards
- Why: spec bug: the M5StickC Plus has no addressable onboard LED, only a plain red LED on GPIO10
- Revisit when: the 8x8 matrix is wired to the M5 Grove port

## 2026-10-21 · `lab_net`: WiFi + ArduinoOTA as its own shared library
- What: `shared/lab_net` (non-blocking connect, `wifi`/`ota` events); projects opt in via `secrets.h`
- Instead of: folding WiFi into `lab_core` (SPEC lists only core, audio, fx, board)
- Why: PlatformIO's LDF would compile WiFi/OTA into every project that includes `lab_core`
- Revisit when: M3's web UI needs a home (likely `lab_net` too)

## 2026-10-21 · esptool baud is each board's `upload_speed` in board.ini
- What: s3mini 921600, m5stickc-plus11 1500000; `just flash` reads the same key PlatformIO uses
- Instead of: one hard-coded 921600
- Why: measured: the M5's FTDI link fails right after switching to 921600; 1500000 is its stock speed
- Revisit when: a board flashes unreliably at its speed

## 2026-10-21 · hil_assert: exactly one boot; ESP-IDF `E (` lines are notes
- What: a second `boot` fails the run (crash or brown-out); IDF error log lines are printed, not failed
- Instead of: SPEC's boot/leds/fps/err checks alone
- Why: a reboot loop can still produce fps lines; FastLED logs one benign IDF error on the S3 every boot
- Revisit when: an IDF error line hides a real fault (then allowlist known ones instead)

## 2026-10-21 · `hw` event names the running app partition
- What: `"app":"app0"` after a USB flash (factory image), `"app1"` after an OTA update
- Instead of: trusting espota's exit code
- Why: `just flash --ota` falls back to USB, so a fresh fw hash alone cannot prove OTA delivered it
- Revisit when: a partition table without two OTA slots is used

## 2026-10-21 · M1: flash and watch work; sim exits 2 until a Wokwi token exists
- What: `just flash` (USB, `--ota`) and `just watch` (30 s capture + hil_assert) work on both boards; add-board landed in M2
- Instead of: the M0 stubs
- Why: verified on hardware; Wokwi needs a `WOKWI_CLI_TOKEN` from Miles
- Revisit when: a Wokwi token exists (sim)

## 2026-10-21 · flash, watch, sim, add-board exit 2 until their milestone (superseded by M1 entry)
- What: the verbs exist (AGENTS.md lists them) but print "not implemented until M1/M2" and exit 2
- Instead of: best-effort implementations in M0
- Why: none can be verified without a board (M1) or M2's scaffolding; an unverified verb breaks principle 5
- Revisit when: M1 (flash, watch, sim) and M2 (add-board)

## 2026-10-21 · M5StickC Plus 1.1 uses variant `m5stack_stickc_plus`
- What: `board = m5stick-c` plus `board_build.variant = m5stack_stickc_plus` and `-DARDUINO_M5STACK_STICKC_PLUS`
- Instead of: SPEC's bare `board = m5stick-c`
- Why: spec bug: that JSON names variant `m5stick_c`, which core 3.x renamed, so the build failed on `pins_arduino.h`
- Revisit when: pioarduino ships an M5StickC Plus board JSON

## 2026-10-21 · Minimal `lab_core` (serial encoder) and `lab_board` (board dispatcher) in M0
- What: `lab::JsonLine` (pure, host-tested) + `lab_core::Event`; `lab_board.h` maps `LAB_BOARD_*` to `boards/<b>/board.h`
- Instead of: creating every shared library in M2
- Why: the M0 template must print the serial contract and pass a native test; the encoder is that test
- Revisit when: done in M2 (begin(), power cap, lab_fx; see the M2 entries above)

## 2026-10-21 · `BOARD_PSRAM_MB` and `BOARD_FLASH_MB` replace `BOARD_HAS_PSRAM`
- What: board.h states sizes (`BOARD_PSRAM_MB 2` / `0`) instead of a has-PSRAM flag
- Instead of: SPEC's `#define BOARD_HAS_PSRAM 1|0`
- Why: spec bug: Arduino-ESP32 reserves `BOARD_HAS_PSRAM` and tests it with `#ifdef`, so `0` would read as "has PSRAM"
- Revisit when: never, unless Arduino-ESP32 drops that macro

## 2026-10-21 · Board envs compose `build_flags` and `lib_deps` explicitly
- What: `build_flags = ${common.build_flags} ${boards_<b>.build_flags}`; `lib_deps` likewise, one dep per line
- Instead of: SPEC's bare `extends = common, boards_<b>`
- Why: spec bug, seen in `pio project config`: `extends` does not merge, the last section wins, so FastLED vanished
- Revisit when: PlatformIO adds merging `extends`

## 2026-10-21 · S3 Mini 4 MB via `board_upload.*` on stock `esp32-s3-devkitc-1`
- What: `board_upload.flash_size = 4MB`, `maximum_size = 4194304`, `board_build.partitions = default.csv`
- Instead of: SPEC's `board_build.flash_size` (not a PlatformIO option) or a custom board JSON
- Why: documented keys; built bootloader header reads 4MB and the app partition is 1.25 MB
- Revisit when: done in M1 (measured 4 MB / 2 MB; see "M1 open questions closed")

## 2026-10-21 · Pin pioarduino `55.03.312-1` (Arduino 3.3.12, IDF 5.5.5) by release URL
- What: `platform = …/releases/download/55.03.312-1/platform-espressif32.zip`
- Instead of: SPEC's `…/releases/download/stable/…` URL
- Why: spec bug: `stable` moves with every pioarduino release, so it pins nothing; 61.04 (Arduino 4.0) is still RC
- Revisit when: Arduino-ESP32 4.0 ships stable, or we need a fix from a newer release

## 2026-10-21 · Supported boards = the project's `default_envs`
- What: `[platformio] default_envs = s3mini, m5stickc-plus11` is the list; `tools/ci_matrix.py` reads it
- Instead of: a custom key or a separate list file
- Why: PlatformIO-native: `cd projects/p && pio run` builds exactly the supported boards
- Revisit when: a project needs a board-specific env override

## 2026-10-21 · Image tagged by content hash; ci.yml calls image.yml first
- What: `esp32-lab-dev:tc-<sha256(Dockerfile, pyproject.toml, uv.lock, .python-version)>`, built only when missing
- Instead of: SPEC's image.yml on Dockerfile change, tags per commit, ci.yml on `:latest`, matrix job on a bare runner
- Why: spec bug for "CI green on first push": ci.yml would race image.yml for an image not yet built (and needs uv)
- Revisit when: image builds get slow enough to want a scheduled rebuild

## 2026-10-21 · Local image is built from the Dockerfile, not pulled from GHCR
- What: `just image` / `just bootstrap` build `esp32-lab-dev:tc-<hash>` for the host's arch
- Instead of: pulling `ghcr.io/<owner>/esp32-lab-dev:latest`
- Why: CI image is amd64 and Miles' Mac is arm64 (emulation is slow); a fresh clone needs no registry login
- Revisit when: image.yml builds multi-arch cheaply

## 2026-10-21 · PlatformIO packages live in a volume/cache, not in the image
- What: `PLATFORMIO_CORE_DIR=/pio`: the `esp32-lab-pio` volume locally, `actions/cache` in CI
- Instead of: installing pioarduino and toolchains during `docker build`
- Why: platform pins stay in one file (platformio.common.ini) and the image stays ~280 MB compressed
- Revisit when: CI cache misses dominate build time

## 2026-10-21 · Python tools pinned in pyproject.toml + uv.lock
- What: PlatformIO, esptool, pyserial, pyyaml; dev group ruff, pytest, clang-format, just (`rust-just`)
- Instead of: separate `uv tool install` pins in the Dockerfile
- Why: one lockfile for container and host; host `uv sync --no-dev` gets esptool and `pio device monitor`
- Revisit when: a tool needs a Python the lockfile cannot satisfy

## 2026-10-21 · `just lint` is an alias of `just check`
- What: one lint verb with two names
- Instead of: two verbs that could drift
- Why: SPEC calls `just check` the single lint verb but its definition of done says `just lint`
- Revisit when: never

## 2026-10-21 · Host prerequisites: Docker, just, uv
- What: README says `brew install just uv`; `just bootstrap` checks Docker and uv and does the rest
- Instead of: a shell script that installs them
- Why: `just bootstrap` needs `just` to exist first; two formulae are the smallest host footprint
- Revisit when: a non-macOS host joins
