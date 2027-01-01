"""Exercise the published math output, source preservation and font delivery."""
import tempfile
import unittest
from pathlib import Path

from test_site import SOURCE, fixture, note
from build import Builder
from core import Catalog
from math_overbars import readable_math_overbars


class MathRenderingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = fixture(Path(self.temp.name) / "site")

    def tearDown(self):
        self.temp.cleanup()

    def build(self):
        builder = Builder(Catalog(self.root), self.root / "output")
        builder.build()
        return builder

    def test_math_overbars_keep_source_and_other_accents_and_limits(self):
        import re
        import xml.etree.ElementTree as ET
        expressions = [r"\bar{x}", r"\overline{x}", r"\bar{\boldsymbol{x}}",
                       r"\sum_{i=1}^{N} p_i\bar{x}_i", r"\bar{\bar{x}}",
                       r"\hat{x} + \vec{x} + \overset{a}{x}"]
        body = "\n\n".join("$$" + value + "$$" for value in expressions)
        note(self.root, body=body)
        self.build()
        page = (self.root / "output/entries/a/index.html").read_text()
        formulas = [ET.fromstring(value) for value in re.findall(
            r"<math\b[^>]*>.*?</math>", page, flags=re.DOTALL)]
        ns = {"m": "http://www.w3.org/1998/Math/MathML"}
        self.assertEqual(len(formulas), len(expressions))
        for formula, source in zip(formulas, expressions):
            self.assertEqual(formula.find(".//m:annotation", ns).text, source)
        rows = [row for formula in formulas for row in formula.findall(".//m:mrow", ns)
                if row.get("class") == "math-overbar-base"]
        self.assertEqual(len(rows), 6)
        self.assertIsNotNone(formulas[3].find(".//m:munderover", ns))
        self.assertEqual(len(formulas[-1].findall(".//m:mover", ns)), 3)
        self.assertNotIn("math-overbar-base", ET.tostring(formulas[-1], encoding="unicode"))
        self.assertEqual(readable_math_overbars(page), page)
        code = '<pre>&lt;math&gt;example&lt;/math&gt;</pre>'
        self.assertEqual(readable_math_overbars(code), code)
        self.assertEqual((self.root / "output/theme/fonts/latinmodern-math.otf").read_bytes(),
                         (SOURCE / "theme/fonts/latinmodern-math.otf").read_bytes())

