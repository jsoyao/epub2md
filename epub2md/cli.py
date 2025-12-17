import typer
from pathlib import Path
from .info import show_info
from .convert import convert_epub
from .extract import extract_epub

app = typer.Typer(add_completion=False)

@app.command()
def info(epub: Path, json: bool = typer.Option(False, "--json")):
    "View EPUB metadata / structure / chapters."
    show_info(epub, as_json=json)

@app.command()
def convert(
    epub: Path,
    out: Path = typer.Option(Path("out"), "-o", "--out"),
    autofix: str = typer.Option("none", "--autofix", help="none|space|space_punct"),
    images: str = typer.Option("keep-remote", "--images", help="keep-remote|localize"),
    merge: bool = typer.Option(False, "--merge", help="Merge all chapters into one Markdown with TOC anchors."),
    keep_split: bool = typer.Option(True, "--keep-split/--no-keep-split", help="Keep per-chapter markdown files when merging."),
    split_by_toc: bool = typer.Option(False, "--split-by-toc", help="Split one XHTML into multiple chapters using TOC fragments."),
    filter_frontmatter: bool = typer.Option(True, "--filter-frontmatter/--no-filter-frontmatter", help="Filter cover/copyright/toc/frontmatter-like sections."),
):
    convert_epub(
        epub,
        out,
        autofix=autofix,
        images_mode=images,
        merge=merge,
        keep_split=keep_split,
        split_by_toc=split_by_toc,
        filter_frontmatter=filter_frontmatter,
    )

@app.command()
def extract(
    epub: Path,
    out: Path = typer.Option(Path("out"), "-o", "--out"),
    format: str = typer.Option("txt", "--format", help="txt|html"),
    images_only: bool = typer.Option(False, "--images-only"),
):
    extract_epub(epub, out, fmt=format, images_only=images_only)

def main():
    app()

if __name__ == "__main__":
    main()
