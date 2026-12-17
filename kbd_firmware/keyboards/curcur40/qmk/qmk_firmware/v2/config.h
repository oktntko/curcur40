// Copyright 2024 foostan
// Copyright 2026 oktntko
// SPDX-License-Identifier: GPL-2.0-or-later

#pragma once

#define SERIAL_USART_TX_PIN GP12
#define SERIAL_USART_SPEED 115200
#define SERIAL_USART_TIMEOUT 5
#define USB_VBUS_PIN GP13

/* SPI1 & PMW3360 25mm Trackball Sensor Configuration (Right Half v2, rJ3) */
#define SPI_DRIVER SPID1
#define SPI_SCK_PIN GP14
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
