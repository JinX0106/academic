"""Notebook membership, outlines, templates and the actual publish/fetch workflow."""
import json
import shutil
from pathlib import Path
import tempfile
import unittest

import yaml
from test_site import SOURCE, fixture, note
import test_site
from build import Builder
from core import Catalog, COMMON, NOTEBOOK_TYPES, SiteError, new_metadata, read_yaml, split_frontmatter, write_markdown
from publish import Publisher


class NotebookTests(unittest.TestCase):
    def test_grouped_learning_plan_uses_the_supplied_checklist_states(self):
        with tempfile.TemporaryDirectory() as temp:
            root = fixture(Path(temp) / "site")
            shutil.copyfile(SOURCE / "data/notebook-plan.md", root / "data/notebook-plan.md")
            shutil.copyfile(SOURCE / "data/notebook-studies.yml", root / "data/notebook-studies.yml")
            note(root, "learning-log", type="learning-log", sections=["notebook"])
            path = root / "data/notebook-plan.md"
            path.write_text(path.read_text() + '\n[Jump to computing](#computing) and [[learning-log]].\n')
            out = root / "output"
            Builder(Catalog(root), out).build()
            page = (out / "notebook/index.html").read_text()
            self.assertIn("2 of 14 completed", page)
            self.assertIn('id="learning-plan-computing"', page)
            self.assertIn('href="#learning-plan-computing"', page)
            self.assertIn('class="plan-groups"', page)
            self.assertIn("Academic Website", page)
            self.assertNotIn('type="checkbox"', page)
            self.assertEqual(page.count('aria-label="Completed"'), 2)
            self.assertEqual(page.count('aria-label="Not completed"'), 12)
            self.assertNotIn("notebook-plan", (out / "catalog.json").read_text())
            self.assertNotIn("Linked from", (out / "entries/learning-log/index.html").read_text())

    def test_notebook_entries_feed_writings_tags_and_one_canonical_body(self):
        with tempfile.TemporaryDirectory() as temp:
            root = fixture(Path(temp) / "site")
            for kind in NOTEBOOK_TYPES:
                note(root, kind, type=kind, sections=["notebook"], series="Decision theory reading")
            note(root, "ordinary", title="An ordinary essay", type="essay")
            note(root, "resource", title="A separate resource", sections=["resources"], type="lecture")
            catalog = Catalog(root)
            out = root / "output"
            Builder(catalog, out).build()
            notebook = (out / "notebook/index.html").read_text()
            writings = (out / "writings/index.html").read_text()
            tag = (out / "tags/decision-theory/index.html").read_text()
            for kind in NOTEBOOK_TYPES:
                self.assertEqual(catalog.items[kind].sections, ["notebook", "writings"])
                for markup in (notebook, writings, tag):
                    self.assertEqual(markup.count(f'data-item="{{&quot;id&quot;: &quot;{kind}&quot;'), 1)
                self.assertIn(f'?type={kind}#notebook-entries', notebook)
                article = (out / f"entries/{kind}/index.html").read_text()
                self.assertIn('class="backlink" href="/academic/notebook/"', article)
            self.assertNotIn("An ordinary essay", notebook)
            self.assertIn("An ordinary essay", writings)
            self.assertNotIn("A separate resource", writings)
            self.assertIn('data-filter="series"', notebook)
            self.assertNotIn('data-filter="material"', notebook)
            records = json.loads((out / "catalog.json").read_text())
            self.assertEqual(len(records), len({row["id"] for row in records}))
            self.assertIn('href="/academic/notebook/"', writings)

    def test_collection_inclusion_is_validated_and_deduplicated(self):
        with tempfile.TemporaryDirectory() as temp:
            root = fixture(Path(temp) / "site")
            note(root, sections=["notebook", "writings"])
            self.assertEqual(Catalog(root).items["a"].sections, ["notebook", "writings"])
            cfg = read_yaml(root / "site.yml")
            cfg["collections"]["writings"]["also_in"] = ["notebook"]
            (root / "site.yml").write_text(yaml.safe_dump(cfg))
            with self.assertRaisesRegex(SiteError, "circular.*also_in"):
                Catalog(root)
            cfg["collections"]["writings"]["also_in"] = ["does-not-exist"]
            (root / "site.yml").write_text(yaml.safe_dump(cfg))
            with self.assertRaisesRegex(SiteError, "unknown also_in"):
                Catalog(root)

    def test_current_records_need_no_extra_markdown_and_preserve_text_safely(self):
        with tempfile.TemporaryDirectory() as temp:
            root = fixture(Path(temp) / "site")
            note(root, "reading", type="reading-note", sections=["notebook"])
            (root / "data/notebook.yml").write_text(yaml.safe_dump({
                "learning": [{"title": "Model <script> & method", "progress": "Chapter 3", "status": "In progress"}],
                "reading": [{"title": "A paper", "entry": "reading", "kind": "Paper", "author": "A. Writer"}]}))
            out = root / "output"
            Builder(Catalog(root), out).build()
            page = (out / "notebook/index.html").read_text()
            self.assertIn("Currently learning", page)
            self.assertIn("Model &lt;script&gt; &amp; method", page)
            self.assertIn("Chapter 3", page)
            self.assertIn('href="/academic/entries/reading/">A paper', page)
            self.assertEqual(len(Catalog(root).selected("notebook")), 1)

    def test_invalid_overview_links_and_fields_stop_the_build(self):
        with tempfile.TemporaryDirectory() as temp:
            root = fixture(Path(temp) / "site")
            for invalid, message in [({"title": "X", "url": "javascript:alert(1)"}, "url must"),
                                      ({"title": "X", "entry": "missing"}, "published entry"),
                                      ({"titel": "X"}, "unknown field")]:
                with self.subTest(invalid=invalid):
                    (root / "data/notebook.yml").write_text(yaml.safe_dump({"reading": [invalid]}))
                    with self.assertRaisesRegex(SiteError, message):
                        Builder(Catalog(root), root / "output").build()

    def test_all_four_templates_have_complete_yaml_and_english_defaults(self):
        names = ("LearningLog", "ReadingNote", "BookReview", "PaperReview")
        with tempfile.TemporaryDirectory() as temp:
            root = fixture(Path(temp) / "site")
            for name, kind in zip(names, NOTEBOOK_TYPES):
                source = (SOURCE / f"writer-kit/templates/{name}.md").read_text()
                source = source.replace("{{title}}", 'A "quoted" title: [test]').replace("{{date:YYYY-MM-DD}}", "2027-01-01")
                meta, body = split_frontmatter(source)
                self.assertEqual(set(meta), COMMON)
                self.assertEqual(meta["type"], kind)
                self.assertEqual(meta["lang"], "en")
                self.assertEqual(meta["sections"], ["notebook", "writings"])
                self.assertTrue(meta["draft"])
                self.assertGreaterEqual(body.count("## "), 4)
                meta.update(id=name.lower(), draft=False)
                note(root, name.lower(), body=body, **{k: v for k, v in meta.items() if k != "id"})
            out = root / "output"
            Builder(Catalog(root), out).build()
            page = (out / "entries/readingnote/index.html").read_text()
            self.assertIn('<html lang="en">', page)
            self.assertIn('<summary>On this page</summary>', page)
            self.assertIn('data-article-toc', page)

    def test_offline_new_command_uses_the_same_presets(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            pub = Publisher(workspace)
            for kind in NOTEBOOK_TYPES:
                pub.new("A learning item", kind=kind, bundle=True)
            paths = list(workspace.glob("drafts/*/index.md"))
            self.assertEqual(len(paths), 4)
            for path in paths:
                meta, body = split_frontmatter(path.read_text())
                self.assertEqual(meta["sections"], ["notebook", "writings"])
                self.assertEqual(meta["lang"], "en")
                self.assertTrue(meta["draft"])
                self.assertIn("## ", body)
            self.assertEqual(new_metadata("Ordinary")["sections"], ["writings"])


class NotebookPublishingTests(unittest.TestCase):
    setUp = test_site.PublishingSafetyTests.setUp
    tearDown = test_site.PublishingSafetyTests.tearDown
    article = test_site.PublishingSafetyTests.article

    def test_notebook_bundle_publish_fetch_edit_and_republish(self):
        source = self.article("book-review", type="book-review", sections=["notebook"], body="## Before reading\n\nMy question.\n\n## After reading\n\nMy reflection.")
        self.pub.publish(source, dry_run=False)
        source.unlink()
        self.pub.fetch("book-review")
        fetched = self.workspace / "drafts/book-review/index.md"
        fetched.write_text(fetched.read_text() + "\nA later assessment.\n")
        self.pub.publish(fetched.parent, dry_run=False)
        with self.pub.snapshot() as repo:
            catalog = Catalog(repo)
            self.assertEqual(catalog.items["book-review"].sections, ["notebook", "writings"])
            self.assertIn("A later assessment", catalog.items["book-review"].body)
            Builder(catalog, repo / "output").build()

    def test_notebook_overview_can_be_fetched_and_uploaded_by_path(self):
        overview = self.workspace / "overview.yml"
        overview.write_text("learning: []\nreading: []\n")
        self.pub.publish(overview, target="data/notebook.yml", dry_run=False)
        self.pub.fetch(remote_path="data/notebook.yml")
        fetched = self.workspace / "edits/data/notebook.yml"
        self.assertEqual(fetched.read_text(), overview.read_text())
        fetched.write_text('learning:\n  - title: "A learning plan"\n    status: "In progress"\nreading: []\n')
        self.pub.publish(fetched, target="data/notebook.yml", dry_run=False)
        with self.pub.snapshot() as repo:
            self.assertIn("A learning plan", (repo / "data/notebook.yml").read_text())

    def test_markdown_learning_plan_fetch_check_and_update(self):
        source = self.workspace / "learning-plan.md"
        write_markdown(source, {"title": "My plan", "updated": "2027-01-01"},
                       "## Mathematics\n\n- [ ] A course\n")
        self.pub.publish(source, target="data/notebook-plan.md", dry_run=False)
        self.pub.fetch(remote_path="data/notebook-plan.md")
        fetched = self.workspace / "edits/data/notebook-plan.md"
        fetched.write_text(fetched.read_text().replace("- [ ]", "- [x]"))
        self.pub.publish(fetched, target="data/notebook-plan.md", dry_run=False)
        with self.pub.snapshot() as repo:
            out = repo / "output"
            Builder(Catalog(repo), out).build()
            page = (out / "notebook/index.html").read_text()
            self.assertIn("1 of 1 completed", page)

    def test_study_registry_and_chapter_notes_publish_and_fetch(self):
        registry = self.workspace / "studies.yml"
        registry.write_text('studies:\n  - id: analysis-i\n    title: "Analysis I"\n    series: "Analysis I"\n')
        self.pub.publish(registry, target="data/notebook-studies.yml", dry_run=False)
        self.pub.fetch(remote_path="data/notebook-studies.yml")
        self.assertTrue((self.workspace / "edits/data/notebook-studies.yml").is_file())
        article = self.article("chapter-note", type="reading-note", sections=["notebook"], series="Analysis I", chapter="Chapter 1")
        self.pub.publish(article, dry_run=False)
        self.pub.fetch("chapter-note")
        with self.pub.snapshot() as repo:
            out=repo/"output";Builder(Catalog(repo),out).build()
            self.assertIn("Chapter 1", (out/"notebook/studies/analysis-i/index.html").read_text())


if __name__ == "__main__":
    unittest.main()
