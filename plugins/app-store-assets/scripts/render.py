#!/usr/bin/env python3
"""Render App Store screenshots (in an iPhone / iPad frame) and the product page header and search result images.

Usage:
    python3 render.py <config.json> [--only slides|creatives] [--size 6.9]
    python3 render.py <config.json> --compare [--forms device|frameless|all] [--size 6.9]   (one slide in the layouts side by side, to choose from)

- Renders only what the config has (skips screenshots without `slides`, header / search images without `creatives`).
  Stops with a message when it has neither, or lacks the one picked with --only
- Lays pages out in HTML/CSS (templates/) and exports exact-size PNGs with headless Chrome
- Finds the screen opening in Apple's official bezel PNG and lays the screenshot under it
  (bezels are never tilted, shadowed, cropped or covered with text, per Apple's marketing guidelines)
- Or, with `layout` (card / bleed / tilt / tilt-bleed / depth / depth-bleed), shows the screenshot frameless: the screen itself as a card with
  rounded corners, upright or tilted, whole or running off the bottom. No device is drawn and no bezel is needed
- On an upright frameless card (card / bleed) or a 3D device facing straight ahead (phone-front / phone-front-bleed), `callout` enlarges one part of the same screenshot (a row, a card, a
  button) and lays it over the screen: across both sides, or past the left or right side
- Or (phone-front / phone-tilt / phone, and the same with -bleed) on the screen of a bundled 3D phone, or tablet at the iPad sizes, that is no real product (scripts/phone.py), light or dark
  to suit the background
- With --compare, renders only a comparison image instead: the first slide that shows a screen in the official bezel
  (left out when it is not at hand) and on the 3D device in every layout, numbered side by side, to choose how to present
  the screens. --forms frameless shows the frameless layouts instead, --forms all every layout. Not a store image
- Exported PNGs have no transparency (RGB) and their sizes are checked (one summary line at the end)
- Headline language: `lang` in the config (e.g. "en", "ja", "zh-Hans", "zh-Hant", "ko"), or guessed from the
  headlines when absent. It sets <html lang>, the default fallback font and the line-break rules
- Fonts in `style.fonts`: reports letters of the titles and subtitles that the font does not have
- Header / search images: reports content that spills out of the safe area (outlined in red in the preview image)
- Screenshots: reports slides whose headline runs into the device, the frameless card, its callout or the 3D phone (overflowing lines hide behind it)
- Config mistakes (unknown sizes, missing bezels) and missing files are reported before anything is rendered
- Requires: Python 3 + Pillow, Google Chrome (or Playwright's Chromium)
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import html
import io
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait
from pathlib import Path

# Import data_home and pillow_check from this folder. Add it to sys.path ourselves so `python3 -I` (which leaves it out) works too
_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)
import pillow_check  # noqa: E402

pillow_check.require_pillow()
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import data_home  # noqa: E402
import font_letters  # noqa: E402
import phone  # noqa: E402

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


def font_notes(cfg: dict, base: Path, do_slides: bool, do_creatives: bool) -> list[str]:
    """Notes on letters of the titles and subtitles that their font (style.fonts) does not have.

    Such letters are drawn in the fallback font, so one headline would mix two typefaces. Reads only `title` and
    `subtitle`, not the text inside html / content_html. Call after check_config (the font files exist)
    """
    texts: dict[tuple[str, str], str] = {}  # (config key, font path) -> the text drawn with it

    def add(style: dict, spec: dict) -> None:
        fonts = style.get("fonts", {})
        if "html" in spec or spec.get("content_html"):
            return
        subtitle = spec.get("subtitle") or ""
        # As in the templates: titles and **emphasis** use bold, the rest of a subtitle regular (bold when there is none)
        parts = [("bold", (spec.get("title") or "") + "".join(re.findall(r"\*\*(.+?)\*\*", subtitle)))]
        parts.append(("regular" if fonts.get("regular") else "bold", re.sub(r"\*\*.+?\*\*", "", subtitle)))
        for key, text in parts:
            if fonts.get(key):
                place = (f"style.fonts.{key}", fonts[key])
                texts[place] = texts.get(place, "") + text.replace("**", "")  # the marks are not drawn

    style = cfg.get("style", {})
    if do_slides:
        for slide in cfg.get("slides", []):
            for spec in (slide, *(slide | sized for sized in slide.get("by_size", {}).values())):
                add(style | spec.get("style", {}), spec)
    if do_creatives:
        for _, spec in creative_specs(cfg).values():
            add(style, spec)
    notes = []
    for (key, path), text in texts.items():
        missing = font_letters.missing_letters(base / path, text)
        if missing is None:
            notes.append(f"Note: could not read which letters {path} ({key}) has. Check in the images that no headline mixes two typefaces")
        elif missing:
            shown = " ".join(missing[:20]) + (f" and {len(missing) - 20} more" if len(missing) > 20 else "")
            notes.append(
                f"Note: {path} ({key}) does not have these letters of the headlines: {shown}. They would be drawn in another"
                " font, mixing two typefaces. Remove style.fonts to use the default font for this language, and tell the user"
            )
    return notes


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
        # Once a page has failed for good, do not start the pages still waiting (each could take minutes to time out)
        wait([future for _, future in futures], return_when=FIRST_EXCEPTION)
        pool.shutdown(wait=False, cancel_futures=True)
        # Look at every page's result, not only those with a DOM, so a failure is never passed over
        doms = {job[1]: future.result() for job, future in futures}
    return {job[1]: doms[job[1]] for job in jobs if job[3]}


def checked_rgb(image: Image.Image, size: tuple[int, int], name: str) -> Image.Image:
    """Check the size of the image Chrome wrote and return it as RGB without transparency. Stops if the size is wrong"""
    if image.size != size:
        raise SystemExit(f"Wrong export size: {image.size} != {size} ({name})")
    # The App Store does not accept an alpha channel, so convert to RGB
    return image.convert("RGB")


CHROME_ATTEMPTS = 2  # a page Chrome fails to render is tried once more
CHROME_TIMEOUT = 180  # seconds given to each try (a page normally takes a few seconds)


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


def chrome_timeout(html_path: Path, attempts: int) -> str:
    """The message when Chrome did not finish in time in the last of `attempts` tries"""
    message = (
        f"Chrome did not finish rendering {html_path.name} within {CHROME_TIMEOUT} seconds, so it was stopped"
        f" ({attempts} tries). This happens when the Mac is very busy. Render again when it is less busy"
    )
    if sys.platform == "darwin" and platform.machine() == "x86_64":
        message += (
            ".\nThis Python is built for Intel (x86_64). On an Apple silicon Mac it makes Chrome run under Rosetta, which"
            " is slower; a Python for Apple silicon avoids this"
        )
    return message


# The mark the page's own check writes on <html> once it has run (after the images and fonts loaded). A DOM without it
# means Chrome took the screenshot before the page was ready: the check did not run, and the image may be off as well
CHECK_MARK = "data-overflow"


def check_missing(html_path: Path, attempts: int) -> str:
    """The message when the page's check never ran, in any of the tries"""
    return (
        f"The check in {html_path.name} did not run before Chrome took the screenshot ({attempts} tries): the page had"
        " not finished loading its images and fonts, so the headline check could not be done and the image may be off."
        " This happens when the Mac is very busy. Render again when it is less busy"
    )


