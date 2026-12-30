"""Verify that installing writing templates preserves user data and scope."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "scripts"))
from install_writer import install_updates


class WriterInstallTests(unittest.TestCase):
    def test_updates_tools_and_templates_with_backups_and_preserves_user_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            vault, site = root / "Academic Blog", root / "AcademicSite"
            vault.mkdir()
            site.mkdir()
            original = {
                vault / "publish.yml": b"repo: Personal/academic\nauthor_email: personal@example.invalid\n",
                vault / ".publisher/state.json": b'{"paths":{"saved":"baseline"}}',
                vault / "drafts/private-note.md": b"UNPUBLISHED_NOTE",
                vault / ".obsidian/community-plugins.json": b'["obsidian-latex-suite","obsidian-tikzjax"]',
                vault / ".obsidian/app.json": b'{"personal-setting":true}',
                site / "site.yml": b"name: Personal Configuration",
                site / "data/works.yml": b"works: [PERSONAL_WORK]",
                site / "content/writings/own/index.md": b"PERSONAL_ARTICLE",
            }
            for path, data in original.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            (vault / "templates").mkdir()
            (vault / "templates/Note.md").write_text("PERSONAL_OLD_TEMPLATE")
            with contextlib.redirect_stdout(io.StringIO()):
                backup = install_updates(SOURCE, vault, site)
            for path, data in original.items():
                self.assertEqual(path.read_bytes(), data)
            self.assertEqual((backup / "vault/templates/Note.md").read_text(), "PERSONAL_OLD_TEMPLATE")
            self.assertEqual((vault / ".tools/core.py").read_bytes(), (SOURCE / "scripts/core.py").read_bytes())
            self.assertEqual((site / "scripts/publish.py").read_bytes(), (SOURCE / "scripts/publish.py").read_bytes())
            self.assertTrue((vault / "reference/ACADEMIC_SITE_MANUAL.md").is_file())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertIsNone(install_updates(SOURCE, vault, site))

    def test_check_is_read_only(self):
        with tempfile.TemporaryDirectory() as directory:
            vault = Path(directory)
            (vault / "publish.yml").write_text("PRESERVE")
            before = {p.relative_to(vault): p.read_bytes() for p in vault.rglob("*") if p.is_file()}
            with contextlib.redirect_stdout(io.StringIO()):
                install_updates(SOURCE, vault, check=True)
            after = {p.relative_to(vault): p.read_bytes() for p in vault.rglob("*") if p.is_file()}
            self.assertEqual(before, after)
            self.assertFalse((vault / ".academic-backups").exists())

    def test_symlink_escape_is_rejected_before_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            vault, outside = root / "vault", root / "outside"
            vault.mkdir()
            outside.mkdir()
            (outside / "Note.md").write_text("PRESERVE_OUTSIDE")
            (vault / "templates").symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "escapes selected folder"):
                install_updates(SOURCE, vault)
            self.assertEqual((outside / "Note.md").read_text(), "PRESERVE_OUTSIDE")
            self.assertFalse((vault / ".tools").exists())
            self.assertFalse((vault / ".academic-backups").exists())


if __name__ == "__main__":
    unittest.main()
