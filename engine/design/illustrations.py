"""Small, editable line illustrations for editorial scenes."""

SHAPES = {
    "label": '<rect x="155" y="45" width="290" height="390" rx="24"/>'
             '<rect x="190" y="110" width="220" height="130" rx="10"/>'
             '<path d="M220 155h150 M220 190h105 M220 305h160 M220 345h110"/>',
    "search": '<circle cx="260" cy="205" r="125"/>'
              '<path d="M350 295l105 105 M210 180h100 M210 220h65"/>',
    "instructions": '<rect x="120" y="65" width="360" height="350" rx="22"/>'
                    '<path d="M165 145h35 M230 145h200 M165 230h35 M230 230h200 '
                    'M165 315h35 M230 315h140"/>',
    "calendar": '<rect x="115" y="95" width="370" height="320" rx="24"/>'
                '<path d="M115 175h370 M205 60v70 M395 60v70 M215 250h45 '
                'M340 250h45 M215 330h45"/>',
    "package": '<path d="M120 155l180-85 180 85v205l-180 85-180-85z '
               'M120 155l180 85 180-85 M300 240v205 M210 112l180 85"/>',
    "storage": '<path d="M105 200l195-120 195 120 M135 185v230h330V185 '
               'M210 415V245h180v170 M240 295h120"/>',
    "notes": '<rect x="145" y="55" width="310" height="370" rx="22"/>'
             '<path d="M200 140h200 M200 205h200 M200 270h135 M200 335h170"/>',
    "check": '<circle cx="300" cy="240" r="165"/>'
             '<path d="M215 245l60 65 125-145"/>',
    "abstract": '<circle cx="300" cy="240" r="155"/>'
                '<path d="M145 240h310 M300 85v310 M190 350l220-220"/>',
}


def illustration(kind: str | None, theme) -> str:
    key = kind or "abstract"
    if key not in SHAPES:
        raise ValueError(f"Unknown illustration: {key}. Choose from {', '.join(SHAPES)}")
    shape = SHAPES[key]
    return (f'<rect x="2" y="2" width="596" height="476" rx="30" '
            f'fill="none" stroke="{theme.line}" stroke-width="3"/>'
            f'<g class="art-strokes" fill="none" stroke="{theme.foreground}" stroke-width="11" '
            'stroke-linecap="round" stroke-linejoin="round">'
            f'{shape}</g>'
            f'<circle cx="510" cy="70" r="16" fill="{theme.accent}"/>')
