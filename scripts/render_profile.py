from __future__ import annotations

import argparse
from dataclasses import dataclass
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
CARD_WIDTH = 900
NARROW_WIDTH = 436
INNER_MARGIN = 10
TEXT_X = 32

FONT_STACK = (
    'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, '
    '"Liberation Mono", monospace'
)
BODY_FONT_SIZE = 14.5
HEADING_FONT_SIZE = 16
LABEL_SEPARATOR_X = 101
VALUE_X = 118
PANEL_TOP = 40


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
    ("prompt", "$ whoami", "", 28),
    ("entry", "role", "Software Engineer", 23),
    ("entry", "interests", "Machine Learning, Data Analysis,\nSoftware Technology,\nOperating Systems, Security", 35),
    ("section", "technical", "", 28),
    ("entry", "code", "Python, SQL, C, C++, Java", 23),
    ("entry", "tools", "Pandas, Jupyter,\nAnaconda, NetworkX", 35),
    ("academic", "academic", "", 28),
    ("entry", "degree", "Computer Science Engineering\n& Informatics", 23),
    ("entry", "university", "University of Ioannina", 23),
    ("entry", "thesis", "Hallucination Detection\nin Large Language Models", 23),
    ("entry", "benchmarks", "SHROOM, SemEval", 35),
    ("section", "languages", "", 28),
    ("entry", "spoken", "Greek (Native), English (B2),\nFrench (A2)", 35),
    ("section", "web", "", 28),
    ("entry", "portfolio", "spyroskontakis.github.io", 0),
)


def panel_markup(narrow: bool) -> tuple[str, int]:
    lines: list[str] = []
    y = 30 if narrow else PANEL_TOP
    for kind, label, value, advance in PANEL_ITEMS:
        if kind == "prompt":
            lines.append(f'      <text class="heading prompt" x="0" y="{y}">{label}</text>')
        elif kind in {"section", "academic"}:
            class_name = "heading section" if kind == "section" else "heading academic"
            lines.append(
                f'      <text class="{class_name}" x="0" y="{y}">&gt; {label}</text>'
            )
        else:
            lines.append(f'      <text class="label" x="0" y="{y}">{label}</text>')
            lines.append(f'      <text class="punctuation" x="{LABEL_SEPARATOR_X}" y="{y}">:</text>')
            # Use explicit line breaks on phones instead of shrinking the whole card.
            parts = value.splitlines() if narrow else [value.replace("\n", " ")]
            for index, part in enumerate(parts):
                if index:
                    y += 21
                lines.append(f'      <text class="value" x="{VALUE_X}" y="{y}">{escape(part)}</text>')
        y += advance
    return "\n".join(lines), y


def render_svg(theme: Theme, narrow: bool = False) -> str:
    markup, last_y = panel_markup(narrow)
    width = NARROW_WIDTH if narrow else CARD_WIDTH
    height = last_y + (20 if narrow else 28)
    text_x = 18 if narrow else TEXT_X
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">Spyros Kontakis - terminal profile</title>
  <desc id="desc">Software engineering interests, technical skills, academic background, languages and portfolio.</desc>
  <style>
    .panel {{ font-family: {FONT_STACK}; font-size: {BODY_FONT_SIZE}px; }}
    .heading {{ font-size: {HEADING_FONT_SIZE}px; font-weight: 700; }}
    .prompt {{ fill: {theme.green}; }}
    .section {{ fill: {theme.blue}; }}
    .academic {{ fill: {theme.orange}; }}
    .label, .punctuation {{ fill: {theme.secondary_text}; }}
    .value {{ fill: {theme.main_text}; font-weight: 500; }}
  </style>
  <rect width="{width}" height="{height}" rx="12" fill="{theme.background}"/>
  <rect x="{INNER_MARGIN}" y="{INNER_MARGIN}" width="{width - 2 * INNER_MARGIN}" height="{height - 2 * INNER_MARGIN}" rx="8" fill="{theme.surface}"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="11" fill="none" stroke="{theme.border}" stroke-width="1"/>
  <g class="panel" transform="translate({text_x} 0)">
{markup}
  </g>
</svg>
'''


def render_all(check: bool = False) -> None:
    stale: list[Path] = []
    for theme in THEMES:
        for narrow, suffix in ((False, ""), (True, "-narrow")):
            output = ASSETS / f"profile-{theme.name}{suffix}.svg"
            rendered = render_svg(theme, narrow=narrow)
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
