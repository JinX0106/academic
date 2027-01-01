"""Obsidian callouts retain Markdown rendering, disclosure state and link targets."""
from html import unescape
from html.parser import HTMLParser
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import yaml

from test_site import SOURCE, fixture, note
from build import Builder
from core import Catalog
from test_article_toc import OutlineLinks


class CalloutMarkup(HTMLParser):
    def __init__(self,text):
        super().__init__();self.callouts=[];self.disclosures=[];self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'data-callout' in attrs:self.callouts.append(attrs)
        if tag=='details' and 'callout-disclosure' in attrs.get('class','').split():self.disclosures.append(attrs)


class CalloutTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=fixture(Path(self.temp.name)/'site')
        note(self.root)
        self.builder=Builder(Catalog(self.root),self.root/'output')
        self.owner=self.builder.c.items['a']
    def tearDown(self):self.temp.cleanup()
    def render(self,text):return self.builder.fragment(text,self.owner)

    def test_static_open_and_closed_modes_and_first_paragraph_body(self):
        html=self.render('> [!note] Note title\n> Same paragraph body.\n\n'
                         '> [!tip]+ Open title\n> Open body.\n\n'
                         '> [!WARNING]- Closed title\n> Closed body.\n')
        controls=CalloutMarkup(html)
        self.assertEqual([row['data-callout-fold'] for row in controls.callouts],['','+','-'])
        self.assertEqual(len(controls.disclosures),2)
        self.assertIn('open',controls.disclosures[0]);self.assertNotIn('open',controls.disclosures[1])
        self.assertIn('<p>Same paragraph body.</p>',html)
        self.assertNotIn('[!note]',html)

    def test_aliases_custom_identifiers_titles_and_title_only(self):
        html=self.render('> [!faq]-\n\n> [!check]+ **Done**\n\n> [!proof]- A proof\n> Text.\n\n> [!tip] Title only\n')
        controls=CalloutMarkup(html)
        self.assertEqual([row['class'] for row in controls.callouts],
                         ['callout callout-question','callout callout-success','callout callout-note','callout callout-tip'])
        self.assertIn('Faq</span>',html);self.assertIn('<strong>Done</strong>',html)
        self.assertIn('A proof</span>',html);self.assertEqual(html.count('class="callout-content"'),1)

    def test_nested_callouts_math_titles_lists_tables_and_code_still_render(self):
        html=self.render('> [!note]- Outer $x$\n>\n> - A list item\n>\n'
                         '> > [!tip]+ Inner **title**\n> >\n> > $$\n> > x^2\\tag{1}\n> > $$\n>\n'
                         '> ```python\n> print("[!note]- literal")\n> ```\n>\n'
                         '> | A | B |\n> |---|---|\n> | 1 | 2 |\n')
        self.assertEqual(len(CalloutMarkup(html).disclosures),2)
        self.assertIn(r'\(x\)',html);self.assertIn(r'x^2\tag{1}',html)
        self.assertIn('<ul>',html);self.assertIn('<table>',html);self.assertIn('literal',html)
        self.assertIn('[!note]- literal',html)

    def test_bullets_immediately_after_callout_title_are_distinct_list_items(self):
        for kind in ['warning','note','tip','question']:
            for marker in ['-','*','+']:
                with self.subTest(kind=kind,marker=marker):
                    html=self.render(f'> [!{kind}]- A list\n> {marker} First point.\n> {marker} Second point.\n')
                    self.assertEqual(html.count('<ul>'),1)
                    self.assertEqual(html.count('<li>'),2)
                    self.assertIn('First point.</li>',html)
                    self.assertIn('Second point.</li>',html)
                    self.assertNotIn('<p>- First',html)

    def test_numbered_and_nested_lists_do_not_need_a_blank_line_after_title(self):
        html=self.render('> [!note]+ Steps\n> 1. First step.\n> 2. Second step.\n>    - Nested detail.\n')
        self.assertIn('<ol',html);self.assertIn('<ul>',html)
        self.assertEqual(html.count('<li>'),3)
        self.assertIn('Nested detail.</li>',html)

    def test_nested_callout_list_and_fenced_literal_are_preserved(self):
        html=self.render('> [!question]+ Outer\n> - Outer point.\n>\n'
                         '> > [!warning]- Inner\n> > - Inner one.\n> > - Inner two.\n>\n'
                         '> ```markdown\n> Paragraph\n> - Literal bullet\n> 1. Literal number\n> ```\n')
        self.assertEqual(html.count('<ul>'),2)
        self.assertEqual(html.count('<li>'),3)
        self.assertNotIn('<ol',html)
        visible_text=unescape(re.sub(r'<[^>]+>','',html))
        self.assertIn('- Literal bullet',visible_text)
        self.assertIn('1. Literal number',visible_text)

    def test_shipped_warning_example_keeps_a_real_list_and_code_block(self):
        html=self.render('> [!warning]- A warning with a list\n> - First point.\n> - Second point.\n>\n'
                         '> ```python\n> print("A code example inside a callout")\n> ```\n')
        self.assertEqual(html.count('<ul>'),1);self.assertEqual(html.count('<li>'),2)
        self.assertIn('<details class="callout-disclosure">',html)
        self.assertIn('<pre',html)
        self.assertIn('A code example inside a callout',html)

    def test_ordinary_quotes_and_code_examples_are_preserved(self):
        html=self.render('> An ordinary quote.\n\n```markdown\n> [!note]- Example syntax\n```\n\n'
                         '> `[!note]-` is code.\n')
        self.assertIn('<blockquote>',html);self.assertIn('Example syntax',html)
        self.assertNotIn('data-callout=',html)

    def test_obsidian_atx_headings_need_no_blank_line_before_them(self):
        html=self.render('A paragraph.\n# Main section\n\n> [!note]- Proof\n> ## Inner heading\n> Text.\n\n'
                         '```markdown\n# Literal code\n```\n')
        self.assertIn('<h1 id="main-section">Main section</h1>',html)
        self.assertIn('<h2 id="inner-heading">Inner heading</h2>',html)
        self.assertNotIn('id="literal-code"',html)

    def test_complete_build_links_embeds_images_transcripts_and_h1_outline(self):
        note(self.root,'b',body='## Lemma\n\n> [!tip]- Embedded proof\n> The lemma.\n')
        folder=note(self.root,'a',body='# Preferences\n\n> [!NOTE]- **Proof** for $x$\n>\n'
                    '> ## Hidden result {#hidden-result}\n>\n> See [[b#Lemma|the lemma]].\n>\n'
                    '> ![Diagram](figure.svg)\n\n# Expected utility\n\n![[b#Lemma]]\n',
                    files=[dict(path='transcript.md',role='transcript')])
        (folder/'figure.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"></svg>')
        (folder/'transcript.md').write_text('# Transcript\n\n> [!info]+ Explanation\n> Text.\n\n## Questions\n')
        builder=Builder(Catalog(self.root),self.root/'output');builder.build()
        page=(self.root/'output/entries/a/index.html').read_text()
        toc=page.split('<nav aria-label="On this page">',1)[1].split('</nav>',1)[0]
        self.assertIn('href="#preferences"',toc);self.assertIn('href="#hidden-result"',toc)
        self.assertIn('href="#expected-utility"',toc);self.assertNotIn('Proof',toc)
        self.assertIn('href="/academic/entries/b/#lemma"',page)
        self.assertIn('src="/academic/assets/entries/a/figure.svg"',page)
        self.assertEqual(len(CalloutMarkup(page).disclosures),2)
        self.assertNotIn('[!NOTE]',page);self.assertIn('Embedded proof',page)
        reader=(self.root/'output/assets/entries/a/transcript.html').read_text()
        self.assertIn('data-callout="info"',reader);self.assertIn('href="#transcript"',reader)
        self.assertRegex(page,r'theme/callouts\.css\?v=[a-f0-9]{12}')
        self.assertRegex(page,r'theme/callouts\.js\?v=[a-f0-9]{12}')
        self.assertEqual(len(OutlineLinks(page).ids),len(set(OutlineLinks(page).ids)))

    def test_research_abstracts_keep_nested_disclosure_behavior(self):
        work=dict(id='research-note',title='Record',type='thesis',abstract='> [!note]- Auxiliary point\n> Details.\n')
        (self.root/'data/works.yml').write_text(yaml.safe_dump({'works':[work]}))
        Builder(Catalog(self.root),self.root/'output').build()
        page=(self.root/'output/research/index.html').read_text()
        self.assertEqual(len(CalloutMarkup(page).disclosures),1)
        self.assertIn('<summary>Abstract</summary>',page)

    @unittest.skipUnless(os.environ.get('TEST_TIKZ')=='1','Run TEST_TIKZ=1 for TeX integration')
    def test_tikz_inside_a_folded_callout_uses_the_existing_compiler(self):
        html=self.render('> [!example]- Diagram\n>\n> ```tikz\n> \\draw (0,0) -- (1,1);\n> ```\n')
        self.assertIn('class="texfigure"',html);self.assertEqual(len(CalloutMarkup(html).disclosures),1)
        self.assertIn('<details class="callout-disclosure">',html)

    def test_deep_link_behavior_without_requiring_a_toc(self):
        result=subprocess.run(['node',str(SOURCE/'tests/callouts.cjs'),str(SOURCE/'theme/callouts.js')],
                              text=True,capture_output=True,check=True)
        self.assertIn('PASS',result.stdout)


if __name__=='__main__':unittest.main()
