"""Shared, Pandoc-free metadata and package rules for builder and publisher."""
from __future__ import annotations

import copy
import datetime as dt
import difflib
import fnmatch
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import yaml


class SiteError(Exception):
    pass


class UniqueLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise SiteError(f"Duplicate YAML key {key!r}, line {key_node.start_mark.line + 1}")
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)
ID = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
DEFAULT_EXCLUDES = [".*", "**/.*", "__pycache__", "**/__pycache__/**",
                    "private", "private/**", "**/private/**", "*.pyc", "**/*.pyc"]
COMMON = {"id", "title", "summary", "type", "sections", "tags", "date", "updated",
          "draft", "example", "lang", "translation_key", "files", "download_bundle",
          "series", "chapter", "course", "event", "authors", "source", "license", "exclude",
          "aliases", "bibliography", "pdf", "view", "backlinks", "files_expanded"}
WORK = COMMON | {"abstract", "author_note", "author_notes", "journal", "venue",
                 "doi", "volume", "issue", "pages", "year", "pdf", "url", "status",
                 "thesis_level"}
PAGE = COMMON | {"slug", "menu", "order", "layout", "source_collection"}
NOTEBOOK_TYPES = {"learning-log": "Learning logs", "reading-note": "Reading notes",
                  "book-review": "Book reviews", "paper-review": "Paper reviews"}
NOTEBOOK_BODIES = {
    "learning-log": "## Current focus\n\n## Progress\n\n## Difficulties and open questions\n\n## Next steps\n",
    "reading-note": "## Source and reading scope\n\n## Questions before reading\n\n## Key ideas and derivations\n\n## Open questions\n\n## Next steps\n",
    "book-review": "## Bibliographic details\n\n## Central argument\n\n## What changed my understanding\n\n## Assessment and reservations\n\n## Further reading\n",
    "paper-review": "## Paper and research question\n\n## Mechanism and approach\n\n## Key argument or proof\n\n## Assessment and open questions\n\n## Connections to my research\n",
}


def new_metadata(title, key="", kind="note", section=None, date="", bundle=False):
    """Complete, safe-to-edit metadata for a Markdown entry (not a registry row)."""
    section = section or ("notebook" if kind in NOTEBOOK_TYPES else "writings")
    return {
        "id": key, "title": title, "summary": "", "type": kind,
        "sections": [section, "writings"] if section == "notebook" else [section],
        "tags": [], "date": date, "updated": "",
        "lang": "en" if section == "notebook" else "zh", "translation_key": "", "draft": True, "example": False,
        "view": "article", "backlinks": "page", "files_expanded": False,
        "download_bundle": bool(bundle), "pdf": "", "files": [],
        "series": "", "chapter": "", "course": "", "event": "", "authors": [],
        "source": "", "license": "", "aliases": [], "bibliography": [], "exclude": [],
    }


def load_yaml(text, label="YAML"):
    try:
        return yaml.load(text, Loader=UniqueLoader) or {}
    except (yaml.YAMLError, TypeError) as exc:
        raise SiteError(f"{label}: {exc}") from exc


def read_yaml(path):
    return load_yaml(Path(path).read_text(encoding="utf-8-sig"), str(path))


def split_frontmatter(text, label="Markdown"):
    text = text.removeprefix("\ufeff")
    match = re.match(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", text, re.S)
    if not match:
        return {}, text
    meta = load_yaml(match.group(1), label)
    require(isinstance(meta, dict), f"{label}: YAML front matter must be a mapping")
    return meta, text[match.end():]


def write_markdown(path, meta, body):
    Path(path).write_text("---\n" + yaml.safe_dump(meta, allow_unicode=True, sort_keys=False)
                          + "---\n\n" + body.lstrip(), encoding="utf-8")


def require(condition, message):
    if not condition:
        raise SiteError(message)


def identifier(value, label):
    require(isinstance(value, str) and ID.fullmatch(value), f"{label}: use a stable ASCII id, e.g. my-first-note")
    return value


def string_list(value, label):
    require(isinstance(value, list) and all(isinstance(x, str) and x.strip() for x in value),
            f"{label}: use a YAML list, e.g. [decision-theory]")
    return list(dict.fromkeys(value))


def date_text(value, label):
    if value in (None, ""):
        return ""
    if isinstance(value, dt.datetime):
        raise SiteError(f"{label}: use YYYY-MM-DD, without a time")
    value = str(value)
    if re.fullmatch(r"\d{4}", value):
        return value
    try:
        require(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)), f"{label}: use YYYY-MM-DD")
        dt.date.fromisoformat(value)
    except ValueError as exc:
        raise SiteError(f"{label}: invalid calendar date {value!r}") from exc
    return value


