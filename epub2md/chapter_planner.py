from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import re
from bs4 import BeautifulSoup
from .toc import TocEntry, flatten_toc
from .normalize import norm_href

@dataclass
class PlannedChapter:
    no: int
    title: str
    file_name: str
    base_norm: str
    frag: Optional[str]
    html: str
    is_frontmatter: bool

_FRONTMATTER_RE = re.compile(
    r"(cover|title page|copyright|contents|table of contents|toc|preface|"
    r"acknowledg|about the author|colophon|front matter|publisher|"
    r"版权|目录|封面|序|前言|扉页|内容简介|出版|鸣谢|作者简介)",
    re.IGNORECASE,
)

def looks_like_frontmatter(title: str, text_sample: str) -> bool:
    hay = ((title or "") + "\n" + (text_sample or ""))[:2000]
    return bool(_FRONTMATTER_RE.search(hay))

def best_title(toc_title: Optional[str], html: str, fallback: str) -> str:
    if toc_title and toc_title.strip():
        return toc_title.strip()

    soup = BeautifulSoup(html, "html.parser")
    for tag in ["h1", "h2"]:
        h = soup.find(tag)
        if h and h.get_text(strip=True):
            return h.get_text(strip=True)

    t = soup.find("title")
    if t and t.get_text(strip=True):
        return t.get_text(strip=True)

    return fallback

def extract_text_sample(html: str, limit_chars: int = 800) -> str:
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text("\n", strip=True)[:limit_chars]

def split_html_by_fragments(full_html: str, frag_ids_in_order: List[str]) -> List[Tuple[str, str]]:
    soup = BeautifulSoup(full_html, "html.parser")

    starts = []
    for fid in frag_ids_in_order:
        node = soup.find(id=fid)
        if node:
            starts.append((fid, node))

    if len(starts) <= 1:
        return []

    def key(item):
        return getattr(item[1], "sourceline", 10**9)
    starts.sort(key=key)

    pieces: List[Tuple[str, str]] = []
    for i, (fid, node) in enumerate(starts):
        next_node = starts[i + 1][1] if i + 1 < len(starts) else None

        seg_nodes = [node]
        cur = node
        while True:
            cur = cur.find_next_sibling()
            if cur is None or cur == next_node:
                break
            seg_nodes.append(cur)

        seg = BeautifulSoup("<html><body></body></html>", "html.parser")
        for n in seg_nodes:
            seg.body.append(n)

        pieces.append((fid, str(seg)))

    return pieces

def build_toc_index(book) -> Tuple[List[TocEntry], Dict[str, List[TocEntry]]]:
    toc_entries = flatten_toc(book.toc, level=1)
    by_base: Dict[str, List[TocEntry]] = {}
    for e in toc_entries:
        base_norm = norm_href(e.base)
        if base_norm:
            by_base.setdefault(base_norm, []).append(e)
    return toc_entries, by_base

def build_chapter_plan(book, spine_chapters, split_by_toc: bool, filter_frontmatter: bool):
    toc_entries, toc_by_base = build_toc_index(book)

    plan: List[PlannedChapter] = []
    cur_no = 0

    for ch in spine_chapters:
        base_norm = norm_href(ch.file_name)
        entries = toc_by_base.get(base_norm, [])

        frag_entries = [e for e in entries if e.frag]
        frag_ids = [e.frag for e in frag_entries if e.frag]

        if split_by_toc and len(frag_ids) >= 2:
            pieces = split_html_by_fragments(ch.html, frag_ids)
            if pieces:
                frag_to_title = {e.frag: e.title for e in frag_entries if e.frag and e.title}
                for fid, piece_html in pieces:
                    cur_no += 1
                    title = best_title(frag_to_title.get(fid), piece_html, fallback=ch.title)
                    sample = extract_text_sample(piece_html)
                    is_fm = looks_like_frontmatter(title, sample)
                    if filter_frontmatter and is_fm:
                        continue
                    plan.append(PlannedChapter(cur_no, title, ch.file_name, base_norm, fid, piece_html, is_fm))
                continue

        toc_title = None
        for e in entries:
            if e.level == 1 and e.title:
                toc_title = e.title
                break
        title = best_title(toc_title, ch.html, fallback=ch.title)
        sample = extract_text_sample(ch.html)
        is_fm = looks_like_frontmatter(title, sample)
        if filter_frontmatter and is_fm:
            continue

        cur_no += 1
        plan.append(PlannedChapter(cur_no, title, ch.file_name, base_norm, None, ch.html, is_fm))

    return plan, toc_entries
