import os
import re
import hashlib
import requests
from pathlib import Path
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from ebooklib import ITEM_IMAGE

IMG_MD = re.compile(r"!\[(.*?)\]\((.*?)\)")

def is_remote(url: str) -> bool:
    return url.startswith("http://") or url.startswith("https://")

def _safe_ext(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext and len(ext) <= 6:
        return ext
    return ".img"

def _hash_bytes(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()[:12]

def download_image(url: str, out_path: Path, timeout=30):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, timeout=timeout, stream=True)
    r.raise_for_status()
    with open(out_path, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 64):
            if chunk:
                f.write(chunk)

def export_embedded_images(book, images_dir: Path):
    images_dir.mkdir(parents=True, exist_ok=True)
    mapping = {}
    used = set()

    for item in book.get_items_of_type(ITEM_IMAGE):
        file_name = getattr(item, "file_name", None) or item.get_name()
        content = item.get_content()

        base = os.path.basename(file_name)
        ext = _safe_ext(base)
        stem = os.path.splitext(base)[0]
        uniq = f"{stem}_{_hash_bytes(content)}{ext}"
        if uniq in used:
            uniq = f"{stem}_{_hash_bytes(content)}_{len(used)}{ext}"
        used.add(uniq)

        out_path = images_dir / uniq
        out_path.write_bytes(content)
        rel = f"images/{uniq}"

        mapping[file_name] = rel
        mapping[base] = rel
        mapping["./" + file_name] = rel
        mapping["../" + file_name] = rel
        mapping["./" + base] = rel
        mapping["../" + base] = rel

    return mapping

def replace_html_img_src(html: str, src_mapping: dict[str, str]) -> str:
    if not src_mapping:
        return html
    soup = BeautifulSoup(html, "html.parser")
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src or is_remote(src) or src.startswith("data:"):
            continue

        if src in src_mapping:
            img["src"] = src_mapping[src]
            continue

        clean = src.split("#", 1)[0].split("?", 1)[0]
        if clean in src_mapping:
            img["src"] = src_mapping[clean]
            continue

        base = os.path.basename(clean)
        if base in src_mapping:
            img["src"] = src_mapping[base]
            continue

    return str(soup)

def localize_remote_images_in_markdown(md_text: str, images_dir: Path, chapter_no: int) -> str:
    counter = 0

    def safe_ext_from_url(url: str) -> str:
        path = urlparse(url).path
        ext = os.path.splitext(path)[1].lower()
        return ext if ext and len(ext) <= 6 else ".img"

    def repl(m):
        nonlocal counter
        alt, url = m.group(1), m.group(2)
        if not is_remote(url):
            return m.group(0)

        counter += 1
        ext = safe_ext_from_url(url)
        filename = f"{chapter_no:04d}_{counter:02d}{ext}"
        out_path = images_dir / filename
        try:
            download_image(url, out_path)
            return f"![{alt}](images/{filename})"
        except Exception:
            return m.group(0)

    images_dir.mkdir(parents=True, exist_ok=True)
    return IMG_MD.sub(repl, md_text)