def boolean(meta, key, default=False):
    value = meta.get(key, default)
    require(type(value) is bool, f"{key}: use true/false without quotation marks")
    return value


def safe_relative(value, label="path"):
    require(isinstance(value, str) and value and "\\" not in value
            and not value.startswith("/") and "\x00" not in value,
            f"{label}: use a relative path within the selected package")
    p = Path(value)
    require(not any(part in ("..", ".git", ".publisher", ".obsidian") for part in p.parts),
            f"{label}: path cannot escape a package or enter a private folder")
    return p


def within(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def external_url(value):
    parts = urlsplit(str(value))
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def excluded(rel, patterns=()):
    p = Path(rel)
    if any(part.startswith(".") or part == "private" or part == "__pycache__" for part in p.parts):
        return True
    return any(fnmatch.fnmatch(p.as_posix(), pattern) for pattern in [*DEFAULT_EXCLUDES, *patterns])


def package_files(root, patterns=()):
    root = Path(root)
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if excluded(rel, patterns):
            continue
        require(not p.is_symlink(), f"{p}: symbolic links are not supported in publication packages")
        if p.is_file():
            yield rel, p


def tag_slug(value):
    key = re.sub(r"[\s_-]+", "-", str(value).strip().lower())
    if re.fullmatch(r"[a-z0-9][a-z0-9-]*", key):
        return key
    return "t-" + hashlib.sha256(key.encode()).hexdigest()[:16]


@dataclass
class Item:
    id: str
    title: str
    type: str
    sections: list
    tags: list
    meta: dict
    body: str = ""
    source: Path | None = None
    package: Path | None = None
    route: str = ""
    work: bool = False
    page: bool = False
    body_html: str = ""
    files: list = field(default_factory=list)
    backlinks: set = field(default_factory=set)
    targets: dict = field(default_factory=dict)
    resource_record: bool = False

    @property
    def date(self):
        return self.meta.get("date", "")


class Catalog:
    def __init__(self, root, drafts=False, demo=False):
        self.root = Path(root).resolve()
        self.drafts, self.demo = drafts, demo
        self.config = read_yaml(self.root / "site.yml")
        self.collections = self.config.get("collections", {})
        self.types = self.config.get("types", {})
        require(isinstance(self.collections, dict) and isinstance(self.types, dict), "site.yml: collections/types must be mappings")
        require(self.config.get("name"), "site.yml: name is required")
        site_url = self.config.get("site_url", "")
        require(not site_url or external_url(site_url), "site.yml: site_url must be an https:// or http:// URL")
        self.base_path = urlsplit(site_url).path.rstrip("/")
        for name, info in self.collections.items():
            identifier(name, "collection")
            require(name not in {"research", "tags", "entries", "read", "assets", "downloads", "index"},
                    f"collection {name}: reserved route")
            directory = safe_relative(info["directory"], "collection.directory")
            require(directory.parts[0] == "content", "collection.directory must be under content/")
        # Feed another archive without duplicating source files or URLs.
        self.section_routes = {}
        def expand_section(name, trail=()):
            require(name not in trail, "site.yml: circular collection also_in: " + " -> ".join((*trail, name)))
            require(name in self.collections, f"site.yml: unknown also_in collection {name!r}")
            result = [name]
            for target in string_list(self.collections[name].get("also_in", []), f"collections.{name}.also_in"):
                result += expand_section(target, (*trail, name))
            return list(dict.fromkeys(result))
        for name in self.collections:
            self.section_routes[name] = expand_section(name)
        self.tags, self.aliases = {}, {}
        registry = read_yaml(self.root / "data/tags.yml").get("tags", {})
        for key, spec in registry.items():
            identifier(key, "tag id")
            require(isinstance(spec, dict), f"data/tags.yml: {key} must be a mapping")
            spec = dict(spec)
            spec.setdefault("label", key.replace("-", " ").title())
            spec.setdefault("group", "Other topics")
            self.tags[key] = spec
            for alias in [key, spec["label"], *spec.get("aliases", [])]:
                slug = tag_slug(alias)
                require(slug not in self.aliases or self.aliases[slug] == key, f"Tag alias collision: {alias}")
                self.aliases[slug] = key
        self.items, self.sources, self.all_ids = {}, {}, set()
        self.warnings = []
        for name, info in self.collections.items():
            directory = self.root / info["directory"]
            for source in sorted(directory.rglob("*.md")):
                if excluded(source.relative_to(directory)):
                    continue
                meta, body = split_frontmatter(source.read_text(encoding="utf-8-sig"), str(source))
                if not meta.get("id") or not meta.get("type"):
                    if source.parent == directory or source.name == "index.md":
                        raise SiteError(f"{source}: article requires id and type; use the supplied template")
                    continue  # supplemental README/transcript, not a separate index entry
                package = None if source.parent == directory else source.parent
                self.add(meta, body, source, package, [name])
        pages_dir = self.root / "content/pages"
        for source in sorted(pages_dir.glob("*.md")):
            meta, body = split_frontmatter(source.read_text(encoding="utf-8-sig"), str(source))
            meta.setdefault("id", source.stem)
            self.add(meta, body, source, None, [], page=True)
        works = read_yaml(self.root / "data/works.yml").get("works", [])
        require(isinstance(works, list), "data/works.yml: works must be a list")
        if demo and (self.root / "examples/works.yml").is_file():
            works = works + read_yaml(self.root / "examples/works.yml").get("works", [])
        for meta in works:
            self.add(meta, "", None, None, ["research"], work=True)
        resource_file = self.root / "data/resources.yml"
        resources = read_yaml(resource_file).get("resources", []) if resource_file.is_file() else []
        require(isinstance(resources, list), "data/resources.yml: resources must be a list")
        if demo and (self.root / "examples/resources.yml").is_file():
            resources = resources + read_yaml(self.root / "examples/resources.yml").get("resources", [])
        for meta in resources:
            self.add(meta, "", None, None, ["resources"], resource=True)
        self.ordered = sorted(self.items.values(), key=lambda x: (x.date, x.id), reverse=True)
        self.alias_items = {}
        for item in self.items.values():
            for alias in [item.id, *item.meta.get("aliases", [])]:
                key = str(alias).casefold()
                if key in self.alias_items and self.alias_items[key] != item.id:
                    raise SiteError(f"Ambiguous article alias: {alias}")
                self.alias_items[key] = item.id

    def canonical_tag(self, value):
        slug = tag_slug(value)
        slug = self.aliases.get(slug, slug)
        self.tags.setdefault(slug, {"label": str(value).replace("-", " ").title(), "group": "Other topics"})
        return slug

    def add(self, raw, body, source, package, defaults, work=False, page=False, resource=False):
        require(isinstance(raw, dict), "Each content record must be a mapping")
        meta = copy.deepcopy(raw)
        registry = "data/resources.yml" if resource else "data/works.yml"
        label = str(source or f"{registry} [{meta.get('id', '?')}]")
        allowed = PAGE if page else WORK if work else COMMON
        unknown = set(meta) - allowed
        if unknown:
            self.warnings.append(f"{label}: unknown field(s) {', '.join(sorted(unknown))}; check docs/YAML_FIELDS.md")
        key = identifier(meta.get("id"), label + ": id")
        require(key not in self.all_ids, f"{label}: duplicate id {key}")
        self.all_ids.add(key)
        title = meta.get("title")
        require(isinstance(title, str) and title.strip(), f"{label}: title is required")
        for boolkey in ["draft", "example", "download_bundle", "files_expanded"]:
            boolean(meta, boolkey)
        for datekey in ["date", "updated"]:
            meta[datekey] = date_text(meta.get(datekey, meta.get("year") if datekey == "date" else None), label + ": " + datekey)
        if not self.drafts and meta.get("draft", False) or not self.demo and meta.get("example", False):
            return
        kind = meta.get("type", "page")
        require(isinstance(kind, str), f"{label}: type must be one text value")
        if not page and kind not in self.types:
            suggestion = difflib.get_close_matches(str(kind), self.types, n=1)
            raise SiteError(f"{label}: unknown type {kind!r}; register it in site.yml."
                            + (f" Did you mean {suggestion[0]!r}?" if suggestion else ""))
        view = meta.setdefault("view", "list" if work else "file" if resource else "article")
        require(view in ("article", "file", "pdf", "list"), f"{label}: view must be article, file, pdf, or list")
        require(not (work or resource) or view != "article",
                f"{label}: data records use list/file/pdf; use Markdown for a full article")
        backlinks = meta.setdefault("backlinks", "page")
        require(backlinks in ("page", "list", "both", "hidden"),
                f"{label}: backlinks must be page, list, both, or hidden")
        if meta.get("pdf"):
            require(isinstance(meta["pdf"], str), f"{label}: pdf must be a path or URL")
            if not external_url(meta["pdf"]):
                safe_relative(meta["pdf"], f"{label}: pdf")
        sections = string_list(meta.get("sections", defaults), label + ": sections")
        require(not resource or "resources" in sections,
                f"{label}: a resources.yml record must include the resources section")
        require(view != "list" or bool(sections), f"{label}: list view needs a section for its anchor")
        for section in sections:
            require(section == "research" and work or section in self.collections,
                    f"{label}: unknown section {section!r}; add a collection to site.yml")
        sections = list(dict.fromkeys(target for section in sections
                        for target in self.section_routes.get(section, [section])))
        tags = [self.canonical_tag(t) for t in string_list(meta.get("tags", []), label + ": tags")]
        chapter = meta.get("chapter", "")
        require(chapter is None or isinstance(chapter, (str, int)) and not isinstance(chapter, bool),
                f"{label}: chapter must be text or a chapter number")
        meta["chapter"] = "" if chapter is None else str(chapter)
        for keyname in ["summary", "lang", "translation_key", "license", "series", "course", "event", "source"]:
            require(keyname not in meta or isinstance(meta[keyname], str), f"{label}: {keyname} must be text")
        for keyname in ["exclude", "aliases"]:
            if keyname in meta:
                string_list(meta[keyname], label + ": " + keyname)
        authors = meta.get("authors", [])
        require(isinstance(authors, str) or isinstance(authors, list) and all(isinstance(a, str) for a in authors),
                f"{label}: authors must be text or a list of names")
        files = meta.get("files", [])
        require(isinstance(files, list), f"{label}: files must be a list")
        for spec in files:
            require(isinstance(spec, dict), f"{label}: each files entry must be a mapping")
            require(bool(spec.get("path")) != bool(spec.get("url")),
                    f"{label}: each file needs exactly one of path or url")
            if spec.get("path"):
                safe_relative(spec["path"], f"{label}: files.path")
            if spec.get("url"):
                require(external_url(spec["url"]), f"{label}: files.url must be an http(s) URL")
            require(spec.get("role", "other") in self.config.get("file_roles", {}),
                    f"{label}: unknown file role; register it in site.yml")
            for filekey in ("label", "license"):
                require(filekey not in spec or isinstance(spec[filekey], str), f"{label}: files.{filekey} must be text")
        notes = meta.get("author_notes", [])
        require(isinstance(notes, list), f"{label}: author_notes must be a list")
        for note in notes:
            require(isinstance(note, dict) and isinstance(note.get("text"), str), f"{label}: author_notes requires text")
            note["date"] = date_text(note.get("date"), label + ": author_notes.date")
        if page:
            slug = meta.get("slug", key)
            identifier(slug, label + ": slug")
            require(slug not in {*self.collections, "research", "tags", "entries", "read", "assets", "downloads"},
                    f"{label}: page slug {slug!r} is reserved")
            route = "" if slug == "home" else slug + "/"
            require(meta.get("layout", "page") in ("page", "archive", "collection"), f"{label}: unknown layout")
        else:
            if work or resource:
                section = "research" if work else "resources"
                route = f"read/{key}/" if view == "pdf" else f"{section}/#{key}"
            else:
                route = f"entries/{key}/"
        if work and meta.get("doi"):
            doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", str(meta["doi"]), flags=re.I)
            require(bool(re.fullmatch(r"10\.\d{4,9}/\S+", doi)), f"{label}: invalid DOI")
            meta["doi"] = doi
        item = Item(key, title, kind, sections, list(dict.fromkeys(tags)), meta, body, source, package, route, work, page)
        item.resource_record = resource
        self.items[key] = item
        if source:
            self.sources[source.resolve()] = key

    def href(self, route):
        return self.base_path + "/" + route.lstrip("/")

    def selected(self, section=None, tag=None):
        return [i for i in self.ordered if not i.page and (not section or section in i.sections)
                and (not tag or tag in i.tags)]
