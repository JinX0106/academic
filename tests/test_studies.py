import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import yaml
from test_site import SOURCE, fixture, note
from core import Catalog, SiteError
from build import Builder


class StudyPageTests(unittest.TestCase):
    def test_optional_study_page_groups_chapters_without_duplicating_entries(self):
        with tempfile.TemporaryDirectory() as temp:
            root=fixture(Path(temp)/"site")
            shutil.copyfile(SOURCE/"data/notebook-studies.yml",root/"data/notebook-studies.yml")
            for key,chapter in (("intro",""),("two","Chapter 2"),("ten","Chapter 10")):
                note(root,key,type="reading-note",sections=["notebook"],series="Analysis I",chapter=chapter,date="2027-01-01")
            note(root,"unrelated",series="Another book",type="note")
            out=root/"output"
            Builder(Catalog(root),out).build()
            page=(out/"notebook/studies/analysis-i/index.html").read_text()
            self.assertLess(page.index('>General notes</h2>'),page.index('>Chapter 2</h2>'))
            self.assertLess(page.index('>Chapter 2</h2>'),page.index('>Chapter 10</h2>'))
            self.assertNotIn("Article unrelated",page)
            for key in ("intro","two","ten"):
                self.assertIn(f'/academic/entries/{key}/',page)
                self.assertIn('/academic/notebook/studies/analysis-i/',(out/f"entries/{key}/index.html").read_text())
            records=json.loads((out/"catalog.json").read_text())
            self.assertEqual(len(records),4)
            self.assertIn('data-filter="year"',page)
            self.assertIn('data-filter="month"',page)
            notebook=(out/"notebook/index.html").read_text()
            self.assertIn('Study notebooks',notebook)

    def test_date_filters_use_publication_dates_and_keep_missing_dates(self):
        with tempfile.TemporaryDirectory() as temp:
            root=fixture(Path(temp)/"site")
            for key,date in (("jan","2027-01-01"),("feb","2026-02-02"),("unknown",""),("year","2027")):
                note(root,key,date=date,sections=["notebook"],type="reading-note")
            out=root/"output";Builder(Catalog(root),out).build()
            for route in ("writings","notebook"):
                page=(out/route/"index.html").read_text()
                self.assertIn('Browse by date',page)
                self.assertIn('value="01">January',page)
                self.assertIn('value="undated">Undated',page)
                self.assertIn('&quot;date&quot;: &quot;2027-01-01&quot;',page)
            result=subprocess.run(["node",str(SOURCE/"tests/date_filters.cjs"),str(SOURCE/"theme/academic.js")],
                                  capture_output=True,text=True,check=True)
            self.assertIn('PASS',result.stdout)

    def test_invalid_or_duplicate_study_registry_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=fixture(Path(temp)/"site")
            variants=[([dict(id="../escape",title="Book")],"stable ASCII"),
                      ([dict(id="a",title="Book"),dict(id="b",title="Book")],"duplicate"),
                      ([dict(id="a",title="Book",serie="Typo")],"unknown field")]
            for records,pattern in variants:
                with self.subTest(records=records):
                    (root/"data/notebook-studies.yml").write_text(yaml.safe_dump({"studies":records}))
                    with self.assertRaisesRegex(SiteError,pattern):Builder(Catalog(root),root/"output").build()

    def test_chapter_number_is_optional_and_old_articles_still_work(self):
        with tempfile.TemporaryDirectory() as temp:
            root=fixture(Path(temp)/"site")
            note(root,"old")
            note(root,"number",chapter=3)
            c=Catalog(root)
            self.assertEqual(c.items["old"].meta["chapter"],"")
            self.assertEqual(c.items["number"].meta["chapter"],"3")


if __name__=="__main__":unittest.main()
