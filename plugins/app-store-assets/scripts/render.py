#!/usr/bin/env python3
"""Render App Store screenshots (in an iPhone / iPad frame) and the product page header and search result images.

Usage:
    python3 render.py <config.json> [--only slides|creatives] [--size 6.9]

- Renders only what the config has (skips screenshots without `slides`, header / search images without `creatives`).
  Stops with a message when it has neither, or lacks the one picked with --only
- Lays pages out in HTML/CSS (templates/) and exports exact-size PNGs with headless Chrome
- Finds the screen opening in Apple's official bezel PNG and lays the screenshot under it
  (bezels are never tilted, shadowed, cropped or covered with text, per Apple's marketing guidelines)
- Exported PNGs have no transparency (RGB) and their sizes are checked (one summary line at the end)
- Headline language: `lang` in the config (e.g. "en", "ja", "zh-Hans", "zh-Hant", "ko"), or guessed from the
  headlines when absent. It sets <html lang>, the default fallback font and the line-break rules
- Header / search images: reports content that spills out of the safe area (outlined in red in the preview image)
- Screenshots: reports slides whose headline runs into the device (overflowing lines hide behind it)
- Config mistakes (unknown sizes, missing bezels) and missing files are reported before anything is rendered
- Requires: Python 3 + Pillow, Google Chrome (or Playwright's Chromium)
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# Import data_home and pillow_check from this folder. Add it to sys.path ourselves so `python3 -I` (which leaves it out) works too
_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)
import pillow_check  # noqa: E402

pillow_check.require_pillow()
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import data_home  # noqa: E402

# Plugin root (parent of scripts/ and templates/). Scripts and templates are shared by both skills
PLUGIN_DIR = Path(__file__).resolve().parent.parent
TEMPLATES = PLUGIN_DIR / "templates"

# Shared on this Mac, not shipped with the plugin. Apple's license does not allow redistributing bezels, so each
# user downloads them from Apple with scripts/fetch_bezels.sh into the data folder.
# data_home.py decides where that is (fetch_bezels.sh uses it too)
DATA_DIR = data_home.data_home()
BEZEL_DIRS = data_home.bezel_dirs()
CACHE_DIR = DATA_DIR / "cache"

# App Store Connect screenshot sizes (portrait). See references/specs.md
SIZE_PRESETS = {
    "6.9": (1320, 2868),  # iPhone with Dynamic Island (large display)
    "6.5": (1284, 2778),  # iPhone with Face ID (large display)
    "6.3": (1206, 2622),  # iPhone with Dynamic Island (medium display)
    "6.1": (1179, 2556),  # iPhone with Dynamic Island (medium display)
    "ipad13": (2064, 2752),  # iPad 13-inch (required for apps that run on iPad)
}
# Header / search creative assets: (export size, "ART SAFE AREA" of Apple's official template as (x, y, width, height))
# What must be seen (logo, tagline) goes inside the safe area. Everything else is artwork that may be cut off (it may
# cross the safe area). The outside is cropped per device and orientation (on iPhone, the app name shows below the header).
# Values read from creative_assets-templates.sketch and listed on the creative assets specifications page (checked 2026-12-16). See references/specs.md
CREATIVES = {
    "header": ((3840, 1646), (1097, 493, 1646, 661)),  # product page header (21:9, PNG only)
    "search": ((3840, 2560), (836, 765, 2168, 1030)),  # search result (3:2)
    "universal": ((5244, 2950), (1921, 660, 1402, 962)),  # 16:9 usable for both (PNG only). The narrowest safe area
}


def content_scale(kind: str) -> float:
    """Scale of the default size of the safe area content (title, subtitle, icon), with the header as 1.

    Scales the header defaults (a text-only title is 230px: 7 full-width characters per line, 2 lines) by the ratio
    of each frame's safe area width and height (the smaller one), so every frame fits the same 7 characters x 2 lines
    """
    _, (_, _, header_w, header_h) = CREATIVES["header"]
    _, (_, _, w, h) = CREATIVES[kind]
    return min(w / header_w, h / header_h)


CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]


# ───────────── Device compositing ─────────────

_HOLE_CACHE: dict[Path, Image.Image] = {}


def cached_hole_mask(bezel_path: Path, bezel: Image.Image) -> Image.Image:
    """Finding the screen opening is slow, so do it once per bezel"""
    key = bezel_path.resolve()
    if key not in _HOLE_CACHE:
        # It takes 10+ seconds per bezel, so keep the result on disk too (redone when the bezel file changes)
        digest = hashlib.sha1(key.read_bytes()).hexdigest()[:16]
        cached = CACHE_DIR / f"hole_{digest}.png"
        if cached.exists():
            _HOLE_CACHE[key] = Image.open(cached).convert("L")
        else:
            _HOLE_CACHE[key] = screen_hole_mask(bezel)
            try:
                CACHE_DIR.mkdir(parents=True, exist_ok=True)
                _HOLE_CACHE[key].save(cached)
            except OSError:
                pass  # carry on even if it cannot be saved
    return _HOLE_CACHE[key]


_SPREAD_CACHE: dict[Path, Image.Image] = {}


def cached_spread_mask(bezel_path: Path, hole: Image.Image) -> Image.Image:
    """The opening mask grown by its anti-aliased edge (where the screenshot is laid)"""
    key = bezel_path.resolve()
    if key not in _SPREAD_CACHE:
        _SPREAD_CACHE[key] = hole.filter(ImageFilter.MaxFilter(5))
    return _SPREAD_CACHE[key]


def screen_hole_mask(bezel: Image.Image) -> Image.Image:
    """Return a mask with the bezel PNG's screen opening (the transparent region connected to the center) in white.

    The Dynamic Island is an opaque island inside the opening, so the flood fill goes around it and covers the whole
    opening. The transparent area outside the device is separated by the bezel edge and is not included.
    """
    mask = bezel.getchannel("A").point(lambda a: 255 if a < 250 else 0)
    seed = (bezel.width // 2, bezel.height // 2)
    if mask.getpixel(seed) != 255:
        raise ValueError("The center of the bezel is not transparent (no screen opening found)")
    ImageDraw.floodfill(mask, seed, 128)
    hole = mask.point(lambda v: 255 if v == 128 else 0)
    if hole.getbbox() is None:
        raise ValueError("No screen opening found in the bezel")
    return hole


# Bezel file name -> name of the Product Bezels DMG that has it (fetch_bezels.sh's argument)
BEZEL_DMG_PATTERNS = [
    (re.compile(r"^iPhone Duo\b"), lambda m: "Bezel-iPhone-Duo"),
    (re.compile(r"^iPhone (\d+)\b"), lambda m: f"Bezel-iPhone-{m.group(1)}"),
    (re.compile(r"^iPad Pro \((M\d+)\)"), lambda m: f"Bezel-iPad-Pro-({m.group(1)})"),
]


def bezel_dmg_name(value: str) -> str | None:
    """Guess the DMG name from the bezel's file name (None if it cannot be told)."""
    name = Path(value).name
    for pattern, dmg in BEZEL_DMG_PATTERNS:
        match = pattern.match(name)
        if match:
            return dmg(match)
    return None


