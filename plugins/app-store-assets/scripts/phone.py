"""The bundled 3D phone and tablet (layouts phone-front, phone-tilt, phone and the same names with -bleed): where they go on a slide, and which of the two colors to use.

The iPad sizes show the tablet, the others the phone. Neither is a real product: generic models made for this plugin,
rendered in advance into templates/phone/ and templates/tablet/ (once facing straight ahead, once tilted to each side,
and for phone and phone-bleed once turned to each side: the body with a transparent hole for the screen, its shadow, and
phone.json / tablet.json with the measurements). render.py lays the screenshot under the hole, with Chrome. Standard library + Pillow only
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
# Where the device sits, as shares of the canvas width: (width of the picture, distance from the top of the device area)
PLACES = {
    "phone": {
        "phone-front": (0.79, 0.032), "phone-front-bleed": (0.88, 0.026), "phone-tilt": (0.885, 0.045), "phone-tilt-bleed": (1.06, 0.03),
        "phone": (0.895, 0.058), "phone-bleed": (0.897, 0.026),
    },
    "tablet": {
        "phone-front": (0.755, 0.026), "phone-front-bleed": (0.88, 0.026), "phone-tilt": (0.80, 0.03), "phone-tilt-bleed": (1.0, 0.03),
        "phone": (0.80, 0.025), "phone-bleed": (0.90, 0.028),
    },
}
# The two devices of a card span (render.py, SPANS), as shares of one canvas width: (width of the picture, distance from
# the left edge of the slide it is held in, distance from the top of the device area). They are the pictures of
# layout "phone", turned at an angle: the reaching one large, leaning away from the other slide, its lower part running across the seam and
# off the bottom; the main one small and whole, leaning the other way. For span_anchor first; second is the other way round
SPAN_PLACES = {
    "phone": {"reach": (1.0577, 0.2249, 0.0933), "main": (0.7052, 0.1778, 0.1082)},
    "tablet": {"reach": (1.10, 0.20, 0.03), "main": (0.66, 0.215, 0.045)},
}
LAYOUTS = tuple(PLACES["phone"])
# Facing straight ahead: one picture for both layouts (only the size differs), with no side to lean to
FRONT_LAYOUTS = ("phone-front", "phone-front-bleed")
# Facing straight ahead and tilted (8 degrees, like the frameless tilt; lean right is clockwise): one picture for each
# side it leans to, for both layouts
TILT_LAYOUTS = ("phone-tilt", "phone-tilt-bleed")
# phone-tilt-bleed is wider than its place: the side it leans to stays this far (a share of the canvas width) inside the
# image and the other side runs off, so both upper corners (clock, battery) stay in view
TILT_BLEED_INSIDE = 0.05
COLORS = ("auto", "light", "dark")
# Backgrounds darker than this (CIE L*, 0 = black, 100 = white) get the light phone, the others the dark one
LIGHT_PHONE_BELOW = 60
# How far a screenshot's shape may be from the device's screen (the sizes of all iPhones with Face ID are within 0.5%)
RATIO_TOLERANCE = 0.02


def device_for(size_key: str) -> str:
    """Which of the two devices a size shows: the tablet at the iPad sizes, the phone at the others"""
    return "tablet" if size_key.startswith("ipad") else "phone"


def measurements(layout: str, lean: str = "right", device: str = "phone") -> dict:
    """Of one picture, in its pixels: size, the screen's size and its corners (quad), the body's outline. lean is ignored
    in the layouts that face straight ahead"""
    pose, side = ("front", "front") if layout in FRONT_LAYOUTS else ("tilt" if layout in TILT_LAYOUTS else layout, lean)
    return json.loads((TEMPLATES / device / f"{device}.json").read_text(encoding="utf-8"))[pose][side]


def screen_box(layout: str, canvas_width: int, device: str = "phone") -> tuple[float, float, float, float]:
    """Where the screen of a device facing straight ahead is in the device area, in canvas pixels: left, top, width, height"""
    m = measurements(layout, device=device)
    share, top = PLACES[device][layout]
    scale = canvas_width * share / m["size"][0]
    (x0, y0), _, (x1, y1), _ = m["quad"]
    return canvas_width * (1 - share) / 2 + x0 * scale, canvas_width * top + y0 * scale, (x1 - x0) * scale, (y1 - y0) * scale


def rim_share(layout: str, device: str = "phone") -> float:
    """How far a device facing straight ahead reaches past its screen on each side (rim and buttons), as a share of the screen's width"""
    m = measurements(layout, device=device)
    left, right = m["quad"][0][0], m["quad"][1][0]
    return (left - min(x for x, _ in m["outline"])) / (right - left)