# Every page notes on <html> the size it was first laid out at (the script is appended by write_page and removes itself,
# so it draws nothing). It must be the export size. By default headless Chrome lays a page out about 90px shorter than the
# window (the height of the browser's own toolbar) and grows it only when it takes the screenshot; when the Mac is busy,
# parts of the page in the added rows were not painted in time, and the image had an empty band at the bottom (#108)
VIEWPORT_MARK = "data-viewport"
VIEWPORT_SCRIPT = (
    '<script>document.documentElement.setAttribute("data-viewport", innerWidth + "x" + innerHeight);'
    "document.currentScript.remove()</script>"
)


def write_page(path: Path, page: str) -> None:
    """Write a page for render_html, with the script that notes its first layout size"""
    path.write_text(page + VIEWPORT_SCRIPT, encoding="utf-8")


def viewport_args(size: tuple[int, int]) -> list[str]:
    """Chrome arguments that give the page the whole export size from the start (a full screen of exactly that size)"""
    return ["--start-fullscreen", f"--screen-info={{{size[0]}x{size[1]}}}"]


def wrong_viewport(html_path: Path, size: tuple[int, int], viewport: str | None, attempts: int) -> str:
    """The message when a page was not laid out at the export size in the last of `attempts` tries"""
    return (
        f"Chrome laid out {html_path.name} at {viewport or 'an unknown size'} instead of {size[0]}x{size[1]} ({attempts} tries),"
        " so the bottom of the image could be missing. The image was not exported."
        ' Update Chrome (or put the path of a newer one in "chrome" in the config) and render again'
    )


def written_despite_exit(tmp: Path, stdout: bytes | None, stderr: bytes | None, dump_dom: bool) -> bool:
    """Whether a Chrome that ended with an error had already written everything (#115): it says how many bytes of the
    screenshot it wrote, the file is exactly that long and a whole PNG, and a DOM that is to be read reaches its end"""
    said = re.findall(r"^(\d+) bytes written to file (.+)$", (stderr or b"").decode("utf-8", errors="replace"), re.M)
    if not any(Path(path.strip()).name == tmp.name and tmp.is_file() and tmp.stat().st_size == int(size) for size, path in said):
        return False
    try:
        with Image.open(tmp) as image:
            if image.format != "PNG":
                return False
            image.load()
    except (OSError, SyntaxError, ValueError):  # Pillow's errors for a broken PNG
        return False
    return not dump_dom or (stdout or b"").rstrip().endswith(b"</html>")


def render_html(chrome: str, html_path: Path, out: Path, size: tuple[int, int], dump_dom: bool = False) -> str:
    """Render HTML to PNG with Chrome. With dump_dom, return the DOM after rendering (an HTML string); otherwise empty.

    The page (written by write_page) must have been laid out at the export size (VIEWPORT_MARK on <html>), and with
    dump_dom its check must have run (CHECK_MARK). If not, the page is rendered again, and if that does not help, this
    stops instead of passing an image that may be incomplete or unchecked. A Chrome that ends with an error only after it
    has written everything (written_despite_exit) passes, with the same checks
    """
    w, h = size
    tmp = out.with_suffix(".raw.png")
    problem = ""
    for _ in range(CHROME_ATTEMPTS):
        tmp.unlink(missing_ok=True)  # never take an image from an earlier run for this one's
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
            *viewport_args(size),
            f"--screenshot={tmp}",
            "--dump-dom",
            html_path.resolve().as_uri(),
        ]
        try:
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=CHROME_TIMEOUT)
        except subprocess.TimeoutExpired:
            result = None  # subprocess.run has already killed Chrome
        finally:
            shutil.rmtree(profile, ignore_errors=True)
        if result is None:
            problem = chrome_timeout(html_path, CHROME_ATTEMPTS)
        elif result.returncode != 0 and not written_despite_exit(tmp, result.stdout, result.stderr, dump_dom):
            # Under heavy load Chrome can hang while shutting down after it has written the page (its watchdog then ends it
            # with exit code 2). That passes when all of it was written; this one is not complete, or failed earlier
            problem = chrome_failure(cmd, result.returncode, result.stderr, CHROME_ATTEMPTS)
        else:
            dom = (result.stdout or b"").decode("utf-8", errors="replace")
            viewport = html_attribute(dom, VIEWPORT_MARK)
            if dump_dom and html_attribute(dom, CHECK_MARK) is None:
                # Chrome ended normally but before the page's check ran (seen under heavy load)
                problem = check_missing(html_path, CHROME_ATTEMPTS)
            elif viewport != f"{w}x{h}":
                problem = wrong_viewport(html_path, size, viewport, CHROME_ATTEMPTS)
            else:
                break
        tmp.unlink(missing_ok=True)
    else:
        raise SystemExit(problem)
    checked_rgb(Image.open(tmp), (w, h), out.name).save(out, optimize=True)
    tmp.unlink()
    return dom if dump_dom else ""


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


# How a slide shows its screen (`layout`, per slide or at the top level for every slide; default "bezel").
# "bezel" puts it in Apple's official bezel, upright and whole (never tilted, cropped or covered).
# "phone" and the other names starting with it put it on the bundled 3D phone (a tablet at the iPad sizes), which is no real product (phone.py).
# The others draw no device at all: the screen itself is a card with rounded corners (templates/slide.html).
# Each frameless form has the same one on the 3D device: card / phone-front, tilt / phone-tilt, depth / phone, and the same with -bleed
# (in this order in both families, so the comparison sheet can show them one above the other).
# A fixed set of the forms popular apps use most, not free placement
LAYOUTS = {
    "bezel": "in the official bezel, upright and whole",
    "phone-front": "3D phone (no real product), facing straight ahead, whole",
    "phone-front-bleed": "3D phone (no real product), facing straight ahead and large, running off the bottom",
    "phone-tilt": "3D phone (no real product), facing straight ahead, tilted, whole",
    "phone-tilt-bleed": "3D phone (no real product), facing straight ahead, tilted and large, running off the bottom",
    "phone": "3D phone (no real product), floating at an angle, whole",
    "phone-bleed": "3D phone (no real product), turned to one side and large, running off the bottom",
    "card": "frameless card, upright and whole",
    "bleed": "frameless card, large, running off the bottom",
    "tilt": "frameless card, tilted, whole",
    "tilt-bleed": "frameless card, tilted and large, running off the bottom",
    "depth": "frameless card, turned to one side in perspective, whole",
    "depth-bleed": "frameless card, turned to one side in perspective and large, running off the bottom",
}
LEANS = ("right", "left")

