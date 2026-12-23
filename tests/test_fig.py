#!/usr/bin/env python3
# version: 1.3.3
# author: harry.ran
"""Run with python3 -m unittest discover -s tests. Set WUXI_BITMAPS=1 for rendering."""
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/wuxi-fig/scripts"
sys.path.insert(0, str(SCRIPTS))
import export_diagram as export
from svgkit import STYLES


class FigureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.svg = self.folder / "sample.svg"
        self.out = self.folder / "out.png"
        self.out.write_bytes(b"previous")
        self.svg.write_text('<svg width="80" height="60"/>')

    def draw(self, layout, name, style="academic", *options):
        out = self.folder / name
        subprocess.run([sys.executable, str(SCRIPTS / "draw_example.py"),
                        layout, str(out), "--style", style, *options], check=True)
        return out

    def test_standalone_license(self):
        skill = SCRIPTS.parent
        target = self.folder/".agents/skills"/skill.name
        shutil.copytree(skill, target)
        license_text = (skill.parents[1]/"LICENSE").read_bytes()
        self.assertIn(b"Copyright (c) 2026 harry.ran", license_text)
        self.assertEqual((target/"LICENSE").read_bytes(), license_text)
        header = (target/"SKILL.md").read_text().split("\n---\n", 1)[0]
        self.assertIn("license: MIT", header.splitlines())

    def test_public_tree_whitelist(self):
        root = SCRIPTS.parents[2]
        allowed_root = {
            ".gitignore", "CONTRIBUTING.md", "LICENSE", "PRIVACY.md",
            "README.md", "README.zh-CN.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
            "guide.md", "guide.zh-CN.md",
        }
        allowed_dirs = {".github", "examples", "images", "skills", "tests"}
        allowed_suffixes = {".gif", ".md", ".png", ".py", ".svg", ".yaml", ".yml"}
        if (root / ".git").exists():
            raw = subprocess.check_output(
                ["git", "-c", "core.quotepath=false", "-C", str(root), "ls-files", "-z"]
            ).decode("utf-8")
            paths = [p for p in raw.split("\0") if p]
        else:
            paths = [
                p.relative_to(root).as_posix()
                for p in root.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts and p.suffix not in {".pyc", ".pyo"}
            ]
        self.assertTrue(paths)
        for path in paths:
            parts = PurePosixPath(path).parts
            if any(part.startswith(".") for part in parts):
                valid_dot = path == ".gitignore" or (
                    len(parts) == 3 and parts[:2] == (".github", "workflows")
                    and not parts[2].startswith(".")
                    and PurePosixPath(path).suffix in {".yaml", ".yml"}
                )
                self.assertTrue(valid_dot, f"unapproved dot path: {path}")
            if len(parts) == 1:
                self.assertIn(path, allowed_root, path)
            else:
                self.assertIn(parts[0], allowed_dirs, path)
            if parts[-1] not in {".gitignore", "LICENSE"}:
                self.assertIn(PurePosixPath(path).suffix, allowed_suffixes, path)

    def test_examples(self):
        for layout in "architecture topology context journey entity interaction sequence state".split():
            for style in STYLES:
                for lang in ("zh-CN", "en"):
                    with self.subTest(layout=layout, style=style, lang=lang):
                        options = ["--lang", "en"] if lang == "en" else []
                        f = self.draw(layout, "diagram.svg", style, *options)
                        root = ElementTree.parse(f).getroot()
                        self.assertTrue(root.tag.endswith("}svg"))
                        check = self.assertNotRegex if lang == "en" else self.assertRegex
                        check("".join(root.itertext()), r"[\u4e00-\u9fff]")
                        export.checked_inputs([f], 1)
                        if layout == "interaction" and style == "academic":
                            sample = SCRIPTS.parents[2] / f"images/interaction.{lang}.svg"
                            self.assertEqual(f.read_bytes(), sample.read_bytes())

    def test_style_previews(self):
        root = SCRIPTS.parents[2]
        for lang, doc in (("zh-CN", "README.zh-CN.md"), ("en", "README.md")):
            with self.subTest(lang=lang):
                path = f"skills/wuxi-fig/references/styles.{lang}.svg"
                self.assertIn(f"]({path})", (root / doc).read_text())
                self.assertIn(f"](../{path})", (root / "examples" / doc).read_text())
                svg = ElementTree.fromstring(export.checked_inputs([root / path], 1)[0])
                flags = [e.text for e in svg.findall(".//{*}text") if e.text.startswith("--style ")]
                self.assertCountEqual(flags, [f"--style {name}" for name in STYLES])
                ids = [e.get("id") for e in svg.iter() if e.get("id")]
                self.assertEqual(len(ids), len(set(ids)))
                for element in svg.iter():
                    for value in element.attrib.values():
                        if value.startswith("url(#"):
                            self.assertIn(value[5:-1], ids)

    def test_payment_views(self):
        root = SCRIPTS.parents[2]
        for lang in ("zh-CN", "en"):
            for view, image in (("checkout", "checkout"), ("sequence", "payment")):
                with self.subTest(lang=lang, view=view):
                    args = ["--lang", "en"] if lang == "en" else []
                    subprocess.run([sys.executable, "-B", str(root / "examples/payment.py"),
                                    view, str(self.svg), *args], check=True)
                    self.assertEqual(self.svg.read_bytes(), (root / f"images/{image}.{lang}.svg").read_bytes())
                    export.checked_inputs([self.svg], 1)

    def test_english_storyboards(self):
        for layout, count in (("state", 6), ("sequence", 5), ("interaction", 6)):
            frames = self.folder / layout
            self.draw(layout, "sample.svg", "academic", "--lang", "en", "--frames-dir", frames)
            files = sorted(frames.glob("*.svg"))
            self.assertEqual(len(files), count)
            for index, frame in enumerate(files, 1):
                text = "".join(ElementTree.parse(frame).getroot().itertext())
                self.assertIn(f"{index} / {count}", text)
                self.assertNotRegex(text, r"[\u4e00-\u9fff]")

    def test_budget_before_render(self):
        with patch.object(export, "render_sources") as renderer:
            for content in ('<svg width="9000" height="1"/>', '<svg width="5000" height="4000"/>',
                            '<svg width="2" height="2"><use href="other.svg"/></svg>',
                            '<!DOCTYPE svg><svg width="2" height="2"/>',
                            '<svg width="2" height="2"><script/></svg>',
                            'x' * (export.MAX_BYTES + 1)):
                self.svg.write_text(content)
                with self.assertRaises(ValueError):
                    export.export_diagram([self.svg], self.out)
            self.svg.write_text('<svg width="4000" height="4000"/>')
            for n in (3, 121):
                with self.assertRaises(ValueError):
                    export.export_diagram([self.svg]*n, self.out.with_suffix(".gif"))
            with self.assertRaises(ValueError):
                export.export_diagram([self.svg], self.out, scale=3)
            renderer.assert_not_called()
        self.assertEqual(self.out.read_bytes(), b"previous")

    def test_static_elements_only(self):
        tags = ("Script", "foreignObject", "STYLE", "Animate", "animateTransform",
                "animateMotion", "animateColor", "set", "discard", "feImage", "iframe",
                "EMBED", "object")
        with patch.object(export, "render_sources") as renderer:
            for tag in tags:
                with self.subTest(tag=tag):
                    self.svg.write_text(f'<svg width="20" height="20" xmlns:x="urn:test">'
                                        f'<g><x:{tag}/></g></svg>')
                    with self.assertRaisesRegex(ValueError, "静态 SVG"):
                        export.export_diagram([self.svg], self.out)
            renderer.assert_not_called()
        self.svg.write_text('<svg width="20" height="20"><rect id="box"/><use href="#box"/></svg>')
        self.assertEqual(export.checked_inputs([self.svg], 1), [self.svg.read_bytes()])

    def test_missing_pillow(self):
        with patch.dict(sys.modules, {"PIL": None, "PIL.Image": None}):
            with self.assertRaisesRegex(ValueError, "Pillow"):
                export.export_diagram([self.svg], self.out)

    def test_write_failure_preserves_file(self):
        class BrokenImage:
            def save(self, path, image_format, **kwargs):
                path.write_bytes(b"partial")
                raise OSError("interrupted write")

        with patch.object(export, "require_pillow"), patch.object(
                export, "render_sources", return_value=[BrokenImage()]):
            with self.assertRaises(OSError):
                export.export_diagram([self.svg], self.out)
        self.assertEqual(self.out.read_bytes(), b"previous")
        self.assertEqual(set(self.folder.iterdir()), {self.svg, self.out})

    def test_timeout_cleanup(self):
        with patch.object(export.shutil, "which", return_value=None), \
                patch.object(export, "chrome_frames", side_effect=subprocess.TimeoutExpired("chrome", 90)) as chrome:
            with self.assertRaises(subprocess.TimeoutExpired):
                export.render_sources([b""], 1)
            self.assertFalse(chrome.call_args.args[2].exists())

    @unittest.skipUnless(os.getenv("WUXI_BITMAPS") == "1", "optional renderer")
    def test_readme_animations(self):
        from PIL import Image, ImageSequence
        root = SCRIPTS.parents[2]
        for lang, doc in (("zh-CN", "README.zh-CN.md"), ("en", "README.md")):
            sample = f"images/payment.{lang}.gif"
            self.assertIn(f"]({sample})", (root / doc).read_text())
            with Image.open(root / sample) as image:
                self.assertEqual((image.size, image.n_frames, image.info.get("loop")), ((710, 404), 7, 0))
                for frame in ImageSequence.Iterator(image):
                    self.assertEqual(frame.info.get("duration"), 1200)

    @unittest.skipUnless(os.getenv("WUXI_BITMAPS") == "1", "optional renderer")
    def test_bitmaps(self):
        from PIL import Image, ImageSequence
        for layout, ext, count in [("interaction", "png", 1), ("sequence", "jpg", 1), ("state", "gif", 6)]:
            with Image.open(self.draw(layout, "result." + ext)) as image:
                self.assertEqual(getattr(image, "n_frames", 1), count)
                for frame in ImageSequence.Iterator(image):
                    frame.load()
