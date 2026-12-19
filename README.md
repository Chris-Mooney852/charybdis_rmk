# Charybdis (wireless) - RMK

RMK firmware for the 5x6 wireless Charybdis (nice!nano v2 on each half, PMW3610 trackball on the right).

## Layout

The base layer is [Graphite](https://github.com/rdavison/graphite-layout) with a few personal tweaks:

- Punctuation moved around: `-` on the top row, `'` at the end of the home row, `,` and `.` on the bottom row.
- Home row mods (Ctrl / Alt / Shift / Gui, mirrored on both hands).
- Layers for numbers & symbols, navigation & media, Bluetooth, plus two trackball layers:
  hold `Q` or `/` to scroll with the ball, hold `X` or `.` for slow, precise movement.
- Caps Word on the left thumb.
- A plain QWERTY game layer: hold the top-right key (FN) and press `2` to switch to it, `1` to go back.

![keymap](keymap-drawer/charybdis.svg)

The image is redrawn automatically by GitHub Actions whenever `keyboard.toml` changes.
To draw it locally: `pip install keymap-drawer && python3 scripts/draw_keymap.py`.

## Files

- `keyboard.toml`: matrix, keymap, combos, trackball. Almost everything lives here.
- `src/pointing.rs`: switches the trackball to scroll mode on the `scroll` layer and slow mode on the `sniper` layer.
- `vial.json`: the physical layout Vial (and the keymap image) uses.

The **right half is the central**: it talks to the computer over USB/BLE and owns the trackball.
The **left half is the peripheral** and connects to the right half over BLE.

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

## Bluetooth pairing

There's no PIN: pairing is "just works". If pairing times out, there's a stale bond on one side:

1. Forget "Charybdis" in the computer's Bluetooth settings.
2. On the keyboard, hold the top-right key (FN layer) and hold the profile key (`N` position = BT0,
   `R` = BT1, `T` = BT2, `S` = BT3, `G` = BT4) for 5 seconds to clear it.
3. Unplug USB from the right half and pair again.

## Vial

Open [Vial](https://get.vial.today/) with the right half plugged in over USB. Hold the
top-left two keys (` and 1) when Vial asks you to unlock.

Changes made in Vial are stored on the keyboard and override `keyboard.toml` until storage is cleared.
