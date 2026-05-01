"""SVG file parsing and element extraction."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from lxml import etree

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"


@dataclass
class SVGElement:
    tag: str
    attribs: dict[str, str]
    children: list["SVGElement"] = field(default_factory=list)


class SVGParser:
    """Parse an SVG file into a structured element tree."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self._tree: etree._ElementTree | None = None

    def parse(self) -> etree._Element:
        self._tree = etree.parse(self.path)
        return self._tree.getroot()

    @property
    def root(self) -> etree._Element:
        if self._tree is None:
            self.parse()
        return self._tree.getroot()

    @property
    def viewbox(self) -> tuple[float, float, float, float] | None:
        vb = self.root.get("viewBox")
        if vb is None:
            return None
        return tuple(float(v) for v in vb.split())

    @property
    def dimensions(self) -> tuple[float | None, float | None]:
        def _px(val: str | None) -> float | None:
            if val is None:
                return None
            return float(val.rstrip("px"))

        return _px(self.root.get("width")), _px(self.root.get("height"))

    def iter_elements(self, tag: str | None = None) -> list[etree._Element]:
        if tag:
            qualified = f"{{{SVG_NS}}}{tag}"
            return list(self.root.iter(qualified))
        return list(self.root.iter())
