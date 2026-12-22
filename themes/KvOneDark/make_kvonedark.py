#!/usr/bin/env python3
"""Build a OneDark-recolored copy of Kvantum's KvArcDark theme as KvOneDark."""
import re, sys
from pathlib import Path

SRC = Path("/usr/share/Kvantum/KvArcDark")
# output lives next to this script (~/themes/KvOneDark/kvantum);
# ~/.config/Kvantum/KvOneDark is a symlink to it
DST = Path(__file__).resolve().parent / "kvantum"

ACCENT_OLD = {"#5294e2": "#61afef", "#4693e6": "#56a2e3", "#58acff": "#73b8f1",
              "#3176bf": "#4d8fd1", "#5796e8": "#61afef"}
SELECTION = "#264569"       # list/menu selection bg (light text reads on it)
TEXT = "#abb2bf"            # OneDark fg
TEXT_BRIGHT = "#dcdfe4"     # text on selection / hover
TEXT_ON_ACCENT = "#282c34"  # dark text on bright #61afef (5.9:1)
TEXT_DIM = "#5c6370"
INPUT_BG = "#21252b"        # text fields / spin boxes, recessed
INPUT_TEXT_MARGIN = 6       # px padding inside text fields (Arc: 1)
# Arc window #383c4a -> OneDark window #282c34: shift bluish greys by this delta
DELTA = (0x38 - 0x28, 0x3c - 0x2c, 0x4a - 0x34)


def shift_grey(hexc: str) -> str:
    h = hexc.lower()
    if h in ACCENT_OLD:
        return ACCENT_OLD[h]
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    # only Arc's blue-tinted dark greys
    if b > r and max(r, g, b) - min(r, g, b) <= 0x20 and 0x10 <= max(r, g, b) <= 0x80:
        r, g, b = (max(0, v - d) for v, d in zip((r, g, b), DELTA))
        return f"#{r:02x}{g:02x}{b:02x}"
    return hexc


HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def recolor_svg(text: str) -> str:
    text = HEX.sub(lambda m: shift_grey(m.group(0)), text)
    # selections: element ids itemview-*, menuitem-*, menubaritem-* use SELECTION
    def sel(m):
        return m.group(0).replace(ACCENT_OLD["#5294e2"], SELECTION)
    text = re.sub(r'<[^<>]*\bid="(?:itemview|menuitem|menubaritem)-[^"]*"[^<>]*>', sel, text)
    # text inputs: recessed (darker than buttons) instead of Arc's lighter fill
    def field(m):
        return m.group(0).replace(shift_grey("#505666"), INPUT_BG)
    return re.sub(r'<[^<>]*\bid="lineedit-[^"]*"[^<>]*>', field, text)


GENERAL = {
    "window.color": "#282c34", "base.color": "#21252b", "alt.base.color": "#2c313a",
    "button.color": "#31353f", "light.color": "#3e4451", "mid.light.color": "#2c313a",
    "dark.color": "#181a1f", "mid.color": "#21252b",
    "highlight.color": SELECTION, "inactive.highlight.color": SELECTION,
    "text.color": TEXT, "window.text.color": TEXT, "button.text.color": TEXT,
    "disabled.text.color": TEXT_DIM, "tooltip.text.color": TEXT,
    "highlight.text.color": TEXT_BRIGHT, "link.color": "#61afef",
    "link.visited.color": "#c678dd", "progress.indicator.text.color": TEXT_ON_ACCENT,
}
# per-section option overrides
OPTIONS = {
    ("Hacks", "iconless_pushbutton"): "false",  # Arc hides push-button icons
    # keep spin_button_width=32: Kvantum sizes QML spin boxes from it (16 shrinks them),
    # and QML spin text margin (3px) / stacked +- are hardcoded in Kvantum anyway
}
ACCENT_SECTIONS = {"PanelButtonCommand", "PanelButtonTool", "HeaderSection",
                   "Progressbar", "Slider", "ToolboxTab"}
SELECT_SECTIONS = {"ItemView", "MenuItem", "MenuBarItem"}


def recolor_kvconfig(text: str) -> str:
    out, section = [], ""
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("["):
            section = s.strip("[]")
        elif "=" in s and not s.startswith("#"):
            k, v = (x.strip() for x in s.split("=", 1))
            if (section, k) in OPTIONS:
                line = f"{k}={OPTIONS[(section, k)]}"
            elif section == "GeneralColors" and k in GENERAL:
                line = f"{k}={GENERAL[k]}"
            elif section == "LineEdit" and k in ("text.margin.left", "text.margin.right"):
                line = f"{k}={INPUT_TEXT_MARGIN}"
            elif k.startswith("text.") and k.endswith(".color"):
                if k in ("text.press.color", "text.toggle.color") and section in ACCENT_SECTIONS:
                    v = TEXT_ON_ACCENT
                elif k in ("text.press.color", "text.toggle.color", "text.focus.color") and section in SELECT_SECTIONS:
                    v = TEXT_BRIGHT
                elif v.lower() in ("white", "#ffffff") or v.lower().startswith("#ffffff"):
                    v = TEXT_BRIGHT if k == "text.focus.color" else TEXT
                else:
                    v = HEX.sub(lambda m: shift_grey(m.group(0)), v)
                line = f"{k}={v}"
            else:
                line = HEX.sub(lambda m: shift_grey(m.group(0)), line)
        out.append(line)
    return "\n".join(out) + "\n"


def main():
    DST.mkdir(parents=True, exist_ok=True)
    (DST / "KvOneDark.svg").write_text(recolor_svg((SRC / "KvArcDark.svg").read_text()))
    (DST / "KvOneDark.kvconfig").write_text(recolor_kvconfig((SRC / "KvArcDark.kvconfig").read_text()))
    print("wrote", DST)


if __name__ == "__main__":
    sys.exit(main())
