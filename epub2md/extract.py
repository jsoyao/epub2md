from pathlib import Path
from bs4 import BeautifulSoup
from .epub_reader import read_book, iter_spine_chapters
from .utils import log, progress, Logger, Progress
from .images import export_embedded_images

def extract_epub(
    epub_path: Path,
    out_dir: Path,
    fmt: str = "txt",
    images_only: bool = False,
    logger: Logger = None,
    progress_cb: Progress = None,
):
    out_dir.mkdir(parents=True, exist_ok=True)
    log(logger, f"读取 EPUB: {epub_path}")
    book = read_book(epub_path)

    if images_only:
        images_dir = out_dir / "images"
        log(logger, "仅图片模式：导出 EPUB 内嵌图片...")
        mapping = export_embedded_images(book, images_dir=images_dir)
        log(logger, f"导出完成：{len(set(mapping.values()))} 张")
        log(logger, "完成 ✅")
        return

    chapters = iter_spine_chapters(book)
    total = len(chapters)
    log(logger, f"章节数: {total}")

    for idx, ch in enumerate(chapters, 1):
        progress(progress_cb, idx, total)
        log(logger, f"[{idx}/{total}] 提取章节: {ch.title}")

        if fmt == "html":
            out = out_dir / f"{idx:04d}.html"
            out.write_text(ch.html, encoding="utf-8")
        else:
            soup = BeautifulSoup(ch.html, "html.parser")
            text = soup.get_text("\n", strip=True)
            out = out_dir / f"{idx:04d}.txt"
            out.write_text(text + "\n", encoding="utf-8")

        log(logger, f"写入: {out}")

    log(logger, "完成 ✅")
    progress(progress_cb, total, total)
