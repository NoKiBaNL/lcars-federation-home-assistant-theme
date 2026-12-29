#!/usr/bin/env python3
"""Build themes/enterprise-1701.yaml from the files in src/.

Usage:
    python scripts/build.py           write the theme file
    python scripts/build.py --check   fail if the theme file is out of date

How it works:
    1. load_template, load_colors and load_shape read the files in src/ and check
       them, so that a mistake gives a message with the name of the file.
    2. render_theme writes the text of one theme for each file in src/colors.
    3. main writes the result, or compares it with the existing file.

The result is written as text and not with yaml.dump, because that would lose the
comments and the readable anchor names, which people need to change the colours.

The script reads local files only and makes no network connection.
"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = Path("themes/enterprise-1701.yaml")
FONTS = Path("assets/fonts")
# Antonio stands low on its line, which cuts letters such as g and p in narrow buttons.
# These values move it up and keep the height of a line. Safari ignores them.
FONT_METRICS = ('    ascentOverride: "105%"', '    descentOverride: "25%"')
# Each font file with the characters it is used for, from the Fontsource package
FONT_RANGES = {
    "antonio-latin-500-normal.woff2": (
        "U+20-7E, U+A0-FF, U+131, U+152-153, U+2C6, U+2DA, U+2DC, U+300-301, U+303-304, U+308, "
        "U+2013-2014, U+2018-201A, U+201C-201E, U+2022, U+2026, U+2039-203A, U+2044, U+20AC, "
        "U+2122, U+2212, U+2215"
    ),
    "antonio-latin-ext-500-normal.woff2": (
        "U+100-130, U+132-148, U+14C-151, U+154-161, U+164-165, U+168-17E, U+192, U+1C4-1CC, "
        "U+1F1-1F5, U+200-21B, U+237, U+2C9, U+1E02-1E03, U+1E0A-1E0B, U+1E1E-1E1F, "
        "U+1E40-1E41, U+1E56-1E57, U+1E60-1E61, U+1E6A-1E6B, U+1E80-1E85, U+1EF2-1EF3, U+2020"
    ),
}

# Always use these patterns with fullmatch, so that the whole text has to be valid
HEX = re.compile(r"#[0-9A-Fa-f]{6}")
ROLE = re.compile(r"\{([a-z-]+)\}")  # {role} in src/template.yaml
SAFE_NAME = re.compile(r"[a-z0-9-]+")  # No dots or slashes, it becomes a file name
MOTION = re.compile(r"\d(\.\d+)?")
THEME_NAME = re.compile(r"[\w .+-]+")
# Comments and texts in styles. Brackets in them do not count.
CSS_SKIP = re.compile(r"""/\*[^*]*\*+(?:[^/*][^*]*\*+)*/|"[^"\n]*"|'[^'\n]*'""")
# A comment on lines of its own
CSS_COMMENT = re.compile(r"^[ \t]*/\*[^*]*\*+(?:[^/*][^*]*\*+)*/[ \t]*\n", re.MULTILINE)
CSS_PAIRS = {"}": "{", ")": "(", "]": "["}
# The colour roles, in the order in which they appear in the theme file. To add one,
# add it here and in every file in src/colors.
ROLES = (
    "background", "on-color", "text", "frame", "block", "aux", "deep", "active",
    "current", "muted", "accent", "success", "warning", "error", "unavailable", "off",
)  # fmt: skip

# Selectors that replace BAR, ROW and TITLE in the `header` part of a shape file
HEADERS = {
    "uix-root": {"BAR": ".header", "ROW": ".toolbar", "TITLE": ".main-title"},
    "uix-top-app-bar-fixed": {"BAR": ".top-app-bar", "ROW": ".row", "TITLE": ".title"},
}


class BuildError(Exception):
    """A problem in one of the source files."""


