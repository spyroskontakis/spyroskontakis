from __future__ import annotations

import argparse
from dataclasses import dataclass
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
CARD_WIDTH = 900
CARD_HEIGHT = 740
INNER_MARGIN = 14
TEXT_X = 50

FONT_STACK = (
    'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, '
    '"Liberation Mono", monospace'
)
LABEL_FONT_SIZE = 20.5
BODY_FONT_SIZE = 22
HEADING_FONT_SIZE = 23.5
BODY_LINE_HEIGHT = 1.545
LABEL_SEPARATOR_X = 142
VALUE_X = 170
PANEL_TOP = 60


@dataclass(frozen=True)
class Theme:
    name: str
    background: str
    surface: str
    border: str
    main_text: str
    secondary_text: str
    blue: str
    green: str
    orange: str


THEMES = (
    Theme(
        name="light",
        background="#ffffff",
        surface="#ffffff",
        border="#d0d7de",
        main_text="#1f2328",
        secondary_text="#57606a",
        blue="#0969da",
        green="#1a7f37",
        orange="#9a6700",
    ),
    Theme(
        name="dark",
        background="#0d1117",
        surface="#161b22",
        border="#30363d",
        main_text="#f0f6fc",
        secondary_text="#8b949e",
        blue="#58a6ff",
        green="#3fb950",
        orange="#d29922",
    ),
)


PANEL_ITEMS = (
    ("prompt", "$ whoami", "", 46),
    ("entry", "role", "Software Engineer", 34),
    ("entry", "interests", "Machine Learning, Data Analysis,", 34),
    ("continuation", "", "Software Technology, Operating Systems, Security", 52),
    ("section", "technical", "", 46),
    ("entry", "code", "Python, SQL, C, C++, Java", 34),
    ("entry", "tools", "Pandas, Jupyter, Anaconda, NetworkX", 52),
    ("academic", "academic", "", 46),
    ("entry", "degree", "Computer Science Engineering & Informatics", 34),
    ("entry", "university", "University of Ioannina", 34),
    ("entry", "thesis", "Hallucination Detection in Large Language Models", 34),
    ("entry", "benchmarks", "SHROOM, SemEval", 52),
    ("section", "languages", "", 46),
    ("entry", "spoken", "Greek (Native), English (B2), French (A2)", 52),
    ("section", "web", "", 46),
    ("entry", "portfolio", "spyroskontakis.github.io", 0),
)


def panel_markup() -> str:
    lines: list[str] = []
    y = PANEL_TOP
    for kind, label, value, advance in PANEL_ITEMS:
        if kind == "prompt":
            lines.append(f'      <text class="heading prompt" x="0" y="{y}">{label}</text>')
        elif kind in {"section", "academic"}:
            class_name = "heading section" if kind == "section" else "heading academic"
            lines.append(
                f'      <text class="{class_name}" x="0" y="{y}">&gt; {label}</text>'
            )
        elif kind == "continuation":
            lines.append(f'      <text class="value" x="{VALUE_X}" y="{y}">{escape(value)}</text>')
        else:
            lines.extend(
                (
                    f'      <text class="label" x="0" y="{y}">{label}</text>',
                    f'      <text class="punctuation" x="{LABEL_SEPARATOR_X}" y="{y}">:</text>',
                    f'      <text class="value" x="{VALUE_X}" y="{y}">{escape(value)}</text>',
                )
            )
        y += advance
    return "\n".join(lines)


def render_svg(theme: Theme) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_WIDTH}" height="{CARD_HEIGHT}" viewBox="0 0 {CARD_WIDTH} {CARD_HEIGHT}" role="img" aria-labelledby="title desc">
  <title id="title">Spyros Kontakis - terminal profile</title>
  <desc id="desc">Software engineering interests, technical skills, academic background, languages and portfolio.</desc>
  <style>
    .panel text {{ font-family: {FONT_STACK}; font-size: {BODY_FONT_SIZE}px; line-height: {BODY_LINE_HEIGHT}; }}
    .heading {{ font-size: {HEADING_FONT_SIZE}px; font-weight: 700; }}
    .prompt {{ fill: {theme.green}; }}
    .section {{ fill: {theme.blue}; }}
    .academic {{ fill: {theme.orange}; }}
    .label, .punctuation {{ fill: {theme.secondary_text}; font-size: {LABEL_FONT_SIZE}px; }}
    .value {{ fill: {theme.main_text}; font-weight: 600; }}
  </style>
  <rect width="{CARD_WIDTH}" height="{CARD_HEIGHT}" rx="18" fill="{theme.background}"/>
  <rect x="{INNER_MARGIN}" y="{INNER_MARGIN}" width="{CARD_WIDTH - 2 * INNER_MARGIN}" height="{CARD_HEIGHT - 2 * INNER_MARGIN}" rx="14" fill="{theme.surface}"/>
  <rect x="1" y="1" width="{CARD_WIDTH - 2}" height="{CARD_HEIGHT - 2}" rx="17" fill="none" stroke="{theme.border}" stroke-width="2"/>
  <g class="panel" transform="translate({TEXT_X} 0)">
{panel_markup()}
  </g>
</svg>
'''


def render_all(check: bool = False) -> None:
    stale: list[Path] = []
    for theme in THEMES:
        output = ASSETS / f"profile-{theme.name}.svg"
        rendered = render_svg(theme)
        if check:
            if not output.exists() or output.read_text(encoding="utf-8") != rendered:
                stale.append(output)
        else:
            output.write_text(rendered, encoding="utf-8", newline="\n")
    if stale:
        names = ", ".join(path.name for path in stale)
        raise SystemExit(f"Generated profile assets are stale: {names}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the theme-aware profile SVG assets.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail when committed SVG assets differ from generated output",
    )
    args = parser.parse_args()
    render_all(check=args.check)


if __name__ == "__main__":
    main()
