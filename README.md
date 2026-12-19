# Charybdis (wireless) - RMK

RMK firmware for the 5x6 wireless Charybdis (nice!nano v2 on each half, PMW3610 trackball on the right).

- **Right half = central**: talks to the computer over USB/BLE and owns the trackball.
- **Left half = peripheral**: connects to the right half over BLE.

Everything lives in `keyboard.toml` (matrix, keymap, combos, trackball). `src/pointing.rs` switches
the trackball to scroll mode on the `scroll` layer and slow mode on the `sniper` layer.

## Build

GitHub Actions builds both UF2s on every push: download the `firmware` artifact from the latest run in the Actions tab.

To build locally:

Requirements: Rust (rustup), the ARM GCC toolchain (`sudo pacman -S arm-none-eabi-gcc arm-none-eabi-newlib`)
and `cargo install cargo-make`.

```sh
cargo make uf2
```

## Flash

1. Double-tap reset on a half; it mounts as a USB drive.
2. Copy `charybdis-central.uf2` to the **right** half, `charybdis-peripheral.uf2` to the **left**.

The first time after ZMK, also clear the old bonds: unpair "Charybdis" on your computer.

## Vial

Open [Vial](https://get.vial.today/) with the right half plugged in over USB. Hold the
top-left two keys (` and 1) when Vial asks you to unlock.

Changes made in Vial are stored on the keyboard and override `keyboard.toml` until storage is cleared.
