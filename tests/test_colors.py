from vector_analyzer.colors import normalize_color, extract_colors
from vector_analyzer.parser import SVGParser
from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "simple.svg"


def test_normalize_hex6():
    assert normalize_color("#FF0000") == "#ff0000"


def test_normalize_hex3():
    assert normalize_color("#F0F") == "#ff00ff"


def test_normalize_rgb():
    assert normalize_color("rgb(255, 165, 0)") == "#ffa500"


def test_normalize_named():
    assert normalize_color("red") == "#ff0000"
    assert normalize_color("none") == "none"


def test_extract_colors():
    root = SVGParser(FIXTURE).root
    profile = extract_colors(root)
    assert "#ff0000" in profile.fills
    assert "#0000ff" in profile.fills
    assert len(profile.palette) >= 3
