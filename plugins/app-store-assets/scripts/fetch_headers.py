#!/usr/bin/env python3
"""Collect what popular apps in a genre put in their product page header (research before choosing a layout).

Usage:
    python3 fetch_headers.py --genre 6014 --out <work folder>/source/header_research   # top apps of a genre
    python3 fetch_headers.py --app 563764220 --out …                                  # top apps of that app's genre
    python3 fetch_headers.py --ids 563764220 405489166 --out …                        # these apps
    python3 fetch_headers.py --list-genres

- Rankings come from Apple's public RSS feed, headers from the data embedded in the App Store web pages.
  Apple does not promise either format, so this stops working if the pages change.
  If the ranking cannot be read, it stops with `Could not read the ranking: …` and leaves --out unchanged (try again later).
  If the ranking is read but no page can be, it ends with 0 headers (the caller then suggests layouts from the
  creative-assets skill's patterns)
- --country is the storefront to look at (default us). Pass the main country of the user's app
- Output: `NN_<id>.jpg` (1920 wide), `headers.json`, `_headers.png` (contact sheet with numbers and safe areas).
  `headers.json` has `date` (the day of the survey, YYYY-MM-DD in this Mac's time zone), `country`, `genre`, `chart`,
  `apps` (every app looked at: rank, ID, name, and whether it has a header) and `headers`
  (the headers collected: names, URLs, kinds; `no` matches the contact sheet)
- Running it again into the same folder first removes the previous run's outputs there (`NN_<id>.jpg` and `_headers.png`;
  `headers.json` is overwritten), so the folder holds only this run's results, even when it finds nothing. Files with
  other names are left alone. This happens only after the ranking was read (with --ids, right away): if the ranking
  cannot be read, it stops and leaves the earlier survey as it was
- When the App Store answers HTTP 429 (too many requests), it waits longer each time (RATE_LIMIT_WAITS, or what the
  server asks for) and tries again. Pages it still cannot read are counted and reported at the end
- The downloaded images are references for layout only. Do not copy their artwork or arrangement, and do not
  share them outside the work folder
- Requires: Python 3 + Pillow
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pillow_check  # noqa: E402

pillow_check.require_pillow()
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from render import CREATIVES  # noqa: E402  safe area values live only in render.py

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.0 Safari/605.1.15"
)
# Reading pages back to back returns empty shells (no embedded data). Pause between pages, and wait and retry on a shell
PAGE_INTERVAL = 4.0
RETRY_WAITS = [8.0, 20.0]
# HTTP 429 (too many requests) needs longer: running several genres back to back ran past the waits above
RATE_LIMIT_WAITS = [30.0, 60.0, 120.0]
MAX_RETRY_AFTER = 300.0  # cap on the wait the server asks for in Retry-After

# App Store genre IDs, with their names on the US store (games also have subgenres)
GENRES = {
    6000: "Business", 6001: "Weather", 6002: "Utilities", 6003: "Travel", 6004: "Sports",
    6005: "Social Networking", 6006: "Reference", 6007: "Productivity", 6008: "Photo & Video",
    6009: "News", 6010: "Navigation", 6011: "Music", 6012: "Lifestyle",
    6013: "Health & Fitness", 6014: "Games", 6015: "Finance", 6016: "Entertainment",
    6017: "Education", 6018: "Books", 6020: "Medical", 6023: "Food & Drink", 6024: "Shopping",
    6026: "Developer Tools", 6027: "Graphics & Design",
    7001: "Games: Action", 7002: "Games: Adventure", 7003: "Games: Casual", 7004: "Games: Board",
    7005: "Games: Card", 7006: "Games: Casino", 7009: "Games: Family", 7011: "Games: Music",
    7012: "Games: Puzzle", 7013: "Games: Racing", 7014: "Games: Roleplaying",
    7015: "Games: Simulation", 7016: "Games: Sports", 7017: "Games: Strategy",
    7018: "Games: Trivia", 7019: "Games: Word",
}
CHARTS = {"free": "topfreeapplications", "paid": "toppaidapplications", "grossing": "topgrossingapplications"}

# Languages of storefronts whose main language is not English, for Accept-Language. Other countries use English
COUNTRY_LANGUAGES = {
    "jp": "ja", "kr": "ko", "cn": "zh-CN", "tw": "zh-TW", "hk": "zh-HK", "mo": "zh-HK",
    "de": "de", "at": "de", "ch": "de", "fr": "fr", "be": "fr", "lu": "fr", "es": "es", "mx": "es", "ar": "es",
    "cl": "es", "co": "es", "pe": "es", "it": "it", "br": "pt-BR", "pt": "pt", "nl": "nl", "se": "sv", "no": "nb",
    "dk": "da", "fi": "fi", "pl": "pl", "cz": "cs", "hu": "hu", "ro": "ro", "gr": "el", "tr": "tr", "ru": "ru",
    "ua": "uk", "il": "he", "sa": "ar", "ae": "ar", "eg": "ar", "th": "th", "vn": "vi", "id": "id", "my": "ms",
}

# Frames that can be registered as a product page header (keys of render.py's CREATIVES). The contact sheet draws
# the safe area on images of these sizes
HEADER_KINDS = ("header", "universal")
SAFE_COLOR = (0, 255, 160)


def accept_language(country: str) -> str:
    """Accept-Language for a storefront: its main language, then English"""
    language = COUNTRY_LANGUAGES.get(country.lower())
    return f"{language},en;q=0.8" if language else "en-US,en;q=0.8"


def http_get(url: str, timeout: float = 30.0, country: str = "us") -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": accept_language(country)})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def genre_of(app_id: str, country: str) -> int:
    data = json.loads(http_get(f"https://itunes.apple.com/lookup?id={app_id}&country={country}", country=country))
    if not data.get("results"):
        raise SystemExit(f"App not found on the {country} store: {app_id}")
    return int(data["results"][0]["primaryGenreId"])


def top_apps(genre: int, country: str, chart: str, limit: int) -> list[tuple[str, str]]:
    """(app ID, name) of the top apps in a genre"""
    url = f"https://itunes.apple.com/{country}/rss/{CHARTS[chart]}/limit={limit}/genre={genre}/json"
    entries = json.loads(http_get(url, country=country)).get("feed", {}).get("entry", [])
    if isinstance(entries, dict):  # a single entry is not wrapped in a list
        entries = [entries]
    return [(e["id"]["attributes"]["im:id"], e["im:name"]["label"]) for e in entries]


def find_kind(node, kind: str):
    """Find the first node whose `$kind` matches in the embedded data (its depth is not fixed)"""
    if isinstance(node, dict):
        if node.get("$kind") == kind:
            return node
        children = node.values()
    elif isinstance(node, list):
        children = node
    else:
        return None
    for child in children:
        found = find_kind(child, kind)
        if found is not None:
            return found
    return None


def find_holder(node, key: str):
    """Find the first dict that has `key`"""
    if isinstance(node, dict):
        if key in node:
            return node
        children = node.values()
    elif isinstance(node, list):
        children = node
    else:
        return None
    for child in children:
        found = find_holder(child, key)
        if found is not None:
            return found
    return None


def item_types(node: dict) -> list[str]:
    return [m.get("value", "") for m in node.get("automationMetadata") or [] if m.get("name") == "itemType"]


def embedded_data(page: str) -> dict:
    """Extract the embedded data (serialized-server-data) from the page HTML. Raises ValueError (the reason) if it cannot"""
    match = re.search(r'<script[^>]*id="?serialized-server-data"?[^>]*>(.*?)</script>', page, re.S)
    if not match:
        raise ValueError("no data embedded in the page")
    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        raise ValueError("cannot parse the embedded data") from None


def retry_after(error: urllib.error.HTTPError) -> float:
    """Seconds the server asks to wait (Retry-After in seconds), capped at MAX_RETRY_AFTER. 0 if not given"""
    try:
        return min(max(float(error.headers.get("Retry-After", "")), 0.0), MAX_RETRY_AFTER)
    except (TypeError, ValueError, AttributeError):
        return 0.0


def page_data(app_id: str, country: str) -> tuple[dict | None, str]:
    """Data embedded in the product page. (data, reason it failed)

    An empty shell or a failed load is retried after RETRY_WAITS. HTTP 429 (too many requests) is retried on its own,
    longer schedule, RATE_LIMIT_WAITS (or longer if the server asks for it in Retry-After)
    """
    url = f"https://apps.apple.com/{country}/app/id{app_id}"
    waits, limited = iter(RETRY_WAITS), iter(RATE_LIMIT_WAITS)
    wait = 0.0
    while True:
        time.sleep(wait)
        try:
            page = http_get(url, country=country).decode("utf-8", errors="replace")
        except urllib.error.HTTPError as error:
            if error.code == 429:
                reason = "rate limited (HTTP 429)"
                wait = next(limited, None)
                if wait is None:
                    return None, f"{reason}; try again later or read it with --ids"
                wait = max(wait, retry_after(error))
                print(f"     rate limited (HTTP 429); waiting {wait:.0f} seconds before trying id{app_id} again", flush=True)
                continue
            reason = f"cannot load ({error})"
        except (urllib.error.URLError, TimeoutError) as error:
            reason = f"cannot load ({error})"
        else:
            try:
                return embedded_data(page), ""
            except ValueError as error:
                reason = str(error)
        wait = next(waits, None)
        if wait is None:
            return None, reason


def header_of(data: dict) -> dict | None:
    """Header info from the page data. None if there is no header"""
    uber = (find_holder(data, "uber") or {}).get("uber")
    if not isinstance(uber, dict):
        return None
    video = uber.get("video") or {}
    artwork = video.get("preview") or uber.get("artwork") or find_kind(uber, "Artwork")
    if not artwork or "template" not in artwork:
        return None
    # Headers registered by the developer are marked customCreativeUber. Unmarked ones may be artwork from Apple's editors
    by_developer = "customCreativeUber" in item_types(uber)
    return {
        "source": "developer" if by_developer else "other",
        "format": "video" if video else "image",
        "width": artwork.get("width"),
        "height": artwork.get("height"),
        "template": artwork["template"],
    }


def download(template: str, width: int, height: int, out: Path) -> None:
    """Download a 1920-wide version, reopen it with Pillow and save it as JPEG"""
    w = min(1920, width)
    h = round(height * w / width)
    url = template.replace("{w}", str(w)).replace("{h}", str(h)).replace("{c}", "bb").replace("{f}", "jpg")
    Image.open(io.BytesIO(http_get(url))).convert("RGB").save(out, "JPEG", quality=88)


def safe_area_of(width: int | None, height: int | None) -> tuple[tuple[int, int], tuple[int, int, int, int]] | None:
    """(full size, safe area) if the original size is a frame that can be registered as a header (header or universal).

    None otherwise (artwork from Apple's editors, for example: the safe area is unknown, so none is drawn)
    """
    for kind in HEADER_KINDS:
        size, safe = CREATIVES[kind]
        if (width, height) == size:
            return size, safe
    return None


def draw_safe_area(image: Image.Image, full_width: int, safe: tuple[int, int, int, int]) -> None:
    """Draw the safe area (x, y, width, height at full size) as a dashed line on image, a scaled-down full_width frame"""
    scale = image.width / full_width
    x, y, w, h = (round(v * scale) for v in safe)
    draw = ImageDraw.Draw(image)
    for i in range(x, x + w, 24):  # dashes
        draw.line([(i, y), (min(i + 12, x + w), y)], fill=SAFE_COLOR, width=3)
        draw.line([(i, y + h), (min(i + 12, x + w), y + h)], fill=SAFE_COLOR, width=3)
    for j in range(y, y + h, 24):
        draw.line([(x, j), (x, min(j + 12, y + h))], fill=SAFE_COLOR, width=3)
        draw.line([(x + w, j), (x + w, min(j + 12, y + h))], fill=SAFE_COLOR, width=3)


def label_font() -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    """Font for the contact sheet labels. A sized default font needs Pillow 10.1+; older Pillow gets the small bitmap font"""
    try:
        return ImageFont.load_default(size=24)
    except TypeError:
        return ImageFont.load_default()


def contact_sheet(items: list[dict], out_dir: Path) -> None:
    """Numbered contact sheet. Headers of a size developers can register (3840×1646, universal 5244×2950)

    get the safe area drawn as a dashed line; other sizes do not
    """
    columns, cell_w, gap, label_h = 3, 960, 24, 44
    cells = []
    for item in items:
        image = Image.open(out_dir / item["file"]).convert("RGB")
        image = image.resize((cell_w, round(image.height * cell_w / image.width)), Image.LANCZOS)
        area = safe_area_of(item["width"], item["height"])
        if area is not None:
            (full_w, _), safe = area
            draw_safe_area(image, full_w, safe)
        cells.append((item, image))
    rows = [cells[i : i + columns] for i in range(0, len(cells), columns)]
    row_heights = [max(image.height for _, image in row) + label_h for row in rows]
    sheet = Image.new("RGB", (columns * cell_w + (columns + 1) * gap, sum(row_heights) + (len(rows) + 1) * gap), "#2a2a2a")
    draw = ImageDraw.Draw(sheet)
    font = label_font()
    y = gap
    for row, row_h in zip(rows, row_heights):
        for column, (item, image) in enumerate(row):
            x = gap + column * (cell_w + gap)
            # Names are in headers.json. Only ASCII goes here (the default font cannot draw every script)
            label = f"{item['no']:02d}  id{item['id']}  {item['format']}  {item['width']}x{item['height']}  {item['source']}"
            draw.text((x, y + 8), label, fill="#ffffff", font=font)
            sheet.paste(image, (x, y + label_h))
        y += row_h + gap
    sheet.save(out_dir / "_headers.png")


OUTPUT_IMAGE = re.compile(r"\d{2,}_\d+\.jpg")  # NN_<id>.jpg, as named in main()


def clear_old_outputs(out_dir: Path) -> int:
    """Remove an earlier run's images and contact sheet from out_dir. Only files named like this script's outputs"""
    removed = 0
    for path in out_dir.iterdir():
        if path.is_file() and (path.name == "_headers.png" or OUTPUT_IMAGE.fullmatch(path.name)):
            path.unlink()
            removed += 1
    return removed


def today() -> str:
    """The day of the survey (YYYY-MM-DD, local time), written to headers.json"""
    return datetime.date.today().isoformat()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--genre", type=int, help="genre ID (see --list-genres)")
    parser.add_argument("--app", help="look at the top apps in this app ID's genre")
    parser.add_argument("--ids", nargs="+", help="look at these app IDs")
    parser.add_argument("--country", default="us",
                        help="storefront country code (default us). Use the main country of the user's app")
    parser.add_argument("--chart", choices=list(CHARTS), default="free")
    parser.add_argument("--scan", type=int, default=30, help="how far down the ranking to look")
    parser.add_argument("--max", type=int, default=9, help="stop after collecting this many headers")
    parser.add_argument("--out", help="output folder")
    parser.add_argument("--list-genres", action="store_true", help="list genre IDs and names")
    args = parser.parse_args()

    if args.list_genres:
        for genre_id, name in GENRES.items():
            print(f"{genre_id}  {name}")
        return
    if not args.out:
        raise SystemExit("Pass the output folder with --out")

    genre = None
    if args.ids:
        apps = [(app_id.removeprefix("id"), "") for app_id in args.ids]
    else:
        genre = args.genre or (genre_of(args.app, args.country) if args.app else None)
        if genre is None:
            raise SystemExit("Pass one of --genre, --app or --ids")
        try:
            apps = top_apps(genre, args.country, args.chart, args.scan)
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as error:
            raise SystemExit(f"Could not read the ranking: {error}. Nothing in --out was changed; try again later")
        print(f"Looking at the top {len(apps)} apps in genre {genre} ({GENRES.get(genre, '?')}; {args.country} / {args.chart})")

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    removed = clear_old_outputs(out_dir)
    if removed:
        print(f"Removed {removed} files of the previous survey from {out_dir} (NN_<id>.jpg, _headers.png)")
    found: list[dict] = []
    seen: list[dict] = []  # every app looked at, in order (headers.json's apps)
    without: list[str] = []
    failed: list[str] = []
    unseen = 0  # apps left unchecked when --max was reached
    for rank, (app_id, name) in enumerate(apps, start=1):
        if len(found) >= args.max:
            unseen = len(apps) - rank + 1
            break
        if rank > 1:
            time.sleep(PAGE_INTERVAL)
        data, reason = page_data(app_id, args.country)
        entry = {"rank": rank if not args.ids else None, "id": app_id, "name": name, "header": None}
        seen.append(entry)
        if data is None:
            failed.append(app_id)
            entry["unreadable"] = reason
            print(f"  {rank:>2} unreadable  id{app_id} {name}: {reason}")
            continue
        # The app name is the title of the page body (the node with uber). Lockups of related apps come first
        name = name or (find_holder(data, "uber") or {}).get("title", "")
        entry["name"] = name
        header = header_of(data)
        entry["header"] = header is not None
        if header is None:
            without.append(app_id)
            print(f"  {rank:>2} no header  id{app_id} {name}")
            continue
        item = {
            "no": len(found) + 1,
            "rank": rank if not args.ids else None,
            "id": app_id,
            "name": name,
            "url": f"https://apps.apple.com/{args.country}/app/id{app_id}",
            "file": f"{len(found) + 1:02d}_{app_id}.jpg",
        } | header
        try:
            download(header["template"], header["width"], header["height"], out_dir / item["file"])
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            failed.append(app_id)
            entry["source"] = header["source"]
            entry["unreadable"] = f"download failed ({error})"
            print(f"  {rank:>2} download failed  id{app_id} {name}: {error}")
            continue
        del item["template"]
        found.append(item)
        entry |= {"no": item["no"], "source": item["source"]}
        print(f"  {rank:>2} header  id{app_id} {name} ({item['format']} / {item['source']} / {item['width']}×{item['height']}) -> {item['file']}")

    summary = {
        "date": today(),
        "country": args.country,
        "genre": genre,
        "chart": None if args.ids else args.chart,
        "checked": len(found) + len(without) + len(failed),
        "without_header": len(without),
        "failed": len(failed),
        "unchecked": unseen,
        "apps": seen,
        "headers": found,
    }
    if unseen:
        print(f"Stopped after collecting {len(found)} headers (--max {args.max}; {unseen} apps left unchecked. Raise --max to see more)")
    (out_dir / "headers.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if found:
        contact_sheet(found, out_dir)
    print(f"Checked {summary['checked']}: {len(found)} with a header, {len(without)} without, {len(failed)} unreadable")
    print(f"Output: {out_dir}" + (" (contact sheet: _headers.png)" if found else ""))
    if not found:
        print("No headers found. Try a nearby genre, or suggest layouts from the creative-assets skill's patterns")
    elif len(failed) > summary["checked"] / 2:
        print("More than half the pages were unreadable. The page format may have changed")


if __name__ == "__main__":
    main()
