# curcur40 Firmware (QMK / Vial)

## 1. Setting Up Your QMK Environment

Please see https://docs.qmk.fm/#/newbs_getting_started and set up your QMK build environment.

## 2. Getting Source Files

Fetch the `qmk/qmk_firmware` and `vial-kb/vial-qmk` submodules:
```sh
make git-submodule
```

## 3. Building Firmware for curcur40

### For VIA
```sh
make qmk-clean
kb=curcur40 make qmk-init
kb=curcur40 kr=rev1 km=via make qmk-compile
```
The compiled `.uf2` firmware will be stored in `keyboards/curcur40/qmk/qmk_firmware/.build/curcur40_rev1_via.uf2`.

### For Vial (Recommended)
```sh
make vial-qmk-clean
kb=curcur40 make vial-qmk-init
kb=curcur40 kr=rev1 km=vial make vial-qmk-compile
```
The compiled `.uf2` firmware will be stored in `keyboards/curcur40/vial-kb/vial-qmk/.build/curcur40_rev1_vial.uf2`.

### Clean & Build All
```sh
make update-all
```

## 4. Dual Pointing, High-Speed Scrolling & v2 Split Transport (`rev1/`)

1. **TMAG5273 / TLV493D-A1B6 3D Hall Under-Plate Inertia Wheel (`rU6` on `curcur40-right` `B.Cu`, Right Half I2C0 `GP24`/`GP25` @ 400 kHz + `rEXSW1` Silent Middle Click `GP7`)**:
   - Auto-detects `TMAG5273` (`A1/B1/C1/D1`, `XZX` pseudo-simultaneous continuous mode) or pin-compatible `TLV493D-A1B6` (3.3 kHz fast continuous mode) on `I2C0`, normalizes off-axis quadrature flux via adaptive peak-envelope tracking, and computes 12-bit angle via integer CORDIC (`24 notches/rev` aligned 1:1 with the 24 outer flutes of the `⌀22.0 mm` `45# Steel` flywheel).
   - Center-bored `45# Steel` (`13.20 g`, `Blackening` black-oxide finish) flywheel mounted on a `2.0 × 12.0 mm` `h7` dowel pin, `⌀2 × ⌀3 mm` SUS inner-ring shims, and degreased `DDL-520ZZ` bearings + glue-free `⌀2.0 × 2.0 mm` axial magnetic detent provides tactile notches on slow rolls, long physical free-spin coasting on flicks, and instant mechanical stop when touched by a finger.
   - Pressing down the wheel actuates the main-PCB silent switch (`rEXSW1` `[4, 6]` on `GP7`, mapped to `MS_BTN3` / `KC_BTN3` by default, with real-time click-blanking to suppress scroll jitter). Assigning and holding `WHL_HRZ` (`QK_KB_3` / `USER03` in Vial / VIA **User / Custom** tab, e.g. on `rEXSW2` `[5, 6]`) converts wheel rotation to horizontal scrolling.
2. **PMW3360 25mm Trackball 2D Inertia Drag-Scroll (`rJ3`, Right Half SPI1 `GP14`/`GP11`/`GP8`/`GP6`)**:
   - **Custom Keycodes** (available in Vial / VIA **User / Custom** tab for assigning to any key/layer):
     - `SCRL_MO` (`QK_KB_0` / `USER00`): Hold for 2D inertia high-speed scroll; releasing immediately brakes and restores normal cursor tracking.
     - `SCRL_TG` (`QK_KB_1` / `USER01`): Toggle hands-free 2D inertia high-speed scroll.
     - `SCRL_SL` (`QK_KB_2` / `USER02`): Hold for slow precision 2D drag-scroll (inertia disabled).
     - `WHL_HRZ` (`QK_KB_3` / `USER03`): Hold to convert passive magnetic inertia wheel rotation to horizontal scroll.
     - `AML_TOG` (`QK_KB_4` / `USER04`): Toggle Auto-Mouse Layer (`Layer 4`, default ON) and save to EEPROM.
     - `AML_INC` / `AML_DEC` (`QK_KB_5..6` / `USER05..06`): Adjust Auto-Mouse Layer timeout by `+100 ms` / `-100 ms` (`150..2500 ms`, default `650 ms`) and save to EEPROM.
   - **Auto-Mouse Layer & Instant Tap-Dance Scroll**: Physical trackball motion activates `Layer 4` (`650 ms` default timeout; keys explicitly configured on `Layer 4` keep the layer active, while pressing any key left unconfigured/`KC_TRNS` on `Layer 4` — including modifiers and `LT`/`MT` keys — immediately exits `Layer 4` prior to Tap-Hold/Combo resolution; wheel free-spin and 2D inertia coasting do not false-trigger). Any Vial `Tap Dance` (`TD(n)`) configured with `On Hold = SCRL_MO / SCRL_SL / WHL_HRZ` resolves immediately into Hold on the very first ball/wheel count (`0 ms` delay, zero cursor jump, zero tap misfire).
   - **Touch-to-Stop & Zoom Guard**: Touching the trackball (or clicking a mouse button) during inertia coasting immediately stops movement; pressing `Ctrl`/`Alt`/`GUI` during coasting cancels inertia to prevent accidental OS zoom.
   - Tuning parameters can be overridden in `rev1/config.h` (see `rev1/curcur40_scroll.h`).
3. **v2 Split Serial Driver & Host Connection Notes (`rev1/curcur40_serial_rp2040.c`)**:
   - Self-contained `115.2 kbps` RP2040 half-duplex PIO serial transport (`4 mA` push-pull active drive during TX + Hi-Z `PUE` input during RX across the `27 Ω + 27 Ω` split `D+` line over a passive non-E-Marker USB 2.0 C-to-C cable), paired with monotonic cumulative counter encoding in `rev1/curcur40_scroll.c` for lossless 1:1 split trackball and wheel tracking without patching upstream QMK or Vial-QMK.
   - **Standard Host Connection & Known Limitation**: Connect the PC USB cable to the **Left half North port (`J1`, Left-Master)**. Operating with the Right half North port (`rJ1`) connected directly to the PC as Right-Master has a known hardware routing limitation (~`220 mm` USB `D+/D-` trace run on `curcur40-right`) that can cause intermittent multi-second USB stalls.
