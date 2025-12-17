import json
from .epub_reader import read_book, iter_spine_chapters
from .toc_tree import build_toc_tree, render_tree

def show_info(epub_path, as_json: bool = False):
    book = read_book(epub_path)

    meta = {
        "title": book.get_metadata("DC", "title"),
        "creator": book.get_metadata("DC", "creator"),
        "language": book.get_metadata("DC", "language"),
        "identifier": book.get_metadata("DC", "identifier"),
        "spine": [x[0] if isinstance(x, tuple) else x for x in book.spine],
    }

    chapters = iter_spine_chapters(book)
    meta["chapters"] = [{"id": c.id, "file_name": c.file_name, "title": c.title} for c in chapters]

    toc_tree = build_toc_tree(book.toc)

    def node_to_dict(n):
        return {
            "title": n.title,
            "href": n.href,
            "base": n.base,
            "frag": n.frag,
            "children": [node_to_dict(c) for c in n.children],
        }

    meta["toc_tree"] = [node_to_dict(n) for n in toc_tree]

    if as_json:
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        return

    print("Title:", meta["title"])
    print("Creator:", meta["creator"])
    print("Language:", meta["language"])
    print("Identifier:", meta["identifier"])

    print("\nSpine:")
    for i, x in enumerate(meta["spine"], 1):
        print(f"  {i:02d}. {x}")

    print("\nChapters (spine documents):")
    for i, c in enumerate(meta["chapters"], 1):
        print(f"  {i:04d}  {c['title']}  ({c['file_name']})")

    print("\nTOC (tree):")
    print(render_tree(toc_tree))
