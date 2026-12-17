// Copyright 2026 oktntko
// SPDX-License-Identifier: GPL-2.0-or-later

#pragma once

#include QMK_KEYBOARD_H

/*
 * curcur40 Custom Keycodes (mapped to QK_KB_0..7 = 0x7E00..0x7E07 for full
 * compatibility across QMK, VIA USER00..07, and Vial customKeycodes).
 * Note: QK_KB_3 is kept reserved so AML_TOG..AML_DEC retain their existing
 * keycode indices (QK_KB_4..6) across v2 -> v3 keymap upgrades.
 */
enum curcur40_keycodes {
    SCRL_MO         = QK_KB_0, // Hold: 2D trackball inertia high-speed drag-scroll (release brakes & restores cursor)
    SCRL_TG         = QK_KB_1, // Toggle: hands-free 2D trackball inertia high-speed drag-scroll
    SCRL_SL         = QK_KB_2, // Hold: precision slow 2D trackball drag-scroll (inertia disabled)
    CURCUR40_RSVD_3 = QK_KB_3, // Reserved (formerly v2 WHL_HRZ)
    AML_TOG         = QK_KB_4, // Toggle: enable/disable Auto-Mouse Layer (Layer 4), persisted in EEPROM
    AML_INC         = QK_KB_5, // Adjust: increase Auto-Mouse Layer timeout by +100 ms (up to 2500 ms), persisted
    AML_DEC         = QK_KB_6, // Adjust: decrease Auto-Mouse Layer timeout by -100 ms (down to 150 ms), persisted
    LT5_SCRL_MO     = QK_KB_7, // Hold: activate Layer 5 + 2D trackball inertia high-speed drag-scroll (release restores layer & brakes)
};

#ifndef CURCUR40_SCROLL_LAYER
#    define CURCUR40_SCROLL_LAYER 5
#endif

/* Optional keymap hook called after via_init() whenever EEPROM presets need seeding */
void curcur40_apply_vial_presets(bool reset_keymap);

/* =========================================================================
 * PMW3360 25mm Trackball Optical Tuning & 2D Inertia Drag-Scroll
 * - Lowers PMW3360 surface quality (`REG_Min_SQ_Run`) and pixel contrast
 *   (`REG_Raw_Data_Threshold`) cutoffs so low-SQUAL metallic/silver and
 *   glossy 25 mm spheres track slow micro-movements without frame drops.
 * - Activated explicitly via Vial-visible keycodes (`SCRL_MO`, `SCRL_TG`, `SCRL_SL`)
 *   or any Vial Tap Dance (`TD(n)`) with `On Hold` set to `SCRL_MO` / `SCRL_SL`
 *   (which resolves immediately to scroll upon the first trackball count).
 * - Flicking and lifting the thumb launches exponential-decay coasting;
 *   touching the ball (micro-motion / reverse nudge) or releasing `SCRL_MO`
 *   brakes immediately to zero.
 * ========================================================================= */
#ifndef CURCUR40_PMW3360_MIN_SQ_RUN
#    define CURCUR40_PMW3360_MIN_SQ_RUN 0x04U
#endif
#ifndef CURCUR40_PMW3360_RAW_DATA_THRESHOLD
#    define CURCUR40_PMW3360_RAW_DATA_THRESHOLD 0x06U
#endif
#ifndef CURCUR40_DRAGSCROLL_DIVISOR
#    define CURCUR40_DRAGSCROLL_DIVISOR 24.0f
#endif
#ifndef CURCUR40_DRAGSCROLL_PRECISION_DIVISOR
#    define CURCUR40_DRAGSCROLL_PRECISION_DIVISOR 48.0f
#endif
#ifndef CURCUR40_SCROLL_AXIS_LOCK_RATIO
#    define CURCUR40_SCROLL_AXIS_LOCK_RATIO 2.5f
#endif
#ifndef CURCUR40_INERTIA_TICK_MS
#    define CURCUR40_INERTIA_TICK_MS 8U
#endif
#ifndef CURCUR40_INERTIA_LIFT_GAP_MS
#    define CURCUR40_INERTIA_LIFT_GAP_MS 14U
#endif
#ifndef CURCUR40_INERTIA_LAUNCH_VEL
#    define CURCUR40_INERTIA_LAUNCH_VEL 0.022f
#endif
#ifndef CURCUR40_INERTIA_BOOST
#    define CURCUR40_INERTIA_BOOST 1.25f
#endif
#ifndef CURCUR40_INERTIA_MAX_VEL
#    define CURCUR40_INERTIA_MAX_VEL 0.220f
#endif
#ifndef CURCUR40_INERTIA_MIN_VEL
#    define CURCUR40_INERTIA_MIN_VEL 0.0025f
#endif
#ifndef CURCUR40_INERTIA_DECAY_8MS
#    define CURCUR40_INERTIA_DECAY_8MS 0.988f
#endif
#ifndef CURCUR40_INERTIA_TOUCH_STOP_COUNTS
#    define CURCUR40_INERTIA_TOUCH_STOP_COUNTS 8
#endif
