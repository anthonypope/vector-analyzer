"""Command-line interface for vector-analyzer."""

from pathlib import Path

import click

from .analyzer import VectorAnalyzer


@click.group()
def main() -> None:
    pass


@main.command()
@click.argument("svg_file", type=click.Path(exists=True, path_type=Path))
@click.option("--json", "as_json", is_flag=True, help="Output as JSON")
def analyze(svg_file: Path, as_json: bool) -> None:
    """Analyze an SVG file and print a summary."""
    result = VectorAnalyzer(svg_file).analyze()

    if as_json:
        import json, dataclasses
        click.echo(json.dumps(dataclasses.asdict(result), default=str, indent=2))
    else:
        click.echo(result.summary())


@main.command()
@click.argument("svg_files", nargs=-1, type=click.Path(exists=True, path_type=Path))
def batch(svg_files: tuple[Path, ...]) -> None:
    """Analyze multiple SVG files and print a comparison table."""
    rows = []
    for f in svg_files:
        r = VectorAnalyzer(f).analyze()
        rows.append((f.name, r.total_elements, len(r.paths), len(r.colors.palette)))

    click.echo(f"{'File':<30} {'Elements':>10} {'Paths':>8} {'Colors':>8}")
    click.echo("-" * 60)
    for name, elems, paths, colors in rows:
        click.echo(f"{name:<30} {elems:>10} {paths:>8} {colors:>8}")
