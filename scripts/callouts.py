"""Turn Obsidian callout blockquotes into accessible Pandoc block structures."""
from __future__ import annotations

import copy
import re


ALIASES = {
    "summary": "abstract", "tldr": "abstract", "hint": "tip", "important": "tip",
    "check": "success", "done": "success", "help": "question", "faq": "question",
    "caution": "warning", "attention": "warning", "fail": "failure", "missing": "failure",
    "error": "danger", "cite": "quote",
}
ICONS = {
    "note": "✎", "abstract": "≡", "info": "i", "todo": "□", "tip": "✦",
    "success": "✓", "question": "?", "warning": "!", "failure": "×",
    "danger": "!", "bug": "!", "example": "◇", "quote": "“",
}
MARKER = re.compile(r"^\[!([A-Za-z0-9_-]+)\]([+-]?)(.*)$")


def raw(text):
    return {"t": "RawBlock", "c": ["html", text]}


def div(classes, blocks, attributes=None):
    return {"t": "Div", "c": [["", classes, attributes or []], blocks]}


def callout(node):
    """Return a replacement for a callout, otherwise None; leave code untouched.

    Keep the title and body as Pandoc nodes so links, math, nested quotes,
    citations, embeds and figures still pass through the ordinary renderer.
    """
    if node.get("t") != "BlockQuote" or not node.get("c"):
        return None
    first = node["c"][0]
    if first.get("t") not in {"Para", "Plain"} or not first.get("c"):
        return None
    inlines = first["c"]
    if inlines[0].get("t") != "Str":
        return None
    marker = MARKER.fullmatch(inlines[0]["c"])
    if marker is None:
        return None
    identifier, folded, suffix = marker.groups()
    identifier = identifier.lower()
    kind = ALIASES.get(identifier, identifier)
    if kind not in ICONS:
        kind = "note"
    remaining = copy.deepcopy(inlines[1:])
    if suffix:
        remaining.insert(0, {"t": "Str", "c": suffix})
    split = next((i for i, inline in enumerate(remaining)
                  if inline.get("t") in {"SoftBreak", "LineBreak"}), len(remaining))
    title = remaining[:split]
    while title and title[0].get("t") == "Space":
        title.pop(0)
    while title and title[-1].get("t") == "Space":
        title.pop()
    if not title:
        title = [{"t": "Str", "c": identifier.replace("-", " ").replace("_", " ").title()}]
    body = copy.deepcopy(node["c"][1:])
    if split < len(remaining) - 1:
        body.insert(0, {"t": first["t"], "c": remaining[split + 1:]})
    icon = {"t": "Span", "c": [["", ["callout-icon"], [["aria-hidden", "true"]]],
                                 [{"t": "Str", "c": ICONS[kind]}]]}
    label = {"t": "Span", "c": [["", ["callout-label"], []], title]}
    # A Pandoc Div beginning with a Header moves that heading's id onto a
    # <section>. Keep the original id on the heading for outline/link parity.
    contents = [raw('<div class="callout-content">'), *body, raw('</div>')] if body else []
    title_block = {"t": "Plain", "c": [icon, label]}
    if folded:
        blocks = [raw('<details class="callout-disclosure"' + (' open' if folded == '+' else '') + '>'),
                  raw('<summary class="callout-title">'), title_block, raw('</summary>'),
                  *contents, raw('</details>')]
    else:
        blocks = [raw('<div class="callout-title">'), title_block, raw('</div>'), *contents]
    return div(["callout", "callout-" + kind], blocks,
               [["data-callout", identifier], ["data-callout-fold", folded]])
