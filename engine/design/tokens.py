"""Shared editorial design tokens. Colors are checked for readable contrast."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    background: str
    foreground: str
    muted: str
    accent: str
    line: str


LIGHT = Theme("#F3EFE6", "#191916", "#484740", "#A53A21", "#C3BBAA")
DARK = Theme("#191916", "#F3EFE6", "#C8C1B2", "#FF9C70", "#57534B")
WIDTH = 1080
MARGIN = 96


def contrast(a: str, b: str) -> float:
    def luminance(color):
        rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
        return sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)