# Spans (`span` on a slide, not with the official bezel): the slide joins the next one, so the two read as one picture when the
# App Store shows them side by side. Each slide is still exported as its own PNG at the required size. A fixed set of
# the forms popular apps use most, not free placement
SPANS = {
    "backdrop": "the background (color and glows) runs on into the next slide; each slide keeps its own card",
    "card": "both slides' cards (or 3D devices) share one picture: one runs across the seam over the other, tilted the other way",
}
# Which slide of a card span holds the card that runs across the seam (`span_anchor`, default "first"). That card
# ("reach") leans away from the other slide and runs about 0.3 of a slide into it; the other slide's own card ("main",
# 0.7 of the slide's width, smaller than a bleed card) leans the other way, and the two overlap at the seam, the reaching card in front
SPAN_ANCHORS = ("first", "second")


def span_plan(slides: list[dict]) -> list[dict]:
    """Where each slide (already resolved for its size) sits in a span. One entry per slide:
    "group": (first slide index, number of slides) of the shared background, or None,
    "card": index of the slide with `span: card` (itself or the one before) when the slide is in a card span, or None,
    "anchor": the span_anchor of that card span.
    Slides joined by `span` (either form) form one background group; a card span covers its slide and the next"""
    plan = [{"group": None, "card": None} for _ in slides]
    start = 0
    while start < len(slides):
        end = start
        while end < len(slides) - 1 and is_one_of(slides[end].get("span"), SPANS):
            end += 1
        if end > start:
            for index in range(start, end + 1):
                plan[index]["group"] = (start, end - start + 1)
        start = end + 1
    for index, slide in enumerate(slides[:-1]):
        if slide.get("span") == "card":
            anchor = slide.get("span_anchor", "first")
            anchor = anchor if is_one_of(anchor, SPAN_ANCHORS) else "first"
            for pair_index in (index, index + 1):
                plan[pair_index] |= {"card": index, "anchor": anchor}
    return plan


def span_problems(cfg: dict, slides: list[dict]) -> list[tuple[int, str]]:
    """Mistakes in the spans of one size: [(slide index, message)]"""
    problems = []
    anchors = " / ".join(SPAN_ANCHORS)
    for index, slide in enumerate(slides):
        span = slide.get("span")
        if span is None:
            if "span_anchor" in slide:
                problems.append((index, f"span_anchor goes with span card and must be one of {anchors}: {slide['span_anchor']!r}"))
            continue
        if not is_one_of(span, SPANS):
            problems.append((index, f"span must be one of {' / '.join(SPANS)}: {span!r}"))
            continue
        if index == len(slides) - 1:
            problems.append((index, "span joins a slide to the next one, but this is the last slide. Move span to the slide before"))
            continue
        for pair_index, other in ((index, slide), (index + 1, slides[index + 1])):
            if "html" in other or slide_layout(cfg, other) == "bezel":
                which = "this slide" if pair_index == index else "the next slide"
                frameless = " / ".join(key for key in LAYOUTS if key != "bezel")
                problems.append((index, f"span works only between slides without the official bezel (layout {frameless}), and {which} is not one. The official bezel is never cut at the seam"))
                break
            if span == "card" and slide_layout(cfg, other) in (*phone.FRONT_LAYOUTS, *phone.TILT_LAYOUTS):
                which = "this slide" if pair_index == index else "the next slide"
                problems.append((index, (
                    f"span card draws two 3D devices turned at an angle, so it does not go with a device facing straight ahead, upright or tilted (layout {slide_layout(cfg, other)}, {which})."
                    " Use layout phone-bleed or phone on both slides, or use span backdrop to join only the background"
                )))
                break
            if span == "card" and slide_layout(cfg, other).startswith("depth"):
                which = "this slide" if pair_index == index else "the next slide"
                problems.append((index, (
                    f"span card draws the two screenshots as flat tilted cards, so it does not go with layout depth / depth-bleed ({which})."
                    " Use layout card, bleed, tilt or tilt-bleed on both slides, or use span backdrop to join only the background"
                )))
                break
        else:
            on_device = [slide_layout(cfg, other) in phone.LAYOUTS for other in (slide, slides[index + 1])]
            if span == "card" and on_device[0] != on_device[1]:
                which = "this slide" if on_device[0] else "the next slide"
                problems.append((index, (
                    f"span card joins two 3D devices or two flat cards, not one of each (only {which} is on the 3D phone or tablet)."
                    " Use layout phone-bleed or phone on both slides, or card, bleed, tilt or tilt-bleed on both"
                )))
        anchor = slide.get("span_anchor")
        if anchor is not None and (span != "card" or not is_one_of(anchor, SPAN_ANCHORS)):
            problems.append((index, f"span_anchor goes with span card and must be one of {anchors}: {anchor!r}"))
        if span == "card" and index > 0 and slides[index - 1].get("span") == "card":
            problems.append((index, "a slide can take part in only one card span. Use span backdrop here, or leave a slide between the two card spans"))
    plan = span_plan(slides)
    for index, slide in enumerate(slides):
        if plan[index]["card"] is not None and "callout" in slide:
            problems.append((index, "callout cannot go on a slide of a card span (its card is drawn with the other slide's card). Move the callout to a slide outside the span, or remove span"))
    return problems


def span_style_cfg(cfg: dict, slide: dict) -> dict:
    """The config with a slide's own style merged in (as for the slide itself), for the background of a span"""
    if "style" not in slide:
        return cfg
    merged = cfg.get("style", {}) | slide["style"]
    if "colors" in slide["style"]:
        merged["colors"] = cfg.get("style", {}).get("colors", {}) | slide["style"]["colors"]
    return cfg | {"style": merged}


def span_html(cfg: dict, base: Path, slides: list[dict], plan: list[dict], index: int,
              size_key: str = "6.9", phone_tone: str | None = None) -> tuple[str, str]:
    """(SPAN_BACKDROP, SPAN_CARD) of a slide in templates/slide.html: the shared scene, shifted to this slide's place"""
    backdrop = card = ""
    group = plan[index]["group"]
    if group:
        start, count = group
        style = style_values(span_style_cfg(cfg, slides[start]), base)
        backdrop = (
            f'<div class="span-backdrop" style="--span-n: {count}; --span-i: {index - start};'
            f' background-color: {style["BG"]}; background-image: {style["GLOWS"]}"></div>'
        )
    owner = plan[index]["card"]
    if owner is not None:
        # The slide holding the reaching card and the other slide; both cards are drawn on both slides (the main card
        # first, so the reaching card is in front where they overlap)
        reach, main = (owner, owner + 1) if plan[index]["anchor"] == "first" else (owner + 1, owner)
        if slide_layout(cfg, slides[owner]) in phone.LAYOUTS:
            cards = phone.span_html(base / slides[reach]["screenshot"], base / slides[main]["screenshot"], plan[index]["anchor"],
                                    phone_tone or "light", SIZE_PRESETS[size_key][0], phone.device_for(size_key))
        else:
            cards = (
                frameless_card(base / slides[main]["screenshot"]).replace('class="frameless-card"', 'class="frameless-card span-main"', 1)
                + frameless_card(base / slides[reach]["screenshot"]).replace('class="frameless-card"', 'class="frameless-card span-reach"', 1)
            )
        card = f'<div class="span-stage span-anchor-{plan[index]["anchor"]}" style="--span-n: 2; --span-i: {index - owner}">{cards}</div>'
    return backdrop, card


