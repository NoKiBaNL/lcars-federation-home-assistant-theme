"""Tests for scripts/build.py. Run: python -m unittest discover tests"""

from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402

THEMES = {
    "Enterprise 1701-D",
    "Enterprise 1701-E",
    "Enterprise 1701-E Nemesis",
    "Titan 80102",
    "Voyager 74656",
}
E_COLORS = "src/colors/enterprise-1701-e.yaml"


def contrast(first: str, second: str) -> float:
    """Return the WCAG contrast ratio of two colours."""

    def luminance(value: str) -> float:
        parts = [int(value[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        parts = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
        return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]

    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


class BuildTest(unittest.TestCase):
    """Build in a copy of the repository, so tests never change the real files."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "repo"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(".git", "docs"))

    def edit(self, name: str, old: str, new: str) -> None:
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def themes(self) -> dict:
        return yaml.safe_load(build.build(self.root))

    def assert_error(self, message: str) -> None:
        with self.assertRaisesRegex(build.BuildError, message):
            build.build(self.root)

    def test_theme_file_is_up_to_date(self) -> None:
        text = (ROOT / build.OUTPUT).read_text(encoding="utf-8")
        self.assertEqual(text, build.build(ROOT))

    def test_names_and_values(self) -> None:
        themes = self.themes()
        self.assertEqual(set(themes), THEMES)
        for name, theme in themes.items():
            self.assertEqual(theme["uix-theme"], name)
            self.assertEqual(list(theme["modes"]), ["dark"])
            values = {**theme, **theme["modes"]["dark"]}
            values.pop("modes")
            for key, value in values.items():
                self.assertIsInstance(value, str, key)

    def test_no_external_files_or_templates(self) -> None:
        text = build.build(self.root)
        self.assertNotRegex(text, r"https?://|@import|\{\{|\{%|javascript:")
        self.assertEqual(set(re.findall(r"url\(\"(.{10})", text)), {"data:font/"})

    def test_motion(self) -> None:
        for name, theme in self.themes().items():
            self.assertEqual(theme["modes"]["dark"]["lcars-motion"], "1", name)
        for value in ("1", '"fast"', '"1; }"'):
            with self.subTest(value):
                self.setUp()
                self.edit("src/template.yaml", '\nmotion: "1"', f"\nmotion: {value}")
                self.assert_error("'motion' must be a number")

    def test_motion_can_be_switched_off(self) -> None:
        for path in (ROOT / "src").rglob("*.yaml"):
            text = path.read_text(encoding="utf-8")
            for rule in re.findall(r"animation(?:-duration|-delay)?: [^;]+;", text):
                with self.subTest(f"{path.name}: {rule}"):
                    self.assertIn("* var(--lcars-motion, 1))", rule)
            quiet = text.count("@media (prefers-reduced-motion: no-preference)")
            if "animation:" in text:
                self.assertGreater(quiet, 0, path.name)

    def test_all_reading_directions(self) -> None:
        for path in (ROOT / "src").rglob("*.yaml"):
            with self.subTest(path.name):
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"(?m)^\s*(left|right|(margin|padding)-(left|right)):")
                self.assertNotRegex(text, r"text-align: (left|right)")

    def test_font_has_the_letters_of_many_languages(self) -> None:
        available = set()
        for part in ", ".join(build.FONT_RANGES.values()).split(", "):
            first, _, last = part.removeprefix("U+").partition("-")
            available.update(range(int(first, 16), int(last or first, 16) + 1))
        for letter in "éëïñçœßåøąćęłńśżčďěňřšťůžğışİőűășțėįųū":
            self.assertIn(ord(letter), available, letter)

    def test_one_theme_does_not_change_the_other(self) -> None:
        before = self.themes()
        self.edit(E_COLORS, "#EC943A", "#123456")
        self.edit("src/shapes/enterprise-1701-e.yaml", "28px", "10px")
        after = self.themes()
        self.assertNotEqual(before["Enterprise 1701-E"], after["Enterprise 1701-E"])
        self.assertEqual(before["Enterprise 1701-D"], after["Enterprise 1701-D"])

    def test_part(self) -> None:
        shape = "src/shapes/voyager-74656.yaml"
        self.edit("src/parts/elbow.yaml", "height: 22px", "height: 23px")
        themes = self.themes()
        self.assertIn("height: 23px", themes["Voyager 74656"]["uix-root"])
        self.assertNotIn("height: 23px", themes["Enterprise 1701-D"]["uix-root"])
        self.edit(shape, "part: elbow", "part: ../elbow")
        self.assert_error("there is no part named")

    def test_shape_replaces_shared_value(self) -> None:
        themes = self.themes()
        self.assertEqual(themes["Titan 80102"]["ha-card-border-width"], "2px")
        self.assertEqual(themes["Voyager 74656"]["ha-card-border-width"], "0px")

    def test_extra_colour_file(self) -> None:
        source = self.root / "src/colors/enterprise-1701-d.yaml"
        text = source.read_text(encoding="utf-8").replace("Enterprise 1701-D", "My Ship")
        (self.root / "src/colors/my-ship.yaml").write_text(text, encoding="utf-8")
        self.assertIn("My Ship", self.themes())

    def test_contrast(self) -> None:
        for path in (ROOT / "src/colors").glob("*.yaml"):
            colors = build.load_colors(path)["colors"]
            for role in ("frame", "block", "aux", "deep", "active", "current", "muted",
                         "accent", "success", "warning", "error", "text"):  # fmt: skip
                ratio = contrast(colors[role], colors["on-color"])
                self.assertGreaterEqual(ratio, 4.5, f"{path.name}: {role}")
            for role in ("text", "active"):
                ratio = contrast(colors[role], colors["off"])
                self.assertGreaterEqual(ratio, 4.5, f"{path.name}: {role} on off")

    def test_errors(self) -> None:
        cases = {
            "missing": ('  frame: "#EC943A"', "  # gone", "missing colours: frame"),
            "unknown": ('  frame: "', '  extra: "#000000"\n  frame: "', "unknown colours: extra"),
            "value": ('"#EC943A"', '"red; } * {"', "frame must look like"),
            "shape": ("shape: enterprise-1701-e", "shape: enterprise-1701-d", "must use"),
            "path": ("shape: enterprise-1701-e", "shape: ../../x", "not a valid shape name"),
            "no shape": ("shape: enterprise-1701-e", "shape: other", "there is no shape named"),
            "empty": ("shape: enterprise-1701-e", "shape: ''", "'shape' must be a text value"),
            "theme": ("theme: Enterprise 1701-E", "theme: 'a: {b}'", "not allowed"),
            "twice": ("theme: Enterprise 1701-E", "theme: Enterprise 1701-D", "is used twice"),
            "yaml": ("colors:", "colors: [", "enterprise-1701-e.yaml"),
        }
        original = (self.root / E_COLORS).read_text(encoding="utf-8")
        for name, (old, new, message) in cases.items():
            with self.subTest(name):
                (self.root / E_COLORS).write_text(original, encoding="utf-8")
                self.edit(E_COLORS, old, new)
                self.assert_error(message)

    def test_colour_in_shape_is_refused(self) -> None:
        self.edit("src/shapes/enterprise-1701-d.yaml", "var(--lcars-frame)", "#FF9900")
        self.assert_error("use a colour role")

    def test_wrong_file_content(self) -> None:
        cases = {
            "- a list": "expected a mapping",
            "theme: A\nshape: enterprise-1701-e\ncolors: text": "'colors' must be a mapping",
            "!!python/object/apply:os.getcwd []": "could not determine a constructor",
        }
        for text, message in cases.items():
            with self.subTest(text):
                (self.root / E_COLORS).write_text(text, encoding="utf-8")
                self.assert_error(message)

    def test_wrong_shape_name(self) -> None:
        self.edit("src/shapes/enterprise-1701-e.yaml", "name: enterprise-1701-e", "name: other")
        self.assert_error("'name' must be 'enterprise-1701-e'")

    def test_comments_are_left_out(self) -> None:
        css = "a {\n  /* one\n     two */\n  content: \"/* text */\";\n}\n"
        self.assertEqual(build.remove_comments(css), 'a {\n  content: "/* text */";\n}\n')
        self.assertNotIn("/*", build.build(self.root))

    def test_missing_parts(self) -> None:
        shape = "src/shapes/enterprise-1701-e.yaml"
        cases = (
            (shape, "\nheader: |", "\nheaders: |", "'header' must be a text value"),
            (shape, "\nvariables:", "\nvariable:", "'variables' is missing"),
            ("src/template.yaml", "\nbase:", "\nbases:", "template.yaml: 'base' is missing"),
        )
        for path, old, new, message in cases:
            with self.subTest(message):
                original = (self.root / path).read_text(encoding="utf-8")
                self.edit(path, old, new)
                self.assert_error(message)
                (self.root / path).write_text(original, encoding="utf-8")

    def test_styles(self) -> None:
        path = Path("shape.yaml")
        for css in ("", 'a { content: "}"; } /* it\'s { */', "a { width: calc((1px + 2px) * 3); }"):
            with self.subTest(css):
                build.check_css(path, "header", css)
        cases = {
            "a { color: red;": "'header' has a '{' that is not closed",
            "a { color: red; } }": "'header' has a '}' in the wrong place",
            "a { width: calc(1px; }": "'header' has a '}' in the wrong place",
            'a { content: "x; }': "a quote that is not closed",
        }
        for css, message in cases.items():
            with self.subTest(css), self.assertRaisesRegex(build.BuildError, message):
                build.check_css(path, "header", css)

    def test_no_colour_files(self) -> None:
        shutil.rmtree(self.root / "src/colors")
        self.assert_error("no colour files found")

    def test_template_colours(self) -> None:
        self.assertEqual(build.render_color("a", "{on-color}", "t1"), "      a: *t1_on_color")
        self.assertEqual(build.render_color("a", 'b"', "t1"), '      a: "b\\""')
        for value, message in {"{other}": "unknown colour", "x {text}": "one role"}.items():
            with self.subTest(value), self.assertRaisesRegex(build.BuildError, message):
                build.render_color("a", value, "t1")

    def run_main(self, *arguments: str) -> tuple[int, str]:
        output = io.StringIO()
        content = build.build
        with (
            patch.object(build, "ROOT", self.root),
            patch.object(build, "build", lambda: content(self.root)),
            redirect_stdout(output),
            redirect_stderr(output),
        ):
            return build.main(list(arguments)), output.getvalue()

    def test_command_line(self) -> None:
        target = self.root / build.OUTPUT
        original = target.read_bytes()
        target.unlink()
        for arguments, code, message in (
            (["--check"], 1, "out of date"),
            ([], 0, "Wrote"),
            (["--check"], 0, "up to date"),
        ):
            result = self.run_main(*arguments)
            self.assertEqual(result[0], code)
            self.assertIn(message, result[1])
        self.assertEqual(target.read_bytes(), original)
        self.edit(E_COLORS, "#EC943A", "orange")
        self.assertEqual(self.run_main()[0], 1)


if __name__ == "__main__":
    unittest.main()
