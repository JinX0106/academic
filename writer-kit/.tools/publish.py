#!/usr/bin/env python3
"""Publish selected drafts through a disposable Git clone; never mirror deletions."""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

from core import (Catalog, NOTEBOOK_BODIES, NOTEBOOK_TYPES, SiteError, boolean, digest, external_url, identifier, load_yaml, new_metadata,
                  package_files, read_yaml, require, safe_relative, split_frontmatter,
                  string_list, within, write_markdown)


def run(args, cwd=None, check=True):
    try:
        proc = subprocess.run([str(x) for x in args], cwd=cwd, capture_output=True,
                              text=True, encoding="utf-8")
    except FileNotFoundError as exc:
        raise SiteError(f"Missing command: {args[0]}") from exc
    if check and proc.returncode:
        raise SiteError(f"{args[0]} failed:\n{proc.stderr[-2500:]}")
    return proc


class Publisher:
    def __init__(self, workspace):
        self.workspace = Path(workspace).resolve()
        self.config_path = self.workspace / "publish.yml"
        self.config = read_yaml(self.config_path) if self.config_path.exists() else {}
        self.state_dir = self.workspace / ".publisher"
        self.state_path = self.state_dir / "state.json"
        self.state = json.loads(self.state_path.read_text()) if self.state_path.exists() else {"paths": {}, "uploads": {}}
        self.repo = self.config.get("repo", "")
        self.branch = self.config.get("branch", "main")

    def validate_repo(self):
        # Local bare repositories are only supported for offline integration tests.
        if self.config.get("test_local_remote"):
            require(os.environ.get("ACADEMIC_TEST_REMOTE") == "1", "Local test remotes are disabled")
            require(Path(self.repo).is_dir(), "Test remote is missing")
        else:
            require(bool(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", self.repo))
                    and "YOUR-" not in self.repo, "Edit publish.yml: repo must be OWNER/REPOSITORY")
        require(bool(re.fullmatch(r"[A-Za-z0-9_/-]+", self.branch)) and not self.branch.startswith("-"),
                "Invalid branch name")

    def save_state(self):
        self.state_dir.mkdir(exist_ok=True)
        temp = self.state_path.with_suffix(".tmp")
        temp.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(self.state_path)

    @contextlib.contextmanager
    def snapshot(self):
        self.validate_repo()
        remote = self.repo if self.config.get("test_local_remote") else "https://github.com/" + self.repo + ".git"
        with tempfile.TemporaryDirectory(prefix="academic-publish-") as temp:
            # Catalog resolves its root; use the same canonical path for temp
            # aliases such as macOS /var -> /private/var before comparing paths.
            repo = (Path(temp) / "repository").resolve()
            run(["git", "clone", "--quiet", "--depth", "1", "--single-branch", "--branch", self.branch, remote, repo])
            yield repo

    def local_path(self, value):
        p = Path(value)
        p = p.resolve() if p.is_absolute() else (self.workspace / p).resolve()
        require(within(p, self.workspace) and p != self.workspace, "Select a file/folder inside the writing workspace")
        require(not within(p, self.state_dir), "Do not publish publisher state")
        require(p.exists(), f"Not found: {p}")
        return p

    def prepare_id(self, source, persist=False):
        meta, body = split_frontmatter(source.read_text(encoding="utf-8-sig"), str(source))
        if not meta.get("id"):
            candidate = source.parent.name if source.name == "index.md" else source.stem
            candidate = re.sub(r"[^a-z0-9_-]+", "-", candidate.lower()).strip("-")
            if not candidate:
                candidate = "entry-" + hashlib.sha256(str(source.relative_to(self.workspace)).encode()).hexdigest()[:12]
            meta["id"] = candidate
            if persist:
                write_markdown(source, meta, body)
        identifier(meta["id"], "id")
        require(meta.get("title") and meta.get("type"), "Article needs title and type; use the new command/template")
        boolean(meta, "draft")
        return meta

    def selection(self, source, repo, target=None, persist=False):
        source = self.local_path(source)
        selected = []
        primary_id = None
        if target:
            remote = safe_relative(target, "--target")
            allowed = (remote.as_posix() == "site.yml" or remote.as_posix() in ("data/works.yml", "data/tags.yml", "data/resources.yml", "data/notebook.yml", "data/notebook-plan.md", "data/notebook-studies.yml")
                       or remote.parts[:2] == ("content", "pages") or remote.parts[0] == "files")
            require(allowed, "--target supports site.yml, data/works.yml, data/tags.yml, data/resources.yml, data/notebook.yml, data/notebook-plan.md, data/notebook-studies.yml, content/pages/ and files/")
            if source.is_dir():
                require(remote.parts[0] == "files", "Folder --target uploads are only supported under files/")
                selected = [(p, remote / rel) for rel, p in package_files(source)]
            else:
                selected = [(source, remote)]
        else:
            primary = source / "index.md" if source.is_dir() else source
            require(primary.is_file() and primary.suffix == ".md", "Select a Markdown file or a folder containing index.md")
            meta = self.prepare_id(primary, persist=persist)
            primary_id = meta["id"]
            sections = string_list(meta.get("sections", ["writings"]), "sections")
            cfg = read_yaml(repo / "site.yml")
            require(sections, "An article must have at least one section")
            collection = sections[0]
            require(collection in cfg["collections"], f"Unknown collection {collection}; add it to site.yml")
            directory = safe_relative(cfg["collections"][collection]["directory"])
            remote_root = directory / primary_id
            if source.is_dir():
                selected = [(p, remote_root / rel) for rel, p in package_files(source, meta.get("exclude", []))]
            else:
                selected = [(source, remote_root / "index.md")]
                # Single-file upload automatically includes relative image/link targets
                # and explicitly declared local files. Nested assets retain relative paths.
                assets = set()
                explicit_assets = set()
                for spec in meta.get("files", []):
                    if spec.get("path"):
                        assets.add(spec["path"])
                        explicit_assets.add(spec["path"])
                if meta.get("pdf") and not external_url(meta["pdf"]):
                    assets.add(meta["pdf"])
                    explicit_assets.add(meta["pdf"])
                bibliography = meta.get("bibliography", [])
                assets.update([bibliography] if isinstance(bibliography, str) else bibliography)
                text = primary.read_text(encoding="utf-8")
                assets.update(re.findall(r"!\[\[([^#|\]]+)(?:[^\]]*)\]\]", text))
                for match in re.findall(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)", text):
                    value = match.strip("<>").split("#")[0]
                    if value and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", value) and not value.startswith(("/", "#")):
                        assets.add(value)
                for value in assets:
                    from urllib.parse import unquote
                    rel = safe_relative(unquote(value), "single-file attachment")
                    asset = primary.parent / rel
                    if asset.suffix.lower() == ".md" and value not in explicit_assets:
                        continue  # article links are resolved against the complete remote catalog
                    if not asset.is_file() and "/" not in value:
                        matches = [p for _, p in package_files(primary.parent) if p.name == rel.name]
                        require(len(matches) <= 1, f"Ambiguous local attachment {value!r}; use a relative path or folder package")
                        if matches:
                            asset = matches[0]
                            rel = asset.relative_to(primary.parent)
                    require(asset.is_file() and within(asset, self.workspace), f"Missing attachment: {value}; use a folder package for shared assets")
                    selected.append((asset, remote_root / rel))
            # Reuse the existing remote source location when a fetched item's sections change.
            catalog = Catalog(repo, drafts=True, demo=True)
            old = catalog.items.get(primary_id)
            if old and old.source:
                existing_root = old.source.parent.relative_to(repo)
                selected = [(p, existing_root / remote.relative_to(remote_root)) for p, remote in selected]
        require(selected, "The selected package is empty")
        for local, remote in selected:
            safe_relative(remote.as_posix())
            require(not local.is_symlink(), f"Symbolic link cannot be uploaded: {local}")
            require(local.stat().st_size <= 95 * 1024 * 1024,
                    f"{local.name}: exceeds this publisher's 95 MiB limit; use an external file URL")
        return source, selected, primary_id

    def guard(self, repo, selected):
        for local, rel in selected:
            remote = repo / rel
            if remote.exists() and digest(remote) != digest(local):
                previous = self.state["paths"].get(rel.as_posix())
                require(previous == digest(remote),
                        f"{rel}: remote content is new or has changed. Fetch the latest version before editing; nothing was pushed.")

    def overlay(self, repo, selected):
        for local, rel in selected:
            destination = repo / rel
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(local, destination)
            if destination.name == "index.md":
                meta, body = split_frontmatter(destination.read_text(encoding="utf-8-sig"), str(destination))
                if not meta.get("id") and meta.get("type"):
                    meta = self.prepare_id(local, persist=False)
                    write_markdown(destination, meta, body)
        # A content validation pass needs no local Pandoc or LaTeX.
        catalog = Catalog(repo)
        for warning in catalog.warnings:
            print("WARNING: " + warning)
        for item in catalog.selected():
            declared = list(item.meta.get("files", []))
            if item.meta.get("pdf") and not external_url(item.meta["pdf"]):
                declared.append({"path": item.meta["pdf"]})
            for spec in declared:
                if spec.get("path"):
                    path = Path(spec["path"])
                    candidates = [repo / path]
                    if item.source:
                        candidates.insert(0, item.source.parent / path)
                    require(any(p.is_file() and within(p, repo) for p in candidates),
                            f"{item.id}: missing declared file {spec['path']}")
        return catalog

    def describe(self, catalog, key, selected):
        print("Files selected:")
        for _, rel in selected:
            print("  " + rel.as_posix())
        if key:
            item = catalog.items.get(key)
            if not item:
                print("Visibility: draft/example; excluded from the public site.")
            else:
                print("Title: " + item.title)
                print("Sections: " + ", ".join(item.sections))
                print("Type: " + item.type)
                print("View: " + item.meta["view"])
                print("Backlinks: " + item.meta["backlinks"])
                print("File list initially expanded: " + str(item.meta.get("files_expanded", False)))
                print("Tags: " + ", ".join(item.tags))
                print("Materials: " + ", ".join(s.get("role", "other") for s in item.meta.get("files", [])))
                print("Bundle download: " + str(item.meta.get("download_bundle", False)))
                print("Public URL: " + catalog.href(item.route))
        print("Only these additions/updates are staged. Missing local files never delete remote files.")
        print("Full link, file and TikZ checks run in GitHub Actions after a push.")

    def publish(self, source, target=None, dry_run=True):
        with self.snapshot() as repo:
            local, selected, key = self.selection(source, repo, target, persist=not dry_run)
            self.guard(repo, selected)
            catalog = self.overlay(repo, selected)
            self.describe(catalog, key, selected)
            if dry_run:
                return
            name = self.config.get("author_name")
            email = self.config.get("author_email")
            require(name and email, "Set author_name and author_email in publish.yml; GitHub's noreply address is supported")
            run(["git", "config", "user.name", name], repo)
            run(["git", "config", "user.email", email], repo)
            run(["git", "add", "--", *[rel.as_posix() for _, rel in selected]], repo)
            staged = run(["git", "diff", "--cached", "--quiet"], repo, check=False).returncode
            if staged:
                run(["git", "commit", "--quiet", "-m", "Update " + (key or str(target))], repo)
                # No force push; concurrent remote changes reject safely.
                run(["git", "push", "--quiet", "origin", self.branch], repo)
            commit = run(["git", "rev-parse", "HEAD"], repo).stdout.strip()
            local_files = {}
            for path, rel in selected:
                checksum = digest(path)
                self.state["paths"][rel.as_posix()] = checksum
                local_files[path.relative_to(self.workspace).as_posix()] = {"remote": rel.as_posix(), "digest": checksum}
            self.state["uploads"][local.relative_to(self.workspace).as_posix()] = {
                "commit": commit, "repo": self.repo, "branch": self.branch, "files": local_files}
            self.save_state()
            print("Pushed commit: " + commit)
            if not self.config.get("test_local_remote"):
                print("Follow deployment: https://github.com/" + self.repo + "/actions")
            print("Keep local files until the deployment succeeds. The clean command checks this.")

    def fetch(self, key=None, remote_path=None, destination=None):
        with self.snapshot() as repo:
            if remote_path:
                rel = safe_relative(remote_path)
                allowed = (rel.as_posix() == "site.yml" or rel.as_posix() in ("data/works.yml", "data/tags.yml", "data/resources.yml", "data/notebook.yml", "data/notebook-plan.md", "data/notebook-studies.yml")
                           or rel.parts[:2] == ("content", "pages") or rel.parts[0] == "files")
                require(allowed, "fetch --path only supports public configuration, pages, and files")
                source = repo / rel
                require(source.exists(), "Remote path not found: " + rel.as_posix())
                destination = self.workspace / (destination or ("edits/" + rel.as_posix()))
                pairs = [(p, destination / sub, rel / sub) for sub, p in package_files(source)] if source.is_dir() else [(source, destination, rel)]
            else:
                catalog = Catalog(repo, drafts=True, demo=True)
                item = catalog.items.get(key)
                require(item and item.source and not item.page,
                        "Article not found; fetch data/works.yml or data/resources.yml with --path for centralized records")
                destination = self.workspace / (destination or ("drafts/" + item.id))
                root = item.source.parent
                pairs = [(p, destination / rel, p.relative_to(repo)) for rel, p in package_files(root)]
            require(within(destination, self.workspace) and destination != self.workspace
                    and not within(destination, self.state_dir), "Invalid local destination")
            for source, local, rel in pairs:
                require(not local.exists() or digest(local) == digest(source),
                        f"{local}: local file differs; fetch to a new --destination to preserve your work")
            for source, local, rel in pairs:
                local.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, local)
                self.state["paths"][rel.as_posix()] = digest(source)
            self.save_state()
            print("Fetched: " + str(destination))

    def deployment(self, commit):
        require(not self.config.get("test_local_remote"), "Deployment checks require an actual GitHub repository")
        result = run(["gh", "run", "list", "--repo", self.repo, "--commit", commit,
                      "--workflow", "deploy.yml", "--branch", self.branch, "--limit", "20",
                      "--json", "status,conclusion,url,headSha,event"])
        runs = json.loads(result.stdout)
        return next((r for r in runs if r.get("headSha") == commit and r.get("event") in ("push", "workflow_dispatch")), None)

    def status(self, commit=None):
        if not commit:
            uploads = list(self.state["uploads"].values())
            require(uploads, "No publication receipt yet")
            commit = uploads[-1]["commit"]
        result = self.deployment(commit)
        if not result:
            print("No deployment run found yet. Check GitHub Actions and Pages settings.")
        else:
            print(result["status"] + " / " + str(result["conclusion"]) + "\n" + result["url"])
        return result

    def clean(self, source, yes=False):
        local = self.local_path(source)
        key = local.relative_to(self.workspace).as_posix()
        receipt = self.state["uploads"].get(key)
        require(receipt and receipt.get("repo") == self.repo and receipt.get("branch") == self.branch,
                "No matching publication receipt; local files were retained")
        state = self.deployment(receipt["commit"])
        require(state and state["status"] == "completed" and state["conclusion"] == "success",
                "Deployment is not confirmed successful; local files were retained")
        # Inspect all files, including excluded/private files, before deleting a folder.
        actual_paths = [p for p in local.rglob("*") if p.is_file() or p.is_symlink()] if local.is_dir() else [local]
        expected = receipt["files"]
        for path in actual_paths:
            rel = path.relative_to(self.workspace).as_posix()
            require(rel in expected and not path.is_symlink() and digest(path) == expected[rel]["digest"],
                    f"{rel}: unpublished, excluded, or modified file found; local files were retained")
        expected_in_scope = [name for name in expected if within(self.workspace / name, local)] if local.is_dir() else [key]
        require(len(actual_paths) == len(expected_in_scope), "Some published local files are missing; review manually before cleanup")
        with self.snapshot() as repo:
            for info in expected.values():
                remote = repo / info["remote"]
                require(remote.is_file() and digest(remote) == info["digest"],
                        "Remote contents changed after this publication; local files were retained")
        if not yes:
            print("Verified deployment and matching remote copies. To remove this local copy, repeat with --yes.")
            return
        if local.is_dir():
            shutil.rmtree(local)
        else:
            local.unlink()
        del self.state["uploads"][key]
        self.save_state()
        print("Removed local copy only. GitHub content is unchanged.")

    def new(self, title, kind="note", section=None, bundle=False):
        identifier(kind, "type")
        section = section or ("notebook" if kind in NOTEBOOK_TYPES else "writings")
        identifier(section, "section")
        stem = re.sub(r"[^a-z0-9_-]+", "-", title.lower()).strip("-")[:45]
        key = (stem or kind) + "-" + uuid.uuid4().hex[:8]
        source = self.workspace / "drafts" / key / "index.md" if bundle else self.workspace / "drafts" / (key + ".md")
        source.parent.mkdir(parents=True, exist_ok=True)
        meta = new_metadata(title, key, kind, section, dt.date.today().isoformat(), bundle)
        write_markdown(source, meta, NOTEBOOK_BODIES.get(kind, "从这里开始写作。\n"))
        print(source)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parents[1])
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("new")
    new.add_argument("title")
    new.add_argument("--type", default="note")
    new.add_argument("--section", help="Default: notebook for learning/review types, otherwise writings")
    new.add_argument("--bundle", action="store_true")
    for name in ("plan", "publish"):
        p = sub.add_parser(name)
        p.add_argument("source")
        p.add_argument("--target")
    fetch = sub.add_parser("fetch")
    fetch.add_argument("id", nargs="?")
    fetch.add_argument("--path")
    fetch.add_argument("--destination")
    status = sub.add_parser("status")
    status.add_argument("--commit")
    clean = sub.add_parser("clean")
    clean.add_argument("source")
    clean.add_argument("--yes", action="store_true")
    sub.add_parser("doctor")
    args = parser.parse_args()
    try:
        publisher = Publisher(args.workspace)
        if args.command == "new":
            publisher.new(args.title, args.type, args.section, args.bundle)
        elif args.command in ("plan", "publish"):
            publisher.publish(args.source, args.target, dry_run=args.command == "plan")
        elif args.command == "fetch":
            require(bool(args.id) != bool(args.path), "Provide either an article id or --path")
            publisher.fetch(args.id, args.path, args.destination)
        elif args.command == "status":
            publisher.status(args.commit)
        elif args.command == "clean":
            publisher.clean(args.source, args.yes)
        elif args.command == "doctor":
            for tool in ("git", "gh"):
                require(shutil.which(tool), f"Install {tool}; see docs/SETUP.md")
            publisher.validate_repo()
            run(["gh", "auth", "status"])
            print("Git, GitHub CLI, repository setting and authentication are ready.")
    except (SiteError, OSError, ValueError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
