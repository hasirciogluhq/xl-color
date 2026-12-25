#!/usr/bin/env python3
"""Prints the two range tables of widths.xl from the Unicode data of this Python (`unicodedata.unidata_version`)."""
import unicodedata

# Format characters (Cf) a terminal draws: the soft hyphen, the Arabic number signs and a few like them.
VISIBLE_FORMAT = {0xAD, *range(0x600, 0x606), 0x6DD, 0x70F, 0x890, 0x891, 0x8E2, 0x110BD, 0x110CD}


def width(cp):
    """0, 1 or 2 columns; None for an unassigned code point, which joins the range it lies in."""
    ch = chr(cp)
    category = unicodedata.category(ch)
    wide = unicodedata.east_asian_width(ch) in "WF"
    if category == "Cn":
        return 2 if wide else None
    if category in ("Mn", "Me") or (category == "Cf" and cp not in VISIBLE_FORMAT) or 0x1160 <= cp <= 0x11FF:
        return 0
    return 2 if wide else 1


def table(name, wanted):
    ranges, open_range = [], None
    for cp in range(0x110000):
        w = width(cp)
        if w == wanted:
            open_range = [open_range[0] if open_range else cp, cp]
        elif w is not None and open_range:
            ranges.append(open_range)
            open_range = None
    if open_range:
        ranges.append(open_range)
    print(f"global {name}: [u32; {2 * len(ranges)}] = [")
    line = "   "
    for i, (first, last) in enumerate(ranges):
        item = f" 0x{first:x}, 0x{last:x}" + ("," if i + 1 < len(ranges) else "")
        if len(line) + len(item) > 124:
            print(line)
            line = "   "
        line += item
    print(line + "\n]")


print(f"// Unicode {unicodedata.unidata_version}")
table("ZERO", 0)
table("WIDE", 2)
