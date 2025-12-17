from pathlib import Path
from .epub_reader import read_book, iter_spine_chapters
from .utils import log, progress, Logger, Progress
from .images import export_embedded_images, replace_html_img_src, localize_remote_images_in_markdown
from .merge import make_chapter_anchor, merge_chapters_with_toc
from .normalize import norm_href, norm_basename
from .chapter_planner import build_chapter_plan
from .html_to_md import html_to_markdown

def convert_epub(
    epub_path: Path,
    out_dir: Path,
    autofix: str,
    images_mode: str,
    merge: bool,
    keep_split: bool,
    split_by_toc: bool = False,
    filter_frontmatter: bool = True,
    logger: Logger = None,
    progress_cb: Progress = None,
):
    out_dir.mkdir(parents=True, exist_ok=True)
    chapters_dir = out_dir / "chapters"
    images_dir = out_dir / "images"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)

    log(logger, f"读取 EPUB: {epub_path}")
    book = read_book(epub_path)

    log(logger, "导出 EPUB 内嵌图片...")
    embedded_map = export_embedded_images(book, images_dir=images_dir)
    log(logger, f"内嵌图片导出数量: {len(set(embedded_map.values()))}")

    spine_chapters = iter_spine_chapters(book)
    log(logger, f"spine 文档数: {len(spine_chapters)}")

    log(logger, f"构建章节计划: split_by_toc={split_by_toc}, filter_frontmatter={filter_frontmatter}")
    plan, toc_entries = build_chapter_plan(
        book,
        spine_chapters,
        split_by_toc=split_by_toc,
        filter_frontmatter=filter_frontmatter,
    )
    total = len(plan)
    log(logger, f"最终章节数(展开后): {total}")

    merged_payload = []
    toc_lookup = {}

    for i, pc in enumerate(plan, 1):
        progress(progress_cb, i, total)
        log(logger, f"[{i}/{total}] 转换: {pc.title}")

        chapter_anchor = make_chapter_anchor(pc.no, pc.title)

        html = replace_html_img_src(pc.html, embedded_map)
        md_text = html_to_markdown(html, autofix=autofix, chapter_anchor=chapter_anchor)

        if images_mode == "localize":
            log(logger, f"[{i}/{total}] 本地化远程图片...")
            md_text = localize_remote_images_in_markdown(md_text, images_dir=images_dir, chapter_no=pc.no)

        if (not merge) or keep_split:
            filename = chapters_dir / f"{pc.no:04d}.md"
            filename.write_text(f"# {pc.title}\n\n{md_text}", encoding="utf-8")
            log(logger, f"写入: {filename}")

        merged_payload.append((pc.no, pc.title, md_text, chapter_anchor))

        base_norm = pc.base_norm
        toc_lookup.setdefault(base_norm, chapter_anchor)
        toc_lookup.setdefault(norm_basename(base_norm), chapter_anchor)

    if merge:
        log(logger, "合并章节生成 book.md (多级 TOC + 章节/小节跳转)...")

        base_map = {}
        for e in toc_entries:
            if not e.base:
                continue
            bnorm = norm_href(e.base)
            bname = norm_basename(e.base)
            ch_anchor = toc_lookup.get(bnorm) or toc_lookup.get(bname)
            if ch_anchor:
                base_map[e.base] = ch_anchor
                base_map[bnorm] = ch_anchor
                base_map[bname] = ch_anchor

        merged_md = merge_chapters_with_toc(
            chapters=merged_payload,
            toc_entries=toc_entries,
            href_to_chapter_anchor=base_map,
        )
        book_path = out_dir / "book.md"
        book_path.write_text(merged_md, encoding="utf-8")
        log(logger, f"写入: {book_path}")

    log(logger, "完成 ✅")
    progress(progress_cb, total, total)