def slide_layout(cfg: dict, slide: dict) -> str:
    """The layout of a slide (already resolved for its size): its own, else the config's, else "bezel" """
    return slide.get("layout", cfg.get("layout", "bezel"))


def needs_bezel(cfg: dict, size_key: str) -> bool:
    """Whether any slide at that size goes in a device frame (is not html and not frameless)"""
    return any(
        "html" not in effective and slide_layout(cfg, effective) == "bezel"
        for effective in (slide_for_size(slide, size_key) for slide in cfg.get("slides", []))
    )


def creative_specs(cfg: dict) -> dict[str, tuple[str, dict]]:
    """{frame: (place in the config, spec)} of the header / search images to render. Also reads the old top-level `universal` key"""
    specs = {kind: (f"creatives.{kind}", spec) for kind, spec in cfg.get("creatives", {}).items()}
    if "universal" in cfg and "universal" not in specs:
        specs["universal"] = ("universal", cfg["universal"])
    return specs


def is_one_of(value: object, allowed) -> bool:
    """Whether a config value is one of the allowed names (a list or other non-string is not, instead of failing)"""
    return isinstance(value, str) and value in allowed


def check_config(cfg: dict, base: Path, do_slides: bool, do_creatives: bool, only_size: str | None, config_path: Path) -> None:
    """Check the config for mistakes and missing files before rendering. If any are found, list what to fix and stop.

    Called before creating the output folder or looking for Chrome
    """
    problems: list[str] = []
    examples = PLUGIN_DIR / "examples/config.example.json"
    lang = cfg.get("lang")
    if lang is not None and not (isinstance(lang, str) and LANG_PATTERN.fullmatch(lang)):
        problems.append(f'lang must be a language tag like "en", "ja", "zh-Hans", "zh-Hant" or "ko": {lang!r}')
    layouts_known = " / ".join(LAYOUTS)
    if "layout" in cfg and not is_one_of(cfg["layout"], LAYOUTS):
        problems.append(f"layout must be one of {layouts_known}: {cfg['layout']!r}")
    if "phone_color" in cfg and not is_one_of(cfg["phone_color"], phone.COLORS):
        problems.append(f"phone_color must be one of {' / '.join(phone.COLORS)}: {cfg['phone_color']!r}")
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
            if "phone_color" in slide or any("phone_color" in v for v in slide.get("by_size", {}).values()):
                problems.append(f"{name}{note}: phone_color goes at the top level of the config, not on a slide (the phone has one color in the whole set)")
            for size_key in targets:
                effective = slide_for_size(slide, size_key)
                by_size = slide.get("by_size", {}).get(size_key, {})
                for key, allowed in (("layout", LAYOUTS), ("lean", LEANS)):
                    if key in effective and not is_one_of(effective[key], allowed) and f"{name}.{key}" not in seen:
                        seen.add(f"{name}.{key}")
                        problems.append(f"{name}{note}: {key} must be one of {' / '.join(allowed)}: {effective[key]!r}")
                # A lean left over from the slide's other layout is fine when by_size switches this size to a straight one
                if ("lean" in by_size or ("lean" in slide and "layout" not in by_size)) and "html" not in effective and is_one_of(slide_layout(cfg, effective), phone.FRONT_LAYOUTS) and f"{name}.lean" not in seen:
                    seen.add(f"{name}.lean")
                    problems.append(
                        f"{name}{note}: layout {slide_layout(cfg, effective)} faces straight ahead and has no side to lean to."
                        " Remove lean, or use phone-tilt / phone-tilt-bleed to tilt the device, or phone / phone-bleed to turn it to one side"
                    )
                if "callout" in effective and f"{name}.callout" not in seen:
                    found = callout_problems(effective, slide_layout(cfg, effective), base)
                    if found:
                        seen.add(f"{name}.callout")
                        problems.extend(f"{name}{note}: {p}" for p in found)
                if "html" not in effective:
                    for key in ("screenshot", "title"):
                        if key not in effective and f"{name}.{key}" not in seen:
                            seen.add(f"{name}.{key}")
                            problems.append(
                                f"{name}{note} has no {key}. A slide that shows a screen needs screenshot and title"
                                " (for a slide without a screen, write html instead)"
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
    if do_slides:
        for size_key in targets:
            on_phone = [
                (index, slide) for index, slide in enumerate(slide_for_size(slide, size_key) for slide in cfg.get("slides", []))
                if "html" not in slide and is_one_of(slide_layout(cfg, slide), phone.LAYOUTS)
            ]
            for index, slide in on_phone:
                shot = slide.get("screenshot")
                if isinstance(shot, str) and (base / shot).is_file():
                    found = phone.screenshot_problem(base / shot, slide_layout(cfg, slide), phone.device_for(size_key))
                    label = f"slides[{index}] (slide {index + 1}, name: {slide.get('name', 'slide')}): {found}"
                    if found and label not in seen:
                        seen.add(label)
                        problems.append(label)
        for size_key in targets:
            slides = [slide_for_size(slide, size_key) for slide in cfg.get("slides", [])]
            for index, message in span_problems(cfg, slides):
                label = f"slides[{index}] (slide {index + 1}, name: {slides[index].get('name', 'slide')}): {message}"
                if label not in seen:
                    seen.add(label)
                    problems.append(label)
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

def frameless_card(screenshot: Path) -> str:
    """HTML of a frameless card: the screenshot as is, with zero-size marks at its corners for the overlap check"""
    with Image.open(screenshot) as shot:
        ratio = shot.width / shot.height
    corners = "".join(f'<i class="frameless-corner corner-{c}"></i>' for c in ("tl", "tr", "br", "bl"))
    return f'<div class="frameless-card" style="--ratio: {ratio:.6f}"><img src="{screenshot.resolve().as_uri()}" alt="">{corners}</div>'


def frameless_classes(layout: str, lean: str) -> str:
    """The state of <body> for a frameless layout (slide_page puts it in class and data-state; templates/slide.html reads it)"""
    classes = ["", "layout-frameless"]
    if layout in ("bleed", "tilt-bleed"):
        classes.append("layout-bleed")
    if layout in ("tilt", "tilt-bleed"):
        classes.append("layout-tilted")
        if lean == "left":
            classes.append("layout-lean-left")
    if layout in ("depth", "depth-bleed"):
        classes.append("layout-depth")
        if layout == "depth-bleed":
            classes.append("layout-bleed")
        if lean == "left":
            classes.append("layout-lean-left")
    return " ".join(classes)


# UI callout: one part of the same screenshot, enlarged and laid over the card so the slide points at one feature.
# `callout` (per slide, at most one): {"crop": [x, y, width, height] in the screenshot's pixels, "place": a name below}.
# The part is cut from the slide's own screenshot, so it is always the app's real screen (no made-up UI). Only on
# upright screens (CALLOUT_LAYOUTS: frameless cards and the 3D device facing straight ahead, not tilted): the official bezel is never
# covered, and on a tilted card the part would run off the image. The look (size, corner radius, edge, shadow) is fixed and takes no numbers
CALLOUT_PLACES = {
    "across": "enlarged to run past both sides of the card, at the part's own height",
    "left": "enlarged 1.5x, running a little past the card's left side, at the part's own height",
    "right": "enlarged 1.5x, running a little past the card's right side, at the part's own height",
}
CALLOUT_ACROSS_WIDTH = 1.1  # share of the card width (a bleed card is 88% of the canvas: the band leaves a margin on both sides)
CALLOUT_SIDE_SCALE = 1.5
CALLOUT_SIDE_OUT = 0.04  # how far a side callout runs past the card's side, as a share of the card width
# On the 3D device the part has to pass the rim and the buttons too, so it is a little larger there
CALLOUT_DEVICE_ACROSS = 1.094  # across: share of the device's width (on phone-front-bleed, a margin of 1.8% of the canvas on both sides)
CALLOUT_DEVICE_SCALE = 1.68  # left / right
CALLOUT_DEVICE_OUT = 0.026  # left / right: how far past the device's side, as a share of its width
CALLOUT_LAYOUTS = ("card", "bleed", *phone.FRONT_LAYOUTS)
# How far down the clock and battery reach in a screenshot, as a share of its height (a callout over them hides half of them)
STATUS_BAR = {"phone": 0.045, "tablet": 0.017}
CALLOUT_ACROSS_MIN = 0.6  # across: the part is at least this share of the screenshot's width (a row or a card)
CALLOUT_SIDE_MAX = 0.4  # left / right: the part is at most this share of the screenshot's width (a button, a number)
CALLOUT_EXAMPLE = '"callout": {"crop": [x, y, width, height], "place": "across"}'


def callout_problems(slide: dict, layout: str, base: Path) -> list[str]:
    """What is wrong with a slide's callout (the slide already resolved for its size), each with how to fix it"""
    callout = slide["callout"]
    if "html" in slide:
        return ["callout needs a screen, and a slide written in html has none. Remove callout, or show a screenshot"]
    if isinstance(callout, list):
        return [f"callout takes one part per slide (an object, not a list): {CALLOUT_EXAMPLE}"]
    if layout not in CALLOUT_LAYOUTS:
        if layout == "bezel":
            why = "nothing may cover Apple's official bezel (Apple's marketing guidelines)"
        elif layout in ("tilt", "tilt-bleed"):
            why = "on a tilted card the enlarged part would run off the image"
        elif layout in ("depth", "depth-bleed"):
            why = "on a card turned in perspective the enlarged part, laid flat, would not match the card"
        elif layout in phone.TILT_LAYOUTS:
            why = "on a tilted 3D device the enlarged part would run off the image"
        elif layout in phone.LAYOUTS:
            why = "on a 3D device turned to one side the enlarged part, laid flat, would not match the screen"
        else:
            why = f"it is made for upright screens, not {layout}"
        instead = " or ".join(phone.FRONT_LAYOUTS if layout in phone.LAYOUTS else CALLOUT_LAYOUTS[:2])
        return [f"callout works only with layout {' / '.join(CALLOUT_LAYOUTS)}: {why}. Set layout to {instead}, or remove callout"]
    if not isinstance(callout, dict):
        return [f"callout must be an object: {CALLOUT_EXAMPLE}"]
    problems = []
    unknown = sorted(set(callout) - {"crop", "place"})
    if unknown:
        problems.append(f"callout takes only crop and place (the look is fixed): {', '.join(unknown)}")
    place = callout.get("place")
    if not is_one_of(place, CALLOUT_PLACES):
        problems.append(f"callout.place must be one of {' / '.join(CALLOUT_PLACES)}: {place!r}")
    crop = callout.get("crop")
    if not (isinstance(crop, list) and len(crop) == 4 and all(type(v) is int and v >= 0 for v in crop) and crop[2] > 0 and crop[3] > 0):
        problems.append(
            f"callout.crop must be [x, y, width, height] in the screenshot's pixels (whole numbers, width and height above 0): {crop!r}"
        )
        return problems
    path = base / slide.get("screenshot", "")
    if not path.is_file():
        return problems
    with Image.open(path) as shot:
        sw, sh = shot.size
    x, y, w, h = crop
    if x + w > sw or y + h > sh:
        problems.append(f"callout.crop {crop} runs outside the screenshot ({sw}x{sh}). Keep it inside the image")
    elif place == "across" and w < sw * CALLOUT_ACROSS_MIN:
        problems.append(
            f"callout.crop is {w}px wide, under {CALLOUT_ACROSS_MIN:.0%} of the screenshot ({sw}px). across is for a row or a card"
            " that spans the screen; for a smaller part use left or right"
        )
    elif place in ("left", "right") and w > sw * CALLOUT_SIDE_MAX:
        problems.append(
            f"callout.crop is {w}px wide, over {CALLOUT_SIDE_MAX:.0%} of the screenshot ({sw}px). {place} is for a small part"
            " (a button, a number, a label); for a row or a card use across"
        )
    return problems


def callout_size_note(slide: dict, size_key: str) -> str | None:
    """A note when a size swaps in its own screenshot (by_size) but keeps the slide's callout: crop is in the pixels of
    the slide's screenshot, so on another image it may cut a different part (a crop outside the image already stops)"""
    by_size = slide.get("by_size", {}).get(size_key, {})
    if "screenshot" in by_size and "callout" not in by_size and "callout" in slide:
        return (
            f"{slide.get('name', 'slide')} uses its own screenshot at {size_key} (by_size) but the slide's callout."
            f" callout.crop is in the pixels of one screenshot, so it may cut a different part of {by_size['screenshot']}."
            f' Write the callout for that screenshot in by_size too ("by_size": {{"{size_key}": {{"callout": …}}}})'
        )
    return None


def callout_covers_clock(screenshot: Path, callout: dict, zoom: float, device: str) -> bool:
    """Whether an enlarged part reaches up over the clock and battery of the screenshot"""
    with Image.open(screenshot) as shot:
        height = shot.height
    _, y, _, h = callout["crop"]
    return y + h / 2 - h * zoom / 2 < height * STATUS_BAR[device]


def callout_html(screenshot: Path, callout: dict, layout: str, canvas_width: int, device: str) -> tuple[str, float]:
    """(HTML of a callout layer, how many times the part is enlarged). The layer has the geometry of the card or of the
    3D device's screen, is not clipped, and holds the enlarged part, centered at its own height, with zero-size marks at
    its corners for the overlap check"""
    with Image.open(screenshot) as shot:
        sw, sh = shot.size
    x, y, w, h = callout["crop"]
    place = callout["place"]
    # All in shares of the screen's width
    across, scale, past = CALLOUT_ACROSS_WIDTH, CALLOUT_SIDE_SCALE, CALLOUT_SIDE_OUT
    if layout in phone.FRONT_LAYOUTS:
        rim = phone.rim_share(layout, device)
        across, scale, past = CALLOUT_DEVICE_ACROSS * (1 + 2 * rim), CALLOUT_DEVICE_SCALE, rim + CALLOUT_DEVICE_OUT * (1 + 2 * rim)
    width = across if place == "across" else scale * w / sw
    cx = {"across": 0.5, "left": width / 2 - past, "right": 1 + past - width / 2}[place]
    cy = (y + h / 2) / sh
    corners = "".join(f'<i class="frameless-corner corner-{c}"></i>' for c in ("tl", "tr", "br", "bl"))
    style = (
        f"left: {cx * 100:.4f}%; top: {cy * 100:.4f}%; width: {width * 100:.4f}%; aspect-ratio: {w} / {h}; "
        f"--zoom: {width * sw / w:.6f}"
    )
    img = (
        f'<img src="{screenshot.resolve().as_uri()}" alt="" '
        f'style="width: {sw / w * 100:.4f}%; left: {-x / w * 100:.4f}%; top: {-y / h * 100:.4f}%">'
    )
    if layout in phone.FRONT_LAYOUTS:
        left, top, box_w, box_h = phone.screen_box(layout, canvas_width, device)
        layer = (f'class="phone-overlay{" phone-overlay-tablet" if device == "tablet" else ""}"'
                 f' style="left: {left:.2f}px; top: {top:.2f}px; width: {box_w:.2f}px; height: {box_h:.2f}px; --cw: {box_w:.2f}px"')
    else:
        layer = f'class="frameless-card frameless-overlay" style="--ratio: {sw / sh:.6f}"'
    return f'<div {layer}><div class="frameless-callout callout-{place}" style="{style}">{img}{corners}</div></div>', width * sw / w


def slide_page(cfg: dict, base: Path, slide: dict, canvas: tuple[int, int], name: str, state: str, device_html: str,
               span_backdrop: str = "", span_card: str = "", device_ratio: str = "auto") -> str:
    """The page of a slide that shows a screen (templates/slide.html; the slide already resolved for its size).

    To restyle one slide, its style (colors, glows) overrides the global style, and background_html (an HTML fragment
    behind the device and headline) and extra_css are added. The name and the state (the layout's classes, each with a space
    before it) are classes of <body> for extra_css; the template itself reads the state from data-state, so a slide may
    have any name"""
    base_uri = base.resolve().as_uri()

    def read_part(key: str) -> str:
        path = slide.get(key)
        return (base / path).read_text(encoding="utf-8").replace("{{BASE}}", base_uri) if path else ""

    return fill_template("slide.html", style_values(span_style_cfg(cfg, slide), base) | {
        "BACKGROUND_HTML": read_part("background_html"),
        "EXTRA_CSS": read_part("extra_css"),
        "SLIDE_CLASS": name + state,
        "SLIDE_STATE": state.strip(),
        "W": str(canvas[0]),
        "H": str(canvas[1]),
        "TITLE": rich_text(slide["title"]),
        "SUBTITLE": rich_text(slide.get("subtitle", "")),
        "DEVICE_HTML": device_html,
        "SPAN_BACKDROP": span_backdrop,
        "SPAN_CARD": span_card,
        "DEVICE_RATIO": device_ratio,
    })


def phone_color(cfg: dict, base: Path, work: Path, chrome: str) -> str | None:
    """The color of the 3D phone in this set (None when no slide shows it). Unless the config names one, it follows the
    background: each slide that shows the phone is drawn once with only its background, and the lightness around the
    phone is measured, so background images and glows count too. Always measured at the first size in the config that
    shows the phone (or the tablet), so every size, iPhone and iPad alike (also with --size), gets the same color"""
    for size_key in cfg.get("sizes", ["6.9"]):
        sized = [slide_for_size(slide, size_key) for slide in cfg["slides"]]
        shown = [index for index, slide in enumerate(sized) if "html" not in slide and slide_layout(cfg, slide) in phone.LAYOUTS]
        if shown and size_key in SIZE_PRESETS:
            break
    else:
        return None
    wanted = cfg.get("phone_color", "auto")
    if wanted != "auto":
        print(f"  Phone color: {wanted} (phone_color in the config)")
        return wanted
    canvas = SIZE_PRESETS[size_key]
    plan = span_plan(sized)
    pages: dict[str, Path] = {}
    for index in shown:
        slide = sized[index]
        # The slide's name matters only to its own CSS; without any, slides with the same background are drawn once
        own = html.escape(slide.get("name", "slide")) if slide.get("extra_css") or slide.get("background_html") else ""
        device = phone.device_html(base / slide["screenshot"], slide_layout(cfg, slide), slide.get("lean", "right"), "light", canvas[0], phone.device_for(size_key))
        page = slide_page(cfg, base, slide | {"title": "", "subtitle": ""}, canvas, own, " layout-phone phone-probe",
                          re.sub(r'<img [^>]*>', "", device), span_html(cfg, base, sized, plan, index, size_key)[0])
        if page not in pages:
            html_path = work / f"phone_background_{index + 1}.html"
            write_page(html_path, page)
            pages[page] = work / f"phone_background_{index + 1}.png"
            queue_render(html_path, pages[page], canvas, dump_dom=True)
        sized[index] = slide | {"_page": page}
    doms = flush_renders(chrome)
    lightness = {}
    for page, out in pages.items():
        with Image.open(out) as image:
            lightness[page] = phone.background_lightness(image, phone.outline_points(html_attribute(doms[out], "data-outline")))
    values = [lightness[sized[index]["_page"]] for index in shown]
    color = phone.pick_color(values)
    print(f"  Phone color: {color} (chosen for the {'dark' if color == 'light' else 'light'} background; to set it yourself, write phone_color)")
    return color


def render_slides(cfg: dict, base: Path, out_dir: Path, work: Path, chrome: str, only_size: str | None) -> list[Path]:
    outputs = []
    sizes = cfg.get("sizes", ["6.9"])
    phone_tone = phone_color(cfg, base, work, chrome)
    for size_key in sizes:
        if only_size and size_key != only_size:
            continue
        canvas = SIZE_PRESETS[size_key]
        bezel = resolve_bezel(base, cfg["bezels"][size_key]) if needs_bezel(cfg, size_key) else None
        size_dir = out_dir / (f"screenshots_{size_key}" if size_key.startswith("ipad") else f"screenshots_{size_key}inch")
        size_dir.mkdir(parents=True, exist_ok=True)
        # Slides joined by span share a scene drawn on each of them (span_html)
        sized = [slide_for_size(slide, size_key) for slide in cfg["slides"]]
        plan = span_plan(sized)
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
                write_page(html_path, page)
                queue_render(html_path, out, canvas)
                outputs.append(out)
                print(f"  {out.relative_to(out_dir)}")
                continue
            layout = slide_layout(cfg, slide)
            slide_state = ""
            if layout == "bezel":
                device = composite_device(base / slide["screenshot"], bezel)
                device_path = work / f"device_{size_key}_{index}.png"
                device.save(device_path)
                device_html = f'<img src="{device_path.resolve().as_uri()}" alt="">'
            elif layout in phone.LAYOUTS:
                device_html = phone.device_html(base / slide["screenshot"], layout, slide.get("lean", "right"), phone_tone, canvas[0], phone.device_for(size_key))
                slide_state = " layout-phone"
            else:
                device_html = frameless_card(base / slide["screenshot"])
                slide_state = frameless_classes(layout, slide.get("lean", "right"))
            if "callout" in slide:
                form = phone.device_for(size_key)
                layer, zoom = callout_html(base / slide["screenshot"], slide["callout"], layout, canvas[0], form)
                device_html += layer
                note = callout_size_note(cfg["slides"][index - 1], size_key)
                if note:
                    print(f"  Note: {note}")
                if callout_covers_clock(base / slide["screenshot"], slide["callout"], zoom, form):
                    print(
                        f"  Note: the callout of {slide.get('name', 'slide')} covers the clock and status bar of the screen at {size_key}."
                        " Leave the callout out at that size (write it in by_size of the other sizes only), or enlarge a part further down"
                    )
            span_backdrop, span_card = span_html(cfg, base, sized, plan, index - 1, size_key, phone_tone)
            if span_card:
                # In a card span, both cards are drawn in the shared scene (span_html), not in the slide's device area
                device_html = ""
            page = slide_page(cfg, base, slide, canvas, html.escape(slide.get("name", "slide")), slide_state, device_html,
                              span_backdrop, span_card, f"{device.width / device.height:.6f}" if layout == "bezel" else "auto")
            html_path = work / f"slide_{size_key}_{index}.html"
            write_page(html_path, page)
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


# ───────────── Comparison sheet (--compare) ─────────────

COMPARE_TILE_W = 440  # width of one slide on the sheet
COMPARE_LABEL_H = 130  # number, layout name and its description under each slide
COMPARE_PAD = 32
COMPARE_NOTE_H = 80
COMPARE_PER_ROW = 4


def size_label(size_key: str) -> str:
    """How a size is named in output names: 6.9inch, ipad13"""
    return size_key if size_key.startswith("ipad") else f"{size_key}inch"


# What the comparison sheet shows (--forms): the official bezel and the 3D device, the frameless layouts, or everything
COMPARE_FORMS = ("device", "frameless", "all")


def compare_slides(cfg: dict, base: Path, size_key: str, forms: str = "device") -> tuple[list[dict], str | None]:
    """The slides of the comparison sheet: the first slide that shows a screen, once in every layout of `forms` (in LAYOUTS
    order, so a layout added there shows up here too). Its own layout, lean, callout and span are dropped. A screenshot of
    another shape than the 3D device's screen gets the frameless layouts in place of the 3D ones.

    The bezel is left out when that size's bezel is not at hand (it is fetched after it is chosen).
    Returns (slides, why the bezel was left out, or None)
    """
    source = next((slide for slide in cfg.get("slides", []) if "html" not in slide_for_size(slide, size_key)), None)
    if source is None:
        raise SystemExit(
            "--compare needs a slide that shows a screen (screenshot and title), but every slide in the config is html"
        )
    slide = {key: value for key, value in slide_for_size(source, size_key).items() if key not in ("layout", "lean", "callout", "span", "span_anchor", "by_size", "name")}
    bezels = cfg.get("bezels")
    missing = None
    if not isinstance(bezels, dict) or not isinstance(bezels.get(size_key), str):
        missing = f"the config has no bezel for {size_key} yet"
    else:
        try:
            resolve_bezel(base, bezels[size_key])
        except SystemExit:
            missing = f"the bezel is not downloaded yet ({bezels[size_key]})"
    layouts = [layout for layout in LAYOUTS if layout != "bezel" or not (missing or forms == "frameless")]
    shot = base / slide.get("screenshot", "")
    if shot.is_file() and phone.screenshot_problem(shot, phone.LAYOUTS[0], phone.device_for(size_key)):
        # Not on the 3D phone or tablet: a screenshot of another shape than its screen
        layouts = [layout for layout in layouts if layout not in phone.LAYOUTS]
    elif forms != "all":
        layouts = [layout for layout in layouts if layout == "bezel" or (layout in phone.LAYOUTS) == (forms == "device")]
    if forms == "frameless":
        missing = None  # the bezel is not wanted on this sheet, so there is nothing to say about it
    return [slide | {"name": layout, "layout": layout} for layout in layouts], missing


def compare_grid(count: int) -> tuple[int, int]:
    """(columns, rows) of the sheet: up to COMPARE_PER_ROW a row, rows as even as possible (7 → 4 + 3, 5 → 3 + 2)"""
    rows = -(-count // COMPARE_PER_ROW)
    return -(-count // rows), rows


def compare_places(layouts: list[str]) -> tuple[int, int, dict[int, int]]:
    """(columns, rows, {tile index: the column it starts at}) of the sheet. With both the 3D and the frameless layouts,
    each family has a row of its own, the same form one above the other: bezel and 3D, then frameless"""
    flat = [index for index, layout in enumerate(layouts) if layout != "bezel" and layout not in phone.LAYOUTS]
    if not flat or len(flat) == len(layouts) or not any(layout in phone.LAYOUTS for layout in layouts):
        return *compare_grid(len(layouts)), {}
    cols = max(flat[0], len(flat))
    return cols, 2, {flat[0]: cols - len(flat) + 1}


def compare_sheet(shots: list[Path], size_key: str, note: str | None, out: Path, work: Path, chrome: str) -> None:
    """Lay the slides side by side, numbered, with the layout's name and description under each (templates/compare.html)"""
    canvas = SIZE_PRESETS[size_key]
    descriptions = {name: text.replace("3D phone", f"3D {phone.device_for(size_key)}") for name, text in LAYOUTS.items()}
    cols, rows, starts = compare_places([shot.stem.split("_", 1)[1] for shot in shots])
    tile_h = round(COMPARE_TILE_W * canvas[1] / canvas[0])
    note_h = COMPARE_NOTE_H if note else 0
    width = COMPARE_PAD + cols * (COMPARE_TILE_W + COMPARE_PAD)
    height = COMPARE_PAD * 2 + note_h + rows * (tile_h + COMPARE_LABEL_H) + (rows - 1) * COMPARE_PAD
    place = {number: f' style="grid-column-start: {column}"' for number, column in starts.items()}
    tiles = "".join(
        f'<div class="tile"{place.get(number - 1, "")}><img src="{shot.resolve().as_uri()}" alt="">'
        f'<div class="label"><b>{number}. {html.escape(shot.stem.split("_", 1)[1])}</b>'
        f'<span>{html.escape(descriptions[shot.stem.split("_", 1)[1]])}</span></div></div>'
        for number, shot in enumerate(shots, start=1)
    )
    page = fill_template("compare.html", {
        "W": str(width), "H": str(height), "PAD": str(COMPARE_PAD), "COLS": str(cols),
        "TILE_W": str(COMPARE_TILE_W), "TILE_H": str(tile_h), "LABEL_H": str(COMPARE_LABEL_H), "NOTE_H": str(note_h),
        "NOTE": f'<p class="note">{html.escape(note)}</p>' if note else "", "TILES": tiles,
    })
    html_path = work / "compare.html"
    write_page(html_path, page)
    render_html(chrome, html_path, out, (width, height))


def render_compare(cfg: dict, base: Path, out_dir: Path, work: Path, chrome: str, size_key: str, forms: str = "device") -> Path:
    """Render the comparison sheet of one size: _compare_layouts_<size>.png in the output folder (not a store image;
    _compare_frameless_ or _compare_all_ with --forms, so one sheet does not replace another)"""
    slides, missing = compare_slides(cfg, base, size_key, forms)
    cmp_cfg = cfg | {"slides": slides, "sizes": [size_key]}
    shots_dir = work / "compare"
    listing = io.StringIO()
    with contextlib.redirect_stdout(listing):
        shots = render_slides(cmp_cfg, base, shots_dir, work, chrome, size_key)
    # Pass on the notes about the headline (they hold for the real slide too), not the list of intermediate images
    for line in listing.getvalue().splitlines():
        if "Note:" in line:
            print(line)
    note = None
    if missing:
        note = (
            f"Official bezel: not shown ({missing}). It puts the screen upright and whole in Apple's iPhone / iPad"
            " frame, like the README sample"
        )
    out = out_dir / f"_compare_{'layouts' if forms == 'device' else forms}_{size_label(size_key)}.png"
    compare_sheet(shots, size_key, note, out, work, chrome)
    names = ", ".join(f"{number}. {shot.stem.split('_', 1)[1]}" for number, shot in enumerate(shots, start=1))
    print(f"  {out.name}: {names}")
    if missing:
        print(f"  Note: the official bezel is left out ({missing}). Fetch bezels only if it is chosen")
    if forms != "frameless" and not any(slide["layout"] in phone.LAYOUTS for slide in slides):
        wanted = "tablet is left out (it takes only portrait iPad 13-inch screenshots)" if phone.device_for(size_key) == "tablet" else "phone is left out (it takes only portrait iPhone screenshots)"
        print(f"  Note: the 3D {wanted}")
    return out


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
        write_page(html_path, fill_template("creative.html", values | {"SHOW_SAFE": "block" if show_safe else "none"}))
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


def compare(cfg: dict, base: Path, config_path: Path, args: argparse.Namespace) -> None:
    """--compare: check the config as the comparison will use it, then render the comparison sheet"""
    planned_parts(cfg, "slides", config_path)
    sizes = cfg.get("sizes", ["6.9"])
    size_key = args.size or (sizes[0] if isinstance(sizes, list) and sizes else "6.9")
    slides, _ = compare_slides(cfg, base, size_key) if size_key in SIZE_PRESETS else ([], None)
    # The layout is not chosen yet: the config's own layout and bezels for the other sizes do not matter here
    cmp_cfg = {key: value for key, value in cfg.items() if key != "layout"} | {"slides": slides or cfg.get("slides", []), "sizes": [size_key]}
    check_config(cmp_cfg, base, True, False, None, config_path)
    if not cfg.get("lang"):
        cfg["lang"], note = guess_lang(headline_texts(cfg))
        if note:
            print(note)
    for note in font_notes(cfg, base, True, False):
        print(note)
    out_dir = (base / cfg.get("output_dir", "out")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    chrome = chrome_path(cfg)
    work = Path(tempfile.mkdtemp(prefix="appstore-shots-"))
    try:
        print("Layouts to compare (not a store image):")
        render_compare(cfg, base, out_dir, work, chrome, size_key, args.forms or COMPARE_FORMS[0])
    finally:
        if args.keep_work:
            print(f"Intermediate files: {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)
    print(f"Output: {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config", help="config file (JSON)")
    parser.add_argument("--only", choices=["slides", "creatives"], help="render only screenshots (slides) or only header / search images (creatives)")
    parser.add_argument("--size", help="render only this screenshot size (e.g. 6.9)")
    parser.add_argument("--keep-work", action="store_true", help="keep the intermediate HTML and device images")
    parser.add_argument(
        "--compare", action="store_true",
        help="instead of the store images, render the first slide that shows a screen in the official bezel and on the 3D"
        " device, numbered side by side, to choose how to present the screens (_compare_layouts_<size>.png; the first size, or --size)",
    )
    parser.add_argument(
        "--forms", choices=COMPARE_FORMS,
        help="with --compare: device (the official bezel and the 3D device; default), frameless (the same forms without a"
        " device; _compare_frameless_<size>.png) or all (_compare_all_<size>.png)",
    )
    args = parser.parse_args()
    if args.forms and not args.compare:
        parser.error("--forms goes with --compare")

    config_path = Path(args.config).resolve()
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    base = config_path.parent
    # Stop on a config with nothing to render before creating the output folder or looking for Chrome
    if args.compare:
        compare(cfg, base, config_path, args)
        return
    do_slides, do_creatives = planned_parts(cfg, args.only, config_path)
    check_config(cfg, base, do_slides, do_creatives, args.size, config_path)
    if not cfg.get("lang"):
        # Decide the language once, so every page uses the same one, and say so when it is a guess worth checking
        cfg["lang"], note = guess_lang(headline_texts(cfg))
        if note:
            print(note)
    for note in font_notes(cfg, base, do_slides, do_creatives):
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
