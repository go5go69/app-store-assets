"""Which letters of a text a font file (OTF / TTF) does not have. render.py uses it on the headline fonts.

A browser draws a letter the font lacks in another font, so one headline ends up in two typefaces. This reads the
font's own table of letters (`cmap`). Standard library only
"""
from __future__ import annotations

import struct
from pathlib import Path

# Unicode tables of a font: (platform, encoding). (3, 0) is for symbol fonts, whose letters are not Unicode
UNICODE_TABLES = {(3, 1), (3, 10), *((0, encoding) for encoding in (0, 1, 2, 3, 4, 6))}
READABLE_FORMATS = (4, 6, 12)
# Joiners, variation selectors and the keycap mark (U+20E3): they change the letter before them and have no shape of their own
INVISIBLE = {0x200B, 0x200C, 0x200D, 0x2060, 0x20E3, 0xFEFF, *range(0xFE00, 0xFE10)}
# Emoji are drawn in the emoji font whatever the headline font is. Every character from EMOJI_FROM on counts as one; before
# it, those drawn as emoji by default (Emoji_Presentation=Yes in Unicode's emoji-data.txt), and any character followed by
# EMOJI_STYLE (U+2764 U+FE0F is an emoji, U+2764 alone an ordinary symbol)
EMOJI_FROM = 0x1F000
EMOJI_STYLE = "\ufe0f"
EMOJI_BEFORE = {
    code
    for first, last in (
        (0x231A, 0x231B), (0x23E9, 0x23EC), (0x23F0, 0x23F0), (0x23F3, 0x23F3), (0x25FD, 0x25FE), (0x2614, 0x2615),
        (0x2648, 0x2653), (0x267F, 0x267F), (0x2693, 0x2693), (0x26A1, 0x26A1), (0x26AA, 0x26AB), (0x26BD, 0x26BE),
        (0x26C4, 0x26C5), (0x26CE, 0x26CE), (0x26D4, 0x26D4), (0x26EA, 0x26EA), (0x26F2, 0x26F3), (0x26F5, 0x26F5),
        (0x26FA, 0x26FA), (0x26FD, 0x26FD), (0x2705, 0x2705), (0x270A, 0x270B), (0x2728, 0x2728), (0x274C, 0x274C),
        (0x274E, 0x274E), (0x2753, 0x2755), (0x2757, 0x2757), (0x2795, 0x2797), (0x27B0, 0x27B0), (0x27BF, 0x27BF),
        (0x2B1B, 0x2B1C), (0x2B50, 0x2B50), (0x2B55, 0x2B55),
    )
    for code in range(first, last + 1)
}


def _is_emoji(letter: str, following: str) -> bool:
    return ord(letter) >= EMOJI_FROM or ord(letter) in EMOJI_BEFORE or following == EMOJI_STYLE


def _has(table: bytes, code: int) -> bool:
    """Whether one cmap subtable maps the character code to a glyph (glyph 0 is "no such letter")"""
    kind = struct.unpack_from(">H", table)[0]
    if kind == 12:
        count = struct.unpack_from(">L", table, 12)[0]
        for start, end, glyph in struct.iter_unpack(">LLL", table[16:16 + count * 12]):
            if start <= code <= end:
                return glyph + code - start != 0
        return False
    if code > 0xFFFF:
        return False
    if kind == 6:
        first, count = struct.unpack_from(">HH", table, 6)
        return first <= code < first + count and struct.unpack_from(">H", table, 10 + (code - first) * 2)[0] != 0
    segments = struct.unpack_from(">H", table, 6)[0] // 2  # format 4
    ends, starts, deltas, offsets = (14, 16 + segments * 2, 16 + segments * 4, 16 + segments * 6)
    for i in range(segments):
        if struct.unpack_from(">H", table, ends + i * 2)[0] < code:
            continue
        start = struct.unpack_from(">H", table, starts + i * 2)[0]
        if code < start:
            return False
        delta = struct.unpack_from(">H", table, deltas + i * 2)[0]
        offset = struct.unpack_from(">H", table, offsets + i * 2)[0]
        if offset == 0:
            return (code + delta) & 0xFFFF != 0
        glyph = struct.unpack_from(">H", table, offsets + i * 2 + offset + (code - start) * 2)[0]
        return glyph != 0 and (glyph + delta) & 0xFFFF != 0
    return False


def _unicode_tables(data: bytes) -> list[bytes]:
    if data[:4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
        raise ValueError("not an OTF / TTF file")
    for i in range(struct.unpack_from(">H", data, 4)[0]):
        tag, _, start, length = struct.unpack_from(">4sLLL", data, 12 + i * 16)
        if tag == b"cmap":
            cmap = data[start:start + length]
            break
    else:
        raise ValueError("no cmap table")
    tables = []
    for i in range(struct.unpack_from(">H", cmap, 2)[0]):
        platform, encoding, offset = struct.unpack_from(">HHL", cmap, 4 + i * 8)
        if (platform, encoding) in UNICODE_TABLES and struct.unpack_from(">H", cmap, offset)[0] in READABLE_FORMATS:
            tables.append(cmap[offset:])
    if not tables:
        raise ValueError("no Unicode table that can be read")
    return tables


def missing_letters(font: Path, text: str) -> list[str] | None:
    """The letters of the text that the font lacks, each once, in order. None when the font file cannot be read.

    Spaces, line breaks, emoji and invisible characters are not counted
    """
    letters = dict.fromkeys(
        c for c, following in zip(text, text[1:] + " ")
        if c.isprintable() and not c.isspace() and ord(c) not in INVISIBLE and not _is_emoji(c, following)
    )
    try:
        tables = _unicode_tables(font.read_bytes())
        return [c for c in letters if not any(_has(table, ord(c)) for table in tables)]
    except (OSError, ValueError, struct.error):
        return None
