"""Geometric shape analysis: area, perimeter, bounding box, complexity."""

from __future__ import annotations

import math
from dataclasses import dataclass

from lxml import etree
from shapely.geometry import Polygon, box

SVG_NS = "http://www.w3.org/2000/svg"


@dataclass
class ShapeMetrics:
    tag: str
    area: float | None
    perimeter: float | None
    bbox: tuple[float, float, float, float] | None  # minx, miny, maxx, maxy
    centroid: tuple[float, float] | None


def analyze_rect(el: etree._Element) -> ShapeMetrics:
    x = float(el.get("x", 0))
    y = float(el.get("y", 0))
    w = float(el.get("width", 0))
    h = float(el.get("height", 0))
    rx = float(el.get("rx", 0))
    ry = float(el.get("ry", rx))
    geom = box(x, y, x + w, y + h) if not rx else Polygon(
        _rounded_rect_coords(x, y, w, h, rx, ry)
    )
    return ShapeMetrics(
        tag="rect",
        area=geom.area,
        perimeter=geom.length,
        bbox=(x, y, x + w, y + h),
        centroid=(x + w / 2, y + h / 2),
    )


def analyze_circle(el: etree._Element) -> ShapeMetrics:
    cx = float(el.get("cx", 0))
    cy = float(el.get("cy", 0))
    r = float(el.get("r", 0))
    return ShapeMetrics(
        tag="circle",
        area=math.pi * r**2,
        perimeter=2 * math.pi * r,
        bbox=(cx - r, cy - r, cx + r, cy + r),
        centroid=(cx, cy),
    )


def analyze_ellipse(el: etree._Element) -> ShapeMetrics:
    cx = float(el.get("cx", 0))
    cy = float(el.get("cy", 0))
    rx = float(el.get("rx", 0))
    ry = float(el.get("ry", 0))
    # Ramanujan approximation for ellipse perimeter
    h = ((rx - ry) / (rx + ry)) ** 2
    perimeter = math.pi * (rx + ry) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))
    return ShapeMetrics(
        tag="ellipse",
        area=math.pi * rx * ry,
        perimeter=perimeter,
        bbox=(cx - rx, cy - ry, cx + rx, cy + ry),
        centroid=(cx, cy),
    )


def _rounded_rect_coords(
    x: float, y: float, w: float, h: float, rx: float, ry: float, steps: int = 8
) -> list[tuple[float, float]]:
    """Approximate a rounded rectangle as a polygon."""
    pts: list[tuple[float, float]] = []
    corners = [
        (x + rx, y + ry, math.pi, 3 * math.pi / 2),
        (x + w - rx, y + ry, 3 * math.pi / 2, 2 * math.pi),
        (x + w - rx, y + h - ry, 0, math.pi / 2),
        (x + rx, y + h - ry, math.pi / 2, math.pi),
    ]
    for cx, cy, start, end in corners:
        for i in range(steps + 1):
            angle = start + (end - start) * i / steps
            pts.append((cx + rx * math.cos(angle), cy + ry * math.sin(angle)))
    return pts
