"""Check formula delivery on articles, records and attached Markdown readers."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_site import SOURCE, fixture, note
from build import Builder
from core import Catalog


class MathJaxSVGTests(unittest.TestCase):
    def test_original_tex_and_assets_reach_all_supported_page_types(self):
        with tempfile.TemporaryDirectory() as temp:
            root = fixture(Path(temp) / "site")
            folder = note(root, body=r"Inline $\dot{x}$. Display:" + "\n\n"
                          + r"$$\bar{x}+\hat{x}+\vec{x}+\widetilde{x}\tag{1}$$",
                          files=[dict(path="transcript.md", role="transcript")])
            (folder / "transcript.md").write_text(r"# Transcript" + "\n\n" + r"$\tilde{x}$")
            (root / "data/works.yml").write_text(
                'works:\n  - id: math-record\n    title: Research record\n    type: thesis\n'
                '    tags: [decision-theory]\n    abstract: "A formula $x^2$."\n')
            out = root / "output"
            builder = Builder(Catalog(root), out)
            builder.build()
            paths = ["entries/a/index.html", "research/index.html", "tags/decision-theory/index.html",
                     "assets/entries/a/transcript.html"]
            for path in paths:
                with self.subTest(path=path):
                    page = (out / path).read_text()
                    self.assertIn('class="math ', page)
                    self.assertIn('href="/academic/theme/mathjax-svg.css"', page)
                    self.assertIn('src="/academic/theme/mathjax-svg.js"', page)
                    self.assertIn('href="/academic/theme/reading-layout.css"', page)
                    self.assertIn('src="/academic/theme/reading-layout.js"', page)
                    self.assertNotIn("math-overbar-base", page)
            article = (out / paths[0]).read_text()
            self.assertIn(r"\(\dot{x}\)", article)
            self.assertIn(r"\[\bar{x}+\hat{x}+\vec{x}+\widetilde{x}\tag{1}\]", article)
            self.assertNotIn('<math display=', article)
            for name in ("mathjax-svg.js", "mathjax-svg.css", "reading-layout.js", "reading-layout.css"):
                self.assertEqual((out / "theme" / name).read_bytes(),
                                 (SOURCE / "theme" / name).read_bytes())

    def test_frontend_load_success_failure_and_pages_without_formulas(self):
        result = subprocess.run(["node", str(SOURCE / "tests/mathjax_loader.cjs"),
                                 str(SOURCE / "theme/mathjax-svg.js")],
                                text=True, capture_output=True, check=True)
        self.assertIn("PASS", result.stdout)

    def test_equation_scroll_hints_follow_overflow_resize_and_expansion(self):
        result = subprocess.run(["node", str(SOURCE / "tests/reading_layout.cjs"),
                                 str(SOURCE / "theme/reading-layout.js")],
                                text=True, capture_output=True, check=True)
        self.assertIn("PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
