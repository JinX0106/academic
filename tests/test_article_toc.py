"""Verify static outlines, heading safety and responsive navigation behavior."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile
import unittest
from urllib.parse import quote

from test_site import SOURCE, fixture, note
from article_toc import add_article_toc
from build import Builder
from core import Catalog


class OutlineLinks(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids, self.links = [], []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            self.links.append(attrs.get("href"))


def article(body):
    return ('<article class="paper"><h1>Title</h1><div class="prose">' + body
            + '</div><section class="backrefs"><h2 id="backrefs">Linked from</h2></section></article>')


class ArticleTOCTests(unittest.TestCase):
    def test_body_h1_starts_the_outline_and_does_not_include_the_page_title(self):
        body=article('<h1 id="part-one">Part one</h1><h2 id="section">Section</h2>'
                     '<h3 id="detail">Detail</h3><h1 id="part-two">Part two</h1>'
                     '<h3 id="skipped">Skipped level</h3><h2 id="last">Last section</h2>')
        result=add_article_toc(body)
        toc=result.split('<nav aria-label="On this page">',1)[1].split('</nav>',1)[0]
        self.assertEqual(OutlineLinks(toc).links,['#part-one','#section','#detail','#part-two','#skipped','#last'])
        self.assertIn('<a href="#part-one">Part one</a><ol><li><a href="#section">Section</a><ol>',toc)
        self.assertIn('<a href="#part-two">Part two</a><ol><li><a href="#skipped">Skipped level</a>',toc)
        self.assertNotIn('Title',toc)
        self.assertEqual(OutlineLinks(result).ids,OutlineLinks(body).ids)

    def test_two_body_h1_sections_get_an_outline_without_any_h2(self):
        result=add_article_toc(article('<h1 id="a">A</h1><h1 id="b">B</h1>'))
        self.assertIn('data-article-toc',result)
        self.assertEqual(OutlineLinks(result).links,['#a','#b'])

    def test_hierarchy_unicode_and_existing_anchors_are_preserved(self):
        body = article('<h2 id="定义">定义</h2><p>Original text.</p>'
                       '<h3 id="case">A <em>case</em></h3><h2 id="proof">Proof</h2>')
        result = add_article_toc(body, "zh")
        self.assertIn('<summary>本文目录</summary>', result)
        self.assertIn('<a href="#' + quote("定义", safe="") + '">定义</a><ol>', result)
        self.assertIn('<a href="#case">A <em>case</em></a>', result)
        self.assertIn('<a href="#proof">Proof</a>', result)
        self.assertNotIn('href="#backrefs"', result)
        self.assertNotIn('href="#title"', result)
        self.assertEqual(OutlineLinks(result).ids, OutlineLinks(body).ids)
        self.assertIn('<h2 id="定义">定义</h2><p>Original text.</p>', result)
        self.assertEqual(add_article_toc(result), result, "Do not insert duplicate outlines")

    def test_short_pages_lists_and_pdf_readers_are_left_intact(self):
        for body in (article("Text only"), article('<h2 id="one">One section</h2>'),
                     '<div class="archive"><h2 id="a">A</h2><h2 id="b">B</h2></div>',
                     article('<h2 id="a">A</h2><h2 id="b">B</h2>').replace('class="paper"', 'class="pdf-reader"')):
            with self.subTest(body=body):
                self.assertEqual(add_article_toc(body), body)

    def test_excluded_headings_and_hidden_ancestors_are_not_listed(self):
        content = ('<h2 id="a">A</h2><h2 id="b">B</h2>'
                   '<h2 id="skip" class="unlisted">Skip</h2>'
                   '<div class="no-toc"><h3 id="skip2">Skip2</h3></div>'
                   '<div hidden><h2 id="hidden">Hidden</h2></div>'
                   '<h2 aria-hidden="true" id="hidden2">Hidden2</h2>'
                   '<h3>No anchor</h3><h4 id="deep">Too deep</h4>')
        result = add_article_toc(article(content))
        links = OutlineLinks(result).links
        self.assertEqual(links, ["#a", "#b"])
        self.assertIn(content, result, "Skip from outline without deleting the actual heading")

    def test_labels_keep_tex_but_do_not_clone_ids_links_or_active_markup(self):
        content = (r'<h2 id="math"><a href="https://example.test"><span id="original" class="math inline">'
                   r'\(\bar{x} &lt; y\)</span></a> <img src="x.png" alt="Diagram">'
                   r'<script>bad()</script></h2><h3 id="next">Next</h3>')
        result = add_article_toc(article(content))
        toc = result.split('<aside class="article-toc"', 1)[1].split('</aside>', 1)[0]
        self.assertIn(r'<span class="math inline">\(\bar{x} &lt; y\)</span>', toc)
        self.assertIn("Diagram", toc)
        self.assertNotIn('id="original"', toc)
        self.assertNotIn("example.test", toc)
        self.assertNotIn("bad()", toc)
        self.assertEqual(result.count('id="original"'), 1)

    def test_complete_build_outlines_articles_about_and_transcripts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = fixture(Path(temp) / "site")
            folder = note(root, body="## Definition\n\nA definition.\n\n### $x$ case\n\nA case.\n\n## Proof\n\nDone.",
                          files=[dict(path="transcript.md", role="transcript")])
            (folder / "transcript.md").write_text("## Lecture\n\nText.\n\n## Questions\n\nMore text.")
            out = root / "output"
            Builder(Catalog(root), out).build()  # Includes the existing broken-link audit.
            for path in ("entries/a/index.html", "about/index.html", "assets/entries/a/transcript.html"):
                page = (out / path).read_text()
                with self.subTest(path=path):
                    self.assertIn('class="article-layout"', page)
                    self.assertIn('data-article-toc', page)
                    self.assertLess(page.index('data-article-toc'), page.index('<div class="prose"'))
                    self.assertRegex(page,r'src="/academic/theme/article-toc\.js\?v=[a-f0-9]{12}"')
                    self.assertRegex(page,r'href="/academic/theme/article-toc\.css\?v=[a-f0-9]{12}"')
                    ids = OutlineLinks(page).ids
                    self.assertEqual(len(ids), len(set(ids)))
            about = (out / "about/index.html").read_text()
            self.assertGreater(about.index('class="about-portrait"'), about.index('<div class="prose"'))
            self.assertNotIn('data-article-toc', (out / "writings/index.html").read_text())
            for name in ("article-toc.js", "article-toc.css"):
                self.assertEqual((out / "theme" / name).read_bytes(), (SOURCE / "theme" / name).read_bytes())

    def test_responsive_placement_and_native_heading_navigation(self):
        result = subprocess.run(["node", str(SOURCE / "tests/article_toc.cjs"),
                                 str(SOURCE / "theme/article-toc.js")],
                                text=True, capture_output=True, check=True)
        self.assertIn("PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