def resolve_bezel(base: Path, value: str) -> Path:
    """Find the bezel PNG for a value in the config's bezels.

    Uses the path relative to the config (or an absolute path) if it exists, otherwise the file with the same name
    in the data folder (BEZEL_DIRS). Writing just the file name uses the one in the data folder.
    """
    direct = base / value
    if direct.exists():
        return direct
    for bezel_dir in BEZEL_DIRS:
        shared = bezel_dir / Path(value).name
        if shared.exists():
            return shared
    lines = []
    for bezel_dir in BEZEL_DIRS:
        have = sorted(p.name for p in bezel_dir.glob("*.png")) if bezel_dir.exists() else []
        lines.append(f"  Looked in: {bezel_dir} ({'has: ' + ', '.join(have) if have else 'empty'})\n")
    script = shlex.quote(str(PLUGIN_DIR / "scripts/fetch_bezels.sh"))
    dmg = bezel_dmg_name(value)
    if dmg:
        add = f"  To add bezels: {script} {shlex.quote(dmg)} (the DMG with this bezel; see the screenshots skill's SKILL.md)"
    else:
        add = (
            f"  To add bezels: {script} <DMG name> (find the DMG name under Product Bezels at"
            " https://developer.apple.com/design/resources/ ; see the screenshots skill's SKILL.md)"
        )
    raise SystemExit(f"Bezel not found: {value}\n" + "".join(lines) + add)


def composite_device(screenshot: Path, bezel_path: Path) -> Image.Image:
    """Return the device image (RGBA): the screenshot scaled to the screen opening and laid under the bezel.

    The opaque parts of the bezel cover the rounded corners and the Dynamic Island.
    """
    bezel = Image.open(bezel_path).convert("RGBA")
    hole = cached_hole_mask(bezel_path, bezel)
    left, top, right, bottom = hole.getbbox()
    hole_w, hole_h = right - left, bottom - top
    shot = Image.open(screenshot).convert("RGBA")
    # If the aspect ratio differs slightly, scale to cover the opening and trim the sides (top aligned)
    scale = max(hole_w / shot.width, hole_h / shot.height)
    resized = shot.resize((round(shot.width * scale), round(shot.height * scale)), Image.LANCZOS)
    crop_x = (resized.width - hole_w) // 2
    resized = resized.crop((crop_x, 0, crop_x + hole_w, hole_h))
    layer = Image.new("RGBA", bezel.size, (0, 0, 0, 0))
    layer.paste(resized, (left, top))
    # The opening edge is semi-transparent (anti-aliased), so lay with a slightly grown mask, then put the bezel on top
    device = Image.new("RGBA", bezel.size, (0, 0, 0, 0))
    device.paste(layer, (0, 0), cached_spread_mask(bezel_path, hole))
    device.alpha_composite(bezel)
    return device


# ───────────── HTML ─────────────

def rich_text(text: str) -> str:
    """Turn line breaks (\\n) and **emphasis** into HTML"""
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r'<span class="hl">\1</span>', escaped)
    return escaped.replace("\n", "<br>")


def fill_template(name: str, values: dict[str, str]) -> str:
    template = (TEMPLATES / name).read_text(encoding="utf-8")
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    leftover = re.findall(r"\{\{(\w+)\}\}", template)
    if leftover:
        raise ValueError(f"Unfilled values in template {name}: {leftover}")
    return template


# ───────────── Headline language ─────────────

