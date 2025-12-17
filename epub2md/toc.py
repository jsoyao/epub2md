from dataclasses import dataclass
from typing import Any, List, Optional, Tuple

@dataclass
class TocEntry:
    title: str
    href: str
    level: int
    base: str
    frag: Optional[str]

def split_href(href: str) -> Tuple[str, Optional[str]]:
    href = (href or "").strip()
    if not href:
        return "", None
    base = href.split("#", 1)[0]
    frag = href.split("#", 1)[1] if "#" in href else None
    base = base.split("?", 1)[0]
    return base, frag

def _title(obj: Any) -> str:
    t = getattr(obj, "title", None)
    if t:
        return str(t).strip()
    gn = getattr(obj, "get_name", None)
    if callable(gn):
        return str(gn()).strip()
    return str(obj).strip()

def _href(obj: Any) -> str:
    h = getattr(obj, "href", None)
    if h:
        return str(h).strip()
    return ""

def flatten_toc(toc: Any, level: int = 1) -> List[TocEntry]:
    out: List[TocEntry] = []

    def walk(node: Any, lvl: int):
        if node is None:
            return
        if isinstance(node, tuple) and len(node) == 2 and isinstance(node[1], (list, tuple)):
            parent, children = node
            href = _href(parent)
            base, frag = split_href(href)
            title = _title(parent)
            if title:
                out.append(TocEntry(title=title, href=href, level=lvl, base=base, frag=frag))
            for c in children:
                walk(c, lvl + 1)
            return
        if isinstance(node, (list, tuple)):
            for x in node:
                walk(x, lvl)
            return
        href = _href(node)
        base, frag = split_href(href)
        title = _title(node)
        if title:
            out.append(TocEntry(title=title, href=href, level=lvl, base=base, frag=frag))

    walk(toc, level)
    return [e for e in out if e.title]
