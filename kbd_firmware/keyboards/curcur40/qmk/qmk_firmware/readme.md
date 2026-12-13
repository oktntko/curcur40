# curcur40

A 40-key split ergonomic keyboard based on Corne v4.1 mini (RP2040), featuring 40x Kailh Choc V2 (`CPG1353`) low-profile hotswap switches with 40x per-key `SK6812MINI-E` RGB LEDs, mid-mount TRRS split interconnect (`PJ-399B-6A`), symmetric Left- or Right-Master USB-C host support, and a `PMW3360` 25mm trackball sensor with 2D kinetic inertia drag-scrolling (`SCRL_MO` / `SCRL_TG` / `SCRL_SL`) on the right half.

## Build & Flash

### VIA (QMK)

```sh
make qmk-clean
kb=curcur40 make qmk-init
kb=curcur40 kr=rev1 km=via make qmk-compile
```

### Vial (Vial-QMK)

```sh
make vial-qmk-clean
kb=curcur40 make vial-qmk-init
kb=curcur40 kr=rev1 km=vial make vial-qmk-compile
```