# Default fallback fonts (when style.fonts.fallback is not set). Each language gets fonts with its own glyph forms:
# Chinese is never drawn with Japanese glyphs, and Latin text does not depend on a CJK font
FALLBACK_FONTS = {
    "ja": "'Hiragino Sans', 'Noto Sans JP', sans-serif",
    "zh-Hans": "'PingFang SC', 'Noto Sans SC', sans-serif",
    "zh-Hant": "'PingFang TC', 'Noto Sans TC', sans-serif",
    "zh-HK": "'PingFang HK', 'Noto Sans HK', sans-serif",
    "ko": "'Apple SD Gothic Neo', 'Noto Sans KR', sans-serif",
}
DEFAULT_FALLBACK = "system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif"
LANG_PATTERN = re.compile(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*")
KANA = re.compile(r"[\u3040-\u30ff\u31f0-\u31ff\uff66-\uff9f]")
HANGUL = re.compile(r"[\u1100-\u11ff\u3130-\u318f\uac00-\ud7af]")
HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")


def font_family_for(lang: str) -> str:
    """Default fallback fonts for a language tag (e.g. "zh-TW" gets Traditional Chinese fonts)"""
    tag = lang.lower()
    if tag.startswith("zh"):
        if tag.startswith(("zh-hk", "zh-mo")) or tag.startswith("zh-hant-hk"):
            return FALLBACK_FONTS["zh-HK"]
        if tag.startswith(("zh-hant", "zh-tw")):
            return FALLBACK_FONTS["zh-Hant"]
        return FALLBACK_FONTS["zh-Hans"]
    return FALLBACK_FONTS.get(tag.split("-")[0], DEFAULT_FALLBACK)


def headline_texts(cfg: dict) -> list[str]:
    """Every title and subtitle in the config (slides, their by_size, and creatives)"""
    texts = []
    specs = [spec for _, spec in creative_specs(cfg).values() if isinstance(spec, dict)]
    for slide in cfg.get("slides", []) if isinstance(cfg.get("slides"), list) else []:
        if isinstance(slide, dict):
            specs += [slide, *[v for v in slide.get("by_size", {}).values() if isinstance(v, dict)]]
    for spec in specs:
        texts += [spec[key] for key in ("title", "subtitle") if isinstance(spec.get(key), str)]
    return texts


def guess_lang(texts: list[str]) -> tuple[str, str]:
    """Guess the headline language from its characters: (language tag, note to show or "").

    Any kana -> ja. Hangul -> ko. Chinese characters without kana -> zh-Hans, with a note (Chinese, or Japanese
    written in kanji only, cannot be told apart). Anything else -> en
    """
    text = "".join(texts)
    if KANA.search(text):
        return "ja", ""
    if HANGUL.search(text):
        return "ko", ""
    if HAN.search(text):
        return "zh-Hans", (
            'Note: the headlines use Chinese characters without kana, so they are rendered as Simplified Chinese.'
            ' Set "lang" in the config ("zh-Hans", "zh-Hant" or "ja") to choose'
        )
    return "en", ""


def headline_lang(cfg: dict) -> str:
    """The `lang` in the config, or the language guessed from the headlines"""
    return cfg.get("lang") or guess_lang(headline_texts(cfg))[0]


def style_values(cfg: dict, base: Path) -> dict[str, str]:
    style = cfg.get("style", {})
    colors = style.get("colors", {})
    fonts = style.get("fonts", {})
    glows = style.get("glows", [])
    glow_css = ", ".join(
        f"radial-gradient(circle at {g['x']} {g['y']}, {g['color']} 0, transparent {g.get('size', '30%')})"
        for g in glows
    ) or "none"

    def font_url(key: str) -> str:
        path = fonts.get(key)
        return (base / path).resolve().as_uri() if path else ""

    lang = headline_lang(cfg)
    return {
        "LANG": html.escape(lang),
        "BG": colors.get("background", "#0B0B0F"),
        "GLOWS": glow_css,
        "TEXT": colors.get("text", "#FFFFFF"),
        "SUBTEXT": colors.get("subtext", "rgba(255,255,255,0.72)"),
        "ACCENT": colors.get("accent", "#F97316"),
        "FONT_BOLD": font_url("bold"),
        "FONT_REGULAR": font_url("regular") or font_url("bold"),
        "FONT_FALLBACK": fonts.get("fallback", font_family_for(lang)),
    }


# ───────────── Rendering with Chrome ─────────────

def chrome_path(cfg: dict) -> str:
    for candidate in [cfg.get("chrome", "")] + CHROME_CANDIDATES:
        if candidate and Path(candidate).exists():
            return candidate
    pw = Path.home() / "Library/Caches/ms-playwright"
    for exe in sorted(pw.glob("chromium-*/chrome-mac*/Chromium.app/Contents/MacOS/Chromium"), reverse=True):
        return str(exe)
    raise SystemExit('Chrome not found. Put its path in "chrome" in the config')


_QUEUE: list[tuple[Path, Path, tuple[int, int], bool]] = []


def queue_render(html_path: Path, out: Path, size: tuple[int, int], dump_dom: bool = False) -> None:
    """Queue a page to render later, in parallel. With dump_dom, also get the DOM after rendering"""
    _QUEUE.append((html_path, out, size, dump_dom))


def flush_renders(chrome: str) -> dict[Path, str]:
    """Render the queued pages with Chrome in parallel (starting Chrome once per page in turn is slow).

    Returns the rendered DOM of the pages queued with dump_dom, as {output path: DOM}
    """
    jobs, _QUEUE[:] = list(_QUEUE), []
    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 2)) as pool:
        futures = [(job, pool.submit(render_html, chrome, *job)) for job in jobs]
        return {job[1]: future.result() for job, future in futures if job[3]}


