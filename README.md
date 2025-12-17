# epub2md

A practical **EPUB → Markdown** toolkit:

- Default conversion to **numbered Markdown files** (`0001.md`, `0002.md`, ...)
- Optional **merge** to a single `book.md` with **multi-level TOC** and **jump links**
- Optional **Chinese/English spacing & punctuation** autocorrection
- Images:
  - Keep remote image links, or download & localize them
  - Export embedded (EPUB) images and rewrite references automatically
- View EPUB info: metadata, spine, and **TOC tree**
- Extraction mode: no conversion, just extract useful content (text/html/images)
- Optional Web UI (Streamlit) and Desktop GUI (Qt/PySide6)

## Install

Editable install (recommended):

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -U pip
pip install -e .
```

## CLI Usage

### View info

```bash
epub2md info book.epub
epub2md info book.epub --json
```

### Convert (default: split chapters)

```bash
epub2md convert book.epub -o out/
```

Outputs:

- `out/chapters/0001.md`, `out/chapters/0002.md`, ...
- `out/images/` (embedded images exported here automatically)

### Autocorrection (CJK/English spacing)

```bash
epub2md convert book.epub -o out/ --autofix space
epub2md convert book.epub -o out/ --autofix space_punct
```

Modes:

- `none` (default)
- `space`
- `space_punct`

### Merge with multi-level TOC + jump links

```bash
epub2md convert book.epub -o out/ --merge
```

Produces `out/book.md` with:

- Multi-level TOC (from EPUB TOC)
- Stable anchors per chapter
- TOC fragment links (`file.xhtml#section`) mapped to unique anchors (avoids collisions)

### Split one XHTML into multiple chapters using TOC fragments

Many EPUBs store many chapters in one XHTML file, and TOC uses `#fragment` to point to each chapter.

```bash
epub2md convert book.epub -o out/ --split-by-toc
```

### Filter frontmatter (cover/copyright/toc)

Enabled by default. Disable to keep everything:

```bash
epub2md convert book.epub -o out/ --no-filter-frontmatter
```

### Images

Embedded images are always exported and rewritten to `out/images/`.

Remote images:

```bash
# keep remote links (default)
epub2md convert book.epub -o out/ --images keep-remote

# download remote images and rewrite to local links
epub2md convert book.epub -o out/ --images localize
```

### Extract only (no Markdown conversion)

```bash
epub2md extract book.epub -o out_extract --format txt
epub2md extract book.epub -o out_extract --format html
epub2md extract book.epub -o out_extract --images-only
```

## Web UI (Streamlit)

```bash
streamlit run ui_web/app_streamlit.py
```

Features: upload EPUB, choose options, real-time logs & progress, download ZIP.

## Desktop GUI (Qt / PySide6)

```bash
python ui_desktop/app_qt.py
```

Features: pick EPUB/output folder, progress bar, logs, open output folder.

## License

MIT (see `LICENSE`).
