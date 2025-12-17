from pathlib import PurePosixPath
from urllib.parse import unquote

def norm_href(href: str) -> str:
    if not href:
        return ""
    href = href.strip()
    href = href.split("#", 1)[0].split("?", 1)[0]
    href = unquote(href)

    p = PurePosixPath(href)
    parts = []
    for part in p.parts:
        if part in ("", "."):
            continue
        if part == "..":
            if parts:
                parts.pop()
            continue
        parts.append(part)
    return "/".join(parts)

def norm_basename(href: str) -> str:
    h = norm_href(href)
    return h.split("/")[-1] if h else ""
