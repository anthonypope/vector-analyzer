"""SVG path analysis: segment counts, curve complexity, bounding box."""

from __future__ import annotations

from dataclasses import dataclass

from svgpathtools import parse_path, Path, Line, QuadraticBezier, CubicBezier, Arc


@dataclass
class PathMetrics:
    segment_count: int
    line_count: int
    quadratic_count: int
    cubic_count: int
    arc_count: int
    is_closed: bool
    approx_length: float
    bbox: tuple[float, float, float, float] | None  # xmin, xmax, ymin, ymax


def analyze_path(d: str) -> PathMetrics:
    try:
        path: Path = parse_path(d)
    except Exception:
        return PathMetrics(0, 0, 0, 0, 0, False, 0.0, None)

    lines = sum(1 for s in path if isinstance(s, Line))
    quads = sum(1 for s in path if isinstance(s, QuadraticBezier))
    cubics = sum(1 for s in path if isinstance(s, CubicBezier))
    arcs = sum(1 for s in path if isinstance(s, Arc))

    try:
        length = path.length(error=1e-3)
    except Exception:
        length = 0.0

    try:
        xmin, xmax, ymin, ymax = path.bbox()
        bbox = (xmin, xmax, ymin, ymax)
    except Exception:
        bbox = None

    return PathMetrics(
        segment_count=len(path),
        line_count=lines,
        quadratic_count=quads,
        cubic_count=cubics,
        arc_count=arcs,
        is_closed=path.isclosed() if path else False,
        approx_length=length,
        bbox=bbox,
    )
