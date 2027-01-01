"""Create a static, accessible outline without changing article heading anchors."""
from __future__ import annotations

from dataclasses import dataclass, field
from html import escape
from html.parser import HTMLParser
from urllib.parse import quote


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}


@dataclass
class Element:
    tag: str
    attrs: dict
    start: int = 0
    end: int = 0
    parent: Element | None = None
    children: list = field(default_factory=list)

    @property
    def classes(self):
        return set((self.attrs.get("class") or "").split())

    def descendants(self):
        for child in self.children:
            if isinstance(child, Element):
                yield child
                yield from child.descendants()


class OutlineHTML(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.lines = [0]
        for index, character in enumerate(source):
            if character == "\n":
                self.lines.append(index + 1)
        self.root = Element("", {})
        self.stack = [self.root]
        self.feed(source)
        self.close()

    def source_offset(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        node = Element(tag, dict(attrs), self.source_offset(), parent=self.stack[-1])
        self.stack[-1].children.append(node)
        if tag in VOID:
            node.end = node.start + len(self.get_starttag_text())
        else:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            node = self.stack.pop()
            node.end = node.start + len(self.get_starttag_text())

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                end = self.source.find(">", self.source_offset()) + 1
                for node in self.stack[index:]:
                    node.end = end
                del self.stack[index:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def label_html(node):
    """Keep emphasis and original TeX, never clone IDs, links or active HTML."""
    if isinstance(node, str):
        return escape(node, quote=False)
    if node.tag in {"script", "style", "template"}:
        return ""
    if node.tag == "img":
        return escape(node.attrs.get("alt") or "", quote=False)
    if node.tag == "br":
        return " "
    content = "".join(label_html(child) for child in node.children)
    if node.tag not in {"em", "strong", "code", "span", "sub", "sup", "b", "i", "s"}:
        return content
    attrs = ' class="math inline"' if node.tag == "span" and "math" in node.classes else ""
    return f"<{node.tag}{attrs}>{content}</{node.tag}>"


def listed(node, prose):
    current = node
    while current is not prose:
        if (current.classes & {"unlisted", "no-toc"} or "hidden" in current.attrs
                or current.attrs.get("aria-hidden") == "true"
                or current.tag in {"nav", "aside", "script", "style", "template"}):
            return False
        current = current.parent
    return True


def outline(headings):
    roots, parents = [], []
    for heading in headings:
        entry = [heading, []]
        level = int(heading.tag[1])
        while parents and int(parents[-1][0].tag[1]) >= level:
            parents.pop()
        if parents:
            parents[-1][1].append(entry)
        else:
            roots.append(entry)
        parents.append(entry)

    def render(entries):
        parts = []
        for heading, children in entries:
            fragment = escape(quote(heading.attrs["id"], safe=""), quote=True)
            title = "".join(label_html(child) for child in heading.children)
            nested = render(children) if children else ""
            parts.append(f'<li><a href="#{fragment}">{title}</a>{nested}</li>')
        return "<ol>" + "".join(parts) + "</ol>"

    return render(roots)


def add_article_toc(body, lang="en"):
    """Outline H1/H2/H3 inside the prose, excluding the page's metadata title."""
    parser = OutlineHTML(body)
    elements = list(parser.root.descendants())
    if any("data-article-toc" in node.attrs for node in elements):
        return body
    for article in elements:
        if article.tag != "article" or "paper" not in article.classes or not article.end:
            continue
        prose = next((child for child in article.children
                      if isinstance(child, Element) and "prose" in child.classes), None)
        if prose is None:
            continue
        headings, seen = [], set()
        for node in prose.descendants():
            anchor = node.attrs.get("id")
            if (node.tag in {"h1", "h2", "h3"} and anchor and anchor not in seen
                    and listed(node, prose)
                    and "".join(label_html(child) for child in node.children).strip()):
                headings.append(node)
                seen.add(anchor)
        if len(headings) < 2:
            continue
        label = "本文目录" if str(lang).lower().startswith("zh") else "On this page"
        toc = ('<aside class="article-toc" data-article-toc><details>'
               f'<summary>{label}</summary><nav aria-label="{label}">'
               + outline(headings) + "</nav></details></aside>")
        return (body[:article.start] + '<div class="article-layout">'
                + body[article.start:prose.start] + toc + body[prose.start:article.end]
                + "</div>" + body[article.end:])
    return body
