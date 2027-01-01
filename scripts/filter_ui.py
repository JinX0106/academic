"""Editorial filter disclosures with native selects kept only as hidden state."""
from collections import defaultdict
from html import escape
import re


def esc(value):
    return escape(str(value), quote=True)


def topic_group_order(label):
    label = str(label)
    return (0 if re.match(r'^[A-Z]\s*[—–·.-]\s*', label) else 1, label.casefold())


def filter_markup(fields, topic_groups, topics_url, prefix):
    states, facets = [], []
    titles = {"type": "Type", "tag": "Topics", "series": "Series"}

    def choices(field, values, include_all=False):
        options = ([('', 'All')] if include_all else []) + list(values)
        return '<ul class="facet-options">' + ''.join(
            '<li><button type="button" class="facet-choice" data-filter-choice="' + esc(field['key'])
            + '" data-value="' + esc(value) + '" aria-pressed="' + ('false' if value else 'true') + '">'
            + esc(label) + '</button></li>' for value, label in options) + '</ul>'

    for number, field in enumerate(fields, 1):
        members = field.get('fields', [field])
        title = field.get('title') if 'fields' in field else titles.get(field['key'], field['title'])
        keys = ' '.join(member['key'] for member in members)
        for member in members:
            states.append('<select hidden tabindex="-1" aria-hidden="true" data-filter="' + esc(member['key']) + '">'
                          '<option value="">All</option>' + ''.join(
                              '<option value="' + esc(value) + '">' + esc(label) + '</option>'
                              for value, label in member['options']) + '</select>')
        panel_id = prefix + '-panel-' + str(number)
        contents = []
        grouped_topic = len(members) == 1 and members[0]['key'] == 'tag'
        if grouped_topic:
            member = members[0]
            contents.append('<div class="facet-all">' + choices(member, [], True) + '</div>')
            groups = defaultdict(list)
            for value, label in member['options']:
                groups[str(topic_groups.get(value, 'Other topics'))].append((value, label))
            columns = ''.join('<section class="facet-section"><h3>' + esc(group) + '</h3>'
                              + choices(member, groups[group]) + '</section>' for group in sorted(groups, key=topic_group_order))
        else:
            columns = ''.join('<section class="facet-section' + (' facet-flat' if len(members) == 1 else '') + '">'
                              + ('<h3>' + esc(member['title']) + '</h3>' if len(members) > 1 else '')
                              + choices(member, member['options'], True) + '</section>' for member in members)
        contents.append('<div class="facet-columns">' + columns + '</div>')
        if grouped_topic:
            contents.append('<p class="facet-footer"><a href="' + esc(topics_url) + '">Browse all topics →</a></p>')
        kind = ' facet-date' if len(members) > 1 else ''
        facets.append('<div class="filter-facet' + kind + '" data-facet-fields="' + esc(keys) + '">'
                      '<button type="button" class="facet-toggle" data-open-facet aria-expanded="false" aria-controls="' + panel_id + '"><span>' + esc(title)
                      + '</span><span class="facet-value" data-facet-value></span></button>'
                      '<div class="facet-panel" hidden id="' + panel_id + '" role="region" aria-label="Filter by ' + esc(title.lower()) + '">'
                      '<div class="facet-heading"><h2>' + esc('Browse by date' if len(members) > 1 else title) + '</h2>'
                      '<button type="button" data-close-facet aria-label="Close ' + esc(title.lower()) + ' filter">Close</button></div>'
                      + ''.join(contents) + '</div></div>')
    return ('<div class="tools enhanced editorial-filters"><div class="filter-search-row">'
            '<label class="search-label">Search<input type="search" data-search placeholder="Title, summary, topics, course…"></label>'
            '<button type="button" data-reset>Clear all</button></div>' + ''.join(states)
            + '<div class="filter-bar">' + ''.join(facets) + '</div></div>'
            '<p class="filter-status enhanced" aria-live="polite" data-status></p>')
