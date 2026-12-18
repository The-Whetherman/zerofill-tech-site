#!/usr/bin/env python3
"""newsite.py -- render a client one-page site from base.html + a client JSON.

Usage:
    python newsite.py sample-client.json
    python newsite.py my-client.json --out C:/sites/my-client

Reads a client JSON (see sample-client.json), fills the {{TOKEN}}s in
base.html, writes out/<slug>/index.html and prints the path. Stdlib only.
Hand-edit the output for anything the JSON does not cover.
"""
import argparse
import html
import json
import os
import re
import sys
import urllib.parse
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "base.html")

REQUIRED = ["business_name", "tagline", "phone", "email", "address", "services", "hours"]


# ---------- color helpers ----------

def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"accent must be a hex color like #2fc4b4, got {h!r}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def shade(hexc, factor):
    """factor < 1 darkens, > 1 lightens."""
    rgb = [max(0, min(255, round(c * factor))) for c in hex_to_rgb(hexc)]
    return rgb_to_hex(rgb)


def rgba(hexc, alpha):
    r, g, b = hex_to_rgb(hexc)
    return f"rgba({r},{g},{b},{alpha})"


def is_dark_enough(hexc):
    r, g, b = hex_to_rgb(hexc)
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
    return lum > 0.55  # light accent -> dark ink on buttons


def phone_href(phone):
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 10:
        digits = "1" + digits
    return "+" + digits if digits.startswith("1") and len(digits) == 11 else digits


def favicon_uri(letter, accent):
    bg = "#121212"
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' width='100' height='100' viewBox='0 0 100 100'>"
        f"<rect width='100' height='100' rx='22' fill='{bg}'/>"
        f"<text x='50' y='70' font-family='sans-serif' font-size='58' font-weight='800' "
        f"text-anchor='middle' fill='{accent}'>{html.escape(letter, quote=True)}</text></svg>"
    )
    return "data:image/svg+xml," + urllib.parse.quote(svg, safe="")


# ---------- rendering ----------

def esc(s):
    return html.escape(str(s), quote=False)


def esc_attr(s):
    return html.escape(str(s), quote=True)


def render(cfg):
    name = cfg["business_name"].strip()
    tagline = cfg["tagline"].strip()
    accent = cfg.get("accent", "#2fc4b4").strip()
    theme = cfg.get("theme", "light").strip()
    if theme not in ("dark", "light"):
        raise ValueError(f"theme must be 'dark' or 'light', got {theme!r}")

    accent_ink = "#17150f" if is_dark_enough(accent) else "#f3efe7"
    accent_2 = shade(accent, 0.85)
    theme_color = "#0a0a0a" if theme == "dark" else "#f6f3ec"

    services = cfg["services"]
    if not services:
        raise ValueError("services list is empty")
    cards = []
    for s in services:
        icon = f'\n      <span class="icon" aria-hidden="true">{esc(s.get("icon", ""))}</span>' if s.get("icon") else ""
        cards.append(
            f'    <div class="card">{icon}\n'
            f'      <h3>{esc(s["name"])}</h3>\n'
            f'      <p>{esc(s.get("desc", ""))}</p>\n'
            f"    </div>"
        )

    hours = cfg["hours"]
    if not hours:
        raise ValueError("hours list is empty")
    rows = []
    for h in hours:
        cls = ' class="closed"' if h.get("closed") else ""
        rows.append(f"    <tr{cls}><td>{esc(h['days'])}</td><td>{esc(h['time'])}</td></tr>")

    about = cfg.get("about") or []
    about_html = "\n".join(f"  <p>{esc(p)}</p>" for p in about) if about else \
        "  <p>About copy goes here.</p>"

    photo = cfg.get("hero_photo", "").strip()
    photo_block = ""
    if photo:
        photo_block = (
            f'  <figure class="hero-photo"><img src="{esc_attr(photo)}" '
            f'alt="{esc_attr(name)}"></figure>'
        )

    map_query = cfg.get("map_query", "").strip() or cfg["address"]
    map_src = "https://www.google.com/maps?q=" + urllib.parse.quote(map_query) + "&output=embed"

    doc_title = cfg.get("doc_title", "").strip() or (
        f"{name} — {tagline}" if len(tagline) <= 60 else name
    )
    meta_desc = cfg.get("meta_desc", "").strip() or tagline

    letter = cfg.get("favicon_letter", "").strip() or (name[:1] if name else "?")

    with open(BASE, encoding="utf-8") as f:
        out = f.read()

    tokens = {
        "{{THEME}}": theme,
        "{{THEME_COLOR}}": theme_color,
        "{{ACCENT}}": accent,
        "{{ACCENT_2}}": accent_2,
        "{{ACCENT_INK}}": accent_ink,
        "{{ACCENT_SOFT}}": rgba(accent, 0.12),
        "{{ACCENT_GLOW}}": rgba(accent, 0.25),
        "{{FAVICON}}": favicon_uri(letter, accent),
        "{{DOC_TITLE}}": esc(doc_title),
        "{{META_DESC}}": esc(meta_desc),
        "{{NAME}}": esc(name),
        "{{TAGLINE}}": esc(tagline),
        "{{PHONE}}": esc(cfg["phone"]),
        "{{PHONE_HREF}}": esc_attr(phone_href(cfg["phone"])),
        "{{EMAIL}}": esc(cfg["email"]),
        "{{ADDRESS}}": esc(cfg["address"]),
        "{{MAP_SRC}}": esc_attr(map_src),
        "{{SERVICES_CARDS}}": "\n".join(cards),
        "{{ABOUT_HTML}}": about_html,
        "{{HOURS_ROWS}}": "\n".join(rows),
        "{{HERO_PHOTO_BLOCK}}": photo_block,
        "{{YEAR}}": str(date.today().year),
    }
    for token, value in tokens.items():
        out = out.replace(token, value)

    leftover = re.findall(r"\{\{[A-Z_]+\}\}", out)
    if leftover:
        raise ValueError(f"unfilled tokens in base.html: {sorted(set(leftover))}")
    return out


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "client"


def main():
    ap = argparse.ArgumentParser(description="Render a client site from base.html + JSON.")
    ap.add_argument("client_json", help="path to the client JSON (see sample-client.json)")
    ap.add_argument("--out", default=None, help="output directory (default: out/<slug>/ next to this script)")
    args = ap.parse_args()

    with open(args.client_json, encoding="utf-8") as f:
        cfg = json.load(f)

    missing = [k for k in REQUIRED if not cfg.get(k)]
    if missing:
        sys.exit(f"client JSON is missing required key(s): {', '.join(missing)}")

    try:
        rendered = render(cfg)
    except ValueError as e:
        sys.exit(f"render failed: {e}")

    slug = slugify(cfg["business_name"])
    out_dir = args.out or os.path.join(HERE, "out", slug)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "index.html")
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(rendered)

    print(f"wrote {out_path} ({len(rendered):,} bytes)")
    print(f"preview: cd {out_dir} && python -m http.server 8765 --bind 127.0.0.1")


if __name__ == "__main__":
    main()