def checked_rgb(image: Image.Image, size: tuple[int, int], name: str) -> Image.Image:
    """Check the size of the image Chrome wrote and return it as RGB without transparency. Stops if the size is wrong"""
    if image.size != size:
        raise SystemExit(f"Wrong export size: {image.size} != {size} ({name})")
    # The App Store does not accept an alpha channel, so convert to RGB
    return image.convert("RGB")


CHROME_ATTEMPTS = 2  # a page Chrome fails to render is tried once more


def chrome_failure(cmd: list[str], returncode: int, stderr: bytes, attempts: int = 1, keep: int = 20) -> str:
    """The message when Chrome fails: the exit code, the command and Chrome's stderr (of the last of `attempts` tries).

    Lines that repeat the one before (apart from Chrome's [process:thread:time] prefix) are shown once with a count,
    and a long stderr keeps its first and last `keep` lines (the cause is often at the start, the crash at the end)
    """
    lines: list[list] = []  # [line, times]
    for line in stderr.decode("utf-8", errors="replace").rstrip().splitlines():
        key = re.sub(r"^\[[\d:/.]+:", "[", line)
        if lines and re.sub(r"^\[[\d:/.]+:", "[", lines[-1][0]) == key:
            lines[-1][1] += 1
        else:
            lines.append([line, 1])
    shown = [f"{line} (repeated {times} times)" if times > 1 else line for line, times in lines]
    if len(shown) > 2 * keep:
        shown = shown[:keep] + [f"... ({len(shown) - 2 * keep} lines left out) ..."] + shown[-keep:]
    return (
        f"Chrome failed with exit code {returncode}" + (f" ({attempts} tries)" if attempts > 1 else "") + "\n"
        f"  Command: {shlex.join(cmd)}\n"
        "  Chrome's stderr:\n" + ("\n".join(f"    {line}" for line in shown) or "    (empty)")
    )


def render_html(chrome: str, html_path: Path, out: Path, size: tuple[int, int], dump_dom: bool = False) -> str:
    """Render HTML to PNG with Chrome. With dump_dom, return the DOM after rendering (an HTML string); otherwise empty"""
    w, h = size
    tmp = out.with_suffix(".raw.png")
    for _ in range(CHROME_ATTEMPTS):
        profile = tempfile.mkdtemp(prefix="appstore-shots-chrome-")  # a profile per run, since they run in parallel
        cmd = [
            chrome,
            f"--user-data-dir={profile}",
            "--no-first-run",
            # The throwaway profile needs no keychain. Without this, macOS can show a keychain dialog (e.g. when HOME is changed)
            "--use-mock-keychain",
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--allow-file-access-from-files",
            "--virtual-time-budget=3000",
            f"--window-size={w},{h}",
            f"--screenshot={tmp}",
            *(["--dump-dom"] if dump_dom else []),
            html_path.resolve().as_uri(),
        ]
        try:
            result = subprocess.run(
                cmd, stdout=subprocess.PIPE if dump_dom else subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=180
            )
        finally:
            shutil.rmtree(profile, ignore_errors=True)
        if result.returncode == 0:
            break
        # Under heavy load Chrome can hang while shutting down after it has written the page (its watchdog then ends it
        # with exit code 2; seen with an x86_64 Python on Apple silicon, where Chrome runs under Rosetta). Try once more
        tmp.unlink(missing_ok=True)
    else:
        raise SystemExit(chrome_failure(cmd, result.returncode, result.stderr, CHROME_ATTEMPTS))
    checked_rgb(Image.open(tmp), (w, h), out.name).save(out, optimize=True)
    tmp.unlink()
    return result.stdout.decode("utf-8", errors="replace") if dump_dom else ""


def html_attribute(dom: str, name: str) -> str | None:
    """The value of an attribute on the document's <html> tag (only the first tag, not text in scripts), or None"""
    tag = re.search(r"<html\b[^>]*>", dom)
    match = tag and re.search(rf'\s{name}="([^"]*)"', tag.group(0))
    return html.unescape(match.group(1)) if match else None


def overflow_names(dom: str) -> list[str] | None:
    """Read the names (class or tag name) of overflowing elements from the rendered DOM.

    For header / search images, the script in templates/creative.html writes the elements that spill out of the safe
    area; for screenshots, the script in templates/slide.html writes the headline parts (title, subtitle) that run
    into the device. Both go in <html data-overflow="…">. Empty if nothing overflows, None if the mark is missing
    (could not be checked)
    """
    value = html_attribute(dom, "data-overflow")
    return None if value is None else value.split()


def logo_scales(dom: str) -> list[tuple[int, int, float]]:
    """Read (natural width, natural height, drawn scale) of the logo images from the preview page's DOM.

    Written by the script in templates/creative.html as <html data-logo="352x178@4.68 …">. SVGs are left out.
    Empty without the mark or a logo
    """
    scales = []
    for item in (html_attribute(dom, "data-logo") or "").split():
        size, _, scale = item.partition("@")
        w, _, h = size.partition("x")
        try:
            scales.append((int(w), int(h), float(scale)))
        except ValueError:
            continue
    return scales


# Logos enlarged beyond this factor may look blurry, so report them
LOGO_UPSCALE_NOTE = 1.2


# ───────────── Checking the config ─────────────

