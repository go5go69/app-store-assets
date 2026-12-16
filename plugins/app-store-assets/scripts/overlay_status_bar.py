#!/usr/bin/env python3
"""Paint a status bar captured from the Simulator onto screenshots made another way (with no status bar).

Usage:
    python3 overlay_status_bar.py <status bar capture> <height px> <black|white> <input.png> <output.png> [<input> <output> ...]

- The capture must be taken with the Simulator in **dark mode**, on a screen whose top is pure black (Settings, for example).
  The brightness of the white text and icons becomes the mask, so a non-black background would be copied too
- Height: the band that holds the status bar (e.g. 200 on iPhone 6.9", 58 on iPad 13").
  The bottom rows of that band must have no bright pixels (if they do, the band cuts into the screen content)
- Color: black if the target screen is light, white if it is dark
- Inputs and the capture must have the same width (the same device size)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pillow_check  # noqa: E402

pillow_check.require_pillow()
from PIL import Image  # noqa: E402


def main() -> None:
    if len(sys.argv) < 6 or len(sys.argv) % 2 != 0:
        raise SystemExit(__doc__)
    source, height, color = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    pairs = list(zip(sys.argv[4::2], sys.argv[5::2]))
    if color not in ("black", "white"):
        raise SystemExit(f"Color must be black or white: {color}")
    rgb = {"black": (0, 0, 0), "white": (255, 255, 255)}[color]
    capture = Image.open(source)
    mask = capture.crop((0, 0, capture.width, height)).convert("L")
    if max(mask.crop((0, height - 2, mask.width, height)).getdata()) > 40:
        raise SystemExit(f"The bottom of the {height}px band has bright pixels. Use a height that holds only the status bar")
    for src, dst in pairs:
        image = Image.open(src).convert("RGB")
        if image.width != mask.width:
            raise SystemExit(f"Widths differ: {src} is {image.width}px, the status bar is {mask.width}px")
        image.paste(Image.new("RGB", mask.size, rgb), (0, 0), mask)
        image.save(dst)
        print(dst)


if __name__ == "__main__":
    main()
