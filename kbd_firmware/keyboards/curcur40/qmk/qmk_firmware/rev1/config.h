// Copyright 2024 foostan
// Copyright 2026 oktntko
// SPDX-License-Identifier: GPL-2.0-or-later

#pragma once

#define SERIAL_USART_TX_PIN GP12
#define SERIAL_USART_SPEED 115200
#define SERIAL_USART_TIMEOUT 5
#define USB_VBUS_PIN GP13

/*
 * Per-Half WS2812 RGB Matrix Data Pin (v3 hardware):
 * - Left Half  (U1):  GP10 (21x SK6812MINI-E)
 * - Right Half (rU1): GP14 (19x SK6812MINI-E; GP10 reassigned to SPI1_SCK for SI separation)
 */
#ifndef __ASSEMBLER__
#    include <stdbool.h>
bool is_keyboard_left(void);
#endif
#undef WS2812_DI_PIN
#define WS2812_DI_PIN (is_keyboard_left() ? GP10 : GP14)

/* SPI1 & PMW3360 25mm Trackball Sensor Configuration (Right Half, rJ3) */
#define SPI_DRIVER SPID1
#define SPI_SCK_PIN GP10
#define SPI_MOSI_PIN GP11
#define SPI_MISO_PIN GP8
#define POINTING_DEVICE_CS_PIN GP6
#define PMW33XX_CS_PIN GP6
#define PMW33XX_SPI_DIVISOR 128

#define SPLIT_POINTING_ENABLE
#define POINTING_DEVICE_RIGHT
#define POINTING_DEVICE_TASK_THROTTLE_MS 2
#define PMW33XX_CPI 800
#define PMW33XX_LIFTOFF_DISTANCE 0x03
#define MOUSE_EXTENDED_REPORT

/*
 * Trackball Sensor (U1: PMW3360DM-T2QU) Orientation on Right Sensor Sub-PCB:
 * - Mounted on B.Cu with optical aperture facing up (+Z) toward the 25mm trackball
 *   (equivalent to a 180 deg flip around the East-West X axis from standard mouse orientation).
 * - Pin 1..8 row is at West (-X), Pin 9..16 row is at East (+X),
 *   with Pin 1/16 (IR LED) at South (+Y_kicad) and Pin 8/9 (Camera) at North (-Y_kicad).
 * - Rolling Right (+X_kicad) moves the ball's bottom surface West (Pin 9..16 -> Pin 1..8 = +X_report, naturally aligned).
 * - Rolling Up (-Y_kicad) moves the ball's bottom surface South (Pin 8/9 -> Pin 1/16 = +Y_report, inverted vs -Y_report = Up).
 * - Y-axis inversion is applied directly inside `pointing_device_driver_get_report()`
 *   (`CURCUR40_TRACKBALL_INVERT_Y` in `curcur40_scroll.c`) prior to cumulative split counter
 *   encoding so Master-side `pointing_device_adjust_by_defines()` does not mutate running totals.
 */
#define CURCUR40_TRACKBALL_INVERT_Y 1

/* Auto-Mouse Layer (Layer 4, 650 ms default timeout, physical trackball trigger) */
#define POINTING_DEVICE_AUTO_MOUSE_ENABLE
#define AUTO_MOUSE_DEFAULT_LAYER 4
#define AUTO_MOUSE_TIME 650
#define AUTO_MOUSE_DEBOUNCE 5
#define AUTO_MOUSE_THRESHOLD 6

/* Tap-Hold Configuration */
#define PERMISSIVE_HOLD
#define HOLD_ON_OTHER_KEY_PRESS
#define QUICK_TAP_TERM 0

/* RP2040- and hardware-specific config */
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET_TIMEOUT 500U
#define PICO_XOSC_STARTUP_DELAY_MULTIPLIER 64