def long_word_names(dom: str) -> tuple[list[str], list[str]]:
    """Headline parts (title, subtitle) with a word longer than the line, from templates/slide.html:
    (set smaller so the word fits, still too long so the word breaks).

    Written as <html data-shrunk="…" data-long-word="…">. Empty without the marks
    """
    return (html_attribute(dom, "data-shrunk") or "").split(), (html_attribute(dom, "data-long-word") or "").split()


# Example bezels (as in examples/config.example.json), shown when one is missing
BEZEL_EXAMPLES = {
    "6.9": "iPhone 18 Pro Max - Silver - Portrait.png",
    "6.3": "iPhone 18 Pro - Silver - Portrait.png",
    "ipad13": 'iPad Pro (M5) 13" - Silver - Portrait.png',
}
# Config keys that point to files
SLIDE_FILE_KEYS = ("screenshot", "background_html", "extra_css")  # a slide without a device has only html
CREATIVE_FILE_KEYS = ("logo", "icon", "background_html", "content_css", "content_html")
FONT_KEYS = ("bold", "regular")


def slide_for_size(slide: dict, size_key: str) -> dict:
    """The slide for one size (values in by_size override the rest)"""
    return slide | slide.get("by_size", {}).get(size_key, {})


def needs_bezel(cfg: dict, size_key: str) -> bool:
    """Whether any slide at that size goes in a device frame (is not html)"""
    return any("html" not in slide_for_size(slide, size_key) for slide in cfg.get("slides", []))


def creative_specs(cfg: dict) -> dict[str, tuple[str, dict]]:
    """{frame: (place in the config, spec)} of the header / search images to render. Also reads the old top-level `universal` key"""
    specs = {kind: (f"creatives.{kind}", spec) for kind, spec in cfg.get("creatives", {}).items()}
    if "universal" in cfg and "universal" not in specs:
        specs["universal"] = ("universal", cfg["universal"])
    return specs


def check_config(cfg: dict, base: Path, do_slides: bool, do_creatives: bool, only_size: str | None, config_path: Path) -> None:
    """Check the config for mistakes and missing files before rendering. If any are found, list what to fix and stop.

    Called before creating the output folder or looking for Chrome
    """
    problems: list[str] = []
    examples = PLUGIN_DIR / "examples/config.example.json"
    lang = cfg.get("lang")
    if lang is not None and not (isinstance(lang, str) and LANG_PATTERN.fullmatch(lang)):
        problems.append(f'lang must be a language tag like "en", "ja", "zh-Hans", "zh-Hant" or "ko": {lang!r}')
    sizes_known = " / ".join(SIZE_PRESETS)
    targets: list[str] = []
    if do_slides:
        sizes = cfg.get("sizes", ["6.9"])
        if not isinstance(sizes, list) or not all(isinstance(key, str) for key in sizes):
            problems.append(f'sizes must be a list of size keys like ["6.9", "6.3"]: {sizes!r} (keys: {sizes_known})')
            sizes = []
        for key in sizes:
            if key not in SIZE_PRESETS:
                problems.append(
                    f'Unknown size "{key}" in sizes. Use one of {sizes_known}'
                    f" (App Store Connect sizes; see the table in {PLUGIN_DIR / 'references/specs.md'})"
                )
        if only_size and only_size not in sizes:
            problems.append(
                f"--size {only_size} is not in the config's sizes ({', '.join(sizes) or 'empty'}). "
                f"Pass a size from sizes, or add it to sizes (keys: {sizes_known})"
            )
        targets = [key for key in sizes if key in SIZE_PRESETS and (not only_size or key == only_size)]
        bezels = cfg.get("bezels")
        for key in targets:
            if not needs_bezel(cfg, key):
                continue
            example = BEZEL_EXAMPLES.get(key, "<bezel PNG name>")
            if not isinstance(bezels, dict):
                problems.append(
                    f"bezels is missing. Slides go in a device frame, so name a bezel PNG for each size in sizes"
                    f' (e.g. "bezels": {{"{key}": "{example}"}}; see {examples})'
                )
                break
            if key not in bezels:
                problems.append(
                    f'bezels has no "{key}" (a size in sizes). Add the bezel PNG name for that size, like "{key}": "{example}"'
                    f" (fetch_bezels.sh --list shows the bezels you have)"
                )
    missing: list[str] = []

    def check_file(label: str, value: object) -> None:
        if not isinstance(value, str) or not value:
            problems.append(f"{label} must be a file path string: {value!r}")
        elif not (base / value).is_file():
            missing.append(f"  {label}: {value} (looked at: {(base / value).resolve()})")

    if do_slides or do_creatives:
        for key in FONT_KEYS:
            if cfg.get("style", {}).get("fonts", {}).get(key):
                check_file(f"style.fonts.{key}", cfg["style"]["fonts"][key])
    if do_slides:
        seen: set[str] = set()
        for index, slide in enumerate(cfg.get("slides", [])):
            name = f"slides[{index}]"
            note = f" (slide {index + 1}, name: {slide.get('name', 'slide')})"
            for size_key in targets:
                effective = slide_for_size(slide, size_key)
                by_size = slide.get("by_size", {}).get(size_key, {})
                if "html" not in effective:
                    for key in ("screenshot", "title"):
                        if key not in effective and f"{name}.{key}" not in seen:
                            seen.add(f"{name}.{key}")
                            problems.append(
                                f"{name}{note} has no {key}. A slide in a device frame needs screenshot and title"
                                " (for a slide without a device, write html instead)"
                            )
                # A slide without a device (html) reads only its html file
                for key in ("html",) if "html" in effective else SLIDE_FILE_KEYS:
                    if key not in effective:
                        continue
                    label = f"{name}.by_size.{size_key}.{key}" if key in by_size else f"{name}.{key}"
                    if label not in seen:
                        seen.add(label)
                        check_file(label + note, effective[key])
            for key in FONT_KEYS:
                font = slide.get("style", {}).get("fonts", {}).get(key)
                if font:
                    check_file(f"{name}.style.fonts.{key}{note}", font)
    if do_creatives:
        for kind, (where, spec) in creative_specs(cfg).items():
            if kind not in CREATIVES:
                problems.append(f"creatives keys must be one of {' / '.join(CREATIVES)}: {kind}")
                continue
            for key in CREATIVE_FILE_KEYS:
                if spec.get(key):
                    check_file(f"{where}.{key}", spec[key])
    if missing:
        problems.append(
            "Files named in the config were not found:\n"
            + "\n".join(missing)
            + "\n  Paths are relative to the config's folder, or absolute. If you carried the config over from an"
            " earlier version, copy the assets into source/ and fix the paths"
            " (without the font files, remove style.fonts to use the default font for the language)"
        )
    if problems:
        raise SystemExit(f"Fix the config: {config_path}\n" + "\n".join(f"- {p}" for p in problems))


