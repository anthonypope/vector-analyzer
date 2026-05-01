# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`vector-analyzer` — a Python library and CLI for analyzing SVG/vector drawings. It extracts geometric, color, and structural properties from SVG files.

## Commands

```bash
# Install in editable mode with dev deps
pip install -e ".[dev]"

# Run all tests
pytest

# Run a single test file
pytest tests/test_analyzer.py

# Run a single test by name
pytest tests/test_shapes.py::test_rect_area

# Lint and format
ruff check src tests
ruff format src tests

# CLI usage
vector-analyzer analyze path/to/file.svg
vector-analyzer analyze path/to/file.svg --json
vector-analyzer batch *.svg
```

## Architecture

The pipeline flows: **Parser → domain analyzers → VectorAnalyzer (orchestrator) → AnalysisResult**

```
src/vector_analyzer/
  parser.py     # SVGParser: wraps lxml, exposes root, viewbox, dimensions, iter_elements()
  shapes.py     # Per-tag analyzers (rect/circle/ellipse) → ShapeMetrics via Shapely
  paths.py      # analyze_path(d) → PathMetrics using svgpathtools (segment types, length, bbox)
  colors.py     # extract_colors(root) → ColorProfile with fill/stroke Counters; normalize_color()
  analyzer.py   # VectorAnalyzer.analyze() wires all modules → AnalysisResult dataclass
  cli.py        # Click CLI: `analyze` (single file) and `batch` (multi-file table) subcommands
```

`VectorAnalyzer.analyze()` is the single entry point — it calls `SVGParser`, iterates all elements dispatching to `_SHAPE_ANALYZERS` for primitive shapes and `analyze_path` for `<path>` elements, then calls `extract_colors` on the root.

`AnalysisResult` is a plain dataclass. `summary()` returns a human-readable string; `dataclasses.asdict()` is used for JSON output in the CLI.

## Key conventions

- All SVG namespace handling uses the constant `SVG_NS = "http://www.w3.org/2000/svg"`.
- Shape analyzers each take a raw `lxml.etree._Element` and return a `*Metrics` dataclass — keep them pure functions, no side effects.
- Colors are always normalized to lowercase 6-digit hex (`#rrggbb`) or `"none"` before counting.
- `svgpathtools.parse_path` can raise on malformed `d` attributes; `analyze_path` absorbs exceptions and returns zeroed metrics.
- Test fixtures live in `tests/fixtures/`; `simple.svg` is the canonical multi-element fixture used across all test modules.