def load(path: Path) -> dict:
    """Read a YAML file that must hold a mapping."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as err:
        raise BuildError(f"{path.name}: {err}") from err
    if not isinstance(data, dict):
        raise BuildError(f"{path.name}: expected a mapping")
    return data


def check_names(path: Path, data: dict) -> None:
    """Check the theme name and the shape name of a colour file."""
    for key in ("theme", "shape"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise BuildError(f"{path.name}: '{key}' must be a text value")
    if not SAFE_NAME.fullmatch(data["shape"]):
        raise BuildError(f"{path.name}: '{data['shape']}' is not a valid shape name")
    if not THEME_NAME.fullmatch(data["theme"]):
        raise BuildError(f"{path.name}: the theme name has characters that are not allowed")


def check_colors(path: Path, colors: object) -> None:
    """Check that every colour role has a valid colour value."""
    if not isinstance(colors, dict):
        raise BuildError(f"{path.name}: 'colors' must be a mapping")
    if missing := sorted(set(ROLES) - set(colors)):
        raise BuildError(f"{path.name}: missing colours: {', '.join(missing)}")
    if unknown := sorted(str(key) for key in set(colors) - set(ROLES)):
        raise BuildError(f"{path.name}: unknown colours: {', '.join(unknown)}")
    for role, value in colors.items():
        if not isinstance(value, str) or not HEX.fullmatch(value):
            raise BuildError(f'{path.name}: {role} must look like "#AABBCC", with quotes')


def check_css(path: Path, key: str, css: object) -> None:
    """Check that every bracket and quote in a block of styles is closed."""
    if not isinstance(css, str):
        raise BuildError(f"{path.name}: '{key}' must be a text value")
    opened: list[str] = []
    for character in CSS_SKIP.sub("", css):
        if character in CSS_PAIRS.values():
            opened.append(character)
        elif character in CSS_PAIRS and (not opened or opened.pop() != CSS_PAIRS[character]):
            raise BuildError(f"{path.name}: '{key}' has a '{character}' in the wrong place")
        elif character in "\"'":
            raise BuildError(f"{path.name}: '{key}' has a quote that is not closed")
    if opened:
        raise BuildError(f"{path.name}: '{key}' has a '{opened[-1]}' that is not closed")


def check_sections(path: Path, data: dict, names: tuple[str, ...]) -> None:
    """Check that the parts of a source file are there, and check the styles for UIX."""
    for name in names:
        if not isinstance(data.get(name), dict):
            raise BuildError(f"{path.name}: '{name}' is missing or is not a mapping")
    for key, css in data["uix"].items():
        check_css(path, key, css)


def load_template(path: Path) -> dict:
    """Read and check the shared base."""
    template = load(path)
    check_sections(path, template, ("base", "colors", "uix"))
    check_css(path, "header", template.get("header"))
    if not isinstance(template.get("motion"), str) or not MOTION.fullmatch(template["motion"]):
        raise BuildError(f'{path.name}: \'motion\' must be a number with quotes, such as "1"')
    return template


def load_colors(path: Path) -> dict:
    """Read and check a colour file."""
    data = load(path)
    check_names(path, data)
    check_colors(path, data.get("colors"))
    return data


def add_part(source: Path, shape_file: Path, shape: dict) -> dict:
    """Put the styles of a file in src/parts before the styles of a shape.

    A part holds what several shapes share but not all of them. The styles of the
    shape come last, so that they can change the part.
    """
    parts = {path.stem: path for path in (source / "parts").glob("*.yaml")}
    path = parts.get(str(shape["part"]))
    if path is None:
        raise BuildError(f"{shape_file.name}: there is no part named '{shape['part']}'")
    part = load(path)
    check_sections(path, part, ("uix",))
    check_css(path, "header", part.get("header"))
    styles = {key: part["uix"].get(key, "") + css for key, css in shape["uix"].items()}
    return {
        **shape,
        "header": part["header"] + shape["header"],
        "uix": {**part["uix"], **styles},
    }


def load_shape(source: Path, colors_file: Path, name: str) -> dict:
    """Read the shape for a colour file.

    A colour file with a shape of its own must use that shape. An extra colour
    file, for example a copy with your own colours, can use any shape.
    """
    shapes = {path.stem for path in (source / "shapes").glob("*.yaml")}
    if name not in shapes:
        raise BuildError(f"{colors_file.name}: there is no shape named '{name}'")
    if colors_file.stem in shapes and name != colors_file.stem:
        raise BuildError(
            f"{colors_file.name}: uses shape '{name}', but must use '{colors_file.stem}'"
        )
    path = source / "shapes" / f"{name}.yaml"
    shape = load(path)
    if shape.get("name") != name:
        raise BuildError(f"shapes/{name}.yaml: 'name' must be '{name}'")
    check_sections(path, shape, ("variables", "uix"))
    check_css(path, "header", shape.get("header"))
    check_css(path, "root", shape.get("root", ""))
    return add_part(source, path, shape) if "part" in shape else shape


def check_no_colors(path: Path) -> None:
    """The template and the shapes must use colour roles, not colour values."""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"#[0-9A-Fa-f]{3,8}\b", line):
            raise BuildError(f"{path.name}:{number}: use a colour role, not a colour value")


def block(key: str, text: str) -> list[str]:
    """Write a multi-line value."""
    return [f"  {key}: |", *(f"    {line}" if line else "" for line in text.strip().splitlines())]


def anchor(prefix: str, role: str) -> str:
    """Return the YAML anchor name of a colour role."""
    return f"{prefix}_{role.replace('-', '_')}"


def render_variables(template: dict, shape: dict) -> list[str]:
    """Write the theme variables that hold no colours."""
    lines = []
    # A shape can replace a value of the shared base
    base = {key: value for key, value in template["base"].items() if key not in shape["variables"]}
    # json.dumps adds quotes and escapes, and its result is valid YAML as well
    for title, values in (("Shared base", base), ("Shape", shape["variables"])):
        lines.append(f"  # {title}")
        lines += [f"  {key}: {json.dumps(str(value))}" for key, value in values.items()]
    return lines


def remove_comments(css: str) -> str:
    """Leave out comments, which are for developers and would make the theme larger."""
    return CSS_COMMENT.sub("", css)


def render_header(part: dict, selectors: dict[str, str]) -> str:
    """Return the header styles of a source file for one of the Home Assistant headers."""
    css = remove_comments(part["header"])
    for word, selector in selectors.items():
        css = re.sub(rf"\b{word}\b", selector, css)
    return css


def render_fonts(folder: Path) -> str:
    """Return the font files as text, so that nothing has to be downloaded."""
    lines = []
    for name, characters in FONT_RANGES.items():
        data = base64.b64encode((folder / name).read_bytes()).decode("ascii")
        lines += [
            f"{name.removesuffix('-500-normal.woff2')}:",
            "  family: Antonio",
            f'  source: url("data:font/woff2;base64,{data}") format("woff2")',
            "  descriptors:",
            '    weight: "100 900"',
            "    display: swap",
            *FONT_METRICS,
            f'    unicodeRange: "{characters}"',
        ]
    return "\n".join(lines)


def render_styles(template: dict, shape: dict, theme: str, font: str) -> list[str]:
    """Write the font and the styles for UIX."""
    lines = ["", "  # Optional layer: only used when UI eXtension (UIX) is installed"]
    lines.append(f"  uix-theme: {json.dumps(theme)}")
    lines += block("uix-fonts", font)
    # A copy, because the next theme uses the same template
    styles = dict(template["uix"])
    for key, selectors in HEADERS.items():
        for part in (template, shape):
            styles[key] = styles.get(key, "") + render_header(part, selectors)
    styles["uix-root"] += shape.get("root", "")
    for key, value in shape["uix"].items():
        styles[key] = styles.get(key, "") + value
    for key, value in styles.items():
        lines += block(key, remove_comments(value))
    return lines


def render_color(key: str, value: str, prefix: str) -> str:
    """Write one theme colour: a reference to a colour role, or plain text."""
    if match := ROLE.fullmatch(value):
        if match[1] not in ROLES:
            raise BuildError(f"template.yaml: {key} uses unknown colour '{match[1]}'")
        return f"      {key}: *{anchor(prefix, match[1])}"
    if "{" in value:
        raise BuildError(f"template.yaml: {key} must be one role or plain text")
    return f"      {key}: {json.dumps(value)}"


def render_colors(template: dict, colors: dict, prefix: str) -> list[str]:
    """Write the dark mode with the colours.

    Each colour is written once with a YAML anchor (&t1_frame). The variables below
    it refer to that anchor (*t1_frame), so one change by hand works everywhere.
    """
    return [
        "",
        "  # LCARS is a dark design, so only a dark mode is defined",
        "  modes:",
        "    dark:",
        "      # ---- YOUR COLOURS: change the values between the quotes ----",
        *(
            f'      lcars-{role}: &{anchor(prefix, role)} "{colors[role].upper()}"'
            for role in ROLES
        ),
        '      # Motion: "1" is on, "0" is off, "2" is half the speed',
        f'      lcars-motion: "{template["motion"]}"',
        "      # ---- end of your colours, everything below follows them ----",
        *(render_color(key, str(value), prefix) for key, value in template["colors"].items()),
    ]


def render_theme(data: dict, shape: dict, template: dict, font: str, prefix: str) -> list[str]:
    """Write one theme."""
    return [
        f"{json.dumps(data['theme'])}:",
        *render_variables(template, shape),
        *render_styles(template, shape, data["theme"], font),
        *render_colors(template, data["colors"], prefix),
    ]


def build(root: Path = ROOT) -> str:
    """Return the content of the theme file."""
    source = root / "src"
    for path in sorted({*source.rglob("*.yaml")} - {*source.glob("colors/*.yaml")}):
        check_no_colors(path)
    template = load_template(source / "template.yaml")
    font = render_fonts(root / FONTS)
    color_files = sorted((source / "colors").glob("*.yaml"))
    if not color_files:
        raise BuildError("no colour files found in src/colors")

    lines = [
        "# LCARS Federation Home Assistant Theme. MIT License.",
        "# Unofficial fan project, not affiliated with Paramount or CBS.",
        "# Includes the Antonio font, SIL Open Font License 1.1.",
        "#",
        "# This file is generated from src/ by scripts/build.py.",
        "# To change colours by hand, look for YOUR COLOURS and see the README.",
    ]
    # The prefix t1, t2 and so on keeps the anchors of the themes apart
    names: set[str] = set()
    for index, path in enumerate(color_files):
        data = load_colors(path)
        if data["theme"] in names:
            raise BuildError(f"{path.name}: the theme name '{data['theme']}' is used twice")
        names.add(data["theme"])
        shape = load_shape(source, path, data["shape"])
        lines += ["", *render_theme(data, shape, template, font, f"t{index + 1}")]
    text = "\n".join(lines) + "\n"
    yaml.safe_load(text)  # Fails when the result is not valid YAML
    return text


def main(arguments: list[str] | None = None) -> int:
    """Run the script."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="only check the theme file")
    args = parser.parse_args(arguments)
    try:
        text = build()
    except (BuildError, OSError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    target = ROOT / OUTPUT
    if args.check:
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            print(f"{OUTPUT} is out of date. Run: python scripts/build.py", file=sys.stderr)
            return 1
        print(f"{OUTPUT} is up to date")
        return 0
    target.parent.mkdir(exist_ok=True)
    target.write_text(text, encoding="utf-8")
    print(f"Wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
