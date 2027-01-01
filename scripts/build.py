#!/usr/bin/env python3
"""Build a complete static site from structured records and Markdown packages."""
from __future__ import annotations

import argparse
import copy
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import calendar
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from article_toc import add_article_toc
from callouts import callout
from notebook import notebook_page
from studies import render_studies, study_links
from filter_ui import filter_markup, topic_group_order
from core import (Catalog, Item, SiteError, boolean, date_text, excluded, external_url,
                  package_files, require, safe_relative, split_frontmatter, within)


def esc(value):
    return html.escape(str(value if value is not None else ""), quote=True)


def plain(nodes):
    if isinstance(nodes, list):
        return "".join(plain(n) for n in nodes)
    if not isinstance(nodes, dict):
        return ""
    if nodes.get("t") in ("Str", "Code", "Math"):
        c = nodes.get("c", "")
        return c if isinstance(c, str) else str(c[-1])
    if nodes.get("t") in ("Space", "SoftBreak", "LineBreak"):
        return " "
    return plain(nodes.get("c", []))


def invoke(args, text="", cwd=None, timeout=120):
    try:
        proc = subprocess.run(args, input=text, text=True, encoding="utf-8",
                              capture_output=True, cwd=cwd, timeout=timeout)
    except FileNotFoundError as exc:
        raise SiteError(f"Required command not installed: {args[0]}. See docs/SETUP.md") from exc
    except subprocess.TimeoutExpired as exc:
        raise SiteError(f"{args[0]} timed out after {timeout} seconds") from exc
    require(proc.returncode == 0, f"{args[0]} failed:\n{proc.stderr[-4500:]}\n{proc.stdout[-1500:]}")
    return proc.stdout


def deterministic_zip(path, files):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, source in sorted(files, key=lambda pair: pair[0]):
            info = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, Path(source).read_bytes())


class LinkAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])


