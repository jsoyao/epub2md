from bs4 import BeautifulSoup
from markdownify import markdownify as md
from .autocorrect import apply_autofix

def namespace_ids(html: str, chapter_anchor: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    id_map = {}

    for tag in soup.find_all(True):
        old = tag.get("id")
        if old:
            new = f"{chapter_anchor}--{old}"
            id_map[old] = new
            tag["id"] = new

    if not id_map:
        return str(soup)

    for a in soup.find_all("a"):
        href = a.get("href")
        if not href or href.startswith(("http://", "https://", "mailto:")):
            continue

        if href.startswith("#"):
            frag = href[1:]
            if frag in id_map:
                a["href"] = "#" + id_map[frag]
            continue

        if "#" in href:
            base, frag = href.split("#", 1)
            if frag in id_map:
                a["href"] = base + "#" + id_map[frag]

    return str(soup)

def html_to_markdown(html: str, autofix: str, chapter_anchor: str | None = None) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()

    html2 = str(soup)
    if chapter_anchor:
        html2 = namespace_ids(html2, chapter_anchor)

    text = md(html2, heading_style="ATX")
    text = text.replace("\r\n", "\n")
    text = "\n".join(line.rstrip() for line in text.splitlines())
    text = apply_autofix(text, autofix)
    return text.strip() + "\n"
