#!/usr/bin/env python3
"""Regenerates index.json from themes/*.theme.css.

Usage:
    python tools/generate_index.py          write index.json
    python tools/generate_index.py --check  fail if it is out of date
"""

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEMES = ROOT / "themes"
INDEX = ROOT / "index.json"
RAW_BASE = "https://raw.githubusercontent.com/ravenwo/themes/main/themes/"
# Raven installs a theme under the name it gets from its own theme_file_name():
# lowercase letters and digits, with single dashes between words.
NAME = re.compile(r"^([a-z0-9]+(?:-[a-z0-9]+)*)\.theme\.css$")
TAG = re.compile(r"^\s*\*?\s*@([A-Za-z]+)\s+(.*?)\s*$")
BLOCK = re.compile(r"([^{}]+)\{([^{}]*)\}", re.S)
VAR = re.compile(r"--([A-Za-z0-9-]+)\s*:\s*([^;]+);")
IMPORTANT = re.compile(r"\s*!important\s*$", re.I)
PLATFORM = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
COLOR = re.compile(
    r"^(?:#[0-9a-fA-F]{3,8}|(?:rgb|rgba|hsl|hsla|oklch)\([0-9a-zA-Z.,%\s/]+\)|[a-zA-Z]+)$"
)
# Preview colors for the website and the catalog card. Any of these variables
# may name the color; a theme does not need all of them.
COLORS = (
    (
        "bg",
        (
            "bg-tertiary",
            "background-base-lowest",
            "background-base-low",
            "background-tertiary",
            "bg-base-tertiary",
            "bg-primary",
            "background-primary",
            "bg-base-primary",
            "bg-1",
            "bg-3",
        ),
    ),
    (
        "side",
        (
            "bg-secondary",
            "background-secondary",
            "bg-base-secondary",
            "background-base-lower",
            "panel",
            "bg-2",
        ),
    ),
    (
        "card",
        (
            "bg-elevated",
            "background-surface-high",
            "background-floating",
            "bg-4",
        ),
    ),
    (
        "accent",
        (
            "accent",
            "accent-color",
            "accent-1",
            "brand-experiment",
            "brand-500",
            "background-brand",
        ),
    ),
    ("text", ("text-normal", "text-primary", "text-1", "text-2")),
    ("muted", ("text-muted", "text-secondary", "text-3", "text-4")),
)


def platforms_of(value):
    """The `@platform` list: `desktop`, `mobile`, an OS, or a comma list."""
    if value is None:
        return []
    targets = [part.strip().lower() for part in value.split(",")]
    if not targets or any(not target for target in targets):
        raise ValueError("@platform lists no target")
    for target in targets:
        if not PLATFORM.match(target):
            raise ValueError(f"@platform target {target!r} is not a platform name")
    return targets


def metadata(source):
    """The `@name`, `@description`, ... tags in the leading comment block."""
    tags = {}
    text = source.lstrip()
    if not text.startswith("/*"):
        return tags
    end = text.find("*/")
    if end == -1:
        return tags
    for line in text[2:end].splitlines():
        match = TAG.match(line)
        if match:
            tags.setdefault(match.group(1).lower(), match.group(2))
    return tags


def color_variables(source):
    """Readable color custom properties set in the theme's root blocks."""
    values = {}
    for selector, body in BLOCK.findall(source):
        if not (":root" in selector or ".theme-dark" in selector or ".theme-light" in selector):
            continue
        for name, raw in VAR.findall(body):
            value = IMPORTANT.sub("", raw.strip())
            if COLOR.match(value):
                values.setdefault(name.lower(), value)
    return values


def preview_colors(values):
    """The preview colors from `values`, or an empty map when it holds no colors."""
    if not values:
        return {}
    preview = {}
    for color, names in COLORS:
        value = next((values[name] for name in names if name in values), None)
        if value is not None:
            preview[color] = value
    fallback = preview.get("bg") or next(iter(values.values()))
    for color, _ in COLORS:
        preview.setdefault(color, fallback)
    return preview


def entry(path):
    file = path.name
    match = NAME.match(file)
    if not match or len(match.group(1)) > 64:
        raise ValueError(
            f"{file}: name must be 1 to 64 lowercase letters, digits or single dashes, then .theme.css"
        )
    # Hash the bytes GitHub serves: the blob stores LF line endings, also when
    # a Windows checkout writes CRLF into the working tree.
    data = path.read_bytes().replace(b"\r\n", b"\n")
    try:
        source = data.decode("utf-8")
    except UnicodeDecodeError as err:
        raise ValueError(f"{file}: not UTF-8 text: {err}") from err
    if re.search(r"@import\b", source):
        raise ValueError(f"{file}: themes must be one file; remove @import")
    tags = metadata(source)
    for key in ("name", "description", "author", "version"):
        if not tags.get(key):
            raise ValueError(f"{file}: header needs @{key}")
    mode = tags.get("mode", "adaptive").strip().lower()
    if mode not in ("dark", "light", "adaptive"):
        raise ValueError(f"{file}: @mode must be dark, light or adaptive")
    preview = preview_colors(color_variables(source))
    if not preview:
        raise ValueError(
            f"{file}: sets no colors Raven can apply; add color variables in :root"
        )
    try:
        platforms = platforms_of(tags.get("platform"))
    except ValueError as err:
        raise ValueError(f"{file}: {err}") from err
    item = {
        "id": match.group(1),
        "name": tags["name"],
        "description": tags["description"],
        "author": tags["author"],
        "version": tags["version"],
        "mode": mode,
    }
    if platforms:
        item["platforms"] = platforms
    item.update(
        {
            "file": file,
            "url": f"{RAW_BASE}{file}",
            "sha256": hashlib.sha256(data).hexdigest(),
            "colors": preview,
        }
    )
    return item


def catalog():
    themes = []
    if THEMES.is_dir():
        for path in sorted(THEMES.iterdir(), key=lambda path: path.name):
            if path.name.startswith(".") or not path.is_file():
                continue
            if path.name == "README.md":
                continue
            themes.append(entry(path))
    if not themes:
        raise ValueError("no .theme.css files in themes/")
    return {"schema": 1, "themes": themes}


def main():
    args = sys.argv[1:]
    unknown = [arg for arg in args if arg != "--check"]
    if unknown:
        print(f"usage: {Path(__file__).name} [--check]", file=sys.stderr)
        return 2
    try:
        index = catalog()
    except ValueError as err:
        print(f"themes: {err}", file=sys.stderr)
        return 1
    content = json.dumps(index, indent=2) + "\n"
    current = INDEX.read_text(encoding="utf-8") if INDEX.is_file() else ""
    if "--check" in args:
        if current != content:
            print(
                "index.json is out of date. Run: python tools/generate_index.py",
                file=sys.stderr,
            )
            return 1
        print(f"index.json is current ({len(index['themes'])} themes)")
        return 0
    if current != content:
        INDEX.write_text(content, encoding="utf-8", newline="\n")
    print(f"index.json updated ({len(index['themes'])} themes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
