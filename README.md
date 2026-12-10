# esp32-lab

One monorepo for every ESP32 project: tooling, boards, inventory and everything learned.
An agent (Claude Code) writes the code; [AGENTS.md](AGENTS.md) is its contract and
[docs/SPEC.md](docs/SPEC.md) the design.

## Start
Prerequisites on the host: Docker, [just](https://just.systems) and [uv](https://docs.astral.sh/uv/)
(`brew install just uv`). Everything else lives in the toolchain image.

```bash
just bootstrap                        # build the toolchain image, install host flash tools
just test-all                         # every native test
just build p000-blink s3mini          # compile one project for one board
just new p003-desk-lamp --board s3mini
```

`just` with no arguments lists every verb.

## Projects
<!-- status:begin -->
| Project | Boards | Status | Last HIL check |
| --- | --- | --- | --- |
| [p000-blink](projects/p000-blink/README.md) | s3mini, m5stickc-plus11 | bench-verified | 2026-10-21 s3mini ok, m5stickc-plus11 ok |
| [p002-matrix-demo](projects/p002-matrix-demo/README.md) | m5stickc-plus11 | bench-verified | 2026-10-21 m5stickc-plus11 ok (sets 1 and 2) |
| [p003-bench](projects/p003-bench/README.md) | m5stickc-plus11, s3mini | bench-verified | 2026-10-22 m5stickc-plus11 ok (showcase fps per LED count; A-hold starts the suite) |
| [p004-sense](projects/p004-sense/README.md) | m5stickc-plus11 | bench-verified | 2026-10-23 m5stickc-plus11 ok (all six steps) |
| [p005-trio](projects/p005-trio/README.md) | m5stickc-plus11, s3mini | bench-verified | 2026-10-27 S3 pixels match their corners (RGB fix); step 5 to redo |
| [p006-crystal-ball](projects/p006-crystal-ball/README.md) | s3mini | prototype, evening glow on (`DEMO_MODE 0` since 2026-12-09) with the ring cutoff, cell and button firmware (2026-12-10, rung 4 on the phase 1 breadboard: WiFi, clock synced, fps 76 lit and 98 dark, ring on at boot and off at 62 s, no err; HIL ok 2026-12-10: a 10 s on / 10 s off test build relit the ring every time (Miles); the cutoff itself waits for the phase 2 board) · earlier, demo rotation (rung 4 on s3mini 720c with the ring wired: WiFi, clock, fps 76; 2 h soak 2026-11-23: fps 76–77, heap flat, WiFi never dropped; OTA update ok, app0 → app1) | 2026-11-26 s3mini 720c: cap 200 mA under the orb, brighter but "not bright"; nothing warm on the ring or the s3mini (ok) |
<!-- status:end -->

## Layout
`boards/` one folder per physical board · `shared/` `lab_*` libraries · `projects/` one
PlatformIO project each · `templates/project/` what `just new` copies · `inventory/stock.yaml`
what exists · `docs/` decisions, lessons, HIL protocol.

MIT licensed. See [LICENSE](LICENSE).
