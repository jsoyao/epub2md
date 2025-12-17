from ebooklib import epub
from typing import List
from bs4 import BeautifulSoup

class Chapter:
    def __init__(self, id_: str, file_name: str, title: str, html: str):
        self.id = id_
        self.file_name = file_name
        self.title = title
        self.html = html

def read_book(epub_path):
    return epub.read_epub(str(epub_path))

def _guess_title_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    h = soup.find(["h1", "h2"])
    if h and h.get_text(strip=True):
        return h.get_text(strip=True)
    t = soup.find("title")
    return (t.get_text(strip=True) if t else "").strip()

def iter_spine_chapters(book) -> List[Chapter]:
    idrefs = [x[0] if isinstance(x, tuple) else x for x in book.spine if x != "nav"]
    chapters: List[Chapter] = []
    for idref in idrefs:
        item = book.get_item_with_id(idref)
        if not item:
            continue
        if item.get_type() != 9:  # ITEM_DOCUMENT
            continue
        html = item.get_content().decode("utf-8", errors="ignore")
        file_name = item.get_name()
        title = _guess_title_from_html(html) or file_name
        chapters.append(Chapter(idref, file_name, title, html))
    return chapters
