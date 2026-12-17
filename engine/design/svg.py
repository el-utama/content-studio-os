"""Render a scene as self-contained vector geometry."""
from html import escape
from .illustrations import illustration
from .layout import fit_heading, words
from .tokens import DARK, LIGHT, MARGIN, WIDTH


def label(text, x, y, size, color, weight=500):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}">{escape(str(text))}</text>')


def scene_svg(scene: dict, index: int, count: int, video=False) -> str:
    height = 1920 if video else 1350
    theme = DARK if index % 4 == 3 else LIGHT
    x, available = MARGIN, WIDTH - 2 * MARGIN
    from .layout import width
    if width(scene["role"].upper(), 25) > available:
        raise ValueError(f"{scene['id']}: role exceeds safe width")
    top = 300 if video else 220
    size, heading, bottom = fit_heading(scene["headline"], scene["accents"],
                                         available, x, top)
    body, body_bottom = words(scene["body"], [], 42, available, x, bottom + 100, 1.30)
    if body_bottom > height - 250:
        raise ValueError(f"{scene['id']}: body exceeds safe area")
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
        f'width="{WIDTH}" height="{height}" role="img" font-family="Arial, sans-serif">',
        f'<rect width="{WIDTH}" height="{height}" fill="{theme.background}"/>',
        f'<path d="M{x} 118 H{WIDTH-x}" stroke="{theme.line}" stroke-width="2"/>',
        label("CONTENT STUDIO", x, 94, 25, theme.muted, 600),
        label(f"{index + 1:02} / {count:02}", WIDTH - x - 105, 94, 25, theme.muted),
    ]
    for n, word in enumerate(heading):
        color = theme.accent if word.accent else theme.foreground
        parts.append(f'<g id="word-{index}-{n}" class="headline-word">'
                     f'<text x="{word.x:.2f}" y="{word.y:.2f}" font-size="{size}" '
                     f'font-weight="700" fill="{color}" textLength="{word.width}" '
                     f'lengthAdjust="spacingAndGlyphs">{escape(word.text)}</text></g>')
    parts.append(f'<g id="body-{index}" class="scene-body">')
    for word in body:
        parts.append(f'<text x="{word.x:.2f}" y="{word.y:.2f}" font-size="42" '
                     f'font-weight="500" fill="{theme.muted}" textLength="{word.width}" '
                     f'lengthAdjust="spacingAndGlyphs">{escape(word.text)}</text>')
    art_top = max(round(body_bottom) + 65, 780 if video else 575)
    art_bottom = height - 200
    if art_bottom - art_top < 180:
        raise ValueError(f"{scene['id']}: insufficient space for illustration")
    parts.append(f'<g id="art-{index}" class="scene-illustration">'
                 f'<svg x="{x}" y="{art_top}" width="{available}" '
                 f'height="{art_bottom-art_top}" viewBox="0 0 600 480" '
                 f'preserveAspectRatio="xMidYMid meet">'
                 f'{illustration(scene.get("visual"), theme)}</svg></g>')
    parts.extend([
        '</g>',
        f'<path d="M{x} {height-150} H{WIDTH-x}" stroke="{theme.line}" stroke-width="2"/>',
        f'<path d="M{x} {height-150} h{available*(index+1)/count:.2f}" '
        f'stroke="{theme.accent}" stroke-width="6"/>',
        label(scene["role"].upper(), x, height - 90, 25, theme.muted, 600),
        '</svg>'
    ])
    return "".join(parts)
