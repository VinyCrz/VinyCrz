#!/usr/bin/env python3
"""Generates the profile SVGs (light + dark) from one palette and one set of texts.

Edit the CONTENT / PALETTES dictionaries below, then run:

    python3 assets/build.py

Every SVG is written next to this script as <name>-light.svg and <name>-dark.svg.
The README picks the right one with <picture> + prefers-color-scheme.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# GitHub's own neutrals, so the cards blend into both themes. One accent (green) only.
PALETTES = {
    "light": {
        "bg": "#f6f8fa", "border": "#d0d7de", "surface": "#ffffff",
        "text": "#1f2328", "muted": "#59636e", "subtle": "#818b98",
        "accent": "#1a7f37", "accent_soft": "#dafbe1", "dot": "#d0d7de",
        "term": "#ffffff", "term_bar": "#eaeef2",
    },
    "dark": {
        "bg": "#161b22", "border": "#30363d", "surface": "#0d1117",
        "text": "#f0f6fc", "muted": "#9198a1", "subtle": "#656c76",
        "accent": "#3fb950", "accent_soft": "#12261e", "dot": "#30363d",
        "term": "#0d1117", "term_bar": "#21262d",
    },
}

CONTENT = {
    "name": "Vinicius",
    "handle": "github.com/VinyCrz",
    "role": "Software Engineering student · University of Brasília (UnB)",
    "focus": "Full-stack development  ·  Automation  ·  DevOps",
    "terminal": [
        ("cmd", "whoami"),
        ("out", "software engineering student @ UnB"),
        ("cmd", "cat focus.txt"),
        ("out", "full-stack · automation · devops"),
        ("cmd", "git log --oneline -1"),
        ("out", "building, shipping, learning"),
    ],
    "project": {
        "eyebrow": "FEATURED PROJECT",
        "title": "Prospect",
        "tagline": "A full-stack B2B prospecting platform, from public data to first contact.",
        "lines": [
            "Maps Brazil's Junior Enterprises using public sources only, scores them by fit,",
            "and tracks every conversation in a kanban pipeline built for a sales team.",
        ],
        # Numbers verified in the repository (data/RELATORIO.md, test files, pnpm workspace).
        "stats": [
            ("1,515", "organizations mapped"),
            ("27/27", "Brazilian states covered"),
            ("200+", "automated tests"),
            ("4", "packages in a monorepo"),
        ],
        "stack": ["TypeScript", "Next.js", "NestJS", "PostgreSQL", "Prisma", "Redis", "Docker"],
    },
}


def svg(width, height, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n{body}\n</svg>\n"
    )


def text(x, y, s, size, fill, weight=400, family=SANS, anchor="start", spacing=0):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{ls}>{escape(s)}</text>'
    )


def dot_grid(x0, y0, cols, rows, gap, color):
    dots = []
    for r in range(rows):
        for c in range(cols):
            # fade towards the left so the grid melts into the card
            op = round(0.15 + 0.85 * (c / max(cols - 1, 1)), 2)
            dots.append(f'<circle cx="{x0 + c * gap}" cy="{y0 + r * gap}" r="1.6" fill="{color}" opacity="{op}"/>')
    return "\n".join(dots)


def header(p):
    W, H = 1200, 300
    c = CONTENT
    parts = [
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{p["bg"]}" stroke="{p["border"]}"/>',
        dot_grid(640, 40, 22, 10, 24, p["dot"]),
        # left column
        f'<rect x="64" y="66" width="8" height="8" rx="2" fill="{p["accent"]}"/>',
        text(84, 75, c["handle"], 15, p["muted"], 500, MONO),
        text(60, 150, c["name"], 64, p["text"], 700, spacing=-1.5),
        text(62, 194, c["role"], 21, p["text"], 500),
        text(62, 230, c["focus"], 17, p["muted"]),
    ]
    # terminal card
    tx, ty, tw, th = 740, 58, 400, 184
    parts += [
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="10" fill="{p["term"]}" stroke="{p["border"]}"/>',
        f'<path d="M{tx} {ty+10} a10 10 0 0 1 10 -10 h{tw-20} a10 10 0 0 1 10 10 v20 h-{tw} z" fill="{p["term_bar"]}"/>',
        f'<line x1="{tx}" y1="{ty+30}" x2="{tx+tw}" y2="{ty+30}" stroke="{p["border"]}"/>',
    ]
    for i in range(3):
        parts.append(f'<circle cx="{tx+18+i*16}" cy="{ty+15}" r="4.5" fill="{p["dot"]}"/>')
    parts.append(text(tx + tw / 2, ty + 20, "~/vinycrz", 12, p["subtle"], 500, MONO, "middle"))
    y = ty + 58
    for kind, line in c["terminal"]:
        if kind == "cmd":
            parts.append(
                f'<text x="{tx+20}" y="{y}" font-family="{MONO}" font-size="14">'
                f'<tspan fill="{p["accent"]}">$</tspan><tspan fill="{p["text"]}" dx="8">{escape(line)}</tspan></text>'
            )
        else:
            parts.append(text(tx + 36, y, line, 14, p["muted"], 400, MONO))
        y += 21
    parts.append(f'<rect x="{tx+20}" y="{y-12}" width="8" height="15" fill="{p["accent"]}" opacity="0.85"/>')
    title = f'{c["name"]}: {c["role"]}. {c["focus"]}.'
    return svg(W, H, "\n".join(parts), title)


def project(p):
    W, H = 1200, 400
    pr = CONTENT["project"]
    parts = [
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{p["bg"]}" stroke="{p["border"]}"/>',
        f'<rect x="0" y="0" width="6" height="{H}" rx="3" fill="{p["accent"]}"/>',
        text(56, 66, pr["eyebrow"], 13, p["accent"], 700, MONO, spacing=2),
        text(54, 122, pr["title"], 48, p["text"], 700, spacing=-1),
        text(56, 162, pr["tagline"], 20, p["text"], 500),
    ]
    y = 196
    for line in pr["lines"]:
        parts.append(text(56, y, line, 16, p["muted"]))
        y += 24
    # stat tiles
    n, gap, x0, ty = len(pr["stats"]), 16, 56, 256
    tw = (W - 2 * x0 - gap * (n - 1)) / n
    for i, (value, label) in enumerate(pr["stats"]):
        x = x0 + i * (tw + gap)
        parts += [
            f'<rect x="{x:.1f}" y="{ty}" width="{tw:.1f}" height="84" rx="10" fill="{p["surface"]}" stroke="{p["border"]}"/>',
            text(f"{x+20:.1f}", ty + 42, value, 28, p["text"], 700),
            text(f"{x+20:.1f}", ty + 66, label, 14, p["muted"]),
        ]
    # stack chips (top-right)
    x = W - 56
    chips = []
    for name in reversed(pr["stack"]):
        w = 18 + len(name) * 7.6
        x -= w
        chips.append(
            f'<rect x="{x:.1f}" y="48" width="{w:.1f}" height="26" rx="13" fill="{p["accent_soft"]}"/>'
            + text(f"{x + w/2:.1f}", 65.5, name, 12.5, p["accent"], 600, MONO, "middle")
        )
        x -= 8
    parts += chips
    title = f'{pr["title"]}: {pr["tagline"]}'
    return svg(W, H, "\n".join(parts), title)


def button(p):
    W, H = 260, 48
    body = (
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="8" fill="{p["accent"]}"/>'
        + text(W / 2, 30, "Explore the code  →", 16, p["surface"], 600, SANS, "middle")
    )
    return svg(W, H, body, "Explore the Prospect repository")


if __name__ == "__main__":
    for name, fn in {"header": header, "prospect": project, "button": button}.items():
        for mode, palette in PALETTES.items():
            path = OUT / f"{name}-{mode}.svg"
            path.write_text(fn(palette), encoding="utf-8")
            print("wrote", path.name)