class Builder:
    def __init__(self, catalog, out):
        self.c, self.root, self.out = catalog, catalog.root, Path(out)
        self.docs, self.extra_docs, self.rendered = {}, {}, {}
        self.incoming = defaultdict(set)
        self.asset_sources, self.preview_sources = {}, {}
        self.item_assets = defaultdict(dict)
        self.supplement_targets = {}
        self.figures, self.bundle_files = {}, {}
        self.generated_pages = {}
        self.warnings = list(catalog.warnings)

    def url(self, route):
        return quote(self.c.href(route), safe="/#?=&:%+")

    def parse(self, text):
        # Native Obsidian block-id links are supported as anchors.
        text = re.sub(r"(?m)(?:[ \t]+|^)\^([A-Za-z0-9-]+)[ \t]*$", r" []{#\1}", text)
        return json.loads(invoke(["pandoc", "-f",
            "markdown+tex_math_dollars+tex_math_single_backslash+wikilinks_title_after_pipe-blank_before_header+lists_without_preceding_blankline",
            "-t", "json"], text))

    def index_targets(self, item, node):
        if isinstance(node, list):
            for child in node:
                self.index_targets(item, child)
        elif isinstance(node, dict):
            t, c = node.get("t"), node.get("c")
            if t is None:
                for child in node.values():
                    self.index_targets(item, child)
                return
            if t == "Header":
                key = c[1][0]
                if key:
                    item.targets[key] = plain(c[2])
            elif t in ("Div", "Span") and c[0][0]:
                item.targets[c[0][0]] = c[0][0]
            self.index_targets(item, c)

    def public_file(self, path):
        path = Path(path)
        require(within(path, self.root) and not path.is_symlink(), f"Invalid asset path: {path}")
        require(path.is_file(), f"Missing attachment: {path}")
        rel = path.relative_to(self.root)
        require(rel.parts[0] in ("files", "images", "content") and not excluded(rel),
                f"{rel}: this path is outside the public content/file directories")
        if path.suffix.lower() == ".md":
            meta, _ = split_frontmatter(path.read_text(encoding="utf-8-sig"), str(path))
            require(self.c.drafts or not boolean(meta, "draft"), f"{rel}: links to draft attachments are not published")
            require(self.c.demo or not boolean(meta, "example"), f"{rel}: links to example attachments are not published")
        return path

    def source_file(self, target, owner, origin=None):
        raw = unquote(target)
        require("\\" not in raw and "\x00" not in raw, f"Invalid attachment path: {raw}")
        candidates = []
        if origin:
            candidates.append(origin.parent / raw)
        candidates.append(self.root / raw)
        if owner and owner.package:
            candidates.append(owner.package / raw)
        for candidate in candidates:
            if within(candidate, self.root) and candidate.is_file():
                if owner and owner.package and within(candidate, owner.package):
                    require(not excluded(candidate.relative_to(owner.package), owner.meta.get("exclude", [])),
                            f"{owner.id}: referenced file is excluded: {raw}")
                return self.public_file(candidate.resolve())
        if "/" not in raw:
            search_root = owner.package if owner and owner.package else origin.parent if origin else None
            if search_root:
                matches = [p for rel, p in package_files(search_root, owner.meta.get("exclude", []) if owner else [])
                           if p.name == raw]
                require(len(matches) <= 1, f"Ambiguous attachment {raw!r}; use its relative path")
                if matches:
                    return self.public_file(matches[0])
        raise SiteError(f"{origin or (owner.id if owner else 'content')}: missing local file {raw!r}")

    def asset(self, path, owner):
        path = self.public_file(path)
        rel = path.relative_to(self.root)
        if rel.parts[0] in ("files", "images"):
            route = rel.as_posix()
        elif owner and owner.package and within(path, owner.package):
            route = f"assets/entries/{owner.id}/" + path.relative_to(owner.package).as_posix()
        else:
            route = "assets/" + rel.as_posix()
        require(route not in self.asset_sources or self.asset_sources[route] == path, f"Attachment collision: {route}")
        self.asset_sources[route] = path
        if owner:
            self.item_assets[owner.id][route] = path
        return route

    def heading(self, item, anchor):
        return self.heading_map(item.targets, anchor, item.id)

    def heading_map(self, targets, anchor, label):
        anchor = unquote(anchor).removeprefix("^")
        if not anchor:
            return ""
        if anchor in targets:
            return anchor
        for key, title in targets.items():
            if title.casefold() == anchor.casefold():
                return key
        raise SiteError(f"{label}: heading/block id {anchor!r} was not found")

    def resolve(self, target, owner, origin, wiki=False, image=False):
        parts = urlsplit(target)
        if parts.scheme:
            require(parts.scheme in ("https", "http", "mailto", "tel"),
                    f"{owner.id}: unsupported link scheme {parts.scheme!r}")
            return target
        if target.startswith("//"):
            return "https:" + target
        if target.startswith("#"):
            targets = self.supplement_targets.get((owner.id, origin), owner.targets)
            return "#" + self.heading_map(targets, parts.fragment, owner.id)
        if target.startswith("/"):
            return self.url(target)
        name = unquote(parts.path)
        linked = None
        if origin:
            linked_id = self.c.sources.get((origin.parent / name).resolve())
            linked = self.c.items.get(linked_id)
        if not linked:
            linked_id = self.c.alias_items.get(name.removesuffix(".md").casefold())
            linked = self.c.items.get(linked_id)
        if linked and not image:
            anchor = self.heading(linked, parts.fragment)
            if owner.id != linked.id and not owner.meta.get("_ignore_backlinks"):
                self.incoming[linked.id].add(owner.id)
            return self.url(linked.route) + ("#" + quote(anchor) if anchor else "")
        if wiki and not Path(name).suffix:
            raise SiteError(f"{owner.id}: unresolved link [[{target}]]; publish the target, or use a registered id/alias")
        path = self.source_file(name, owner, origin)
        if path.suffix.lower() == ".md" and not image:
            route = self.supplement(path, owner)
        else:
            route = self.asset(path, owner)
        return self.url(route) + ("#" + quote(parts.fragment) if parts.fragment else "")

    def supplement(self, path, owner):
        key = (owner.id, path)
        route = self.asset(path, owner).removesuffix(".md") + ".html"
        if key not in self.extra_docs:
            meta, body = split_frontmatter(path.read_text(encoding="utf-8-sig"), str(path))
            self.extra_docs[key] = (route, meta.get("title", path.stem.replace("-", " ").title()), self.parse(body))
            shadow = copy.copy(owner)
            shadow.targets = {}
            self.index_targets(shadow, self.extra_docs[key][2])
            self.supplement_targets[key] = shadow.targets
        return route

    @staticmethod
    def wiki(node):
        if node.get("t") not in ("Link", "Image"):
            return False
        c = node["c"]
        return c[2][1] == "wikilink" or "wikilink" in c[0][1]

    def embed(self, image, owner, origin, stack):
        raw = image["c"][2][0]
        name, _, anchor = raw.partition("#")
        linked_id = self.c.alias_items.get(name.removesuffix(".md").casefold())
        if not linked_id and origin:
            linked_id = self.c.sources.get((origin.parent / name).resolve())
        if not linked_id:
            return None
        require(linked_id not in stack, f"Circular document embed: {' -> '.join([*stack, linked_id])}")
        linked = self.c.items[linked_id]
        self.incoming[linked_id].add(owner.id)
        blocks = copy.deepcopy(self.docs[linked_id]["blocks"])
        if anchor:
            anchor = self.heading(linked, anchor)
            found, selected, level = False, [], 100
            for block in blocks:
                if block["t"] == "Header" and block["c"][1][0] == anchor:
                    found, level = True, block["c"][0]
                elif found and block["t"] == "Header" and block["c"][0] <= level:
                    break
                if found:
                    selected.append(block)
            require(selected, f"{owner.id}: embeds currently support documents and heading sections, not isolated blocks")
            blocks = selected
        blocks = self.transform(blocks, owner, linked.source, [*stack, linked_id])
        # Embedded anchors must not duplicate identifiers in the receiving page.
        def strip_ids(node):
            if isinstance(node, list):
                return [strip_ids(n) for n in node]
            if isinstance(node, dict):
                node = copy.deepcopy(node)
                if node.get("t") == "Header":
                    node["c"][1][0] = ""
                if node.get("t") in ("Div", "Span"):
                    node["c"][0][0] = ""
                return {k: strip_ids(v) for k, v in node.items()}
            return node
        blocks = strip_ids(blocks)
        blocks.append({"t": "Para", "c": [{"t": "Link", "c": [["", [], []],
            [{"t": "Str", "c": "Source: " + linked.title}], [self.url(linked.route), ""]]}]})
        return {"t": "Div", "c": [["", ["reused"], []], blocks]}

    def diagram(self, node, owner):
        attrs, source = node["c"]
        kind = next((k for k in attrs[1] if k in ("tikz", "pgfplots", "latex-figure")), None)
        if not kind:
            return None
        # TikZJax uses a document environment; short figure snippets omit it.
        # Ignore TeX comments when detecting wrappers, but compile the source intact.
        active_source = re.sub(r"(?m)(?<!\\)(?:\\\\)*%[^\n]*", "", source)
        require(not re.search(r"\\documentclass\b", active_source),
                f"{owner.id}: omit \\documentclass from figure blocks; the site supplies it")
        document_markers = re.findall(r"\\(begin|end)\s*\{\s*document\s*\}", active_source)
        require(not document_markers or document_markers == ["begin", "end"],
                f"{owner.id}: use exactly one matching \\begin{{document}} / \\end{{document}} pair, or omit both")
        if not document_markers:
            if kind != "latex-figure" and not re.search(r"\\begin\s*\{\s*tikzpicture\s*\}", active_source):
                source = "\\begin{tikzpicture}\n" + source + "\n\\end{tikzpicture}"
            source = "\\begin{document}\n" + source + "\n\\end{document}"
        tex = (r"\documentclass[border=6pt]{standalone}" + "\n"
               r"\usepackage{amsmath,amssymb,fontspec,tikz,pgfplots}" + "\n"
               r"\IfFontExistsTF{Noto Serif CJK SC}{\setmainfont{Noto Serif CJK SC}}{}" + "\n"
               r"\usetikzlibrary{arrows.meta,calc,positioning,patterns}" + "\n"
               r"\pgfplotsset{compat=1.18}" + "\n" + source + "\n")
        code = hashlib.sha256(tex.encode()).hexdigest()[:24]
        route = f"figures/{code}"
        cache = self.root / ".cache/figures"
        cache.mkdir(parents=True, exist_ok=True)
        svg = cache / (code + ".svg")
        if not svg.exists():
            print(f"TikZ -> SVG: {owner.id}", file=sys.stderr)
            with tempfile.TemporaryDirectory(prefix="academic-tikz-") as temp:
                temp = Path(temp)
                (temp / "figure.tex").write_text(tex, encoding="utf-8")
                try:
                    transcript = invoke(["xelatex", "-no-shell-escape", "-halt-on-error",
                            "-interaction=nonstopmode", "figure.tex"], cwd=temp)
                    require("Missing character:" not in transcript,
                            f"{owner.id}: missing glyph in TikZ output; install a suitable font")
                    invoke(["pdftocairo", "-svg", "figure.pdf", "figure.svg"], cwd=temp)
                except SiteError as exc:
                    log = temp / "figure.log"
                    raise SiteError(f"{owner.id}: TikZ compilation failed.\n"
                                    + (log.read_text(errors="replace")[-3500:] if log.exists() else str(exc))) from exc
                svg.write_bytes((temp / "figure.svg").read_bytes())
        self.figures[route + ".svg"] = svg.read_bytes()
        self.figures[route + ".tex"] = tex.encode()
        caption = dict(attrs[2]).get("caption", "LaTeX figure")
        markup = (f'<figure class="texfigure"><img src="{self.url(route + ".svg")}" alt="{esc(caption)}">'
                  f'<figcaption>{esc(caption)} · <a href="{self.url(route + ".tex")}" download>TeX</a>'
                  f' · <a href="{self.url(route + ".svg")}" download>SVG</a></figcaption></figure>')
        return {"t": "RawBlock", "c": ["html", markup]}

    def transform(self, node, owner, origin=None, stack=None):
        stack = stack or [owner.id]
        if isinstance(node, list):
            return [self.transform(child, owner, origin, stack) for child in node]
        if not isinstance(node, dict):
            return node
        t, c = node.get("t"), node.get("c")
        if t == "BlockQuote":
            replacement = callout(node)
            if replacement is not None:
                return self.transform(replacement, owner, origin, stack)
        image = None
        if t in ("Para", "Plain") and len(c) == 1 and c[0].get("t") == "Image":
            image = c[0]
        if t == "Figure" and c[2] and c[2][0].get("t") in ("Plain", "Para"):
            inlines = c[2][0]["c"]
            if len(inlines) == 1 and inlines[0].get("t") == "Image":
                image = inlines[0]
        if image and self.wiki(image):
            embedded = self.embed(image, owner, origin, stack)
            if embedded:
                return embedded
        if t in ("Link", "Image"):
            raw = c[2][0]
            if t == "Image" and self.wiki(node) and not Path(raw.split("#")[0]).suffix:
                raise SiteError(f"{owner.id}: put a note embed on its own paragraph")
            node = copy.deepcopy(node)
            node["c"][2] = [self.resolve(raw, owner, origin, self.wiki(node), t == "Image"), ""]
            node["c"][0][1] = [cls for cls in node["c"][0][1] if cls != "wikilink"]
            node["c"][1] = self.transform(node["c"][1], owner, origin, stack)
            return node
        if t == "CodeBlock":
            figure = self.diagram(node, owner)
            if figure:
                return figure
        return {k: self.transform(v, owner, origin, stack) for k, v in node.items()}

    def render_doc(self, doc, owner, origin=None):
        doc = self.transform(copy.deepcopy(doc), owner, origin)
        bibliography = owner.meta.get("bibliography")
        args = ["pandoc", "-f", "json", "-t", "html5", "--mathjax", "--wrap=none"]
        if bibliography:
            values = [bibliography] if isinstance(bibliography, str) else bibliography
            doc.setdefault("meta", {})["bibliography"] = {"t": "MetaList", "c": [
                {"t": "MetaString", "c": str(self.source_file(p, owner, origin))} for p in values]}
            args.append("--citeproc")
        return invoke(args, json.dumps(doc, ensure_ascii=False), cwd=self.root)

    def fragment(self, text, owner):
        return self.render_doc(self.parse(str(text)), owner, owner.source)

    def prepare_files(self, item):
        specs = item.meta.get("files", [])
        require(isinstance(specs, list), f"{item.id}: files must be a list")
        specs = copy.deepcopy(specs)
        if item.meta.get("pdf"):
            value = item.meta["pdf"]
            field = "url" if external_url(value) else "path"
            matching = next((s for s in specs if s.get(field) == value), None)
            if matching:
                specs.remove(matching)
                specs.insert(0, matching)
            else:
                role = "paper" if item.work else item.type if item.type in self.c.config["file_roles"] else "other"
                specs.insert(0, {field: value, "role": role, "label": "PDF"})
        seen = set()
        for spec in specs:
            require(isinstance(spec, dict) and bool(spec.get("path")) != bool(spec.get("url")),
                    f"{item.id}: each file requires exactly one of path/url")
            role = spec.get("role", "other")
            require(role in self.c.config.get("file_roles", {}), f"{item.id}: register file role {role!r} in site.yml")
            remote = spec.get("url")
            if remote:
                require(external_url(remote), f"{item.id}: file URL must use http(s)")
                filename, size, route, view = urlsplit(remote).path, None, remote, remote
                local = False
            else:
                path = self.source_file(spec["path"], item, item.source)
                filename, size = path.name, path.stat().st_size
                route = self.url(self.asset(path, item))
                view = self.url(self.supplement(path, item)) if path.suffix.lower() == ".md" else route
                local = True
            if route in seen:
                continue
            seen.add(route)
            declared_pdf = item.meta.get("pdf") in (spec.get("path"), spec.get("url")) if item.meta.get("pdf") else False
            item.files.append(dict(label=spec.get("label") or Path(filename).name or role,
                role=role, format="PDF" if declared_pdf else Path(filename).suffix.removeprefix(".").upper() or "LINK",
                size=size, href=route, view=view, local=local,
                license=spec.get("license", item.meta.get("license", ""))))
        if item.meta.get("view") == "file":
            require(bool(item.files), f"{item.id}: view: file requires pdf or at least one files entry")
        if item.meta.get("view") == "pdf":
            require(any(f["format"] == "PDF" for f in item.files),
                    f"{item.id}: view: pdf requires a PDF file (use pdf: path/to/file.pdf)")
        if item.package:
            for rel, path in package_files(item.package, item.meta.get("exclude", [])):
                if path.suffix == ".md":
                    meta, _ = split_frontmatter(path.read_text(encoding="utf-8-sig"), str(path))
                    if not self.c.drafts and meta.get("draft") or not self.c.demo and meta.get("example"):
                        continue
                self.asset(path, item)
        if boolean(item.meta, "download_bundle"):
            files = {}
            for route, path in self.asset_sources.items():
                prefix = f"assets/entries/{item.id}/"
                if route.startswith(prefix):
                    files[route[len(prefix):]] = path
            if not item.package:
                if item.source:
                    files[item.source.name] = item.source
                for spec in specs:
                    if spec.get("path"):
                        path = self.source_file(spec["path"], item, item.source)
                        name = Path(spec["path"]).as_posix()
                        safe_relative(name, f"{item.id}: ZIP member")
                        files[name] = path
            require(files, f"{item.id}: no local files available for a download bundle")
            self.bundle_files[item.id] = list(files.items())

    def prepare(self):
        for item in self.c.items.values():
            self.docs[item.id] = self.parse(item.body)
            self.index_targets(item, self.docs[item.id])
        for item in self.c.items.values():
            self.prepare_files(item)
        for item in self.c.items.values():
            item.body_html = self.render_doc(self.docs[item.id], item, item.source)
            if item.work:
                for key in ("abstract", "author_note"):
                    self.rendered[(item.id, key)] = self.fragment(item.meta.get(key, ""), item)
                for n, note in enumerate(item.meta.get("author_notes", [])):
                    self.rendered[(item.id, f"note-{n}")] = self.fragment(note["text"], item)
        done = set()
        while len(done) < len(self.extra_docs):
            for key, (route, title, doc) in list(self.extra_docs.items()):
                if key in done:
                    continue
                item = self.c.items[key[0]]
                self.preview_sources[route] = (item, title, self.render_doc(doc, item, key[1]))
                done.add(key)
        for tag, spec in self.c.tags.items():
            if spec.get("description"):
                owner = Item("tag-" + tag, spec["label"], "page", [], [],
                             {"_ignore_backlinks": True}, route="tags/" + tag + "/", page=True)
                self.rendered[("tag", tag)] = self.fragment(spec["description"], owner)

    def taglinks(self, item):
        return '<div class="taglinks">' + "".join(
            f'<a class="tag" href="{self.url("tags/" + tag + "/")}">{esc(self.c.tags[tag]["label"])}</a>'
            for tag in item.tags) + "</div>"

    def filelinks(self, item, compact=False):
        links = []
        for f in item.files:
            size = f' · {f["size"] / 1024:.1f} KB' if f["size"] is not None else ""
            download = ' download' if f["local"] else ' target="_blank" rel="noopener"'
            preview = (f'<a href="{esc(f["view"])}">Read</a> · ' if f["format"] in ("PDF", "MD", "SVG", "PNG", "JPG", "TXT", "HTML") else "")
            links.append(f'<li data-file-role="{esc(f["role"])}" data-file-format="{esc(f["format"])}">'
                f'<span>{esc(f["label"])}</span> <small>{esc(f["format"])}{size}</small>'
                f'<span class="file-actions">{preview}<a href="{esc(f["href"])}"{download}>Download</a></span>'
                + (f'<small class="file-license">{esc(f["license"])}</small>' if f["license"] else "") + "</li>")
        if item.id in self.bundle_files:
            links.append(f'<li><a class="bundle" href="{self.url("downloads/" + item.id + ".zip")}" download>Download all files · ZIP</a></li>')
        if not links:
            return ""
        markup = '<ul class="file-list">' + "".join(links) + "</ul>"
        if compact:
            opened = " open" if item.meta.get("files_expanded", False) else ""
            label = f"Files ({len(item.files)})" if item.files else "Download package"
            markup = f'<details class="downloads-disclosure"{opened}><summary>{label}</summary>{markup}</details>'
        return markup

    def backlinks(self, item, context="page"):
        mode = item.meta.get("backlinks", "page")
        if mode == "hidden" or mode not in (context, "both"):
            return ""
        incoming = sorted((self.c.items[i] for i in self.incoming[item.id]), key=lambda x: (x.date, x.id), reverse=True)
        if not incoming:
            return ""
        links = "<ul>" + "".join(
            f'<li><a href="{self.url(i.route)}">{esc(i.title)}</a></li>' for i in incoming) + "</ul>"
        if context == "list":
            return f'<details class="backrefs"><summary>Linked from ({len(incoming)})</summary>{links}</details>'
        return '<section class="backrefs"><h2>Linked from</h2>' + links + "</section>"

    def title_href(self, item):
        if item.meta.get("view") == "file":
            return item.files[0]["view"]
        if item.meta.get("view") == "list" and not item.work and not item.resource_record:
            return self.url(item.sections[0] + "/#" + item.id)
        return self.url(item.route)

    def pdf_reader(self, item):
        pdf = next(f for f in item.files if f["format"] == "PDF")
        section = "research" if item.work else item.sections[0] if item.sections else "resources"
        label = "Research" if section == "research" else self.c.collections.get(section, {}).get("title", section.title())
        download = " download" if pdf["local"] else ' target="_blank" rel="noopener"'
        authors = item.meta.get("authors", [])
        authors = ", ".join(authors) if isinstance(authors, list) else authors
        body = (f'<article class="pdf-reader"><a class="backlink" href="{self.url(section + "/")}">← {esc(label)}</a>'
                f'<h1>{esc(item.title)}</h1>')
        if item.meta.get("example"):
            body += '<p class="sample">Demonstration PDF — not an actual research work.</p>'
        if authors:
            body += f'<p class="authors">{esc(authors)}</p>'
        if item.meta.get("summary"):
            body += f'<p class="listing-description">{esc(item.meta["summary"])}</p>'
        body += (f'<div class="pdf-toolbar"><a href="{esc(pdf["href"])}">Open PDF</a>'
                 f'<a href="{esc(pdf["href"])}"{download}>Download PDF</a></div>'
                 f'<iframe class="pdf-frame" src="{esc(pdf["href"])}" title="{esc("PDF: " + item.title)}" loading="lazy"></iframe>'
                 f'<p class="pdf-fallback">If the PDF does not display, <a href="{esc(pdf["href"])}">open it directly</a>.</p>')
        if item.body_html:
            body += f'<div class="prose">{item.body_html}</div>'
        if len(item.files) > 1 or item.id in self.bundle_files:
            body += self.filelinks(item, compact=True)
        body += self.backlinks(item, "page") + "</article>"
        self.write_page(item.route, item.title, body, item.meta.get("lang"))

    def redirect_entry(self, item, href):
        # Preserve old Markdown permalinks without inserting an introduction page.
        self.write_page(item.route, item.title,
                        f'<p class="redirect-note"><a href="{esc(href)}">Open {esc(item.title)}</a></p>')
        route = item.route + "index.html"
        markup = self.generated_pages[route]
        markup = markup.replace("</head>", '<meta name="robots" content="noindex">'
                                f'<meta http-equiv="refresh" content="0; url={esc(href)}"></head>', 1)
        self.generated_pages[route] = markup

    def record(self, item):
        data = dict(id=item.id, type=item.type, tags=item.tags, sections=item.sections, date=item.date,
                    series=[str(item.meta[k]) for k in ("series", "course", "event") if item.meta.get(k)],
                    lang=item.meta.get("lang", self.c.config.get("lang", "en")),
                    materials=list(dict.fromkeys(f["role"] for f in item.files)),
                    formats=list(dict.fromkeys(f["format"] for f in item.files)),
                    files=[{"role": f["role"], "format": f["format"]} for f in item.files],
                    search=" ".join([item.title, str(item.meta.get("summary", "")),
                        str(item.meta.get("abstract", "")), *[self.c.tags[t]["label"] for t in item.tags],
                        *[str(item.meta.get(k, "")) for k in ("series", "chapter", "course", "event", "authors", "venue", "journal")]]))
        example = '<span class="sample">Demonstration · not an actual work</span>' if item.meta.get("example") else ""
        updated = f' · Updated {esc(item.meta["updated"])}' if item.meta.get("updated") else ""
        series_text = " · ".join(str(item.meta[k]) for k in ("series", "course", "event", "status") if item.meta.get(k))
        series_html = f'<p class="series-label">{esc(series_text)}</p>' if series_text else ""
        series_html = study_links(self, item) or series_html
        if item.work:
            authors = item.meta.get("authors", [])
            authors = ", ".join(authors) if isinstance(authors, list) else str(authors)
            publication = " · ".join(str(item.meta[k]) for k in ("venue", "journal", "volume", "issue", "pages") if item.meta.get(k))
            abstract = self.rendered.get((item.id, "abstract"), "")
            details = f'<details><summary>Abstract</summary><div class="prose compact">{abstract}</div></details>' if abstract else ""
            notes = self.rendered.get((item.id, "author_note"), "")
            for n, note in enumerate(item.meta.get("author_notes", [])):
                notes += f'<div class="dated-note"><time>{esc(note["date"])}</time>{self.rendered[(item.id, f"note-{n}")]}</div>'
            if notes:
                details += f'<details class="author-note"><summary>Author’s note</summary><div class="prose compact">{notes}</div></details>'
            doi = f'<a href="https://doi.org/{esc(item.meta["doi"])}">DOI</a>' if item.meta.get("doi") else ""
            external = item.meta.get("url")
            require(not external or external_url(external), f"{item.id}: url must use http(s)")
            external = f'<a href="{esc(external)}">Publication</a>' if external else ""
            level = {"undergraduate": "Undergraduate thesis", "masters": "Master’s thesis",
                     "doctoral": "Doctoral dissertation"}.get(item.meta.get("thesis_level"), item.meta.get("thesis_level", ""))
            content = (f'<h3><a href="{esc(self.title_href(item))}">{esc(item.title)}</a></h3>'
                f'<p class="authors">{esc(authors)}</p>'
                + (f'<p>{esc(publication)}</p>' if publication else "")
                + (f'<p>{esc(level)}</p>' if level else "")
                + f'<div class="paper-tools">{doi}{external}<a href="{self.url(item.route)}">Permalink</a></div>'
                + self.filelinks(item, compact=True) + self.taglinks(item) + details + self.backlinks(item, "list"))
        else:
            authors = item.meta.get("authors", [])
            authors = ", ".join(authors) if isinstance(authors, list) else authors
            content = (f'<h3><a href="{esc(self.title_href(item))}">{esc(item.title)}</a></h3>'
                       + (f'<p>{esc(item.meta["summary"])}</p>' if item.meta.get("summary") else "")
                       + self.taglinks(item) + self.filelinks(item, compact=True) + self.backlinks(item, "list"))
            if authors:
                content += f'<p class="authors">{esc(authors)}</p>'
        content = series_html + content
        date_html = f'<time>{esc(item.date)}</time> · ' if item.date else ""
        return (f'<article class="record" id="{esc(item.id)}" data-item="{esc(json.dumps(data, ensure_ascii=False))}">'
                f'<div class="record-meta">{date_html}{esc(self.c.types.get(item.type, item.type))}'
                f'{updated}{example}</div><div class="entry">{content}</div></article>')

    def filters(self, items, resources=False, global_scope=False, series_filter=False, date_filter=False):
        def select(key, title, options):
            return dict(key=key, title=title, options=list(dict(options).items()))
        tags = {t for i in items for t in i.tags}
        kinds = {i.type for i in items}
        fields = [select("type", "Work type", [(k, v) for k, v in self.c.types.items() if k in kinds]),
                  select("tag", "Topic", [(t, self.c.tags[t]["label"]) for t in sorted(tags, key=lambda x: self.c.tags[x]["label"])])]
        if date_filter:
            years = sorted({item.date[:4] for item in items if item.date}, reverse=True)
            year_options = [(year, year) for year in years]
            if any(not item.date for item in items):
                year_options.append(("undated", "Undated"))
            months = sorted({item.date[5:7] for item in items if len(item.date) >= 7})
            fields.append(dict(title="Date", fields=[select("year", "Year", year_options),
                select("month", "Month", [(month, calendar.month_name[int(month)]) for month in months])]))
        if global_scope:
            fields.append(select("section", "Collection", [("research", "Research"),
                *[(k, v["title"]) for k, v in self.c.collections.items()]]))
        if resources:
            roles = {f["role"] for i in items for f in i.files}
            formats = sorted({f["format"] for i in items for f in i.files})
            fields += [select("material", "Material", [(k, v) for k, v in self.c.config["file_roles"].items() if k in roles]),
                       select("format", "Format", [(f, f) for f in formats])]
        if resources or series_filter:
            series = sorted({str(i.meta[k]) for i in items for k in ("series", "course", "event") if i.meta.get(k)})
            fields += [select("series", "Course / series", [(s, s) for s in series])]
        langs = sorted({i.meta.get("lang", self.c.config.get("lang", "en")) for i in items})
        if len(langs) > 1:
            fields.append(select("lang", "Language", [(l, l) for l in langs]))
        self._filter_seq = getattr(self, "_filter_seq", 0) + 1
        return filter_markup(fields, {tag: self.c.tags[tag].get("group", "Other topics") for tag in tags},
                             self.url("tags/"), "filters-" + str(self._filter_seq))

    def listing(self, items, title, description="", resources=False, global_scope=False, yearly=False,
                series_filter=False, intro="", groups=None):
        header = f'<section class="archive" data-list><h1>{esc(title)}</h1><p class="listing-description">{esc(description)}</p>'
        header += intro + self.filters(items, resources, global_scope, series_filter, yearly or groups is not None)
        if groups is not None:
            body = "".join(f'<section class="record-group" id="{esc(anchor)}"><h2>{esc(label)}</h2>'
                           + "".join(self.record(item) for item in group) + '</section>' for label, anchor, group in groups)
        elif yearly:
            groups = defaultdict(list)
            for item in items:
                groups[item.date[:4] or "Undated"].append(item)
            body = "".join(f'<section class="record-group"><h2>{esc(year)}</h2>'
                           + "".join(self.record(i) for i in group) + "</section>" for year, group in groups.items())
        else:
            body = "".join(self.record(i) for i in items)
        return header + body + '<p data-empty' + (" hidden" if items else "") + '>No matching entries.</p></section>'

    def page(self, title, body, active="", lang=None, description=""):
        cfg = self.c.config
        body = add_article_toc(body, lang=lang or cfg.get("lang", "en"))
        nav = []
        configured_urls = set()
        for entry in cfg.get("navigation", []):
            if entry.get("file"):
                file = self.root / safe_relative(entry["file"])
                if not file.is_file():
                    continue
                href = self.url(self.asset(file, None))
            else:
                href = self.url(entry["url"])
                configured_urls.add(entry["url"].strip("/"))
            current = ' aria-current="page"' if href.split("#")[0] == self.url(active) else ""
            nav.append(f'<a href="{href}"{current}>{esc(entry["label"])}</a>')
        for item in sorted((i for i in self.c.items.values() if i.page and i.meta.get("menu") == "top"),
                           key=lambda x: (int(x.meta.get("order", 100)), x.id)):
            if item.route.strip("/") not in configured_urls:
                nav.append(f'<a href="{self.url(item.route)}">{esc(item.title)}</a>')
        notice = ('<aside class="preview-banner">LOCAL PREVIEW · includes drafts'
                  + (" and explicitly marked demonstrations" if self.c.demo else "") + "</aside>") if self.c.drafts else ""
        canonical = cfg.get("site_url", "").rstrip("/") + ("/" + active.lstrip("/")) if cfg.get("site_url") else ""
        robots = '<meta name="robots" content="noindex,nofollow">' if self.c.drafts else ""
        contact = f'<a href="mailto:{esc(cfg["email"])}">Email</a>' if cfg.get("email") else ""
        filter_version = hashlib.sha256((self.root / "theme/filter-panels.js").read_bytes()
                                        + (self.root / "theme/filter-panels.css").read_bytes()).hexdigest()[:12]
        toc_version = hashlib.sha256((self.root / "theme/article-toc.js").read_bytes()
                                     + (self.root / "theme/article-toc.css").read_bytes()).hexdigest()[:12]
        callout_version = hashlib.sha256((self.root / "theme/callouts.js").read_bytes()
                                         + (self.root / "theme/callouts.css").read_bytes()).hexdigest()[:12]
        return (f'<!doctype html><html lang="{esc(lang or cfg.get("lang", "en"))}"><head>'
            '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)} · {esc(cfg["name"])}</title><meta name="description" content="{esc(description or cfg.get("bio", ""))}">'
            f'<link rel="canonical" href="{esc(canonical)}">{robots}'
            f'<link rel="icon" href="{self.url("theme/mark.svg")}">'
            f'<link rel="stylesheet" href="{self.url("theme/style.css")}">'
            f'<link rel="stylesheet" href="{self.url("theme/academic.css")}">'
            f'<link rel="stylesheet" href="{self.url("theme/article-toc.css")}?v={toc_version}">'
            f'<script src="{self.url("theme/article-toc.js")}?v={toc_version}" defer></script>'
            f'<link rel="stylesheet" href="{self.url("theme/mathjax-svg.css")}">'
            f'<script src="{self.url("theme/mathjax-svg.js")}" defer></script>'
            f'<link rel="stylesheet" href="{self.url("theme/reading-layout.css")}">'
            f'<script src="{self.url("theme/reading-layout.js")}" defer></script>'
            f'<link rel="stylesheet" href="{self.url("theme/callouts.css")}?v={callout_version}">'
            f'<script src="{self.url("theme/callouts.js")}?v={callout_version}" defer></script>'
            f'<link rel="stylesheet" href="{self.url("theme/notebook.css")}">'
            f'<script src="{self.url("theme/academic.js")}" defer></script>'
            f'<link rel="stylesheet" href="{self.url("theme/filter-panels.css")}?v={filter_version}">'
            f'<script src="{self.url("theme/filter-panels.js")}?v={filter_version}" defer></script></head>'
            '<body id="top"><a class="skip" href="#main">Skip to content</a>'
            f'<header class="mast wrap"><a class="brand" href="{self.url("")}" aria-label="Home">{esc(cfg.get("initials", "CX"))}<i>.</i></a>'
            f'<nav aria-label="Main navigation">{"".join(nav)}</nav></header>{notice}'
            f'<main id="main" class="wrap">{body}</main>'
            f'<footer class="wrap"><span>{esc(cfg["name"])}</span>{contact}'
            '<a href="#top" class="top">Back to top ↑</a></footer></body></html>')

    def write_page(self, route, title, body, lang=None):
        if not route or route.endswith("/"):
            file = route + "index.html"
        else:
            file = route
        require(file not in self.generated_pages, f"Duplicate page route: {file}")
        self.generated_pages[file] = self.page(title, body, route, lang)

    def about_portrait(self):
        portrait = self.c.config.get("portrait") or {}
        require(isinstance(portrait, dict), "site.yml: portrait must contain file and optional alt")
        file = portrait.get("file") or ""
        require(isinstance(file, str), "site.yml: portrait.file must be a local image path or empty")
        if not file:
            return ('<figure class="about-portrait"><div class="portrait-frame portrait-placeholder"'
                    ' role="img" aria-label="Personal portrait placeholder"><span>Portrait</span></div></figure>')
        source = self.root / safe_relative(file, "portrait.file")
        require(source.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".svg"),
                "site.yml: portrait.file must be a supported image, such as JPG, PNG, or WebP")
        require(source.is_file(), f"site.yml: portrait.file does not exist: {file}")
        alt = portrait.get("alt") or "Portrait of " + self.c.config["name"]
        require(isinstance(alt, str), "site.yml: portrait.alt must be text")
        href = self.url(self.asset(source, None))
        return (f'<figure class="about-portrait"><div class="portrait-frame">'
                f'<img src="{href}" alt="{esc(alt)}" width="200" height="250"></div></figure>')

    def render_site(self):
        cfg = self.c.config
        home = next((i for i in self.c.items.values() if i.page and i.route == ""), None)
        gallery = (f'<div class="gallery"><figure class="plot"><img src="{self.url("images/choice.svg")}"'
                   ' alt="Utility maximization under a budget constraint">'
                   '<figcaption>Choice, information, and economic reasoning.</figcaption></figure></div>')
        links = "".join(f'<a href="{self.url(v["url"])}">{esc(v["label"])} →</a>' for v in cfg.get("home_links", []))
        hero = (f'<section class="hero"><div class="intro"><h1>{esc(cfg["name"])}</h1>'
                f'<div class="role">{esc(cfg.get("role", ""))}</div><p>{esc(cfg.get("bio", ""))}</p>'
                f'<div class="links">{links}</div></div>{gallery}</section>')
        if home:
            hero += '<div class="prose">' + home.body_html + "</div>"
        recent = self.c.selected("writings")[:5]
        if recent:
            hero += '<section class="recent"><h2>Recent writing</h2>' + "".join(self.record(i) for i in recent) + "</section>"
        self.write_page("", "Home", hero)
        interests = []
        for tag, info in self.c.tags.items():
            if info.get("interest"):
                interests.append(f'<section><h2><a href="{self.url("tags/" + tag + "/")}">{esc(info["label"])} →</a></h2>'
                                 + self.rendered.get(("tag", tag), "") + "</section>")
        research = '<section class="focus"><h1>Research</h1><div class="interests">' + "".join(interests) + "</div></section>"
        works = self.c.selected("research")
        research += '<section class="archive" data-list><h2>Research outputs</h2>' + self.filters(works, global_scope=False)
        order = list(dict.fromkeys([*cfg.get("research_order", []), *[i.type for i in works]]))
        for kind in order:
            group = [i for i in works if i.type == kind]
            if group:
                research += f'<section class="record-group"><h2>{esc(self.c.types.get(kind, kind))}</h2>' + "".join(self.record(i) for i in group) + "</section>"
        research += '<p data-empty' + (" hidden" if works else "") + '>No research entries published yet.</p></section>'
        self.write_page("research/", "Research", research)
        for name, info in self.c.collections.items():
            body = notebook_page(self) if name == "notebook" else self.listing(self.c.selected(name), info["title"],
                info.get("description", ""), resources=name == "resources", yearly=name == "writings")
            self.write_page(name + "/", info["title"], body)
        render_studies(self)
        for item in self.c.items.values():
            if not item.page and item.meta.get("view") == "pdf":
                self.pdf_reader(item)
                continue
            if item.work or item.page:
                continue
            if item.resource_record:
                continue
            if item.meta.get("view") in ("file", "list"):
                self.redirect_entry(item, self.title_href(item))
                continue
            badge = '<p class="sample">Demonstration content — replace or remove.</p>' if item.meta.get("example") else ""
            body = (f'<article class="paper"><a class="backlink" href="{self.url(item.sections[0] + "/") if item.sections else self.url("")}">← Back</a>'
                    f'<h1>{esc(item.title)}</h1>{badge}<div class="byline">{esc(item.date)} · {esc(self.c.types[item.type])}'
                    + (f' · Updated {esc(item.meta["updated"])}' if item.meta.get("updated") else "") + "</div>"
                    + self.taglinks(item) + study_links(self, item) + f'<div class="prose" lang="{esc(item.meta.get("lang", cfg.get("lang", "en")))}">'
                    + item.body_html + "</div>" + self.filelinks(item))
            authors = item.meta.get("authors", [])
            authors = ", ".join(authors) if isinstance(authors, list) else authors
            if authors:
                body += f'<p class="authors">Author(s): {esc(authors)}</p>'
            series = " · ".join(str(item.meta[k]) for k in ("series", "course", "event") if item.meta.get(k))
            if series:
                body += f'<p class="rights">{esc(series)}</p>'
            if item.meta.get("source"):
                body += f'<p class="rights">Source: {esc(item.meta["source"])}</p>'
            body += f'<p class="rights">Reuse terms: {esc(item.meta.get("license") or "License not specified")}</p>'
            body += self.backlinks(item) + "</article>"
            self.write_page(item.route, item.title, body, item.meta.get("lang"))
        for item in self.c.items.values():
            if not item.page or item.route == "":
                continue
            layout = item.meta.get("layout", "page")
            if layout in ("archive", "collection"):
                selected = self.c.selected(item.meta.get("source_collection"))
                body = self.listing(selected, item.title, item.meta.get("summary", ""), resources=True, global_scope=True, yearly=True)
                body = f'<div class="prose">{item.body_html}</div>' + body
            else:
                about = item.id == "about"
                article_class = "paper about-page" if about else "paper"
                portrait = self.about_portrait() if about else ""
                body = (f'<article class="{article_class}"><h1>{esc(item.title)}</h1>'
                        f'<div class="prose">{portrait}{item.body_html}</div>' + self.backlinks(item))
                cv = self.root / cfg.get("cv", "files/cv.pdf")
                if item.id == "about" and cv.is_file():
                    body += f'<p><a href="{self.url(self.asset(cv, None))}" download>Download CV · PDF</a></p>'
                body += "</article>"
            self.write_page(item.route, item.title, body, item.meta.get("lang"))
        active_tags = {tag for i in self.c.selected() for tag in i.tags}
        grouped = defaultdict(list)
        for tag, info in self.c.tags.items():
            if tag in active_tags or info.get("interest"):
                grouped[info.get("group", "Other topics")].append((tag, info))
            items = self.c.selected(tag=tag)
            intro = self.rendered.get(("tag", tag), "")
            body = self.listing(items, info["label"], resources=True, global_scope=True)
            if intro:
                body = '<div class="topic-intro prose">' + intro + "</div>" + body
            self.write_page("tags/" + tag + "/", info["label"], body)
        directory = '<section class="archive"><h1>Tags</h1>'
        for group, tags in sorted(grouped.items(), key=lambda row: topic_group_order(row[0])):
            directory += f'<section class="tag-group"><h2>{esc(group)}</h2><div class="tag-directory">'
            for tag, info in sorted(tags, key=lambda x: x[1]["label"]):
                directory += f'<a href="{self.url("tags/" + tag + "/")}"><span>{esc(info["label"])}</span><small>{len(self.c.selected(tag=tag))}</small></a>'
            directory += "</div></section>"
        self.write_page("tags/", "Tags", directory + "</section>")
        for route, (item, title, rendered) in self.preview_sources.items():
            body = f'<article class="paper"><a href="{self.url(item.route)}">← {esc(item.title)}</a><h1>{esc(title)}</h1><div class="prose">{rendered}</div></article>'
            self.write_page(route, title, body, item.meta.get("lang"))

    def save(self):
        self.out.mkdir(parents=True, exist_ok=True)
        (self.out / ".academic-site-output").write_text("generated\n")
        (self.out / ".nojekyll").touch()
        shutil.copytree(self.root / "theme", self.out / "theme", ignore=shutil.ignore_patterns("*.lua"))
        # The home illustration is a preserved theme asset.
        self.asset(self.root / "images/choice.svg", None)
        for route, source in self.asset_sources.items():
            target = self.out / route
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        for route, data in self.figures.items():
            target = self.out / route
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        for key, files in self.bundle_files.items():
            item = self.c.items[key]
            # Include assets discovered while resolving the Markdown body as well.
            members = dict(files)
            if not item.package:
                for route, path in self.item_assets[key].items():
                    if item.source and within(path, item.source.parent):
                        members[path.relative_to(item.source.parent).as_posix()] = path
            files = list(members.items())
            target = self.out / "downloads" / (key + ".zip")
            target.parent.mkdir(exist_ok=True)
            deterministic_zip(target, files)
        for route, markup in self.generated_pages.items():
            target = self.out / route
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(markup, encoding="utf-8")
        catalog = [{"id": i.id, "title": i.title, "url": self.c.href(i.route), "type": i.type,
                    "tags": i.tags, "sections": i.sections, "date": i.date} for i in self.c.selected()]
        (self.out / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
        base = self.c.config.get("site_url", "").rstrip("/")
        routes = [route.removesuffix("index.html") for route in self.generated_pages if route.endswith("index.html")]
        sitemap = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
            "<url><loc>" + esc(base + "/" + route) + "</loc></url>" for route in routes) + "</urlset>"
        (self.out / "sitemap.xml").write_text(sitemap, encoding="utf-8")
        (self.out / "robots.txt").write_text("User-agent: *\n" + ("Disallow: /\n" if self.c.drafts else "Allow: /\n"))

    def audit(self):
        audits = {}
        for source in self.out.rglob("*.html"):
            parser = LinkAudit()
            parser.feed(source.read_text(encoding="utf-8"))
            audits[source] = parser
        errors = []
        for source, parser in audits.items():
            for value in parser.links:
                parts = urlsplit(value)
                if parts.scheme or value.startswith("//"):
                    continue
                raw = unquote(parts.path)
                if raw.startswith("/"):
                    prefix = self.c.base_path
                    if prefix:
                        require(raw == prefix or raw.startswith(prefix + "/"), f"Wrong base path: {raw}")
                        raw = raw[len(prefix):]
                    target = self.out / raw.lstrip("/")
                elif raw:
                    target = source.parent / raw
                else:
                    target = source
                if target.is_dir():
                    target = target / "index.html"
                target = target.resolve()
                if not within(target, self.out) or not target.exists():
                    errors.append(f"{source.relative_to(self.out)}: missing {value}")
                elif parts.fragment and target in audits and unquote(parts.fragment) not in audits[target].ids:
                    errors.append(f"{source.relative_to(self.out)}: missing anchor {value}")
        require(not errors, "Generated link check failed:\n" + "\n".join(errors[:30]))

    def build(self):
        self.prepare()
        self.render_site()
        self.save()
        self.audit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--drafts", action="store_true")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--check", action="store_true", help="Full build and link check in a temporary folder")
    parser.add_argument("--inspect", action="store_true", help="Show planned contents without Pandoc")
    args = parser.parse_args()
    try:
        catalog = Catalog(args.root, drafts=args.drafts or args.demo, demo=args.demo)
        for warning in catalog.warnings:
            print("WARNING: " + warning, file=sys.stderr)
        if args.inspect:
            print(json.dumps([{"id": i.id, "title": i.title, "type": i.type, "sections": i.sections,
                "tags": i.tags, "url": catalog.href(i.route), "files": len(i.meta.get("files", []))}
                for i in catalog.selected()], ensure_ascii=False, indent=2))
            return
        target = (args.out or (catalog.root / ("preview" if catalog.drafts else "public"))).resolve()
        require(within(target, catalog.root) and target != catalog.root, "--out must be a generated subdirectory of the project")
        if target.exists() and not args.check:
            require((target / ".academic-site-output").is_file(),
                    f"Refusing to replace {target}: it is not marked as generated output")
        with tempfile.TemporaryDirectory(prefix=".build-", dir=catalog.root) as temp:
            stage = Path(temp) / "output"
            builder = Builder(catalog, stage)
            builder.build()
            if not args.check:
                if target.exists():
                    shutil.rmtree(target)
                shutil.move(str(stage), target)
            print(f"Validated {len(catalog.selected())} entries and {len(builder.generated_pages)} HTML pages."
                  + ("" if args.check else f" Output: {target}"))
    except (SiteError, OSError, ValueError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
