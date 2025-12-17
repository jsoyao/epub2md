import re
from typing import Dict, List, Tuple
from .toc import TocEntry
from .normalize import norm_href, norm_basename

def slugify(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"[^a-z0-9\-\u4e00-\u9fff]+", "", s)
    return s[:60] if s else "chapter"

def make_chapter_anchor(ch_no: int, title: str) -> str:
    return f"ch-{ch_no:04d}-{slugify(title)}"

def make_fragment_anchor(chapter_anchor: str, frag: str) -> str:
    return f"{chapter_anchor}--{frag}"

def merge_chapters_with_toc(
    chapters: List[Tuple[int, str, str, str]],
    toc_entries: List[TocEntry],
    href_to_chapter_anchor: Dict[str, str],
) -> str:
    toc_lines = ["# Table of Contents\n\n"]

    for e in toc_entries:
        indent = "  " * max(0, e.level - 1)
        ch_anchor = (
            href_to_chapter_anchor.get(e.base)
            or href_to_chapter_anchor.get(norm_href(e.base))
            or href_to_chapter_anchor.get(norm_basename(e.base))
        )
        if not ch_anchor:
            continue

        target = make_fragment_anchor(ch_anchor, e.frag) if e.frag else ch_anchor
        toc_lines.append(f"{indent}- [{e.title}](#{target})\n")

    body = []
    for no, title, md_text, ch_anchor in chapters:
        body.append(f"\n<a id=\"{ch_anchor}\"></a>\n\n# {title}\n\n{md_text}\n")

    return "".join(toc_lines) + "\n" + "".join(body).strip() + "\n"
