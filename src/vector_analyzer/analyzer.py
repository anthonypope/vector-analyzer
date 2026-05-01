"""Top-level analysis orchestrator: combines parser, shapes, paths, and colors."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .colors import ColorProfile, extract_colors
from .parser import SVGParser
from .paths import PathMetrics, analyze_path
from .shapes import ShapeMetrics, analyze_circle, analyze_ellipse, analyze_rect

SVG_NS = "http://www.w3.org/2000/svg"

_SHAPE_ANALYZERS = {
    f"{{{SVG_NS}}}rect": analyze_rect,
    f"{{{SVG_NS}}}circle": analyze_circle,
    f"{{{SVG_NS}}}ellipse": analyze_ellipse,
}


@dataclass
class AnalysisResult:
    path: Path
    width: float | None
    height: float | None
    viewbox: tuple[float, float, float, float] | None
    element_counts: dict[str, int]
    shapes: list[ShapeMetrics]
    paths: list[PathMetrics]
    colors: ColorProfile
    layer_count: int

    @property
    def total_elements(self) -> int:
        return sum(self.element_counts.values())

    def summary(self) -> str:
        lines = [
            f"File: {self.path.name}",
            f"Dimensions: {self.width}×{self.height}  viewBox: {self.viewbox}",
            f"Elements: {self.total_elements}  ({dict(self.element_counts)})",
            f"Shapes: {len(self.shapes)}  Paths: {len(self.paths)}",
            f"Palette ({len(self.colors.palette)} colors): {self.colors.palette[:8]}",
            f"Layers/groups: {self.layer_count}",
        ]
        return "\n".join(lines)


class VectorAnalyzer:
    """Analyze an SVG file and return a structured AnalysisResult."""

    def __init__(self, svg_path: str | Path) -> None:
        self.svg_path = Path(svg_path)

    def analyze(self) -> AnalysisResult:
        parser = SVGParser(self.svg_path)
        root = parser.parse()

        element_counts: dict[str, int] = {}
        shapes: list[ShapeMetrics] = []
        paths: list[PathMetrics] = []

        for el in root.iter():
            tag = el.tag
            if not isinstance(tag, str):
                continue
            local = tag.split("}")[-1] if "}" in tag else tag
            element_counts[local] = element_counts.get(local, 0) + 1

            if tag in _SHAPE_ANALYZERS:
                shapes.append(_SHAPE_ANALYZERS[tag](el))

            if tag == f"{{{SVG_NS}}}path":
                d = el.get("d", "")
                if d:
                    paths.append(analyze_path(d))

        colors = extract_colors(root)
        layer_count = len(root.findall(f".//{{{SVG_NS}}}g"))

        w, h = parser.dimensions
        return AnalysisResult(
            path=self.svg_path,
            width=w,
            height=h,
            viewbox=parser.viewbox,
            element_counts=element_counts,
            shapes=shapes,
            paths=paths,
            colors=colors,
            layer_count=layer_count,
        )
