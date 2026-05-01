import math
from lxml import etree
from vector_analyzer.shapes import analyze_rect, analyze_circle, analyze_ellipse


def _el(tag: str, attribs: dict) -> etree._Element:
    el = etree.Element(tag)
    for k, v in attribs.items():
        el.set(k, str(v))
    return el


def test_rect_area():
    el = _el("rect", {"x": 0, "y": 0, "width": 10, "height": 5})
    m = analyze_rect(el)
    assert m.area == pytest.approx(50.0)
    assert m.centroid == (5.0, 2.5)


def test_circle_area():
    el = _el("circle", {"cx": 0, "cy": 0, "r": 5})
    m = analyze_circle(el)
    assert m.area == pytest.approx(math.pi * 25, rel=1e-5)
    assert m.perimeter == pytest.approx(2 * math.pi * 5, rel=1e-5)


def test_ellipse_area():
    el = _el("ellipse", {"cx": 0, "cy": 0, "rx": 10, "ry": 5})
    m = analyze_ellipse(el)
    assert m.area == pytest.approx(math.pi * 50, rel=1e-5)


import pytest
