from dataclasses import dataclass, field
from typing import Any, List, Optional
from .toc import split_href

@dataclass
class TocNode:
    title: str
    href: str = ""
    base: str = ""
    frag: Optional[str] = None
    children: List["TocNode"] = field(default_factory=list)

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

def build_toc_tree(toc: Any) -> List[TocNode]:
    def walk(node: Any) -> List[TocNode]:
        if node is None:
            return []
        if isinstance(node, tuple) and len(node) == 2 and isinstance(node[1], (list, tuple)):
            parent, children = node
            href = _href(parent)
            base, frag = split_href(href)
            root = TocNode(title=_title(parent), href=href, base=base, frag=frag)
            for c in children:
                root.children.extend(walk(c))
            return [root]
        if isinstance(node, (list, tuple)):
            out = []
            for x in node:
                out.extend(walk(x))
            return out
        href = _href(node)
        base, frag = split_href(href)
        return [TocNode(title=_title(node), href=href, base=base, frag=frag)]
    return walk(toc)

def render_tree(nodes: List[TocNode], indent: str = "  ") -> str:
    lines: List[str] = []
    def rec(ns: List[TocNode], depth: int):
        for n in ns:
            pad = indent * depth
            ref = f" ({n.href})" if n.href else ""
            lines.append(f"{pad}- {n.title}{ref}")
            if n.children:
                rec(n.children, depth + 1)
    rec(nodes, 0)
    return "\n".join(lines)
