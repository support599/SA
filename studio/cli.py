"""CLI entrypoint: `studio transcribe|pack|render`."""

from __future__ import annotations

from pathlib import Path

import typer

from studio.edl import EDL
from studio.pack import pack, write_packed
from studio.render import render as render_edl
from studio.transcribe import transcribe as transcribe_source

app = typer.Typer()


@app.command()
def transcribe(source: Path, model: str = "small", force: bool = False) -> None:
    words = transcribe_source(source, model_size=model, force=force)
    typer.echo(f"{len(words)} words -> {source.with_suffix(source.suffix + '.words.json')}")


@app.command()
def pack_cmd(source: Path, out: Path = Path("edit/takes_packed.md")) -> None:
    from studio.transcribe import cache_path, load

    words = load(cache_path(source))
    phrases = pack(words)
    write_packed(phrases, out, source_label=source.name)
    typer.echo(f"{len(phrases)} phrases -> {out}")


@app.command()
def render_cmd(edl_path: Path, out: Path = Path("edit/final.mp4")) -> None:
    edl = EDL.load(edl_path)
    render_edl(edl, out)
    typer.echo(f"rendered -> {out}")


if __name__ == "__main__":
    app()
