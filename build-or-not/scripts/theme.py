#!/usr/bin/env python3
"""Pick the look of the decision page. Standard library only.

Order (D8): a brand-system pack if given -> a style given on the spot -> the built-in default.
Every source ends up as the same small set of CSS variables, so render.py never cares where they came from.
Colours that would be hard to read are replaced by safe ones, and the reason is recorded in theme["notes"].
"""
import base64
import json
import os
import re

DEFAULT = {
    "name": "Default",
    "vars": {
        "bg": "#FBFBF9",
        "surface": "#F5F6F8",
        "border": "#E2E5EA",
        "text": "#1A1D24",
        "muted": "#5A6170",
        "primary": "#1D3557",
        "accent": "#2563EB",
        "font-body": '"IBM Plex Sans", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
        "font-heading": '"Piazzolla", Georgia, "Times New Roman", serif',
        "radius": "10px",
    },
    "logo": None,
    "notes": [],
}

# Maps brand-system's CSS variables (css/brand.css) to ours.
BRAND_MAP = {
    "bg": ["--color-surface", "--color-background"],
    "surface": ["--color-background", "--color-neutral-100", "--color-neutral-50"],
    "border": ["--color-border", "--color-neutral-200"],
    "text": ["--color-text", "--color-neutral-900"],
    "muted": ["--color-text-muted", "--color-neutral-600"],
    "primary": ["--color-primary"],
    "accent": ["--color-accent"],
    "font-body": ["--font-body"],
    "font-heading": ["--font-heading", "--font-body"],
    "radius": ["--radius-lg", "--radius-md"],
}
LOGO_ORDER = ["horizontal-full.svg", "horizontal-mono.svg", "wordmark-full.svg", "symbol-full.svg"]


# ---------- colour helpers ----------

def _rgb(hex_):
    h = hex_.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"not a hex colour: {hex_}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(hex_):
    def ch(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in _rgb(hex_))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def is_hex(v):
    try:
        _rgb(v)
        return True
    except (ValueError, AttributeError):
        return False


# ---------- sources ----------

def read_brand_css(path):
    """The :root variables of a brand-system css/brand.css file."""
    with open(path, encoding="utf-8") as fh:
        css = fh.read()
    m = re.search(r":root\s*\{(.*?)\}", css, re.S)
    out = {}
    for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", m.group(1) if m else ""):
        out[name] = value.strip()
    return out


def is_brand_pack(folder):
    return os.path.isfile(os.path.join(folder, "brand.json")) and os.path.isfile(os.path.join(folder, "css", "brand.css"))


def find_brand_packs(search_dirs):
    """Brand-system packs (folders with brand.json and css/brand.css) directly inside the given folders."""
    found = []
    for base in search_dirs:
        if not os.path.isdir(base):
            continue
        if is_brand_pack(base):
            found.append(base)
            continue
        for name in sorted(os.listdir(base)):
            full = os.path.join(base, name)
            if os.path.isdir(full) and is_brand_pack(full):
                found.append(full)
    return found


def _data_uri(path):
    ext = os.path.splitext(path)[1].lower()
    mime = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}.get(ext)
    if not mime:
        raise ValueError(f"logo must be svg, png or jpg: {path}")
    with open(path, "rb") as fh:
        return f"data:{mime};base64,{base64.b64encode(fh.read()).decode()}"


def from_brand_pack(folder):
    css = read_brand_css(os.path.join(folder, "css", "brand.css"))
    theme = {"name": os.path.basename(os.path.normpath(folder)), "vars": dict(DEFAULT["vars"]), "logo": None, "notes": []}
    for ours, theirs in BRAND_MAP.items():
        for t in theirs:
            if css.get(t):
                theme["vars"][ours] = css[t]
                break
    try:
        with open(os.path.join(folder, "brand.json"), encoding="utf-8") as fh:
            theme["name"] = json.load(fh).get("brand", {}).get("name") or theme["name"]
    except (OSError, ValueError):
        pass
    logo_dir = os.path.join(folder, "assets", "logo")
    for fn in LOGO_ORDER:
        if os.path.isfile(os.path.join(logo_dir, fn)):
            theme["logo"] = _data_uri(os.path.join(logo_dir, fn))
            break
    return make_safe(theme)


