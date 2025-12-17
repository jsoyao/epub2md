from typing import Callable, Optional

Logger = Optional[Callable[[str], None]]
Progress = Optional[Callable[[int, int], None]]

def log(logger: Logger, msg: str):
    if logger:
        logger(msg)

def progress(progress_cb: Progress, i: int, total: int):
    if progress_cb:
        progress_cb(i, total)