# ───────────── Rendering ─────────────

def render_slides(cfg: dict, base: Path, out_dir: Path, work: Path, chrome: str, only_size: str | None) -> list[Path]:
    outputs = []
    sizes = cfg.get("sizes", ["6.9"])
    for size_key in sizes:
        if only_size and size_key != only_size:
            continue
        canvas = SIZE_PRESETS[size_key]
        bezel = resolve_bezel(base, cfg["bezels"][size_key]) if needs_bezel(cfg, size_key) else None
        size_dir = out_dir / (f"screenshots_{size_key}" if size_key.startswith("ipad") else f"screenshots_{size_key}inch")
        size_dir.mkdir(parents=True, exist_ok=True)
        for index, slide in enumerate(cfg["slides"], start=1):
            # Per-size values (such as an iPad screenshot) go in the slide's by_size
            slide = slide_for_size(slide, size_key)
            out = size_dir / f"{index:02d}_{slide.get('name', 'slide')}.png"
            if "html" in slide:
                # A slide without a device (a what's-new notice, etc.): the whole page is your own HTML.
                # {{W}}, {{H}}, {{BASE}}, {{LANG}}, {{FONT_BOLD}}, {{FONT_REGULAR}} and the style colors are available
                page = (base / slide["html"]).read_text(encoding="utf-8")
                values = style_values(cfg, base) | {"W": str(canvas[0]), "H": str(canvas[1]), "BASE": base.resolve().as_uri()}
                for key, value in values.items():
                    page = page.replace("{{" + key + "}}", value)
                html_path = work / f"slide_{size_key}_{index}.html"
                html_path.write_text(page, encoding="utf-8")
                queue_render(html_path, out, canvas)
                outputs.append(out)
                print(f"  {out.relative_to(out_dir)}")
                continue
            device = composite_device(base / slide["screenshot"], bezel)
            device_path = work / f"device_{size_key}_{index}.png"
            device.save(device_path)
            # To restyle one slide, its style (colors, glows) overrides the global style, and
            # background_html (an HTML fragment behind the device and headline) and extra_css are added
            slide_cfg = cfg
            if "style" in slide:
                merged = cfg.get("style", {}) | slide["style"]
                if "colors" in slide["style"]:
                    merged["colors"] = cfg.get("style", {}).get("colors", {}) | slide["style"]["colors"]
                slide_cfg = cfg | {"style": merged}
            base_uri = base.resolve().as_uri()
            def read_part(key: str) -> str:
                path = slide.get(key)
                return (base / path).read_text(encoding="utf-8").replace("{{BASE}}", base_uri) if path else ""
            values = style_values(slide_cfg, base) | {
                "BACKGROUND_HTML": read_part("background_html"),
                "EXTRA_CSS": read_part("extra_css"),
                "SLIDE_CLASS": html.escape(slide.get("name", "slide")),
                "W": str(canvas[0]),
                "H": str(canvas[1]),
                "TITLE": rich_text(slide["title"]),
                "SUBTITLE": rich_text(slide.get("subtitle", "")),
                "DEVICE": device_path.resolve().as_uri(),
                "DEVICE_RATIO": f"{device.width / device.height:.6f}",
            }
            html_path = work / f"slide_{size_key}_{index}.html"
            html_path.write_text(fill_template("slide.html", values), encoding="utf-8")
            out = size_dir / f"{index:02d}_{slide.get('name', 'slide')}.png"
            # Check in the rendered DOM whether the headline runs into the device (the script in templates/slide.html)
            queue_render(html_path, out, canvas, dump_dom=True)
            outputs.append(out)
            print(f"  {out.relative_to(out_dir)}")
    doms = flush_renders(chrome)
    for out, dom in doms.items():
        over = overflow_names(dom)
        name = out.relative_to(out_dir)
        if over is None:
            print(f"  Note: could not check whether the headline of {name} runs into the device. Open the image and look")
        elif over:
            print(
                f"  Note: the headline of {name} runs into the device ({', '.join(over)}). Overflowing lines hide behind it."
                " Shorten the text or move the \\n line breaks (up to 2 lines of title and 1 line of subtitle)"
            )
        shrunk, broken = long_word_names(dom)
        for part in shrunk:
            print(
                f"  Note: the {part} of {name} was set smaller so its longest word fits on one line."
                " A shorter word keeps the headline the same size as on the other slides"
            )
        for part in broken:
            print(f"  Note: a word in the {part} of {name} is longer than a line and breaks in the middle. Use a shorter word")
    return outputs