def solve(rows: list[list[float]], values: list[float]) -> list[float]:
    """Solve a small set of linear equations (Gauss-Jordan)"""
    n = len(values)
    m = [[float(v) for v in row] + [float(value)] for row, value in zip(rows, values)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[pivot] = m[pivot], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [a - f * b for a, b in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def matrix3d(width: float, height: float, quad: list[list[float]]) -> str:
    """The CSS matrix3d that takes a width x height box to the four corners (top left, top right, bottom right, bottom left)"""
    rows, values = [], []
    for (x, y), (u, v) in zip(((0, 0), (width, 0), (width, height), (0, height)), quad):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        values += [u, v]
    a, b, c, d, e, f, g, h = solve(rows, values)
    return "matrix3d(" + ", ".join(f"{v:.10g}" for v in (a, d, 0, g, b, e, 0, h, 0, 0, 1, 0, c, f, 0, 1)) + ")"


def device_html(screenshot: Path, layout: str, lean: str, color: str, canvas_width: int, device: str = "phone",
                place: tuple[float, float, float] | None = None) -> str:
    """HTML of the phone with the screenshot on its screen, for the device area of templates/slide.html.
    Each side it can face has its own pictures (one long button on one side, two on the other).
    Zero-size marks along the phone's outline are read by the overlap check. place puts it elsewhere than PLACES says:
    (width of the picture, left, top), as shares of the canvas width"""
    m = measurements(layout, lean, device)
    if layout in FRONT_LAYOUTS:
        lean = "front"
    tilted = layout in TILT_LAYOUTS
    picture = "front" if lean == "front" else f"{'tilt' if tilted else layout}_{lean}"
    (w, h), (sw, sh), margin = m["size"], m["screen"], m["shadow_margin"]
    share, top = PLACES[device][layout]
    left = (1 - share) / 2
    if layout == "phone-tilt-bleed":
        left = 1 - TILT_BLEED_INSIDE - share if lean == "right" else TILT_BLEED_INSIDE
    if place:
        share, left, top = place
    uri = lambda name: html.escape((TEMPLATES / device / name).as_uri())  # noqa: E731
    if lean == "front" or tilted:
        # A plain rectangle, or one turned in its plane. In perspective, Chrome would blend the last row of a screen that runs off the canvas with the background
        (x0, y0), (x1, y1), _, (x2, y2) = m["quad"]
        onto = f"matrix({(x1 - x0) / sw:.10g}, {(y1 - y0) / sw:.10g}, {(x2 - x0) / sh:.10g}, {(y2 - y0) / sh:.10g}, {x0}, {y0})"
    else:
        onto = matrix3d(sw, sh, m["quad"])
    marks = "".join(f'<i class="phone-mark" style="left: {x:.2f}px; top: {y:.2f}px"></i>' for x, y in m["outline"])
    scale = canvas_width * share / w
    return (
        f'<div class="phone phone-{color} phone-{lean}{" phone-tilted" if tilted else ""}{" phone-tablet" if device == "tablet" else ""}" style="width: {w}px; height: {h}px; left: {canvas_width * left:.2f}px;'
        f' top: {canvas_width * top:.2f}px; transform: scale({scale:.6f})">'
        f'<img class="phone-shadow" src="{uri(f"{picture}_shadow.webp")}" alt="" style="left: {-margin}px; top: {-margin}px;'
        f' width: {w + 2 * margin}px; height: {h + 2 * margin}px">'
        f'<div class="phone-screen" style="width: {sw}px; height: {sh}px; transform: {onto}">'
        f'<div class="phone-glass"><img src="{html.escape(screenshot.resolve().as_uri())}" alt=""></div></div>'
        f'<img class="phone-body" src="{uri(f"{picture}_{color}.webp")}" alt="">{marks}</div>'
    )


def span_html(reach: Path, main: Path, anchor: str, color: str, canvas_width: int, device: str) -> str:
    """HTML of the two devices of a card span, for a stage two canvases wide (the main one first: the other is in front).
    They are wrapped in a device area of their own, which the CSS of the device goes by"""
    def one(shot: Path, role: str, slide: int) -> str:
        share, left, top = SPAN_PLACES[device][role]
        lean = "right" if role == "reach" else "left"
        left += slide
        if anchor == "second":
            lean, left = "left" if lean == "right" else "right", 2 - left - share
        return device_html(shot, "phone", lean, color, canvas_width, device, (share, left, top))
    return '<div class="device-area">' + one(main, "main", 1) + one(reach, "reach", 0) + '</div>'


def screenshot_problem(path: Path, layout: str, device: str = "phone") -> str | None:
    """A message when a screenshot does not have the shape of the device's screen (its sides or bottom would be cut)"""
    sw, sh = measurements(layout, device=device)["screen"]
    with Image.open(path) as shot:
        w, h = shot.size
    if abs((w / h) / (sw / sh) - 1) <= RATIO_TOLERANCE:
        return None
    if device == "tablet":
        return (
            f"at ipad13, layout {layout} shows a tablet and needs a portrait iPad 13-inch screenshot ({sw}x{sh}), and {path.name} is {w}x{h}."
            ' Give the slide an iPad screenshot for that size ("by_size": {"ipad13": {"screenshot": "<iPad screenshot>"}}),'
            " or a frameless layout there (card / bleed)"
        )
    return (
        f"layout {layout} needs a portrait screenshot of an iPhone with Face ID (such as {sw}x{sh}), and {path.name} is {w}x{h}."
        " Use a screenshot of that shape, or a frameless layout (card / bleed)"
    )


def outline_points(value: str | None) -> list[tuple[float, float]]:
    """The phone's outline as written by the page ("x,y x,y …")"""
    return [tuple(float(v) for v in point.split(",")) for point in (value or "").split()]


def background_lightness(image: Image.Image, outline: list[tuple[float, float]]) -> float:
    """How light the background is around the phone: the mean CIE L* (0 to 100) of a band along the phone's outline.
    The middle of the phone is left out, as nothing of the background is seen there"""
    small = image.convert("RGB")
    small.thumbnail((400, 900))
    k = small.width / image.width
    cx = sum(x for x, _ in outline) / len(outline)
    cy = sum(y for _, y in outline) / len(outline)

    def mask(grow: float) -> Image.Image:
        layer = Image.new("L", small.size)
        ImageDraw.Draw(layer).polygon([((cx + (x - cx) * grow) * k, (cy + (y - cy) * grow) * k) for x, y in outline], fill=255)
        return layer

    band = ImageChops.subtract(mask(1.15), mask(0.95))
    total = count = 0.0
    linear = [v / 255 / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in range(256)]
    colors = Image.composite(small.convert("RGBA"), Image.new("RGBA", small.size), band).getcolors(small.width * small.height)
    for n, (r, g, b, a) in colors:
        if a:
            y = 0.2126 * linear[r] + 0.7152 * linear[g] + 0.0722 * linear[b]
            total += n * (116 * y ** (1 / 3) - 16 if y > 0.008856 else 903.3 * y)
            count += n
    return total / count if count else 0.0


def pick_color(lightness: list[float]) -> str:
    """One color for the whole set, from the background of each slide that shows the phone"""
    return "light" if sum(lightness) / len(lightness) < LIGHT_PHONE_BELOW else "dark"
