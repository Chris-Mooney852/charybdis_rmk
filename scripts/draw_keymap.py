#!/usr/bin/env python3
"""Render keyboard.toml as an SVG with keymap-drawer (pip install keymap-drawer).

Physical key positions come from vial.json; keys follow the [layout] map order.
Usage: python3 scripts/draw_keymap.py  ->  keymap-drawer/charybdis.svg
"""

import json
import re
import subprocess
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "keymap-drawer" / "charybdis.svg"

LEGENDS = {
    "grave": "`", "minus": "-", "equal": "=", "leftbracket": "[", "rightbracket": "]",
    "backslash": "\\", "semicolon": ";", "quote": "'", "comma": ",", "dot": ".", "slash": "/",
    "backspace": "⌫", "delete": "Del", "escape": "Esc", "enter": "⏎", "space": "␣", "tab": "⇥",
    "capslock": "Caps", "capswordtoggle": "Caps Word",
    "left": "←", "right": "→", "up": "↑", "down": "↓",
    "home": "Home", "end": "End", "pageup": "PgUp", "pagedown": "PgDn",
    "audiovolup": "Vol+", "audiovoldown": "Vol-", "audiomute": "Mute",
    "mediaplaypause": "Play", "medianexttrack": "Next", "mediaprevtrack": "Prev",
    "mousebtn1": "L Click", "mousebtn2": "R Click", "mousebtn3": "M Click",
    "lctrl": "Ctrl", "rctrl": "Ctrl", "lshift": "Shift", "rshift": "Shift",
    "lalt": "Alt", "ralt": "AltGr", "lgui": "Gui", "rgui": "Gui",
}
SHIFTED = {
    "kc1": "!", "kc2": "@", "kc3": "#", "kc4": "$", "kc5": "%", "kc6": "^", "kc7": "&",
    "kc8": "*", "kc9": "(", "kc0": ")", "minus": "_", "equal": "+", "leftbracket": "{",
    "rightbracket": "}", "backslash": "|", "semicolon": ":", "quote": '"', "comma": "<",
    "dot": ">", "slash": "?", "grave": "~",
}
USER = {0: "BT0", 1: "BT1", 2: "BT2", 3: "BT3", 4: "BT4", 5: "BT Next", 6: "BT Prev", 7: "BT Clear", 8: "USB/BLE"}


def split_args(s):
    """Split 'a, F(b, c), d' on top-level commas."""
    out, depth, cur = [], 0, ""
    for ch in s:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return out + [cur.strip()] if cur.strip() else out


def key_legend(name):
    low = name.lower()
    if low in LEGENDS:
        return LEGENDS[low]
    if re.fullmatch(r"kc\d", low):
        return low[2:]
    if re.fullmatch(r"user\d+", low):
        return USER.get(int(low[4:]), name)
    return name


def mods_legend(mods):
    return "+".join(dict.fromkeys(key_legend(m.strip()) for m in mods.split("|")))


class Labeler:
    def __init__(self, cfg):
        self.aliases = cfg.get("aliases", {})
        self.layer_names = [layer.get("name", str(i)) for i, layer in enumerate(cfg["keymap"]["layer"])]

    def normalize(self, action):
        """Canonical form for comparing actions: no spaces, lowercase, layer names -> numbers."""
        action = action.replace(" ", "")
        for i, name in enumerate(self.layer_names):
            action = action.replace(f"({name},", f"({i},")
        return action.lower()

    def layer(self, ref):
        return self.layer_names[int(ref)] if ref.isdigit() else ref

    def label(self, action):
        action = action.strip()
        if action.startswith("@"):
            action = self.aliases[action[1:]]
        if re.fullmatch(r"_+|trns", action, re.I):
            return {"t": "▽", "type": "trans"}
        if action.lower() == "no":
            return ""
        m = re.fullmatch(r"(\w+)\((.*)\)", action)
        if not m:
            return key_legend(action)
        fn, args = m.group(1).upper(), split_args(m.group(2))
        tap = lambda a: (lambda l: l["t"] if isinstance(l, dict) else l)(self.label(a))
        if fn == "MT":
            return {"t": tap(args[0]), "h": mods_legend(args[1])}
        if fn == "LT":
            return {"t": tap(args[1]), "h": self.layer(args[0])}
        if fn == "WM":
            if args[1].replace(" ", "").lower() in ("lshift", "rshift") and args[0].lower() in SHIFTED:
                return SHIFTED[args[0].lower()]
            return f"{mods_legend(args[1])}+{tap(args[0])}"
        if fn == "MOD":
            return mods_legend(args[0])
        if fn in ("MO", "TO", "TG", "DF", "OSL", "TT"):
            return {"t": f"{fn} {self.layer(args[0])}", "type": "held"}
        return action


def parse_kle(rows):
    """Minimal KLE parser -> {'r,c': QMK info.json key dict}."""
    keys, x, y, r, rx, ry, w = {}, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0
    for row in rows:
        for item in row:
            if isinstance(item, dict):
                r = item.get("r", r)
                if "rx" in item:
                    rx = x = item["rx"]
                if "ry" in item:
                    ry = y = item["ry"]
                x += item.get("x", 0)
                y += item.get("y", 0)
                w = item.get("w", w)
            else:
                keys[item.split("\n")[0]] = {"x": x, "y": y, "w": w, "r": r, "rx": rx, "ry": ry}
                x += w
                w = 1.0
        y += 1
        x = rx
    return keys


def main():
    cfg = tomllib.loads((ROOT / "keyboard.toml").read_text())
    vial = json.loads((ROOT / "vial.json").read_text())

    positions = re.findall(r"\(\s*(\d+)\s*,\s*(\d+)[^)]*\)", cfg["layout"]["map"])
    kle = parse_kle(vial["layouts"]["keymap"])
    layout = [kle[f"{r},{c}"] for r, c in positions]

    labeler = Labeler(cfg)
    layers, raw_layers = {}, []
    for name, layer in zip(labeler.layer_names, cfg["keymap"]["layer"]):
        tokens = re.findall(r"\w+\([^()]*(?:\([^()]*\)[^()]*)*\)|@\w+|\S+", layer["keys"])
        assert len(tokens) == len(layout), f"layer {name}: {len(tokens)} keys, expected {len(layout)}"
        raw_layers.append([labeler.normalize(t) for t in tokens])
        layers[name] = [labeler.label(t) for t in tokens]

    combos = []
    for combo in cfg.get("behavior", {}).get("combo", {}).get("combos", []):
        layer_idx = combo.get("layer", 0)
        wanted = [labeler.normalize(a) for a in combo["actions"]]
        combo_def = {
            "p": [raw_layers[layer_idx].index(a) for a in wanted],
            "k": labeler.label(combo["output"]),
        }
        if "layer" in combo:
            combo_def["l"] = [labeler.layer_names[layer_idx]]
        combos.append(combo_def)

    keymap = {
        "layout": {"qmk_info_json": "layout.json"},
        "draw_config": {"key_w": 60, "key_h": 56, "dark_mode": "auto",
                        "separate_combo_diagrams": True, "shrink_wide_legends": 6},
        "layers": layers,
        "combos": combos,
    }
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "layout.json").write_text(json.dumps({"layouts": {"LAYOUT": {"layout": layout}}}))
        Path(tmp, "keymap.yaml").write_text(json.dumps(keymap))  # JSON is valid YAML
        svg = subprocess.run(
            ["keymap", "draw", "keymap.yaml"], cwd=tmp, check=True, capture_output=True, text=True
        ).stdout
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(svg)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
