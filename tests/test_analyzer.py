from pathlib import Path

from vector_analyzer.analyzer import VectorAnalyzer

FIXTURE = Path(__file__).parent / "fixtures" / "simple.svg"


def test_analyze_returns_result():
    result = VectorAnalyzer(FIXTURE).analyze()
    assert result.width == 200.0
    assert result.height == 200.0
    assert result.total_elements > 0


def test_shape_counts():
    result = VectorAnalyzer(FIXTURE).analyze()
    assert len(result.shapes) == 3  # rect, circle, ellipse
    assert len(result.paths) == 1


def test_layer_count():
    result = VectorAnalyzer(FIXTURE).analyze()
    assert result.layer_count == 1


def test_summary_is_string():
    result = VectorAnalyzer(FIXTURE).analyze()
    summary = result.summary()
    assert "simple.svg" in summary
    assert "200" in summary
