#!/usr/bin/env python3
"""Check a BIMI logo against the SVG Tiny 1.2 Portable/Secure profile.

Mail providers do not report why they rejected a logo — they just show nothing,
which looks identical to "BIMI isn't set up yet". This catches the mechanical
failures before the file reaches the live URL.

It does NOT check that the logo looks right, that the trademark matches a VMC,
or that DNS points here. Those still need eyes.

    python3 scripts/validate_bimi_svg.py ipi-bimi-logo.svg
"""

import re
import sys
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"


def check(path: str) -> list[str]:
    problems: list[str] = []
    raw = open(path, encoding="utf-8").read()

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"not well-formed XML: {exc}"]

    if root.tag != f"{{{SVG_NS}}}svg":
        problems.append(f"root element is {root.tag}, expected an SVG in the SVG namespace")

    if root.get("version") != "1.2":
        problems.append(f'version is {root.get("version")!r}, must be "1.2"')

    if root.get("baseProfile") != "tiny-ps":
        problems.append(f'baseProfile is {root.get("baseProfile")!r}, must be "tiny-ps"')

    # A <title> is mandatory and should name the brand.
    titles = root.findall(f"{{{SVG_NS}}}title")
    if not titles:
        problems.append("no <title> element — required, and it should name the brand")
    elif not (titles[0].text or "").strip():
        problems.append("<title> is empty")

    # The root must not be positioned; the canvas must be square.
    for attr in ("x", "y"):
        if root.get(attr) is not None:
            problems.append(f'root <svg> has a {attr}="" attribute, which is not allowed')

    view_box = root.get("viewBox")
    if not view_box:
        problems.append("no viewBox")
    else:
        parts = view_box.replace(",", " ").split()
        if len(parts) != 4:
            problems.append(f"viewBox has {len(parts)} values, expected 4")
        else:
            try:
                _, _, w, h = (float(p) for p in parts)
                if w != h:
                    problems.append(f"viewBox is {w}x{h}, must be square")
            except ValueError:
                problems.append(f"viewBox is not numeric: {view_box!r}")

    # Nothing executable, animated, or fetched from elsewhere.
    lowered = raw.lower()
    for banned in ("<script", "<animate", "<foreignobject", "<image", "<use"):
        if banned in lowered:
            problems.append(f"contains {banned}> — not allowed in the tiny-ps profile")

    # href is permitted only as an internal fragment reference.
    for match in re.finditer(r'(?:xlink:)?href\s*=\s*"([^"]*)"', raw):
        if not match.group(1).startswith("#"):
            problems.append(f"external reference: href={match.group(1)!r}")

    return problems


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2

    path = sys.argv[1]
    problems = check(path)

    if problems:
        print(f"{path} is not a valid BIMI logo:")
        for p in problems:
            print(f"  - {p}")
        return 1

    print(f"{path}: valid SVG Tiny PS BIMI logo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
