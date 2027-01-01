"""Integration tests cover published behavior and remote/local data preservation."""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "scripts"))
from core import Catalog, COMMON, SiteError, new_metadata, read_yaml, split_frontmatter, write_markdown
from build import Builder
from publish import Publisher, run
import yaml


def fixture(root):
    root.mkdir(parents=True, exist_ok=True)
    for directory in ["data", "content/pages", "content/writings", "content/resources", "files"]:
        (root / directory).mkdir(parents=True, exist_ok=True)
    for name in ["site.yml", "data/tags.yml", "content/pages/about.md"]:
        shutil.copyfile(SOURCE / name, root / name)
    shutil.copyfile(SOURCE / "files/portrait.jpg", root / "files/portrait.jpg")
    shutil.copytree(SOURCE / "theme", root / "theme")
    shutil.copytree(SOURCE / "images", root / "images")
    (root / "data/works.yml").write_text("works: []\n")
    return root


def note(root, key="a", **changes):
    directory = root / "content/writings" / key
    directory.mkdir(parents=True, exist_ok=True)
    meta = dict(id=key, title="Article " + key, type="note", sections=["writings"],
                tags=["decision-theory"], date="2026-12-28", draft=False)
    body = changes.pop("body", "A mathematical expression: $x^2+y^2$.\n")
    meta.update(changes)
    write_markdown(directory / "index.md", meta, body)
    return directory


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = fixture(Path(self.temp.name) / "site")

    def tearDown(self):
        self.temp.cleanup()

    def build(self, **kwargs):
        builder = Builder(Catalog(self.root, **kwargs), self.root / "output")
        builder.build()
        return builder

    def test_full_obsidian_templates_cover_supported_entry_fields(self):
        for name in ("Note", "Idea", "Essay", "Resource"):
            with self.subTest(template=name):
                text = (SOURCE / f"writer-kit/templates/{name}.md").read_text()
                rendered = text.replace("{{title}}", 'A "quoted" title: [example]').replace(
                    "{{date:YYYY-MM-DD}}", "2026-12-29")
                meta, body = split_frontmatter(rendered)
                self.assertEqual(set(meta), COMMON)
                self.assertEqual(meta["title"], 'A "quoted" title: [example]')
                self.assertTrue(meta["draft"])
                self.assertFalse(meta["example"])
                self.assertEqual(meta["files"], [])
                self.assertEqual(meta["pdf"], "")
                meta.update(id="template-" + name.lower(), draft=False)
                note(self.root, "template-" + name.lower(), body=body, **{k: v for k, v in meta.items() if k != "id"})
        catalog = Catalog(self.root)
        self.assertFalse(catalog.warnings)
        builder = Builder(catalog, self.root / "output")
        builder.build()
        self.assertIn("template-resource", {item.id for item in catalog.selected("resources")})

    def test_work_list_tags_and_dated_notes_without_markdown(self):
        works = [dict(id="thesis", title="Actual record fixture", type="thesis",
                      tags=["decision-theory"], date="2025", abstract="An **abstract** with $x$.",
                      author_notes=[dict(date="2026-12-28", text="A later *reflection*.")])]
        (self.root / "data/works.yml").write_text(yaml.safe_dump({"works": works}))
        note(self.root, body="I refer to [[thesis]].")
        self.build()
        page = (self.root / "output/research/index.html").read_text()
        self.assertIn('id="thesis"', page)
        self.assertIn("<summary>Abstract</summary>", page)
        self.assertIn("Author’s note", page)
        self.assertIn("2026-12-28", page)
        self.assertNotIn("Linked from", page)
        self.assertFalse((self.root / "output/entries/thesis").exists())
        topic = (self.root / "output/tags/decision-theory/index.html").read_text()
        self.assertIn("Actual record fixture", topic)
        self.assertIn("Article a", topic)

    def test_resource_package_online_transcript_and_complete_zip(self):
        directory = self.root / "content/resources/kit"
        (directory / "data").mkdir(parents=True)
        (directory / "private").mkdir()
        write_markdown(directory / "index.md", dict(id="kit", title="Kit", type="lecture",
            sections=["resources"], tags=["information-economics"], download_bundle=True,
            files=[dict(path="transcript.md", role="transcript"), dict(path="data/x.csv", role="dataset")]),
            "See the attached materials.")
        (directory / "transcript.md").write_text("# A transcript\n\nEquation: $x=1$.")
        (directory / "data/x.csv").write_text("x,y\n1,2\n")
        (directory / "private/secret.txt").write_text("never publish")
        (directory / "unlinked.txt").write_text("included as part of the whole public folder")
        self.build()
        with zipfile.ZipFile(self.root / "output/downloads/kit.zip") as z:
            self.assertIn("data/x.csv", z.namelist())
            self.assertIn("unlinked.txt", z.namelist())
            self.assertNotIn("private/secret.txt", z.namelist())
        preview = self.root / "output/assets/entries/kit/transcript.html"
        self.assertIn("A transcript", preview.read_text())
        catalog = json.loads((self.root / "output/catalog.json").read_text())
        self.assertEqual([i["id"] for i in catalog], ["kit"])

    def test_resource_downloads_are_collapsed_with_an_expanded_override(self):
        directory = note(self.root, sections=["resources"],
                         files=[dict(path="data.csv", role="dataset")])
        (directory / "data.csv").write_text("x\n1\n")
        self.build()
        page = (self.root / "output/resources/index.html").read_text()
        self.assertIn('<details class="downloads-disclosure"><summary>Files (1)</summary>', page)
        note(self.root, sections=["resources"], files_expanded=True,
             files=[dict(path="data.csv", role="dataset")])
        shutil.rmtree(self.root / "output")
        self.build()
        self.assertIn('<details class="downloads-disclosure" open>',
                      (self.root / "output/resources/index.html").read_text())

    def test_standalone_pdf_resource_requires_no_markdown_or_detail_page(self):
        (self.root / "files/short.pdf").write_bytes(b"%PDF-fixture")
        record = dict(id="short-pdf", title="A short handout", summary="A brief summary.",
                      type="lecture-notes", pdf="files/short.pdf", tags=["decision-theory"])
        (self.root / "data/resources.yml").write_text(yaml.safe_dump({"resources": [record]}))
        self.build()
        page = (self.root / "output/resources/index.html").read_text()
        self.assertIn('<h3><a href="/academic/files/short.pdf">A short handout</a></h3>', page)
        self.assertIn("A brief summary.", page)
        self.assertFalse((self.root / "output/entries/short-pdf").exists())
        self.assertFalse((self.root / "output/read/short-pdf").exists())
        self.assertIn("A short handout", (self.root / "output/tags/decision-theory/index.html").read_text())

    def test_markdown_resource_can_open_file_and_keep_old_permalink(self):
        directory = note(self.root, sections=["resources"], view="file", pdf="short.pdf", body="")
        (directory / "short.pdf").write_bytes(b"%PDF-fixture")
        self.build()
        listing = (self.root / "output/resources/index.html").read_text()
        self.assertIn('<h3><a href="/academic/assets/entries/a/short.pdf">Article a</a></h3>', listing)
        redirect = (self.root / "output/entries/a/index.html").read_text()
        self.assertIn('http-equiv="refresh"', redirect)

    def test_pdf_reader_moves_work_backlinks_below_the_pdf(self):
        (self.root / "files/thesis.pdf").write_bytes(b"%PDF-fixture")
        record = dict(id="thesis", title="Thesis", type="thesis", pdf="files/thesis.pdf",
                      view="pdf", tags=["decision-theory"])
        (self.root / "data/works.yml").write_text(yaml.safe_dump({"works": [record]}))
        note(self.root, body="See [[thesis]].")
        self.build()
        listing = (self.root / "output/research/index.html").read_text()
        self.assertIn('<h3><a href="/academic/read/thesis/">Thesis</a></h3>', listing)
        self.assertNotIn("Linked from", listing)
        reader = (self.root / "output/read/thesis/index.html").read_text()
        self.assertIn('class="pdf-frame"', reader)
        self.assertLess(reader.index("</iframe>"), reader.index("Linked from"))
        self.assertIn("/academic/read/thesis/", (self.root / "output/entries/a/index.html").read_text())

    def test_backlink_visibility_is_an_explicit_per_item_choice(self):
        (self.root / "files/thesis.pdf").write_bytes(b"%PDF-fixture")
        note(self.root, body="See [[thesis]].")
        for mode, in_list, in_page in [("hidden", False, False), ("page", False, True),
                                       ("list", True, False), ("both", True, True)]:
            with self.subTest(mode=mode):
                record = dict(id="thesis", title="Thesis", type="thesis", view="pdf",
                              pdf="files/thesis.pdf", backlinks=mode)
                (self.root / "data/works.yml").write_text(yaml.safe_dump({"works": [record]}))
                if (self.root / "output").exists():
                    shutil.rmtree(self.root / "output")
                self.build()
                listing = (self.root / "output/research/index.html").read_text()
                reader = (self.root / "output/read/thesis/index.html").read_text()
                self.assertEqual("Linked from" in listing, in_list)
                self.assertEqual("Linked from" in reader, in_page)
                if in_list:
                    self.assertIn('<details class="backrefs">', listing)

    def test_pdf_reader_resource_stays_in_the_unified_index(self):
        (self.root / "files/handout.pdf").write_bytes(b"%PDF-fixture")
        record = dict(id="handout", title="Handout", type="lecture-notes", view="pdf",
                      pdf="files/handout.pdf", tags=["decision-theory"])
        (self.root / "data/resources.yml").write_text(yaml.safe_dump({"resources": [record]}))
        note(self.root, body="See [[handout]].")
        self.build()
        self.assertIn("Linked from", (self.root / "output/read/handout/index.html").read_text())
        self.assertIn("Handout", (self.root / "output/tags/decision-theory/index.html").read_text())

    def test_invalid_presentation_options_fail_with_field_names(self):
        for changes, message in [({"view": "reader"}, "view must"),
                                 ({"backlinks": "sometimes"}, "backlinks must"),
                                 ({"files_expanded": "true"}, "without quotation")]:
            with self.subTest(changes=changes):
                note(self.root, **changes)
                with self.assertRaisesRegex(SiteError, message):
                    Catalog(self.root)
        note(self.root, view="pdf", files=[])
        with self.assertRaisesRegex(SiteError, "requires a PDF"):
            self.build()

    def test_drafts_and_examples_are_excluded(self):
        note(self.root, "draft-entry", draft=True, body="PRIVATE_DRAFT_MARKER")
        note(self.root, "sample", example=True, body="SAMPLE_ONLY_MARKER")
        self.build()
        html = "".join(p.read_text() for p in (self.root / "output").rglob("*.html"))
        self.assertNotIn("PRIVATE_DRAFT_MARKER", html)
        self.assertNotIn("SAMPLE_ONLY_MARKER", html)

    def test_alias_heading_link_embed_and_backlink(self):
        note(self.root, "b", aliases=["old-name"], body="## Target heading\n\nA reusable paragraph.")
        note(self.root, "a", body="Link: [[old-name#Target heading]].\n\n![[b#Target heading]]\n")
        self.build()
        page = (self.root / "output/entries/a/index.html").read_text()
        self.assertIn("/entries/b/#target-heading", page)
        self.assertIn("A reusable paragraph", page)
        self.assertIn("Linked from", (self.root / "output/entries/b/index.html").read_text())

    def test_cycles_and_missing_links_fail(self):
        note(self.root, "a", body="![[b]]")
        note(self.root, "b", body="![[a]]")
        with self.assertRaisesRegex(SiteError, "Circular"):
            self.build()

    def test_sections_and_custom_collection_are_configuration_driven(self):
        cfg = read_yaml(self.root / "site.yml")
        cfg["collections"]["teaching"] = dict(title="Teaching", directory="content/teaching")
        cfg["types"]["review"] = "Reviews"
        (self.root / "site.yml").write_text(yaml.safe_dump(cfg, sort_keys=False))
        (self.root / "content/teaching").mkdir()
        note(self.root, type="review", sections=["writings", "resources", "teaching"])
        self.build()
        for section in ("writings", "resources", "teaching"):
            self.assertIn("Article a", (self.root / "output" / section / "index.html").read_text())
        self.assertTrue((self.root / "output/entries/a/index.html").is_file())

    def test_project_base_path_and_standalone_archive(self):
        cfg = read_yaml(self.root / "site.yml")
        cfg["site_url"] = "https://example.github.io/academic"
        (self.root / "site.yml").write_text(yaml.safe_dump(cfg, sort_keys=False))
        write_markdown(self.root / "content/pages/archive.md",
                       dict(id="archive", title="Archive", layout="archive", menu="top"), "")
        note(self.root)
        self.build()
        self.assertIn('/academic/entries/a/', (self.root / "output/archive/index.html").read_text())

    def test_metadata_errors_and_missing_files_are_explicit(self):
        directory = note(self.root, draft="false")
        with self.assertRaisesRegex(SiteError, "without quotation"):
            Catalog(self.root)
        note(self.root, files=[dict(path="absent.pdf", role="slides")])
        with self.assertRaisesRegex(SiteError, "missing local file"):
            self.build()

    def test_unknown_type_is_not_silently_created(self):
        note(self.root, type="esay")
        with self.assertRaisesRegex(SiteError, "unknown type"):
            Catalog(self.root)

    def test_transcript_has_its_own_local_heading_targets(self):
        directory = note(self.root, files=[dict(path="transcript.md", role="transcript")])
        (directory / "transcript.md").write_text("# Transcript\n\n[Next](#second)\n\n## Second\n\nText.")
        self.build()
        rendered = (self.root / "output/assets/entries/a/transcript.html").read_text()
        self.assertIn('href="#second"', rendered)

    def test_tag_description_links_do_not_create_false_article_backlinks(self):
        note(self.root, "a")
        note(self.root, "b")
        tags = read_yaml(self.root / "data/tags.yml")
        tags["tags"]["decision-theory"]["description"] = "Read [[b]]."
        (self.root / "data/tags.yml").write_text(yaml.safe_dump(tags))
        self.build()
        b = (self.root / "output/entries/b/index.html").read_text()
        self.assertNotIn("Linked from", b)

    def test_excluded_attachment_is_not_published_by_an_inline_link(self):
        directory = note(self.root, exclude=["scratch/**"], body="[Do not publish](scratch/draft.txt)")
        (directory / "scratch").mkdir()
        (directory / "scratch/draft.txt").write_text("private scratch")
        with self.assertRaisesRegex(SiteError, "excluded"):
            self.build()

    @unittest.skipUnless(shutil.which("node"), "Node is optional locally; GitHub runners include it")
    def test_shipped_frontend_filter_combinations(self):
        note(self.root, sections=["writings", "resources"])
        directory = self.root / "content/resources/kit"
        directory.mkdir()
        write_markdown(directory / "index.md", dict(id="kit", title="Teaching Kit", type="lecture",
            sections=["resources"], tags=["information-economics"],
            files=[dict(path="slides.pdf", role="slides"), dict(path="data.csv", role="dataset")]), "Materials.")
        (directory / "slides.pdf").write_bytes(b"PDF fixture")
        (directory / "data.csv").write_text("x\n1\n")
        self.build()
        class Records(HTMLParser):
            def __init__(self):
                super().__init__()
                self.items = []
            def handle_starttag(self, tag, attrs):
                value = dict(attrs).get("data-item")
                if value:
                    self.items.append(json.loads(value))
        records = Records()
        records.feed((self.root / "output/resources/index.html").read_text())
        data = self.root / "filter-fixture.json"
        data.write_text(json.dumps(records.items))
        result = run(["node", SOURCE / "tests/filter_behavior.cjs", self.root / "theme/academic.js", data])
        self.assertIn("passed", result.stdout)

    @unittest.skipUnless(os.environ.get("TEST_TIKZ") == "1", "Run TEST_TIKZ=1 for the full TeX integration check")
    def test_real_tikz_compilation(self):
        note(self.root, body="~~~tikz\n\\draw (0,0) -- (1,1);\n~~~\n")
        self.build()
        self.assertTrue(list((self.root / "output/figures").glob("*.svg")))

    @unittest.skipUnless(os.environ.get("TEST_TIKZ") == "1", "Run TEST_TIKZ=1 for the full TeX integration check")
    def test_tikzjax_document_preamble_and_short_forms_compile(self):
        picture = (r"\begin{tikzpicture}" + "\n"
                   r"\draw[->] (0,0) -- (3,0) node[right] {$x$};" + "\n"
                   r"\draw[->] (0,0) -- (0,2) node[above] {$y$};" + "\n"
                   r"\draw[thick] (0,0) -- (2.5,1.5);" + "\n"
                   r"\end{tikzpicture}")
        cases = {
            "picture-only": picture,
            "tikzjax-document": "\\begin{document}\n" + picture + "\n\\end{document}",
            "tikzjax-preamble": (r"\usepackage{amsmath}" + "\n"
                r"\usetikzlibrary{decorations.pathmorphing}" + "\n"
                r"\newcommand{\testlabel}{x}" + "\n\\begin{document}\n\\begin{tikzpicture}\n"
                r"\draw[decorate,decoration={snake}] (0,0) -- (2,0) node[right] {$\testlabel$};"
                + "\n\\end{tikzpicture}\n\\end{document}"),
            "commented-markers": "% \\begin{document}\n% \\end{document}\n\\draw (0,0) -- (2,1);",
        }
        for key, source in cases.items():
            note(self.root, key, body="$$\\mathbb{E}[u(X)] = \\sum_{i=1}^{n} p_i u(x_i).$$\n\n```tikz\n"
                 + source + "\n```\n")
        self.build()
        self.assertTrue(list((self.root / "output/figures").glob("*.svg")))
        for key in cases:
            page = (self.root / f"output/entries/{key}/index.html").read_text()
            self.assertIn('class="math display"', page)
            self.assertIn('class="texfigure"', page)

    def test_invalid_tikz_document_wrappers_report_the_article(self):
        for source in ("\\begin{document}\n\\draw (0,0) -- (1,1);",
                       "\\end{document}",
                       "\\begin{document}\\begin{document}\\end{document}\\end{document}"):
            with self.subTest(source=source):
                note(self.root, body="```tikz\n" + source + "\n```\n")
                with self.assertRaisesRegex(SiteError, r"a: use exactly one matching.*document"):
                    self.build()


class PublishingSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.seed = fixture(base / "seed")
        run(["git", "init", "--quiet", "-b", "main"], self.seed)
        run(["git", "config", "user.name", "Fixture"], self.seed)
        run(["git", "config", "user.email", "fixture@example.invalid"], self.seed)
        run(["git", "add", "."], self.seed)
        run(["git", "commit", "--quiet", "-m", "Initial"], self.seed)
        self.remote = base / "remote.git"
        run(["git", "init", "--bare", "--quiet", self.remote])
        run(["git", "remote", "add", "origin", self.remote], self.seed)
        run(["git", "push", "--quiet", "origin", "main"], self.seed)
        self.workspace = base / "writing"
        self.workspace.mkdir()
        config = dict(repo=str(self.remote), branch="main", test_local_remote=True,
                      author_name="Fixture", author_email="fixture@example.invalid")
        (self.workspace / "publish.yml").write_text(yaml.safe_dump(config))
        self.env = patch.dict(os.environ, {"ACADEMIC_TEST_REMOTE": "1"})
        self.env.start()
        self.pub = Publisher(self.workspace)
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()

    def tearDown(self):
        self.output.__exit__(None, None, None)
        self.env.stop()
        self.temp.cleanup()

    def article(self, key, body="Initial text", **kwargs):
        path = self.workspace / (key + ".md")
        meta = dict(id=key, title=key, type="note", sections=["writings"], draft=False)
        meta.update(kwargs)
        write_markdown(path, meta, body)
        return path

    def test_new_command_creates_complete_metadata_and_unique_ids(self):
        self.pub.new('A "quoted" note')
        self.pub.new('A "quoted" note')
        self.pub.new("Resource package", kind="lecture", section="resources", bundle=True)
        files = list((self.workspace / "drafts").rglob("*.md"))
        self.assertEqual(len(files), 3)
        ids = set()
        for path in files:
            meta, _ = split_frontmatter(path.read_text())
            self.assertEqual(set(meta), COMMON)
            self.assertTrue(meta["draft"])
            self.assertFalse(meta["example"])
            self.assertTrue(meta["id"])
            ids.add(meta["id"])
            if path.name == "index.md":
                self.assertEqual(meta["sections"], ["resources"])
                self.assertTrue(meta["download_bundle"])
        self.assertEqual(len(ids), 3)

    def test_local_removal_does_not_delete_remote_on_later_push(self):
        first = self.article("first")
        self.pub.publish(first, dry_run=False)
        first.unlink()
        self.pub.publish(self.article("second"), dry_run=False)
        with self.pub.snapshot() as repo:
            self.assertTrue((repo / "content/writings/first/index.md").is_file())
            self.assertTrue((repo / "content/writings/second/index.md").is_file())

    def test_stale_update_cannot_overwrite_new_remote_content(self):
        path = self.article("first")
        self.pub.publish(path, dry_run=False)
        with self.pub.snapshot() as repo:
            target = repo / "content/writings/first/index.md"
            target.write_text(target.read_text() + "\nNEW_REMOTE_EDIT\n")
            run(["git", "config", "user.name", "Other"], repo)
            run(["git", "config", "user.email", "other@example.invalid"], repo)
            run(["git", "add", "."], repo)
            run(["git", "commit", "--quiet", "-m", "Other change"], repo)
            run(["git", "push", "--quiet", "origin", "main"], repo)
        path.write_text(path.read_text() + "\nSTALE_LOCAL_EDIT\n")
        with self.assertRaisesRegex(SiteError, "remote content is new or has changed"):
            self.pub.publish(path, dry_run=False)

    def test_clean_requires_success_and_preserves_changed_local_files(self):
        path = self.article("first")
        self.pub.publish(path, dry_run=False)
        with patch.object(self.pub, "deployment", return_value={"status": "completed", "conclusion": "failure"}):
            with self.assertRaisesRegex(SiteError, "not confirmed"):
                self.pub.clean(path, yes=True)
        self.assertTrue(path.exists())
        path.write_text(path.read_text() + "\nUNPUBLISHED_EDIT\n")
        with patch.object(self.pub, "deployment", return_value={"status": "completed", "conclusion": "success"}):
            with self.assertRaisesRegex(SiteError, "modified"):
                self.pub.clean(path, yes=True)
        self.assertTrue(path.exists())

    def test_successful_cleanup_and_on_demand_fetch(self):
        path = self.article("first")
        self.pub.publish(path, dry_run=False)
        with patch.object(self.pub, "deployment", return_value={"status": "completed", "conclusion": "success"}):
            self.pub.clean(path, yes=True)
        self.assertFalse(path.exists())
        self.pub.fetch("first")
        self.assertTrue((self.workspace / "drafts/first/index.md").is_file())

    def test_fetch_update_and_cleanup_with_an_aliased_temporary_directory(self):
        path = self.article("first", body="ORIGINAL_REMOTE_TEXT")
        self.pub.publish(path, dry_run=False)
        success = {"status": "completed", "conclusion": "success"}
        with patch.object(self.pub, "deployment", return_value=success):
            self.pub.clean(path, yes=True)
        original_head = run(["git", "--git-dir", self.remote, "rev-parse", "main"]).stdout
        real_temp_root = self.workspace.parent / "private-var"
        real_temp_root.mkdir()
        alias = self.workspace.parent / "var"
        alias.symlink_to(real_temp_root, target_is_directory=True)
        temporary_directory = tempfile.TemporaryDirectory

        def aliased_directory(*args, **kwargs):
            return temporary_directory(*args, dir=alias, **kwargs)

        # Real symlinks reproduce macOS /var -> /private/var on other systems.
        with patch("publish.tempfile.TemporaryDirectory", side_effect=aliased_directory):
            self.pub.fetch("first")
            fetched = self.workspace / "drafts/first/index.md"
            self.assertIn("ORIGINAL_REMOTE_TEXT", fetched.read_text())
            self.assertEqual(run(["git", "--git-dir", self.remote, "rev-parse", "main"]).stdout,
                             original_head)
            fetched.write_text(fetched.read_text() + "\nEDIT_AFTER_FETCH\n")
            self.pub.publish(fetched.parent, dry_run=True)
            self.assertEqual(run(["git", "--git-dir", self.remote, "rev-parse", "main"]).stdout,
                             original_head)
            self.pub.publish(fetched.parent, dry_run=False)
            with self.pub.snapshot() as repo:
                self.assertIn("EDIT_AFTER_FETCH", (repo / "content/writings/first/index.md").read_text())
                self.assertEqual([item.id for item in Catalog(repo).selected()], ["first"])
            with patch.object(self.pub, "deployment", return_value=success):
                self.pub.clean(fetched.parent, yes=True)
            self.assertFalse(fetched.parent.exists())
            self.pub.fetch("first")
            self.assertIn("EDIT_AFTER_FETCH", fetched.read_text())

    def test_plan_is_read_only_and_missing_id_is_persisted_only_on_publish(self):
        path = self.article("first")
        text = path.read_text().replace("id: first\n", "id: ''\n")
        path.write_text(text)
        self.pub.publish(path, dry_run=True)
        self.assertEqual(path.read_text(), text)
        self.pub.publish(path, dry_run=False)
        self.assertIn("id: first", path.read_text())

    def test_single_markdown_upload_includes_wikilink_image_and_transcript(self):
        path = self.article("first", body="![[figure.svg]]", files=[dict(path="transcript.md", role="transcript")])
        (self.workspace / "attachments").mkdir()
        (self.workspace / "attachments/figure.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        (self.workspace / "transcript.md").write_text("# Supplement")
        self.pub.publish(path, dry_run=False)
        with self.pub.snapshot() as repo:
            self.assertTrue((repo / "content/writings/first/attachments/figure.svg").is_file())
            self.assertTrue((repo / "content/writings/first/transcript.md").is_file())

    def test_single_file_cleanup_keeps_shared_attachments(self):
        (self.workspace / "figure.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        path = self.article("first", body="![Figure](figure.svg)")
        self.pub.publish(path, dry_run=False)
        with patch.object(self.pub, "deployment", return_value={"status": "completed", "conclusion": "success"}):
            self.pub.clean(path, yes=True)
        self.assertFalse(path.exists())
        self.assertTrue((self.workspace / "figure.svg").exists())

    def test_resource_registry_upload_and_fetch_without_markdown(self):
        pdf = self.workspace / "short.pdf"
        pdf.write_bytes(b"%PDF-fixture")
        self.pub.publish(pdf, target="files/short.pdf", dry_run=False)
        registry = self.workspace / "resources.yml"
        registry.write_text(yaml.safe_dump({"resources": [
            dict(id="short", title="Short PDF", type="lecture-notes", pdf="files/short.pdf")]}))
        self.pub.publish(registry, target="data/resources.yml", dry_run=False)
        self.pub.fetch(remote_path="data/resources.yml")
        self.assertTrue((self.workspace / "edits/data/resources.yml").is_file())
        with self.pub.snapshot() as repo:
            item = Catalog(repo).items["short"]
            self.assertEqual(item.meta["view"], "file")
            self.assertIsNone(item.source)

    def test_single_file_pdf_shortcut_uploads_the_pdf(self):
        path = self.article("first", body="", view="file", pdf="handout.pdf", sections=["resources"])
        (self.workspace / "handout.pdf").write_bytes(b"%PDF-fixture")
        self.pub.publish(path, dry_run=False)
        with self.pub.snapshot() as repo:
            self.assertTrue((repo / "content/resources/first/handout.pdf").is_file())


if __name__ == "__main__":
    unittest.main()