def creative_content(spec: dict, base: Path) -> str:
    """HTML for inside the safe area: the `content_html` fragment if given, otherwise built from `icon`, `logo`, `title`, `subtitle`"""
    if spec.get("content_html"):
        return (base / spec["content_html"]).read_text(encoding="utf-8").replace("{{BASE}}", base.resolve().as_uri())
    icon, logo = spec.get("icon"), spec.get("logo")
    # Text only: make it as large as the safe area allows (small text is unreadable on an iPhone)
    solo = " solo" if not (icon or logo or spec.get("subtitle")) else ""
    return "\n".join(
        [
            f'<img class="icon" src="{(base / icon).resolve().as_uri()}">' if icon else "",
            f'<img class="logo" src="{(base / logo).resolve().as_uri()}">' if logo else "",
            f'<p class="title{solo}">{rich_text(spec["title"])}</p>' if spec.get("title") else "",
            f'<p class="subtitle">{rich_text(spec.get("subtitle", ""))}</p>' if spec.get("subtitle") else "",
        ]
    )


def logo_size(kind: str, spec: dict) -> float:
    """`logo_size`: size of the box the logo fits in, as a share of the safe area width and height (above 0, up to 1).
    Default 1 (all of it).

    The logo keeps its aspect ratio inside that box, so it is a share of the width for wide logos and of the height
    for tall ones
    """
    value = spec.get("logo_size", 1)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value <= 1:
        raise SystemExit(
            f"creatives.{kind}.logo_size must be a share of the safe area, a number above 0 and up to 1"
            f" (e.g. 0.8; default 1 = all of it): {value!r}"
        )
    return float(value)


