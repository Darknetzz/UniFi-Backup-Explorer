#!/usr/bin/env python3
"""Generate README banner, logo and social-preview artwork.

Writes SVG sources to docs/images/svg-src/ and docs/images/, then renders
PNGs with headless Chrome/Edge (set CHROME=<path> to override).

    python scripts/gen_artwork.py
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "docs" / "images"
SRC = IMG / "svg-src"

ACCENT = "#0559c9"
SECOND = "#38bdf8"
CANVAS = "#060e1a"

DEFS = f"""
  <defs>
    <linearGradient id="ac" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{ACCENT}"/>
      <stop offset="1" stop-color="{SECOND}"/>
    </linearGradient>
    <linearGradient id="acH" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#5fa8ff"/>
      <stop offset="1" stop-color="{SECOND}"/>
    </linearGradient>
    <linearGradient id="docFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0d2c55"/>
      <stop offset="1" stop-color="#081a33"/>
    </linearGradient>
    <linearGradient id="canvasGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#050e1b"/>
      <stop offset="0.45" stop-color="#051e40"/>
      <stop offset="1" stop-color="{CANVAS}"/>
    </linearGradient>
    <radialGradient id="glowA" cx="18%" cy="22%" r="55%">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.32"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowB" cx="88%" cy="80%" r="50%">
      <stop offset="0" stop-color="{SECOND}" stop-opacity="0.22"/>
      <stop offset="1" stop-color="{SECOND}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="lensGlass" cx="40%" cy="35%" r="70%">
      <stop offset="0" stop-color="#123a6b"/>
      <stop offset="1" stop-color="#071629"/>
    </radialGradient>
    <pattern id="dots" width="32" height="32" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.6" fill="#5b8fd6" fill-opacity="0.16"/>
    </pattern>
  </defs>"""

# The mark: an encrypted backup file with BSON records, inspected by a lens.
# Drawn in a 512x512 box, visually centred.
MARK = f"""
  <g transform="translate(-46 -16)">
    <path d="M168 92 H300 L368 160 V396 Q368 420 344 420 H168 Q144 420 144 396 V116 Q144 92 168 92 Z"
          fill="url(#docFill)" stroke="url(#ac)" stroke-width="12" stroke-linejoin="round"/>
    <path d="M300 92 V138 Q300 160 322 160 H368" fill="none" stroke="url(#ac)" stroke-width="12" stroke-linejoin="round"/>
    <g fill="url(#acH)">
      <circle cx="190" cy="196" r="9"/><rect x="210" y="187" width="92" height="18" rx="9" opacity="0.9"/>
      <circle cx="190" cy="240" r="9"/><rect x="210" y="231" width="120" height="18" rx="9" opacity="0.7"/>
      <circle cx="190" cy="284" r="9"/><rect x="210" y="275" width="70" height="18" rx="9" opacity="0.5"/>
      <circle cx="190" cy="328" r="9" opacity="0.6"/><rect x="210" y="319" width="40" height="18" rx="9" opacity="0.35"/>
    </g>
    <line x1="402" y1="394" x2="450" y2="442" stroke="url(#ac)" stroke-width="30" stroke-linecap="round"/>
    <circle cx="350" cy="342" r="76" fill="url(#lensGlass)" stroke="{SECOND}" stroke-width="18"/>
    <text x="350" y="364" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace"
          font-weight="700" font-size="62" fill="#e6f4ff">{{ }}</text>
  </g>"""


# The same mark simplified for 16-48 px: heavier strokes, three rows, no glyphs
# in the lens (they turn to mush below ~64 px).
FAVICON_MARK = f"""
  <g transform="translate(-40 -20)">
    <path d="M166 84 H292 L370 162 V400 Q370 432 338 432 H166 Q134 432 134 400 V116 Q134 84 166 84 Z"
          fill="url(#docFill)" stroke="url(#ac)" stroke-width="28" stroke-linejoin="round"/>
    <g fill="url(#acH)">
      <rect x="180" y="190" width="120" height="34" rx="17"/>
      <rect x="180" y="256" width="150" height="34" rx="17" opacity="0.75"/>
      <rect x="180" y="322" width="70" height="34" rx="17" opacity="0.5"/>
    </g>
    <line x1="416" y1="410" x2="468" y2="462" stroke="url(#ac)" stroke-width="52" stroke-linecap="round"/>
    <circle cx="356" cy="350" r="86" fill="url(#lensGlass)" stroke="{SECOND}" stroke-width="36"/>
  </g>"""


def favicon():
    return svg(512, 512, background(512, 512, "gradient", rx=112) + FAVICON_MARK)


def svg(w, h, body, label="UniFi Backup Explorer"):
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{label}">\n  <title>{label}</title>{DEFS}\n{body}\n</svg>\n'
    )


def background(w, h, style, rx=0):
    if style == "transparent":
        return ""
    if style == "solid":
        return f'  <rect width="{w}" height="{h}" rx="{rx}" fill="{CANVAS}"/>'
    return (
        f'  <rect width="{w}" height="{h}" rx="{rx}" fill="url(#canvasGrad)"/>\n'
        f'  <rect width="{w}" height="{h}" rx="{rx}" fill="url(#glowA)"/>\n'
        f'  <rect width="{w}" height="{h}" rx="{rx}" fill="url(#glowB)"/>'
    )


def logo(style):
    return svg(512, 512, background(512, 512, style, rx=112) + MARK)


def chip(x, y, text, width):
    return (
        f'  <rect x="{x}" y="{y}" width="{width}" height="44" rx="22" fill="#0a2240" fill-opacity="0.85" '
        f'stroke="#1f5296" stroke-width="2"/>\n'
        f'  <text x="{x + width / 2}" y="{y + 29}" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace" '
        f'font-size="19" fill="#bfe3ff">{text}</text>'
    )


def network(style):
    """Faint topology on the right edge: nodes and links, like a site map."""
    if style == "transparent":
        return ""
    nodes = [(1060, 90), (1180, 150), (1120, 250), (1230, 320), (1150, 420), (1240, 520), (1060, 560)]
    links = [(0, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5), (4, 6)]
    out = ['  <g stroke="#3d7fd6" stroke-opacity="0.22" stroke-width="2">']
    out += [f'    <line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}"/>' for a, b in links]
    out.append("  </g>")
    out.append('  <g fill="#38bdf8" fill-opacity="0.30">')
    out += [f'    <circle cx="{x}" cy="{y}" r="6"/>' for x, y in nodes]
    out.append("  </g>")
    return "\n".join(out)


def banner(style):
    w, h = 1280, 640
    title_fill = "#ffffff" if style != "transparent" else "#e6f0ff"
    body = [
        background(w, h, style),
        '  <rect width="1280" height="640" fill="url(#dots)"/>' if style == "gradient" else "",
        network(style),
        f'  <g transform="translate(70 100) scale(0.86)">{MARK}\n  </g>',
        '  <text x="540" y="214" font-family="Segoe UI, Inter, Arial, sans-serif" font-weight="600" '
        f'font-size="20" letter-spacing="4" fill="{SECOND}">OPEN SOURCE · 100% CLIENT-SIDE</text>',
        '  <text font-family="Segoe UI, Inter, Arial, sans-serif" font-weight="700" font-size="82">'
        f'<tspan x="534" y="300" fill="{title_fill}">UniFi Backup</tspan>'
        '<tspan x="534" y="390" fill="url(#acH)">Explorer</tspan></text>',
        '  <text font-family="Segoe UI, Inter, Arial, sans-serif" font-size="27" fill="#8fb3e0">'
        '<tspan x="538" y="448">Decrypt and browse .unf / .unifi backups</tspan>'
        '<tspan x="538" y="484">right in your browser. Nothing is uploaded.</tspan></text>',
        chip(538, 520, "AES decrypt", 170),
        chip(722, 520, "BSON browser", 184),
        chip(920, 520, "Zero install", 178),
    ]
    return svg(w, h, "\n".join(b for b in body if b))


def find_browser():
    env = os.environ.get("CHROME")
    candidates = [env] if env else []
    candidates += [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("chromium") or "",
        shutil.which("google-chrome") or "",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise SystemExit("No Chrome/Edge found; set CHROME=<path>")


def render(browser, svg_path, png_path, w, h):
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             f"--user-data-dir={profile}", "--default-background-color=00000000",
             f"--window-size={w},{h}", f"--screenshot={png_path}", svg_path.as_uri()],
            check=True, capture_output=True,
        )


def main():
    browser = find_browser()
    jobs = []
    for style in ("gradient", "solid", "transparent"):
        jobs.append((f"logo-{style}", logo(style), 512, 512))
        jobs.append((f"banner-{style}", banner(style), 1280, 640))
    jobs.append(("UniFi-Backup-Explorer-og", banner("gradient"), 1280, 640))

    for name, content, w, h in jobs:
        (SRC / f"{name}.svg").write_text(content, encoding="utf-8")
        if not name.endswith("-og"):
            (IMG / f"{name}.svg").write_text(content, encoding="utf-8")
        png = IMG / "og" / "UniFi-Backup-Explorer.png" if name.endswith("-og") else IMG / f"{name}.png"
        render(browser, SRC / f"{name}.svg", png, w, h)
        print("wrote", png.relative_to(ROOT))

    make_favicon(browser)


def make_favicon(browser):
    """favicon.svg/.ico/PNGs, and the SVG inlined into backup-explorer.html."""
    content = favicon()
    (SRC / "favicon.svg").write_text(content, encoding="utf-8")
    (IMG / "favicon.svg").write_text(content, encoding="utf-8")
    big = IMG / "favicon-512.png"
    render(browser, SRC / "favicon.svg", big, 512, 512)
    magick = shutil.which("magick")
    if not magick:
        print("skipped favicon.ico/PNGs: ImageMagick (magick) not found")
    else:
        for size in (32, 180):
            subprocess.run([magick, big, "-resize", f"{size}x{size}", IMG / f"favicon-{size}.png"], check=True)
        subprocess.run([magick, big, "-define", "icon:auto-resize=48,32,16", IMG / "favicon.ico"], check=True)
    inline_favicon(content)
    print("wrote favicon set")


def inline_favicon(content):
    import re
    from urllib.parse import quote

    body = re.sub(r"<\?xml[^>]*>\s*|<title>.*?</title>", "", content)
    body = re.sub(r"\s+", " ", re.sub(r">\s+<", "><", body)).strip().replace('"', "'")
    href = "data:image/svg+xml," + quote(body, safe=" =:/,()'-.")
    tag = f'<link rel="icon" type="image/svg+xml" href="{href}">'
    html_path = ROOT / "backup-explorer.html"
    with open(html_path, encoding="utf-8", newline="") as f:
        html = f.read()
    html, n = re.subn(r'<link rel="icon" type="image/svg\+xml" href="[^"]*">', lambda _: tag, html)
    if n == 0:
        eol = "\r\n" if "\r\n" in html else "\n"
        html = html.replace("    <title>", f"    {tag}{eol}    <title>", 1)
    with open(html_path, "w", encoding="utf-8", newline="") as f:
        f.write(html)


if __name__ == "__main__":
    main()
