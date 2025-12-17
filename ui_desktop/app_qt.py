import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QFileDialog, QComboBox, QCheckBox, QTextEdit, QMessageBox,
    QProgressBar
)
from PySide6.QtGui import QDesktopServices
from PySide6.QtCore import QUrl

from epub2md.convert import convert_epub
from epub2md.extract import extract_epub
from epub2md.info import show_info

class App(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EPUB → Markdown 工具")
        self.resize(980, 650)

        self.epub_path: Path | None = None
        self.out_dir: Path | None = None

        layout = QVBoxLayout()

        file_row = QHBoxLayout()
        self.file_label = QLabel("未选择 EPUB")
        btn_pick = QPushButton("选择 EPUB")
        btn_pick.clicked.connect(self.pick_epub)
        file_row.addWidget(self.file_label, 1)
        file_row.addWidget(btn_pick)
        layout.addLayout(file_row)

        opt_row = QHBoxLayout()
        self.mode = QComboBox()
        self.mode.addItems(["info", "convert", "extract"])

        self.autofix = QComboBox()
        self.autofix.addItems(["none", "space", "space_punct"])

        self.images_mode = QComboBox()
        self.images_mode.addItems(["keep-remote", "localize"])

        self.merge = QCheckBox("Merge → book.md")
        self.keep_split = QCheckBox("Keep split md")
        self.keep_split.setChecked(True)

        self.split_by_toc = QCheckBox("Split by TOC fragments")
        self.filter_frontmatter = QCheckBox("Filter frontmatter")
        self.filter_frontmatter.setChecked(True)

        self.extract_fmt = QComboBox()
        self.extract_fmt.addItems(["txt", "html"])

        self.images_only = QCheckBox("Extract images only")

        opt_row.addWidget(QLabel("Mode:"))
        opt_row.addWidget(self.mode)
        opt_row.addWidget(QLabel("Autofix:"))
        opt_row.addWidget(self.autofix)
        opt_row.addWidget(QLabel("Images:"))
        opt_row.addWidget(self.images_mode)
        opt_row.addWidget(self.merge)
        opt_row.addWidget(self.keep_split)
        opt_row.addWidget(self.split_by_toc)
        opt_row.addWidget(self.filter_frontmatter)
        opt_row.addWidget(QLabel("Extract fmt:"))
        opt_row.addWidget(self.extract_fmt)
        opt_row.addWidget(self.images_only)
        layout.addLayout(opt_row)

        btn_row = QHBoxLayout()
        btn_out = QPushButton("选择输出目录")
        btn_out.clicked.connect(self.pick_out_dir)

        btn_open = QPushButton("打开输出目录")
        btn_open.clicked.connect(self.open_out_dir)

        btn_run = QPushButton("运行")
        btn_run.clicked.connect(self.run)

        btn_row.addWidget(btn_out)
        btn_row.addWidget(btn_open)
        btn_row.addWidget(btn_run)
        layout.addLayout(btn_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log, 1)

        self.setLayout(layout)

    def pick_epub(self):
        path, _ = QFileDialog.getOpenFileName(self, "选择 EPUB", "", "EPUB (*.epub)")
        if path:
            self.epub_path = Path(path)
            self.file_label.setText(str(self.epub_path))

    def pick_out_dir(self):
        path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if path:
            self.out_dir = Path(path)
            self.log.append(f"输出目录：{self.out_dir}")

    def open_out_dir(self):
        if not self.out_dir:
            QMessageBox.information(self, "提示", "尚未选择输出目录")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.out_dir)))

    def run(self):
        if not self.epub_path or not self.epub_path.exists():
            QMessageBox.warning(self, "提示", "请先选择 EPUB 文件")
            return
        if not self.out_dir:
            QMessageBox.warning(self, "提示", "请先选择输出目录")
            return

        mode = self.mode.currentText()
        autofix = self.autofix.currentText()
        images_mode = self.images_mode.currentText()
        merge = self.merge.isChecked()
        keep_split = self.keep_split.isChecked()
        split_by_toc = self.split_by_toc.isChecked()
        filter_frontmatter = self.filter_frontmatter.isChecked()
        extract_fmt = self.extract_fmt.currentText()
        images_only = self.images_only.isChecked()

        self.progress.setValue(0)
        self.log.append(f"开始：mode={mode}")

        def logger(msg: str):
            self.log.append(msg)
            QApplication.processEvents()

        def progress_cb(i: int, total: int):
            v = 0 if total <= 0 else int(min(100, (i / total) * 100))
            self.progress.setValue(v)
            QApplication.processEvents()

        try:
            if mode == "info":
                import io, contextlib
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    show_info(self.epub_path, as_json=False)
                self.log.append(buf.getvalue())
                self.progress.setValue(100)

            elif mode == "convert":
                convert_epub(
                    self.epub_path,
                    self.out_dir,
                    autofix=autofix,
                    images_mode=images_mode,
                    merge=merge,
                    keep_split=keep_split,
                    split_by_toc=split_by_toc,
                    filter_frontmatter=filter_frontmatter,
                    logger=logger,
                    progress_cb=progress_cb,
                )
                self.progress.setValue(100)

            elif mode == "extract":
                extract_epub(
                    self.epub_path,
                    self.out_dir,
                    fmt=extract_fmt,
                    images_only=images_only,
                    logger=logger,
                    progress_cb=progress_cb,
                )
                self.progress.setValue(100)

            self.log.append("完成 ✅")

        except Exception as e:
            self.log.append(f"错误：{e}")
            QMessageBox.critical(self, "错误", str(e))

def main():
    app = QApplication(sys.argv)
    w = App()
    w.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
