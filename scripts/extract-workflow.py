#!/usr/bin/env python3
"""Extract the interactive workflow diagram from an Archify page.

The workflow pages ship the whole Archify viewer. We only want the diagram
surface, so this script pulls out:

  evidence/<out>.svg   the inline SVG, id-namespaced (so several diagrams
                       can live on one page without id collisions)
  evidence/<out>.json  node/edge metadata, source references, the
                       reader-rail info cards and repo pin

The portfolio inlines both (update-content.py) and adds its own pan/zoom,
node-detail and guided-tour behaviour (js/main.js).

Usage:
  python3 scripts/extract-workflow.py [path-to-workflow.html] [out-name] [id-prefix]

Defaults: the Agent-Harness workflow, out `agent-eval-workflow`, prefix `mgnflow`.
Example for Knowledge Graph QA:
  python3 scripts/extract-workflow.py /mnt/newvolume/PROJECTS/Knowledge-Graph-QA/archify-out/knowledge-graph-qa.workflow.html knowledge-graph-workflow mgnflowkg
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC = Path('/mnt/newvolume/PROJECTS/Agent-Harness/agent-eval-harness-workflow.html')
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
OUT_NAME = sys.argv[2] if len(sys.argv) > 2 else 'agent-eval-workflow'
PREFIX = sys.argv[3] if len(sys.argv) > 3 else 'mgnflow'
OUT_SVG = ROOT / f'evidence/{OUT_NAME}.svg'
OUT_JSON = ROOT / f'evidence/{OUT_NAME}.json'


def attr(attrs, name):
    m = re.search(re.escape(name) + r'="([^"]*)"', attrs)
    return html.unescape(m.group(1)) if m else ''


def strip_tags(text):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', text)).strip())


def main():
    if not SRC.exists():
        sys.exit(f'source not found: {SRC}')
    doc = SRC.read_text(errors='ignore')

    start, end = doc.find('<svg'), doc.find('</svg>', doc.find('<svg')) + 6
    if start < 0 or end < 6:
        sys.exit('no inline SVG found')
    svg = doc[start:end]

    # namespace every real id (not data-node-id etc.) and its references
    ids = re.findall(r'(?<![\w-])id="([^"]+)"', svg)
    for old in ids:
        svg = re.sub(r'(?<![\w-])id="' + re.escape(old) + r'"', f'id="{PREFIX}-{old}"', svg)
        svg = svg.replace(f'url(#{old})', f'url(#{PREFIX}-{old})')
        svg = svg.replace(f'href="#{old}"', f'href="#{PREFIX}-{old}"')

    def prefix_list(m):
        tokens = m.group(2).split()
        return m.group(1) + ' '.join(PREFIX + '-' + t for t in tokens) + '"'

    svg = re.sub(r'(aria-labelledby=")([^"]+)"', prefix_list, svg)
    # entry-animation timing hooks belong to the Archify viewer, not the diagram
    svg = re.sub(r'\sstyle="--step:\d+"', '', svg)

    # node metadata (labels/sublabels/context) lives on the node groups
    nodes = []
    for m in re.finditer(r'<g id="' + PREFIX + r'-node-([^"]+)"([^>]*)>', svg):
        nid, attrs = m.group(1), m.group(2)
        nodes.append({
            'id': nid,
            'label': attr(attrs, 'data-node-label'),
            'sublabel': attr(attrs, 'data-node-sublabel'),
            'context': attr(attrs, 'data-node-context'),
            'kind': attr(attrs, 'data-node-kind'),
        })

    edges = []
    for m in re.finditer(r'<path([^>]*data-edge-from="[^"]+"[^>]*)>', svg):
        attrs = m.group(1)
        edges.append({
            'id': attr(attrs, 'data-edge-id'),
            'from': attr(attrs, 'data-edge-from'),
            'to': attr(attrs, 'data-edge-to'),
            'label': attr(attrs, 'data-edge-label'),
        })

    ev_m = re.search(r'<script[^>]*id="archify-source-evidence-data"[^>]*>(.*?)</script>', doc, re.S)
    evidence = json.loads(ev_m.group(1)) if ev_m else {'repository': {}, 'nodes': {}}
    for n in nodes:
        refs = evidence['nodes'].get(n['id'], [])
        n['sources'] = [{
            'path': r.get('path'),
            'line': r.get('line'),
            'endLine': r.get('endLine'),
            'label': r.get('label'),
            'kind': r.get('kind'),
            'href': r.get('href'),
        } for r in refs]

    cards = []
    for cm in re.finditer(r'<div class="card">\s*<div class="card-header">.*?<h3>(.*?)</h3>.*?</div>\s*<ul>(.*?)</ul>', doc, re.S):
        cards.append({
            'title': strip_tags(cm.group(1)),
            'items': [strip_tags(li) for li in re.findall(r'<li>(.*?)</li>', cm.group(2), re.S)],
        })

    data = {
        'repo': evidence.get('repository', {}),
        'nodes': nodes,
        'edges': edges,
        'cards': cards,
    }
    OUT_SVG.write_text(svg)
    OUT_JSON.write_text(json.dumps(data, indent=1))
    print(f'wrote {OUT_SVG.relative_to(ROOT)} ({len(svg)} bytes)')
    print(f'wrote {OUT_JSON.relative_to(ROOT)} ({len(nodes)} nodes, {len(edges)} edges, {len(cards)} cards)')


if __name__ == '__main__':
    main()