def from_style(style, base_dir="."):
    """A style given on the spot: {"primary": "#..", "accent": "#..", "text": .., "bg": .., "font": "..", "heading_font": "..", "logo": "path"}."""
    theme = {"name": style.get("name", "Custom"), "vars": dict(DEFAULT["vars"]), "logo": None, "notes": []}
    for key in ("primary", "accent", "text", "muted", "bg", "surface", "border"):
        if style.get(key):
            theme["vars"][key] = style[key]
    if style.get("font"):
        theme["vars"]["font-body"] = f'{style["font"]}, {DEFAULT["vars"]["font-body"]}'
        theme["vars"]["font-heading"] = theme["vars"]["font-body"]
    if style.get("heading_font"):
        theme["vars"]["font-heading"] = f'{style["heading_font"]}, {DEFAULT["vars"]["font-heading"]}'
    if style.get("logo"):
        theme["logo"] = _data_uri(os.path.join(base_dir, style["logo"]))
    return make_safe(theme)


def default():
    return {"name": "Default", "vars": dict(DEFAULT["vars"]), "logo": None, "notes": []}


def make_safe(theme):
    """Keep the page readable: swap colours that fail contrast for the default ones, and say why."""
    v, d = theme["vars"], DEFAULT["vars"]
    for key in ("bg", "surface", "border", "text", "muted", "primary", "accent"):
        if not is_hex(v.get(key, "")):
            theme["notes"].append(f"{key}: {v.get(key)!r} is not a hex colour, used the default")
            v[key] = d[key]
    if contrast(v["text"], v["bg"]) < 7 and contrast(v["text"], v["bg"]) < contrast(d["text"], v["bg"]):
        if contrast(v["text"], v["bg"]) < 4.5:
            theme["notes"].append(f"text {v['text']} on {v['bg']} is hard to read, used {d['text']}")
            v["text"] = d["text"]
    if contrast(v["bg"], d["text"]) < 4.5:
        theme["notes"].append(f"background {v['bg']} is too dark for a printed document, used the default background")
        v["bg"], v["surface"], v["border"] = d["bg"], d["surface"], d["border"]
    if contrast(v["muted"], v["bg"]) < 4.5:
        theme["notes"].append(f"muted text {v['muted']} on {v['bg']} is under 4.5:1, used {d['muted']}")
        v["muted"] = d["muted"]
    if contrast(v["muted"], v["surface"]) < 4.5:
        v["surface"] = d["surface"]
    for key in ("primary", "accent"):
        if contrast(v[key], v["bg"]) < 3:
            theme["notes"].append(f"{key} {v[key]} on {v['bg']} is under 3:1, used the text colour for headings and links")
            v[key] = v["text"]
    return theme


# Fonts shipped with the skill (SIL Open Font License, see assets/fonts). They are embedded only
# when a theme actually uses them as its first choice, so brand packs keep their own faces.
FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
BUNDLED_FONTS = {
    "IBM Plex Sans": [("ibm-plex-sans-latin.woff2", "400 600")],
    "Piazzolla": [("piazzolla-600-latin.woff2", "600")],
}


def first_family(stack):
    return (stack or "").split(",")[0].strip().strip('"\'')


def font_faces(theme):
    """@font-face rules, as data URIs, for the bundled fonts this theme leads with."""
    wanted = {first_family(theme["vars"].get(k)) for k in ("font-body", "font-heading")}
    out = []
    for family in sorted(wanted & set(BUNDLED_FONTS)):
        for fname, weight in BUNDLED_FONTS[family]:
            path = os.path.join(FONT_DIR, fname)
            if not os.path.isfile(path):
                continue
            with open(path, "rb") as fh:
                data = base64.b64encode(fh.read()).decode()
            out.append(f'@font-face{{font-family:"{family}";src:url(data:font/woff2;base64,{data}) format("woff2");'
                       f'font-weight:{weight};font-style:normal;font-display:swap;}}')
    return "\n".join(out)


def resolve(brand=None, style=None, base_dir="."):
    if brand:
        return from_brand_pack(brand)
    if style:
        return from_style(style, base_dir)
    return default()
