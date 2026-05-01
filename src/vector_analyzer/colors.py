"""Color extraction and analysis from SVG elements."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from lxml import etree

_HEX6 = re.compile(r"^#([0-9a-fA-F]{6})$")
_HEX3 = re.compile(r"^#([0-9a-fA-F]{3})$")
_RGB = re.compile(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)")

CSS_NAMED: dict[str, str] = {
    "black": "#000000", "white": "#ffffff", "red": "#ff0000",
    "green": "#008000", "blue": "#0000ff", "yellow": "#ffff00",
    "cyan": "#00ffff", "magenta": "#ff00ff", "gray": "#808080",
    "grey": "#808080", "orange": "#ffa500", "purple": "#800080",
    "none": "none",
}


@dataclass
class ColorProfile:
    fills: Counter
    strokes: Counter

    @property
    def unique_fills(self) -> list[str]:
        return [c for c in self.fills if c not in ("none", "inherit")]

    @property
    def unique_strokes(self) -> list[str]:
        return [c for c in self.strokes if c not in ("none", "inherit")]

    @property
    def palette(self) -> list[str]:
        return list(dict.fromkeys(self.unique_fills + self.unique_strokes))


def normalize_color(raw: str | None) -> str:
    if not raw:
        return "none"
    raw = raw.strip()
    if raw in CSS_NAMED:
        return CSS_NAMED[raw]
    if m := _HEX6.match(raw):
        return f"#{m.group(1).lower()}"
    if m := _HEX3.match(raw):
        c = m.group(1)
        return f"#{c[0]*2}{c[1]*2}{c[2]*2}".lower()
    if m := _RGB.match(raw):
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"#{r:02x}{g:02x}{b:02x}"
    return raw.lower()


def extract_colors(root: etree._Element) -> ColorProfile:
    fills: Counter = Counter()
    strokes: Counter = Counter()

    for el in root.iter():
        style = el.get("style", "")
        fill = _style_prop(style, "fill") or el.get("fill")
        stroke = _style_prop(style, "stroke") or el.get("stroke")
        if fill is not None:
            fills[normalize_color(fill)] += 1
        if stroke is not None:
            strokes[normalize_color(stroke)] += 1

    return ColorProfile(fills=fills, strokes=strokes)


def _style_prop(style: str, prop: str) -> str | None:
    for part in style.split(";"):
        if ":" in part:
            k, _, v = part.partition(":")
            if k.strip() == prop:
                return v.strip()
    return None
