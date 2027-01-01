"""Optional book/course landing pages, using existing series and chapter metadata."""
from collections import defaultdict
from html import escape
import re

from core import identifier, read_yaml, require


def definitions(builder):
    if "notebook" not in builder.c.collections:
        return []
    path = builder.root / "data/notebook-studies.yml"
    data = read_yaml(path) if path.is_file() else {}
    require(isinstance(data, dict) and not (set(data) - {"studies"}),
            "data/notebook-studies.yml: use a studies list")
    rows = data.get("studies", [])
    require(isinstance(rows, list), "data/notebook-studies.yml: studies must be a list")
    ids, names, result = set(), set(), []
    for index, original in enumerate(rows, 1):
        label = f"data/notebook-studies.yml: studies[{index}]"
        require(isinstance(original, dict), label + " must be a mapping")
        require(not (set(original) - {"id", "title", "series", "author", "summary"}), label + ": unknown field")
        require(all(isinstance(value, str) for value in original.values()), label + ": all values must be text")
        row = dict(original)
        key = identifier(row.get("id"), label + ": id")
        require(row.get("title", "").strip(), label + ": title is required")
        row.setdefault("series", row["title"])
        require(row["series"].strip(), label + ": series cannot be empty")
        require(key not in ids and row["series"] not in names, label + ": duplicate id or series")
        ids.add(key); names.add(row["series"])
        row["route"] = "notebook/studies/" + key + "/"
        result.append(row)
    return result


def members(builder, spec):
    return [item for item in builder.c.selected() if not item.work and not item.resource_record
            and item.meta.get("series") == spec["series"]]


def study_links(builder, item):
    if item.work or item.page or item.resource_record:
        return ""
    for spec in definitions(builder):
        if item.meta.get("series") == spec["series"]:
            chapter = item.meta.get("chapter", "")
            return ('<p class="study-entry-link"><a href="' + builder.url(spec["route"]) + '">'
                    + escape(spec["title"]) + '</a>' + (" · " + escape(chapter) if chapter else "") + '</p>')
    return ""


def study_cards(builder):
    cards = []
    for spec in definitions(builder):
        count = len(members(builder, spec))
        cards.append('<a href="' + builder.url(spec["route"]) + '"><span>' + escape(spec["title"])
                     + '</span><small>' + str(count) + (' entry' if count == 1 else ' entries') + '</small></a>')
    return ('<section class="study-directory"><h2>Study notebooks</h2>'
            '<div class="study-cards">' + "".join(cards) + '</div></section>') if cards else ""


def render_studies(builder):
    for spec in definitions(builder):
        items = members(builder, spec)
        chapters = defaultdict(list)
        for item in items:
            chapters[item.meta.get("chapter", "")].append(item)
        # Chapter 2 precedes Chapter 10; unspecified chapters come first.
        def order(label):
            return [int(part) if part.isdigit() else part.casefold() for part in re.split(r"(\d+)", label)]
        labels = sorted(chapters, key=order)
        groups = [(label or "General notes", "study-chapter-" + str(index), chapters[label])
                  for index, label in enumerate(labels, 1)]
        navigation = '<nav class="study-chapters" aria-label="Chapters">' + "".join(
            '<a href="#' + anchor + '">' + escape(label) + '</a>' for label, anchor, _ in groups) + '</nav>' if groups else ""
        author = '<p class="study-author">' + escape(spec["author"]) + '</p>' if spec.get("author") else ""
        body = ('<p class="study-back"><a class="backlink" href="' + builder.url("notebook/") + '">← Notebook</a></p>'
                + builder.listing(items, spec["title"], spec.get("summary", ""),
                                  series_filter=False, intro=author + navigation, groups=groups))
        builder.write_page(spec["route"], spec["title"], body)
