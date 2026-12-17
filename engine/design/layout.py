"""Deterministic word layout for editable SVG and HTML compositions."""
from dataclasses import dataclass
import re
import unicodedata


def width(text: str, size: int) -> float:
    def factor(char):
        if unicodedata.east_asian_width(char) in ("W", "F"):
            return 1.0
        if char in "ilI.,:;!'|":
            return 0.30
        if char in "MW@%":
            return 0.90
        if char.isupper():
            return 0.70
        return 0.56
    return round(sum(factor(c) for c in text) * size, 2)


@dataclass(frozen=True)
class Word:
    text: str
    x: float
    y: float
    width: float
    accent: bool


def words(text: str, accents: list[str], size: int, max_width: int,
          x: int, baseline: int, leading: float) -> tuple[list[Word], int]:
    spans = []
    for accent in accents:
        spans.extend((m.start(), m.end()) for m in re.finditer(re.escape(accent), text))
    result = []
    cursor, y = float(x), float(baseline)
    space = size * 0.28
    for match in re.finditer(r"\S+", text):
        token = match.group()
        extent = width(token, size)
        if extent > max_width:
            raise ValueError("A word exceeds the available width")
        if cursor > x and cursor + extent > x + max_width:
            cursor, y = float(x), y + size * leading
        active = any(a < match.end() and b > match.start() for a, b in spans)
        result.append(Word(token, cursor, y, extent, active))
        cursor += extent + space
    return result, round(y)


def fit_heading(text, accents, max_width, x, baseline, max_lines=4):
    for size in range(88, 47, -4):
        try:
            items, bottom = words(text, accents, size, max_width, x, baseline, 1.13)
        except ValueError:
            continue
        if bottom <= baseline + (max_lines - 1) * size * 1.13 + 1:
            return size, items, bottom
    raise ValueError("Headline exceeds the maximum number of lines")
