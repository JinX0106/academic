"""Notebook overview and archive, built from existing entries and a small registry."""
from html import escape
from urllib.parse import unquote

from core import Item, NOTEBOOK_TYPES, date_text, external_url, read_yaml, require, split_frontmatter
from studies import study_cards


def text(value):
    return escape(str(value), quote=True)


def learning_plan(builder):
    path = builder.root / "data/notebook-plan.md"
    if not path.is_file():
        return ""
    meta, body = split_frontmatter(path.read_text(encoding="utf-8-sig"), str(path))
    title = meta.get("title", "Learning plan")
    period = meta.get("period", "")
    lang = meta.get("lang", "en")
    require(all(isinstance(value, str) for value in (title, period, lang)),
            "data/notebook-plan.md: title, period and lang must be text")
    updated = date_text(meta.get("updated", ""), "data/notebook-plan.md: updated")
    owner = Item("notebook-plan", title, "page", [], [], {"_ignore_backlinks": True},
                 source=path, route="notebook/", page=True)
    doc = builder.parse(body)
    anchors, counts = {}, [0, 0]

    def index(node):
        if isinstance(node, list):
            for child in node:
                index(child)
        elif isinstance(node, dict):
            kind, content = node.get("t"), node.get("c")
            if kind in ("Header", "Div", "Span"):
                attrs = content[1] if kind == "Header" else content[0]
                if attrs[0]:
                    original = attrs[0]
                    attrs[0] = "learning-plan-" + original
                    anchors[original] = attrs[0]
            if kind in ("Plain", "Para") and content and content[0].get("t") == "Str":
                flag = content[0].get("c")
                if flag in ("☐", "☒"):
                    counts[0] += 1
                    counts[1] += flag == "☒"
                    done = flag == "☒"
                    content[0] = {"t": "Span", "c": [["", ["plan-task-status", "is-complete" if done else "is-pending"],
                        [["role", "img"], ["aria-label", "Completed" if done else "Not completed"]]],
                        [{"t": "Str", "c": "✓" if done else "\u00a0"}]]}
            index(content)

    def local_links(node):
        if isinstance(node, list):
            for child in node:
                local_links(child)
        elif isinstance(node, dict):
            if node.get("t") == "Link":
                target = node["c"][2][0]
                anchor = unquote(target[1:]) if target.startswith("#") else ""
                if anchor in anchors:
                    node["c"][2][0] = "#" + anchors[anchor]
            local_links(node.get("c"))

    index(doc["blocks"])
    local_links(doc["blocks"])
    # Two-column subject groups on wide screens, one column on narrow screens.
    preface, groups, current = [], [], None
    for block in doc["blocks"]:
        if block.get("t") == "Header" and block["c"][0] == 2:
            block["c"][0] = 3
            current = {"t": "Div", "c": [["", ["plan-group"], []], [block]]}
            groups.append(current)
        elif current is not None:
            current["c"][1].append(block)
        else:
            preface.append(block)
    doc["blocks"] = preface + ([{"t": "Div", "c": [["", ["plan-groups"], []], groups]}] if groups else [])
    builder.index_targets(owner, doc)
    markup = builder.render_doc(doc, owner, path)
    detail = " · ".join(part for part in (text(period), "Updated " + text(updated) if updated else "") if part)
    progress = f'<span class="plan-count">{counts[1]} of {counts[0]} completed</span>' if counts[0] else ""
    return ('<section class="learning-plan"><div class="plan-heading">'
            f'<h2>{text(title)}</h2>{progress}</div>'
            + (f'<p class="plan-meta">{detail}</p>' if detail else "")
            + f'<div class="prose plan-prose" lang="{text(lang)}">{markup}</div></section>')


def notebook_page(builder):
    path = builder.root / "data/notebook.yml"
    data = read_yaml(path) if path.is_file() else {}
    require(isinstance(data, dict), "data/notebook.yml must be a mapping")
    require(not (set(data) - {"learning", "reading"}),
            "data/notebook.yml: supported groups are learning and reading")
    panels = []
    for key, label in (("learning", "Currently learning"), ("reading", "Currently reading")):
        rows = data.get(key, [])
        require(isinstance(rows, list), f"data/notebook.yml: {key} must be a list")
        content = []
        for number, row in enumerate(rows, 1):
            context = f"data/notebook.yml: {key}[{number}]"
            require(isinstance(row, dict), context + " must be a mapping")
            require(not (set(row) - {"title", "detail", "status", "progress", "entry", "url", "author", "kind"}),
                    context + ": unknown field")
            require(all(isinstance(value, str) for value in row.values()), context + ": all values must be text")
            require(row.get("title", "").strip(), context + ": title is required")
            require(not (row.get("entry") and row.get("url")), context + ": choose entry or url")
            title = text(row["title"])
            href = row.get("url", "")
            if row.get("entry"):
                item = builder.c.items.get(row["entry"])
                require(item is not None and not item.page, context + ": entry must name a published entry id")
                href = builder.title_href(item)
            elif href:
                require(external_url(href) or href.startswith("/") and not href.startswith("//"),
                        context + ": url must be http(s) or a site path beginning with /")
                if not external_url(href):
                    href = builder.url(href)
            if href:
                title = f'<a href="{text(href)}">{title}</a>'
            meta = " · ".join(text(row[field]) for field in ("kind", "author", "status") if row.get(field))
            details = "".join(f'<p class="notebook-detail">{text(row[field])}</p>'
                              for field in ("detail", "progress") if row.get(field))
            content.append(f'<li><h3>{title}</h3>'
                           + (f'<p class="notebook-meta">{meta}</p>' if meta else "") + details + "</li>")
        listing = '<ul class="notebook-current-list">' + "".join(content) + "</ul>" if content else (
            '<p class="notebook-empty">No current items listed.</p>')
        if rows:
            panels.append(f'<section><h2>{label}</h2>{listing}</section>')
    items = builder.c.selected("notebook")
    cards = []
    for kind, default_label in NOTEBOOK_TYPES.items():
        count = sum(item.type == kind for item in items)
        label = builder.c.types.get(kind, default_label)
        cards.append(f'<a href="{builder.url("notebook/")}?type={kind}#notebook-entries">'
                     f'<span>{text(label)}</span><small>{count} {"entry" if count == 1 else "entries"}</small></a>')
    overview = '<div class="notebook-overview">' + "".join(panels) + "</div>" if panels else ""
    intro = (learning_plan(builder) + overview + study_cards(builder)
             + '<nav class="notebook-kinds" aria-label="Browse notebook by writing type">'
             + "".join(cards) + '</nav><h2 id="notebook-entries" class="notebook-entries-heading">Notebook entries</h2>')
    config = builder.c.collections["notebook"]
    return builder.listing(items, config["title"], config.get("description", ""),
                           yearly=True, series_filter=True, intro=intro)
