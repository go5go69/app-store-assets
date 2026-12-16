#!/usr/bin/env python3
"""Check whether raw screenshots (screen images before they go into a frame) fit the App Store sizes.

Usage:
    python3 check_screenshots.py <image or folder> [...] [--sizes 6.9 6.3 ipad13]

- For each image, prints its size, aspect ratio (which device screen it matches) and whether it has transparency
  (an alpha channel with no transparent pixels counts as "Transparency: none"; those are summed up in one line at the end)
- For each of --sizes (the sizes to make; the same keys as `sizes` in render.py's config, default 6.9 and 6.3),
  says whether the image can be used, and if not, what does not fit
- Only checks what numbers can tell. Open the images to check by eye: that they are not already-exported
  screenshots with a frame and caption (those have the same size as raw ones), the status bar (time, signal,
  battery), and debug banners
- Exits with 1 if anything does not fit
- Requires: Python 3 + Pillow
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pillow_check  # noqa: E402

pillow_check.require_pillow()
from PIL import Image  # noqa: E402

from render import SIZE_PRESETS  # noqa: E402  the size table lives only in render.py

# Screen size -> name. Includes sizes App Store Connect accepts besides SIZE_PRESETS (references/specs.md)
KNOWN_SCREENS = {
    (1320, 2868): "iPhone 6.9-inch",
    (1290, 2796): "iPhone 6.9-inch (6.7-inch models)",
    (1260, 2736): "iPhone 6.9-inch class (iPhone Air)",
    (1284, 2778): "iPhone 6.5-inch",
    (1242, 2688): "iPhone 6.5-inch",
    (1206, 2622): "iPhone 6.3-inch",
    (1179, 2556): "iPhone 6.1-inch",
    (2064, 2752): "iPad 13-inch",
    (2048, 2732): "iPad 13-inch (12.9-inch models)",
}
SIZE_LABELS = {"6.9": "iPhone 6.9-inch", "6.5": "iPhone 6.5-inch", "6.3": "iPhone 6.3-inch",
               "6.1": "iPhone 6.1-inch", "ipad13": "iPad 13-inch"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}

# Share cropped off by an aspect ratio difference that still counts as "the same ratio" (iPhones of one family differ by 0.5% or less)
CROP_OK = 0.015
# Beyond this, UI at the screen edges is lost: treat it as an image of another device
CROP_MAX = 0.05
# In the framed image the device screen is drawn at about 75% of its full size (templates/slide.html leaves room
# for the caption and margins). Images smaller than that get stretched and look soft
SHARP_MIN = 0.75


def describe_screen(width: int, height: int) -> str:
    """Name the device screen an image size matches"""
    if (width, height) in KNOWN_SCREENS:
        return KNOWN_SCREENS[(width, height)]
    if width > height:
        return "landscape"
    ratio = width / height
    if abs(ratio - 0.4605) < 0.006:
        return "iPhone (Face ID / Dynamic Island) aspect ratio, but not a size the App Store accepts"
    if abs(ratio - 0.75) < 0.006:
        return "iPad aspect ratio, but not a size the App Store accepts"
    if abs(ratio - 0.5625) < 0.006:
        return "16:9 (iPhones with a Home button, etc.)"
    return "aspect ratio of no known device screen"


def has_transparency(image: Image.Image) -> bool | None:
    """True if any pixel is transparent, False if there is an alpha channel but every pixel is opaque, None without alpha"""
    if image.mode == "P" and "transparency" in image.info:
        image = image.convert("RGBA")
    if "A" not in image.getbands():
        return None
    return image.getchannel("A").getextrema()[0] < 255


def fit(width: int, height: int, size_key: str) -> tuple[str, str]:
    """What happens when the image is laid into the size_key screen: (verdict, explanation). Verdict is ok / warn / ng

    Like render.py's composite_device, it is scaled to cover the screen and the overflow on the sides (or bottom) is cut.
    """
    target_w, target_h = SIZE_PRESETS[size_key]
    label = SIZE_LABELS.get(size_key, size_key)
    if (width, height) == (target_w, target_h):
        return "ok", f"{label}: exact fit ({target_w}×{target_h})"
    scale = max(target_w / width, target_h / height)
    crop_x = 1 - target_w / (width * scale)
    crop_y = 1 - target_h / (height * scale)
    if max(crop_x, crop_y) > CROP_MAX:
        cut = f"{crop_x:.0%} off the sides" if crop_x > crop_y else f"{crop_y:.0%} off the bottom"
        return "ng", (
            f"{label}: does not fit. The aspect ratio differs, cutting {cut}"
            f" (this image is {width / height:.3f}, {label} is {target_w / target_h:.3f}). Needs an image taken on a {label} screen"
        )
    notes = []
    verdict = "ok"
    if max(crop_x, crop_y) > CROP_OK:
        verdict = "warn"
        notes.append(f"Aspect ratio differs slightly, cutting {max(crop_x, crop_y):.1%} off the {'sides' if crop_x > crop_y else 'bottom'}")
    if scale <= 1:
        notes.append(f"At {1 / scale:.0%} of the size, it can be scaled down")
    elif 1 / scale >= SHARP_MIN:
        notes.append(f"{1 / scale:.0%} of the {label} screen. It is drawn smaller inside the frame, so it should still look sharp")
    else:
        verdict = "ng" if 1 / scale < 0.5 else "warn"
        notes.append(f"Only {1 / scale:.0%} of the {label} screen, so it will be stretched and look soft. Better to retake it at {target_w}×{target_h}")
    head = {"ok": "usable", "warn": "usable, with a caveat", "ng": "does not fit"}[verdict]
    return verdict, f"{label}: {head}. {'. '.join(notes)}"


def collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw in paths:
        path = Path(raw).expanduser()
        if path.is_dir():
            files += sorted(p for p in path.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES and not p.name.startswith(("_", ".")))
        else:
            files.append(path)
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description="Check whether raw screenshots fit the App Store sizes")
    parser.add_argument("paths", nargs="+", help="images (png / jpg) or folders of images")
    parser.add_argument("--sizes", nargs="+", default=["6.9", "6.3"], choices=list(SIZE_PRESETS),
                        help="sizes to make (the same keys as sizes in the config; default 6.9 and 6.3)")
    args = parser.parse_args()

    files = collect(args.paths)
    if not files:
        raise SystemExit("No images found (png / jpg / jpeg)")
    problems = 0
    usable: dict[str, list[str]] = {key: [] for key in args.sizes}
    opaque_alpha = 0  # images with an alpha channel but no transparent pixels (summed up at the end, not per image)
    for path in files:
        try:
            with Image.open(path) as image:
                width, height = image.size
                transparent = has_transparency(image)
        except (OSError, ValueError) as error:
            print(f"{path.name}: cannot read ({error})")
            problems += 1
            continue
        print(f"{path.name}: {width}×{height} (aspect ratio {width / height:.3f}). {describe_screen(width, height)}")
        if transparent:
            print("  Transparency: has transparent pixels (rounded corners cut out, etc.). The background would show through; use an image without transparency")
            problems += 1
        else:
            print("  Transparency: none")
            opaque_alpha += transparent is False
        if width > height:
            print("  Does not fit: landscape image. Only portrait screenshots are made, so a portrait capture is needed")
            problems += 1
            continue
        verdicts = []
        for key in args.sizes:
            verdict, text = fit(width, height, key)
            verdicts.append(verdict)
            print(f"  {text}")
            if verdict != "ng":
                usable[key].append(path.name)
        if all(v == "ng" for v in verdicts):
            problems += 1

    print()
    print("Summary by size:")
    for key in args.sizes:
        label = SIZE_LABELS.get(key, key)
        if usable[key]:
            print(f"  {label}: {len(usable[key])} usable image(s)")
        else:
            print(f"  {label}: no usable image. Needs images taken on a {label} screen")
            problems += 1
    if opaque_alpha:
        print(f"Transparency: {opaque_alpha} image(s) have an alpha channel but are fully opaque. Fine as they are (exported as RGB)")
    print("Checked only size, aspect ratio and transparency. Next, open the images and check by eye: "
          "that they are not already-exported screenshots with a frame and caption (same size, so not detectable here), "
          "the status bar (time, signal, battery), and debug banners")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