def render_creative(kind: str, spec: dict, cfg: dict, base: Path, out_dir: Path, work: Path, chrome: str) -> Path:
    """Render a header / search (/ universal) image, plus scaled-down previews showing the safe area.

    Only what must be seen goes inside the safe area: by default `logo` (an image) or `title` (a tagline). `icon` and
    `subtitle` appear only when given. The logo size is `logo_size` (share of the safe area; default 1).
    `content_html` (an HTML fragment) replaces the whole content.
    Artwork goes in `background_html` (an HTML fragment laid over the full image behind the safe area); it may cross
    the safe area. CSS goes in `content_css`. `{{BASE}}` in fragments becomes the file:// URL of the config's folder.
    The previews are one with the safe area drawn as a dashed line and one with everything outside it dimmed.
    """
    (w_px, h_px), (x, y, w, h) = CREATIVES[kind]
    base_uri = base.resolve().as_uri()
    def read_part(key: str) -> str:
        return (base / spec[key]).read_text(encoding="utf-8").replace("{{BASE}}", base_uri) if spec.get(key) else ""

    content = creative_content(spec, base)
    # Only the middle is visible, so background glows can be set per frame (glows)
    style_cfg = cfg if "glows" not in spec else cfg | {"style": cfg.get("style", {}) | {"glows": spec["glows"]}}
    values = style_values(style_cfg, base) | {
        "W": str(w_px),
        "H": str(h_px),
        "SAFE_X": str(x),
        "SAFE_Y": str(y),
        "SAFE_W": str(w),
        "SAFE_H": str(h),
        "SCALE": f"{content_scale(kind):.6g}",
        "LOGO_SIZE": f"{logo_size(kind, spec):.6g}",
        "CONTENT": content,
        "BACKGROUND_HTML": read_part("background_html"),
        "EXTRA_CSS": read_part("content_css"),
    }
    out = out_dir / f"{kind}_{w_px}x{h_px}.png"
    guide_path = work / f"{kind}_safe.png"
    for show_safe, path in [(False, out), (True, guide_path)]:
        html_path = work / f"{kind}_{'safe' if show_safe else 'final'}.html"
        html_path.write_text(
            fill_template("creative.html", values | {"SHOW_SAFE": "block" if show_safe else "none"}),
            encoding="utf-8",
        )
        dom = render_html(chrome, html_path, path, (w_px, h_px), dump_dom=show_safe)
    guide = Image.open(guide_path)
    guide.resize((guide.width // 3, guide.height // 3), Image.LANCZOS).save(out_dir / f"_preview_{kind}_safe_area.png")
    # A version with the outside dimmed, to check the message gets across with only what is visible here
    final = Image.open(out).convert("RGB")
    dimmed = Image.blend(final, Image.new("RGB", final.size, "black"), 0.75)
    dimmed.paste(final.crop((x, y, x + w, y + h)), (x, y))
    dimmed.resize((final.width // 3, final.height // 3), Image.LANCZOS).save(out_dir / f"_preview_{kind}_safe_only.png")
    print(f"  {out.relative_to(out_dir)} (previews: _preview_{kind}_safe_area.png, _preview_{kind}_safe_only.png)")
    over = overflow_names(dom)
    if over is None:
        print(f"    Note: could not check for content outside the safe area. Look for red outlines in _preview_{kind}_safe_area.png")
    elif over:
        print(
            f"    Note: content spills out of the safe area ({', '.join(over)}); see the red outlines in _preview_{kind}_safe_area.png."
            " Titles do not wrap on their own. Shorten the text or break it with \\n"
            " (a text-only title fits about 7 CJK characters or roughly 15 lowercase Latin letters per line, 2 lines)"
        )
    for logo_w, logo_h, scale in logo_scales(dom):
        if scale >= LOGO_UPSCALE_NOTE:
            print(
                f"    Note: the logo image ({logo_w}×{logo_h}) is enlarged about {scale:.1f}x and may look blurry."
                " Tell the user. A larger image or an SVG will look sharp"
            )
    return out


def render_creatives(cfg: dict, base: Path, out_dir: Path, work: Path, chrome: str) -> list[Path]:
    """Render header / search / universal in `creatives` (also reads the old top-level `universal` key)"""
    creatives = {kind: spec for kind, (_, spec) in creative_specs(cfg).items()}
    for kind, spec in creatives.items():
        if kind not in CREATIVES:
            raise SystemExit(f"creatives keys must be one of {' / '.join(CREATIVES)}: {kind}")
    return [render_creative(kind, spec, cfg, base, out_dir, work, chrome) for kind, spec in creatives.items()]


def planned_parts(cfg: dict, only: str | None, config_path: Path) -> tuple[bool, bool]:
    """From the config and --only, decide (render screenshots?, render header / search images?).

    Without --only, render only what the config has (skip screenshots without `slides`, header / search images
    without `creatives`). With nothing to render, say what to add and stop
    """
    has_slides = bool(cfg.get("slides"))
    has_creatives = bool(cfg.get("creatives")) or "universal" in cfg  # the old universal key counts too
    examples = PLUGIN_DIR / "examples"
    if not (has_slides or has_creatives):
        raise SystemExit(
            f"Nothing to render: the config has neither slides nor creatives: {config_path}\n"
            "  For screenshots, add slides (with sizes and bezels); "
            f"for header / search images, add creatives ({' / '.join(CREATIVES)})\n"
            f"  Examples: {examples / 'config.example.json'} (screenshots), {examples / 'creatives.example.json'} (header / search)"
        )
    if only == "slides" and not has_slides:
        raise SystemExit(
            f"--only slides was given, but the config has no slides: {config_path}\n"
            "  It has creatives. To render header / search images, drop --only or use --only creatives\n"
            f"  To render screenshots, add slides (with sizes and bezels; example: {examples / 'config.example.json'})"
        )
    if only == "creatives" and not has_creatives:
        raise SystemExit(
            f"--only creatives was given, but the config has no creatives: {config_path}\n"
            "  It has slides. To render screenshots, drop --only or use --only slides\n"
            f"  To render header / search images, add creatives ({' / '.join(CREATIVES)}; example: {examples / 'creatives.example.json'})"
        )
    return has_slides and only != "creatives", has_creatives and only != "slides"


def contact_sheet(paths: list[Path], out: Path, height: int = 900) -> None:
    """Make a side-by-side contact sheet of thumbnails for review"""
    if not paths:
        return
    thumbs = []
    for p in paths:
        im = Image.open(p)
        thumbs.append(im.resize((round(im.width * height / im.height), height), Image.LANCZOS))
    gap = 24
    sheet = Image.new("RGB", (sum(t.width for t in thumbs) + gap * (len(thumbs) + 1), height + gap * 2), "#2a2a2a")
    x = gap
    for t in thumbs:
        sheet.paste(t, (x, gap))
        x += t.width + gap
    sheet.save(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config", help="config file (JSON)")
    parser.add_argument("--only", choices=["slides", "creatives"], help="render only screenshots (slides) or only header / search images (creatives)")
    parser.add_argument("--size", help="render only this screenshot size (e.g. 6.9)")
    parser.add_argument("--keep-work", action="store_true", help="keep the intermediate HTML and device images")
    args = parser.parse_args()

    config_path = Path(args.config).resolve()
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    base = config_path.parent
    # Stop on a config with nothing to render before creating the output folder or looking for Chrome
    do_slides, do_creatives = planned_parts(cfg, args.only, config_path)
    check_config(cfg, base, do_slides, do_creatives, args.size, config_path)
    if not cfg.get("lang"):
        # Decide the language once, so every page uses the same one, and say so when it is a guess worth checking
        cfg["lang"], note = guess_lang(headline_texts(cfg))
        if note:
            print(note)
    out_dir = (base / cfg.get("output_dir", "out")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    chrome = chrome_path(cfg)
    work = Path(tempfile.mkdtemp(prefix="appstore-shots-"))
    try:
        slides: list[Path] = []
        creatives: list[Path] = []
        # Skip what the config does not have, without even printing its heading
        if do_slides:
            print("Screenshots:")
            slides = render_slides(cfg, base, out_dir, work, chrome, args.size)
            for size_key in {p.parent.name for p in slides}:
                group = sorted(p for p in slides if p.parent.name == size_key)
                contact_sheet(group, out_dir / f"_preview_{size_key}.png")
        if do_creatives:
            print("Header / search images:")
            creatives = render_creatives(cfg, base, out_dir, work, chrome)
    finally:
        if args.keep_work:
            print(f"Intermediate files: {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)
    count = len(slides) + len(creatives)
    if count:
        # Every image went through render_html's checked_rgb (which stops on a wrong size)
        print(f"Checked: all {count} exported images have the required pixel size and no transparency (RGB) (_preview_*.png are previews and not counted)")
    print(f"Output: {out_dir}")


if __name__ == "__main__":
    main()
