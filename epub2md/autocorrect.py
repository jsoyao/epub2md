import re

_CJK = r"\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af"

def fix_spaces(text: str) -> str:
    text = re.sub(fr"([{_CJK}])([A-Za-z0-9@#&\(\)\[\]\{{\}}<>\+\-_=:/\\])", r"\1 \2", text)
    text = re.sub(fr"([A-Za-z0-9!;,\.:\?\)]+)([{_CJK}])", r"\1 \2", text)
    return text

def fix_punct(text: str) -> str:
    text = re.sub(fr"([{_CJK}])([,;:\.\!\?])", r"\1 \2", text)
    return text

def apply_autofix(text: str, mode: str) -> str:
    mode = (mode or "none").lower()
    if mode == "none":
        return text
    if mode == "space":
        return fix_spaces(text)
    if mode == "space_punct":
        return fix_punct(fix_spaces(text))
    return text
