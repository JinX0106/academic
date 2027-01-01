from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

import yaml
from test_site import SOURCE, fixture, note
from build import Builder
from core import Catalog


class Controls(HTMLParser):
    def __init__(self, source):
        super().__init__();self.selects=[];self.buttons=[];self.ids=set();self.controls=[];self.triggers=[];self.panels=[];self.feed(source)
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.add(attrs['id'])
        if 'aria-controls' in attrs:self.controls.append(attrs['aria-controls'])
        if tag=='select':self.selects.append(attrs)
        if tag=='button' and 'data-filter-choice' in attrs:self.buttons.append(attrs)
        if 'data-open-facet' in attrs:self.triggers.append((tag,attrs))
        if 'facet-panel' in attrs.get('class','').split():self.panels.append(attrs)


class FilterUITests(unittest.TestCase):
    def test_filters_render_grouped_panels_and_hide_native_selects_on_every_listing(self):
        with tempfile.TemporaryDirectory() as temp:
            root=fixture(Path(temp)/'site')
            cfg=yaml.safe_load((root/'data/tags.yml').read_text())
            cfg['tags']['decision-theory']['group']='D — Microeconomics'
            cfg['tags']['economics-of-crime']['group']='K — Law and Economics'
            cfg['tags']['mathematical-methods']={'label':'Mathematical Methods','group':'C — Mathematical and Quantitative Methods'}
            (root/'data/tags.yml').write_text(yaml.safe_dump(cfg))
            note(root,'decision',sections=['notebook'],date='2027-01-01',type='reading-note',series='Analysis I',chapter='Chapter 1')
            note(root,'crime',tags=['economics-of-crime'],date='2026-12-01')
            note(root,'methods',tags=['mathematical-methods'],date='2027-01-02')
            shutil.copyfile(SOURCE/'data/notebook-studies.yml',root/'data/notebook-studies.yml')
            out=root/'output';Builder(Catalog(root),out).build()
            for path in ('writings','notebook','resources','research','tags/decision-theory','notebook/studies/analysis-i'):
                with self.subTest(path=path):
                    page=(out/path/'index.html').read_text();controls=Controls(page)
                    self.assertTrue(controls.selects)
                    self.assertTrue(all('hidden' in attrs and attrs.get('tabindex')=='-1' for attrs in controls.selects))
                    self.assertTrue(controls.buttons)
                    self.assertTrue(all(control in controls.ids for control in controls.controls))
                    self.assertTrue(controls.triggers)
                    self.assertEqual(len(controls.triggers),len(controls.panels))
                    self.assertTrue(all(tag=='button' and attrs.get('type')=='button' and attrs.get('aria-expanded')=='false'
                                        for tag,attrs in controls.triggers))
                    self.assertTrue(all('hidden' in attrs for attrs in controls.panels))
                    self.assertNotIn('<details class="filter-facet',page)
                    self.assertIn('filter-panels.js',page)
            page=(out/'writings/index.html').read_text()
            self.assertIn('D — Microeconomics',page);self.assertIn('K — Law and Economics',page)
            self.assertLess(page.index('<h3>D — Microeconomics'),page.index('<h3>K — Law and Economics'))
            self.assertLess(page.index('<h3>C — Mathematical'),page.index('<h3>D — Microeconomics'))
            directory=(out/'tags/index.html').read_text()
            self.assertLess(directory.index('<h2>C — Mathematical'),directory.index('<h2>D — Microeconomics'))
            self.assertIn('data-facet-fields="year month"',page)
            self.assertIn('Browse all topics',page)
            self.assertEqual((out/'theme/filter-panels.js').read_bytes(),(SOURCE/'theme/filter-panels.js').read_bytes())

    def test_filter_assets_change_their_cache_key_when_either_asset_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root=fixture(Path(temp)/'site');note(root)
            out=root/'output'
            def build_key():
                shutil.rmtree(out,ignore_errors=True)
                Builder(Catalog(root),out).build()
                page=(out/'writings/index.html').read_text()
                keys=re.findall(r'theme/filter-panels\.(?:css|js)\?v=([a-f0-9]{12})',page)
                self.assertEqual(len(keys),2)
                self.assertEqual(keys[0],keys[1])
                return keys[0]
            previous=build_key()
            for name in ('filter-panels.js','filter-panels.css'):
                path=root/'theme'/name
                path.write_text(path.read_text()+'\n/* Update fixture. */\n')
                current=build_key();self.assertNotEqual(previous,current);previous=current

    def test_panel_behavior_against_the_real_filter_script(self):
        result=subprocess.run(['node',str(SOURCE/'tests/filter_panels.cjs'),str(SOURCE/'theme/academic.js'),str(SOURCE/'theme/filter-panels.js')],
                              capture_output=True,text=True,check=True)
        self.assertIn('PASS',result.stdout)


if __name__=='__main__':unittest.main()
