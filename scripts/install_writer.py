#!/usr/bin/env python3
"""Install the handbook and full writing templates without replacing user data."""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import stat
import tempfile


TEMPLATES = ["Note.md", "Idea.md", "Essay.md", "Resource.md", "Supplement.md",
             "LearningLog.md", "ReadingNote.md", "BookReview.md", "PaperReview.md", "LearningPlan.md"]
SITE_FILES = ["README.md", "scripts/core.py", "scripts/publish.py", "scripts/generate_templates.py",
              "scripts/install_writer.py", "tests/test_site.py", "tests/test_writer_install.py",
              "writer-kit/.tools/core.py", "writer-kit/.tools/publish.py", "writer-kit/START_HERE.md",
              "docs/ACADEMIC_SITE_MANUAL.md", "docs/OPERATIONS.md", "docs/UPGRADE.md", "docs/VALIDATION.md",
              "docs/NOTEBOOK.md",
              *["writer-kit/templates/" + name for name in TEMPLATES]]


def atomic_write(path, data, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".academic-update-", dir=path.parent)
    temporary = Path(temporary)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def install_updates(source, vault, site=None, check=False):
    source, vault = Path(source).resolve(), Path(vault).resolve()
    if not vault.is_dir():
        raise ValueError("Writing vault folder does not exist")
    jobs = []
    mappings = [("writer-kit/.tools/" + name, ".tools/" + name) for name in ("core.py", "publish.py")]
    mappings += [("writer-kit/templates/" + name, "templates/" + name) for name in TEMPLATES]
    mappings += [("docs/ACADEMIC_SITE_MANUAL.md", "reference/ACADEMIC_SITE_MANUAL.md")]
    mappings += [("docs/NOTEBOOK.md", "reference/NOTEBOOK.md")]
    roots = [(vault, mappings, "vault")]
    if site is not None:
        site = Path(site).resolve()
        if not site.is_dir() or site == vault:
            raise ValueError("Select the separate, existing AcademicSite folder")
        roots.append((site, [(name, name) for name in SITE_FILES], "site"))
    for root, mapping, label in roots:
        for origin, relative in mapping:
            source_file, target = source / origin, root / relative
            if not source_file.is_file():
                raise ValueError("Update payload is missing: " + origin)
            try:
                target.resolve().relative_to(root)
            except ValueError as exc:
                raise ValueError("Target escapes selected folder: " + str(target)) from exc
            if target.exists() and not target.is_file():
                raise ValueError("Target is not a regular file: " + str(target))
            old = target.read_bytes() if target.exists() else None
            data = source_file.read_bytes()
            if old != data:
                mode = stat.S_IMODE(target.stat().st_mode) if target.exists() else 0o644
                jobs.append((target, data, old, mode, label + "/" + relative))
    if check:
        print("Would update", len(jobs), "tool/template/reference files; user configuration is preserved.")
        return None
    if not jobs:
        print("Tools, templates and handbook are already up to date.")
        return None
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = vault / ".academic-backups" / stamp
    backup.mkdir(parents=True)
    manifest = []
    for target, data, old, mode, relative in jobs:
        if old is not None:
            atomic_write(backup / relative, old, mode)
        manifest.append({"target": str(target), "backup": relative if old is not None else None})
    atomic_write(backup / "manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2).encode())
    completed = []
    try:
        for target, data, old, mode, relative in jobs:
            atomic_write(target, data, mode)
            completed.append((target, old, mode))
    except Exception:
        for target, old, mode in reversed(completed):
            if old is None:
                target.unlink(missing_ok=True)
            else:
                atomic_write(target, old, mode)
        raise
    print("Updated", len(jobs), "tool/template/reference files.")
    print("Backup:", backup)
    print("Preserved publish.yml, .publisher, drafts, attachments and all .obsidian settings/plugins.")
    print("Next: Obsidian Settings > Files and links > Default template for new notes > templates/Note.md")
    return backup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault", required=True, type=Path)
    parser.add_argument("--site", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    source = here.parent if here.name == "scripts" else here / "AcademicSite"
    try:
        install_updates(source, args.vault, args.site, args.check)
    except (OSError, ValueError) as exc:
        parser.exit(1, "ERROR: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
