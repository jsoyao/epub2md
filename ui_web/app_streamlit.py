import streamlit as st
from pathlib import Path
import tempfile
import shutil

from epub2md.info import show_info
from epub2md.convert import convert_epub
from epub2md.extract import extract_epub

st.set_page_config(page_title="EPUB → Markdown", layout="wide")
st.title("EPUB → Markdown 工具")

with st.sidebar:
    st.header("参数")
    mode = st.selectbox("模式", ["info", "convert", "extract"])
    autofix = st.selectbox("Autofix", ["none", "space", "space_punct"])
    images_mode = st.selectbox("Images", ["keep-remote", "localize"])
    merge = st.checkbox("Merge chapters into single book.md", value=False)
    keep_split = st.checkbox("Keep per-chapter files when merging", value=True)
    split_by_toc = st.checkbox("Split by TOC fragments (one XHTML → multiple chapters)", value=False)
    filter_frontmatter = st.checkbox("Filter frontmatter (cover/copyright/toc)", value=True)
    extract_fmt = st.selectbox("Extract format", ["txt", "html"])
    images_only = st.checkbox("Extract images only", value=False)

uploaded = st.file_uploader("上传 EPUB 文件", type=["epub"])

def list_files(root: Path, limit=300):
    files = []
    for p in sorted(root.rglob("*")):
        if p.is_file():
            files.append(str(p.relative_to(root)))
            if len(files) >= limit:
                files.append("... (too many files)")
                break
    return files

def run_info(epub_path: Path) -> str:
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        show_info(epub_path, as_json=False)
    return buf.getvalue()

if uploaded:
    td_obj = tempfile.TemporaryDirectory()
    td = Path(td_obj.name)

    epub_path = td / uploaded.name
    epub_path.write_bytes(uploaded.getvalue())
    out_dir = td / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("操作")
        run_btn = st.button("运行", type="primary")
        st.divider()
        st.caption("运行日志")
        log_box = st.empty()
        st.caption("进度")
        prog = st.progress(0)

    with col2:
        st.subheader("结果")
        result_box = st.empty()

    if run_btn:
        logs = []

        def logger(msg: str):
            logs.append(msg)
            log_box.code("\n".join(logs), language="text")

        def progress_cb(i: int, total: int):
            prog.progress(0 if total <= 0 else min(1.0, i / total))

        try:
            if mode == "info":
                result_box.text(run_info(epub_path))

            elif mode == "convert":
                convert_epub(
                    epub_path,
                    out_dir,
                    autofix=autofix,
                    images_mode=images_mode,
                    merge=merge,
                    keep_split=keep_split,
                    split_by_toc=split_by_toc,
                    filter_frontmatter=filter_frontmatter,
                    logger=logger,
                    progress_cb=progress_cb,
                )
                result_box.write("输出文件：")
                result_box.code("\n".join(list_files(out_dir)), language="text")

                zip_path = td / "result.zip"
                shutil.make_archive(str(zip_path).replace(".zip", ""), "zip", out_dir)
                st.download_button(
                    "下载结果 ZIP",
                    data=zip_path.read_bytes(),
                    file_name="result.zip",
                    mime="application/zip",
                )

            else:
                extract_epub(
                    epub_path,
                    out_dir,
                    fmt=extract_fmt,
                    images_only=images_only,
                    logger=logger,
                    progress_cb=progress_cb,
                )
                result_box.write("输出文件：")
                result_box.code("\n".join(list_files(out_dir)), language="text")

                zip_path = td / "result.zip"
                shutil.make_archive(str(zip_path).replace(".zip", ""), "zip", out_dir)
                st.download_button(
                    "下载结果 ZIP",
                    data=zip_path.read_bytes(),
                    file_name="result.zip",
                    mime="application/zip",
                )

            st.success("完成 ✅")
        except Exception as e:
            st.exception(e)

    st.caption("（提示：刷新页面会清空临时输出）")
else:
    st.info("请先上传一个 .epub 文件")
