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

## 4. v3 Hardware, Trackball 2D Inertia Scroll & Split Transport (`rev1/`)

1. **40-Key Direct-Pin Matrix & 40-LED Per-Half RGB Matrix (`keyboard.json` / `config.h`)**:
   - All 40 keys (`21` Left + `19` Right, including `rEXSW1` `[4, 6]` on `GP29` with per-key `rEXLED1`) use Kailh Choc V2 or Cherry MX hotswap switches and `SK6812MINI-E` RGB LEDs.
   - `WS2812_DI_PIN` automatically selects `GP10` on Left and `GP14` on Right via `is_keyboard_left()`, allowing a single unified `.uf2` firmware image for both halves.
2. **PMW3360 25mm / 19mm Trackball 2D Inertia Drag-Scroll (`rJ3`, Right Half SPI1 `SCK=GP10 / MOSI=GP11 / MISO=GP8 / CS=GP6`)**:
   - **Custom Keycodes** (available in Vial / VIA **User / Custom** tab for assigning to any key/layer):
     - `SCRL_MO` (`QK_KB_0` / `USER00`): Hold for 2D inertia high-speed scroll; releasing immediately brakes and restores normal cursor tracking.
     - `SCRL_TG` (`QK_KB_1` / `USER01`): Toggle hands-free 2D inertia high-speed scroll.
     - `SCRL_SL` (`QK_KB_2` / `USER02`): Hold for slow precision 2D drag-scroll (inertia disabled).
     - `AML_TOG` (`QK_KB_4` / `USER04`): Toggle Auto-Mouse Layer (`Layer 1`, default ON) and save to EEPROM.
     - `AML_INC` / `AML_DEC` (`QK_KB_5..6` / `USER05..06`): Adjust Auto-Mouse Layer timeout by `+100 ms` / `-100 ms` (`150..2500 ms`, default `650 ms`) and save to EEPROM.
     - `LT5_SCRL_MO` (`QK_KB_7` / `USER07`): Hold to activate `Layer 5` together with 2D inertia high-speed scroll; releasing turns off `Layer 5`, brakes inertia, and restores normal cursor tracking.
   - **Auto-Mouse Layer & Instant Tap-Dance Scroll**: Physical trackball motion activates `Layer 1` (`650 ms` default timeout; normal typing keys exit immediately, modifiers stay active for `Ctrl`/`Shift`+click, and because `Layer 1` sits below `Layer 2..5`, standard QMK multi-layer priority lets switched layers naturally take precedence without custom layer-state overrides). Any Vial `Tap Dance` (`TD(n)`) configured with `On Hold = SCRL_MO / SCRL_SL / LT5_SCRL_MO` resolves immediately into Hold on the first ball count (`0 ms` delay).
   - **Touch-to-Stop & Zoom Guard**: Touching the trackball (or clicking a mouse button) during inertia coasting immediately stops movement; pressing `Ctrl`/`Alt`/`GUI` during coasting cancels inertia to prevent accidental OS zoom.
   - Tuning parameters can be overridden in `rev1/config.h` (see `rev1/curcur40_scroll.h`).
3. **v3 Split Serial Driver & Dual-Side Host Support (`rev1/curcur40_serial_rp2040.c`)**:
   - Self-contained `115.2 kbps` RP2040 half-duplex PIO serial transport (`GP12` over mid-mount TRRS `PJ-399B-6A` `J2 <-> rJ2`), paired with monotonic cumulative counter encoding in `rev1/curcur40_scroll.c` for lossless 1:1 split trackball tracking without patching upstream QMK or Vial-QMK.
   - Both Left (`J1`) and Right (`rJ1`) North USB-C ports satisfy strict USB 2.0 SI routing constraints (`<= 60 mm`, `0` waivers) and support either Left-Master or Right-Master host connection.
