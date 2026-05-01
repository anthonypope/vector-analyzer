from pathlib import Path

import pytest

from vector_analyzer.parser import SVGParser

FIXTURE = Path(__file__).parent / "fixtures" / "simple.svg"


def test_dimensions():
    p = SVGParser(FIXTURE)
    w, h = p.dimensions
    assert w == 200.0
    assert h == 200.0


def test_viewbox():
    p = SVGParser(FIXTURE)
    assert p.viewbox == (0.0, 0.0, 200.0, 200.0)


def test_iter_elements_by_tag():
    p = SVGParser(FIXTURE)
    rects = p.iter_elements("rect")
    assert len(rects) == 1
    circles = p.iter_elements("circle")
    assert len(circles) == 1
