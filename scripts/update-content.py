#!/usr/bin/env python3
"""Apply Saket Gupta's content to the recreated site (index.html in place).

Run once after the site was built from the origin capture. Replaces copy,
images, links and placeholders by section; asserts each replacement landed.
Missing real assets (photo, CV PDF, hobby photos, project/demo URLs) are
filled with clearly-marked placeholders for Saket to replace later:
  assets/portrait.svg          -> real portrait photo
  assets/Saket_Gupta_Ai.pdf    -> real résumé (linked from View Resume)
  assets/hobbies/*.svg         -> real hobby photos
  project/code/demo links      -> real repo/demo URLs (currently GitHub profile)
"""
import html as H
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IDX = ROOT / "index.html"
WARN = []


def esc(t):
    return H.escape(t, quote=False)


def split_span(text):
    words = text.split(' ')
    parts = []
    for wi, w in enumerate(words):
        chars = ''.join(f'<span class="mgn-c"><span class="mgn-ci">{esc(ch)}</span></span>' for ch in w)
        parts.append(f'<span class="mgn-w" aria-hidden="true">{chars}</span>')
        if wi < len(words) - 1:
            parts.append(' ')
    return f'<span class="mgn-split" aria-label="{H.escape(text, quote=True)}" role="text">{"".join(parts)}</span>'


UNDER_SVG = ('<svg class="mgn-mark" aria-hidden="true" viewBox="0 0 2 14" '
             'style="left:-1px;top:-7px;width:2px;height:14px">'
             '<path class="mgn-draw" pathLength="1" d="M2 11C2 11 2 11 2 11"></path></svg>')
OVAL_SVG = ('<svg class="mgn-mark" aria-hidden="true" viewBox="0 0 18 8" '
            'style="left:-9px;top:-4px;width:18px;height:8px">'
            '<path class="mgn-draw" pathLength="1" d="M6 0C6 0 6 0 6 0"></path></svg>')


def marked(segments):
    """segments: list of (text, kind|None) -> paragraph inner HTML with pencil marks."""
    out = []
    for text, kind in segments:
        if kind == 'under':
            out.append(f'<span class="mgn-mk">{esc(text)}{UNDER_SVG}</span>')
        elif kind == 'oval':
            out.append(f'<span class="mgn-mk">{esc(text)}{OVAL_SVG}</span>')
        else:
            out.append(esc(text))
    return ''.join(out)


def sub(seg, old, new, label, count=1):
    n = seg.count(old)
    if n == 0:
        WARN.append(f'MISSING [{label}]: {old[:70]!r}')
        return seg
    if count != -1 and n < count:
        WARN.append(f'COUNT {n}<{count} [{label}]: {old[:70]!r}')
    return seg.replace(old, new) if count == -1 else seg.replace(old, new, count)


def sub_re(seg, pat, repl, label, flags=0):
    new, n = re.subn(pat, repl, seg, count=1, flags=flags)
    if n == 0:
        WARN.append(f'RE-MISSING [{label}]: {pat[:70]}')
    return new


def replace_split(seg, old_label, new_text, label):
    pat = r'<span class="mgn-split" aria-label="' + re.escape(old_label) + r'" role="text">.*?</span></h2>'
    return sub_re(seg, pat, lambda m: split_span(new_text) + '</h2>', label, flags=re.S)


def smooth_path(pts):
    def la(n):
        return str(round(10 * n) / 10)
    t = 'M' + la(pts[0][0]) + ' ' + la(pts[0][1])
    for i in range(len(pts) - 1):
        r = pts[i - 1] if i > 0 else pts[i]
        a, b, s = pts[i], pts[i + 1], pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
        o = [a[0] + (b[0] - r[0]) / 6, a[1] + (b[1] - r[1]) / 6]
        l = [b[0] - (s[0] - a[0]) / 6, b[1] - (s[1] - a[1]) / 6]
        t += 'C' + la(o[0]) + ' ' + la(o[1]) + ' ' + la(l[0]) + ' ' + la(l[1]) + ' ' + la(b[0]) + ' ' + la(b[1])
    return t


def lang_bar(frac, seed):
    import math, random
    rnd = random.Random(seed)
    pts = []
    for i in range(15):
        x = 2 + (196 * frac) * i / 14
        y = 8.5 + math.sin(i * 1.3 + seed) * 1.2 + (rnd.random() - 0.5)
        pts.append([x, y])
    return smooth_path(pts)


# ---------------------------------------------------------------- placeholders
def write_placeholders():
    a = ROOT / 'assets'
    portrait = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 750">
<rect width="600" height="750" fill="#ecebe7"/>
<rect x="26" y="26" width="548" height="698" fill="none" stroke="#7d84ef" stroke-width="3" stroke-dasharray="10 8"/>
<circle cx="300" cy="320" r="150" fill="none" stroke="#242426" stroke-width="3"/>
<text x="300" y="368" text-anchor="middle" font-family="Georgia,serif" font-size="150" fill="#242426">SG</text>
<text x="300" y="560" text-anchor="middle" font-family="cursive" font-size="34" fill="#7d84ef">your photo here</text>
<text x="300" y="610" text-anchor="middle" font-family="Georgia,serif" font-size="20" fill="#55534e">Saket Gupta</text>
</svg>'''
    (a / 'portrait.svg').write_text(portrait)

    def hobby(name, c1, c2, word, sub):
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 450 975">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>
<rect width="450" height="975" fill="url(#g)"/>
<rect x="22" y="22" width="406" height="931" fill="none" stroke="#ffffff" stroke-opacity=".45" stroke-width="3" stroke-dasharray="10 8"/>
<text x="225" y="500" text-anchor="middle" font-family="Georgia,serif" font-size="72" fill="#ffffff">{word}</text>
<text x="225" y="560" text-anchor="middle" font-family="cursive" font-size="30" fill="#ffffff" opacity=".85">{sub}</text>
<text x="225" y="900" text-anchor="middle" font-family="Georgia,serif" font-size="18" fill="#ffffff" opacity=".7">photo placeholder — replace this file</text>
</svg>'''
        (a / 'hobbies' / f'{name}.svg').write_text(svg)

    hobby('cricket', '#2e5d33', '#101c12', 'Cricket', 'your photo here')
    hobby('exploring', '#b07a3a', '#3a2410', 'Exploring', 'your photo here')
    hobby('editing', '#5b4a8a', '#17102b', 'Editing', 'your photo here')
    hobby('building', '#33506b', '#0e1622', 'Building', 'your photo here')
    hobby('music', '#3d3d40', '#101012', 'Music', 'your photo here')

    # (real résumé lives at assets/Saket_Gupta_Ai.pdf — the Education
    #  section's View Resume button links there; no placeholder needed)


# ---------------------------------------------------------------- main update
def main():
    write_placeholders()
    doc = IDX.read_text(encoding='utf-8')

    # global identity swaps (before section work)
    doc = doc.replace('Prabhal Machahary', 'Saket Gupta')
    doc = doc.replace('prabhal.machahary@outlook.com', 'saketgupta2707@gmail.com')
    doc = doc.replace('assets/prabhal-machahary-cv.pdf', 'assets/Saket_Gupta_Ai.pdf')
    doc = doc.replace('https://www.linkedin.com/in/prabhal-machahary-2b41a6347/', 'https://www.linkedin.com/in/saket0x07')
    doc = doc.replace('https://github.com/prabhal-machahary/RepurposeAgent', 'https://github.com/saket0x07')
    doc = doc.replace('https://github.com/prabhal-machahary/clinical-simplification-mistral', 'https://github.com/saket0x07')
    doc = doc.replace('https://github.com/prabhal-machahary/hybrid-rag', 'https://github.com/saket0x07')
    doc = doc.replace('https://huggingface.co/prabhal/mistral-clinical-simplifier', 'https://github.com/saket0x07')
    doc = doc.replace('https://github.com/prabhal-machahary', 'https://github.com/saket0x07')
    doc = doc.replace('https://www.prabhalmachahary.in/prabhal-machahary-cv.pdf', 'https://github.com/saket0x07')
    doc = doc.replace('https://biomedicalrag.streamlit.app/', 'https://github.com/saket0x07')
    doc = doc.replace('https://repurposeagent.streamlit.app/', 'https://github.com/saket0x07')
    doc = sub(doc, 'content="Applied AI Engineer from Northeast India with a life sciences background. RAG, fine-tuned LLMs and agentic workflows, evaluated and deployed."',
              'content="Applied AI Engineer building agentic AI and LLM systems — RAG, GraphRAG, agent evaluation and observability, built to be trusted in production."', 'meta-desc')

    # menu project labels (plain text in index items; headings are split spans handled per-sheet)
    doc = doc.replace('>Clinical Simplifier<', '>Agent Harness<')
    doc = doc.replace('>Hybrid RAG<', '>Knowledge Graph QA<')
    doc = doc.replace('>Repurpose Agent<', '>Echo Reach<')
    # section data-labels drive the top-bar hand label while scrolling
    doc = doc.replace('data-label="clinical simplifier"', 'data-label="agent harness"')
    doc = doc.replace('data-label="hybrid rag"', 'data-label="knowledge graph qa"')
    doc = doc.replace('data-label="repurpose agent"', 'data-label="echo reach"')

    # split into prefix + sheet segments
    starts = [m.start() for m in re.finditer(r'<section[^>]*data-sheet="', doc)]
    prefix, segs = doc[:starts[0]], []
    bounds = starts + [len(doc)]
    for i in range(len(starts)):
        m = re.search(r'data-sheet="([^"]+)"', doc[bounds[i]:bounds[i] + 200])
        segs.append([m.group(1), doc[bounds[i]:bounds[i + 1]]])
    seg = {name: s for name, s in segs}
    order = [name for name, _ in segs]

    # ---- menu (prefix): project labels updated globally above.
    # CloudFlow AI sheet was removed 2026-12-08 (menu back to 11 items).

    # ---------------- cover ----------------
    s = seg['cover']
    s = sub(s, 'aria-label="Portfolio — Saket Gupta, Applied AI Engineer"', 'aria-label="Portfolio — Saket Gupta, Applied AI Engineer"', 'cover-aria')  # already global-swapped
    s = sub(s, 'Northeast India', 'Ahmedabad, India', 'cover-location')
    seg['cover'] = s

    # ---------------- hello ----------------
    s = seg['hello']
    # hello portrait: the user's Spider-Man photo (assets/spidey.jpg)
    s = sub_re(s, r'<div class="mgn-portrait-img"><img src="assets/prabhal\.jpg"[^>]*/></div>',
               '<div class="mgn-portrait-img">'
               '<img src="assets/spidey.jpg" alt="Saket Gupta in a Spider-Man hoodie" loading="lazy" decoding="async" draggable="false"/></div>',
               'hello-photo-src')
    for old, new in [('>curious<', '>curious<'), ('>research-driven<', '>evaluation-driven<'),
                     ('>sociable<', '>detail-minded<'), ('>team work<', '>team player<')]:
        s = sub(s, old, new, f'trait-{new}')
    bio = marked([
        ("I'm an Applied AI Engineer who cares less about making an LLM demo work and more about knowing ", None),
        ('why it works', 'under'),
        (' and ', None),
        ("when it won't", 'oval'),
        (". Over the past year I've built RAG and GraphRAG systems, agent evaluation tooling, and multi-step AI pipelines. "
         "I also build the full-stack layers around them, using FastAPI, React, Next.js, RabbitMQ and Docker. "
         "My focus is making AI reliable with schema validation, tracing, evaluation and observability, so failures show up early instead of in production.", None),
    ])
    s = sub_re(s, r'(<p class="mgn-p" data-ink="true">).*?(</p>)', lambda m: m.group(1) + bio + m.group(2), 'hello-bio', flags=re.S)
    seg['hello'] = s

    # ---------------- education ----------------
    s = seg['education']
    s = sub(s, 'I have a background in life sciences and a year of experience working in Applied AI. Now looking for new opportunities.',
            "I graduated in Computer Engineering in 2026 and I'm looking for an AI engineering role with real problems and real users.", 'edu-intro')
    s = sub(s, '>M.Sc. Bioinformatics<', '>B.E. Computer Engineering<', 'edu-t1')
    s = sub(s, 'Savitribai Phule Pune University, Pune · 2022 — 24',
            'Government Engineering College, Modasa · Sept 2023 — June 2026 · CGPA 7.98 / 10', 'edu-s1')
    s = sub(s, '>B.Sc. Biochemistry<', '>Diploma in Computer Engineering<', 'edu-t2')
    s = sub(s, 'Assam Down Town University, Guwahati · 2018 — 21',
            'Government Polytechnic, Ahmedabad · July 2020 — June 2023 · CGPA 9.3 / 10', 'edu-s2')
    certs = ('<p class="mgn-p mgn-muted" style="margin-top:20px"><b>Certifications</b> — Microsoft Data &amp; AI Skills Program '
             '(CloudThat, 2025) · Introduction to AI (Infosys Springboard, 2025) · Python Programming &amp; Prompt Engineering (Udemy, 2024)</p>')
    s = sub(s, '</ul></div><div><div class="mgn-qr-wrap"', '</ul>' + certs + '</div><div><div class="mgn-qr-wrap"', 'edu-certs')
    # QR: static user-supplied QR image (assets/Scan Me.png) in the qrbox
    s = sub_re(s, r'<svg viewBox="-2 -2 37 37".*?</svg>', '<div id="qrbox" aria-hidden="true"><img src="assets/Scan%20Me.png" alt="QR code to view my résumé" loading="lazy" decoding="async" draggable="false" style="width:100%;height:auto;display:block"/></div>', 'qr-svg', flags=re.S)
    s = sub(s, 'aria-label="QR code for my CV: https://github.com/saket0x07"', 'aria-label="QR code to view my résumé"', 'qr-aria')
    # languages: rename rows + regenerate bar paths, drop Japanese row
    rows = [('Bodo', 'native', 'Bodo: 100%', 0.90, 'English', 'professional', 'English: 90%'),
            ('Assamese', 'native', 'Assamese: 100%', 0.85, 'Hindi', 'professional', 'Hindi: 85%'),
            ('Hindi', 'B2', 'Hindi: 72%', 0.60, 'Gujarati', 'conversational', 'Gujarati: 60%')]
    for old_name, old_lvl, old_aria, frac, new_name, new_lvl, new_aria in rows:
        s = sub(s, f'<b>{old_name}</b><span class="mgn-muted">{old_lvl}</span>', f'<b>{new_name}</b><span class="mgn-muted">{new_lvl}</span>', f'lang-{new_name}')
        s = sub(s, f'aria-label="{old_aria}"', f'aria-label="{new_aria}"', f'lang-aria-{new_name}')
        # regenerate this second path (pen stroke) d: find svg with new aria, replace its 2nd path d
        def _lang_repl(m, frac=frac, seed=len(new_name)):
            open_tag, first_path, second_path = m.group(1), m.group(2), m.group(3)
            new_d = lang_bar(frac, seed)
            second_path = re.sub(r'd="[^"]+"', f'd="{new_d}"', second_path, count=1)
            return open_tag + first_path + second_path
        pat = r'(<svg viewBox="0 0 200 16" preserveAspectRatio="none" aria-label="' + re.escape(new_aria) + r'"[^>]*>)(<path d="M2 9H198"[^>]*></path>)(<path class="mgn-draw"[^>]*></path>)'
        s2 = sub_re(s, pat, _lang_repl, f'lang-path-{new_name}')
        s = s2
    s = sub_re(s, r'<div class="mgn-lang"><b>Japanese</b>.*?</div>', '', 'lang-drop-japanese', flags=re.S)
    s = sub_re(s, r'<div class="mgn-lang"><b>English</b><span class="mgn-muted">C1</span>.*?</div>', '', 'lang-drop-english-c1', flags=re.S)
    seg['education'] = s

    # ---------------- experience ----------------
    s = seg['experience']
    s = sub(s, '>genes → reports → AI<', ">why it works · when it won't<", 'exp-note')
    # job 1 title (plain h3 or split-span heading)
    if re.search(r'(<h3[^>]*>)Applied AI Engineer(</h3>)', s):
        s = sub_re(s, r'(<h3[^>]*>)Applied AI Engineer(</h3>)', r'\g<1>Machine Learning Intern\g<2>', 'job1-title-re')
    else:
        s = replace_split(s, 'Applied AI Engineer', 'Machine Learning Intern', 'job1-title-split')
    s = sub(s, 'Spotmies LLP', 'F(x) Data Labs (Fxis.ai) · Remote', 'job1-co', count=1)
    s = sub(s, 'Oct 2025 – Oct 2026', 'May 2026 – Oct 2026', 'job1-date')
    bullets1 = [
        marked([('Built an ', None), ('agent evaluation harness', 'under'), (' that captures ', None), ('execution traces', 'oval'), (', tool calls, latency and performance metrics.', None)]),
        marked([('Cut manual evaluation effort by ~60% and sped up experiment cycles ', None), ('2–3×', 'under'), ('.', None)]),
        marked([('Added Pydantic schema validation and end-to-end tracing, so malformed outputs are ', None), ('caught early', 'oval'), (' and manual triage drops.', None)]),
        marked([('Designed ', None), ('prompt pipelines', 'under'), (' using chain-of-thought, few-shot and RAG patterns.', None)]),
    ]
    # job2
    if re.search(r'(<h3[^>]*>)AI Research Intern(</h3>)', s):
        s = sub_re(s, r'(<h3[^>]*>)AI Research Intern(</h3>)', r'\g<1>AI Prompt Architect Intern\g<2>', 'job2-title-re')
    else:
        s = replace_split(s, 'AI Research Intern', 'AI Prompt Architect Intern', 'job2-title-split')
    # second Spotmies occurrence is job2 company
    s = sub(s, 'Spotmies LLP', 'Bytwise LLC (Buildur AI) · Ahmedabad', 'job2-co', count=1)
    s = sub(s, 'Aug 2025 – Oct 2025', 'Oct 2025 – Apr 2026', 'job2-date')
    bullets2 = [
        marked([('Built ', None), ('end-to-end pipelines', 'under'), (' covering ingestion, normalisation, scoring, filtering, ranking and structured output, including scheduled nightly runs.', None)]),
        marked([('Reduced manual intervention by ', None), ('over 90%', 'oval'), ('.', None)]),
        marked([('Designed ', None), ('structured prompt architectures', 'under'), (' that cut hallucination and redo cycles by 30%.', None)]),
        marked([('Moved workloads to local Ollama models with strict Pydantic schemas, cutting cloud API costs by 90% with ', None), ('zero production pipeline failures', 'oval'), ('.', None)]),
    ]
    # replace bullet contents per job-list ul (outer li.mgn-job wraps each ul)
    def replace_ul_bullets(seg_, bullets, label, occurrence=0):
        ms = list(re.finditer(r'<ul class="mgn-job-list"[^>]*>(.*?)</ul>', seg_, flags=re.S))
        if len(ms) <= occurrence:
            WARN.append(f'{label}: job-list ul #{occurrence} not found ({len(ms)} total)')
            return seg_
        m = ms[occurrence]
        inner = m.group(1)
        lis = list(re.finditer(r'(<li[^>]*>)(.*?)(</li>)', inner, flags=re.S))
        if len(lis) != len(bullets):
            WARN.append(f'{label}: li count {len(lis)} != {len(bullets)} (rebuilding list)')
            new_inner = ''.join(f'<li>{t}</li>' for t in bullets)
            return seg_[:m.start(1)] + new_inner + seg_[m.end(1):]
        new_inner = inner
        for li, txt in zip(reversed(lis), reversed(bullets)):
            new_inner = new_inner[:li.start()] + li.group(1) + txt + li.group(3) + new_inner[li.end():]
        return seg_[:m.start(1)] + new_inner + seg_[m.end(1):]
    s = replace_ul_bullets(s, bullets1, 'job1-bullets', occurrence=0)
    s = replace_ul_bullets(s, bullets2, 'job2-bullets', occurrence=1)
    # per-job summary lead line before each bullet list (Saket's own wording)
    leads = ['Worked on prompt pipelines and agent evaluation for AI workflows.',
             'Built AI automation pipelines with a focus on prompt architecture and removing manual work.']
    _ms = list(re.finditer(r'<ul class="mgn-job-list"', s))
    if len(_ms) >= len(leads):
        _out, _last = [], 0
        for _m, _lead in zip(_ms, leads):
            _out.append(s[_last:_m.start()])
            _out.append(f'<p class="mgn-p mgn-muted" style="margin-bottom:12px">{esc(_lead)}</p>')
            _last = _m.start()
        _out.append(s[_last:])
        s = ''.join(_out)
    else:
        WARN.append(f'job leads: only {len(_ms)} job-list uls')
    # job tags: replace texts in order per job container rebuild
    tag_groups = [
        ['Python', 'FastAPI', 'LangChain', 'Pydantic', 'SQLite', 'Streamlit', 'LangGraph', 'CrewAI', 'RAGAS', 'LangSmith'],
        ['Python', 'FastAPI', 'LangChain', 'Ollama', 'Firebase', 'SQLite', 'Pydantic'],
    ]
    # find tag containers: sequences of span.mgn-job-tag
    def _tags_repl(m, tags):
        return ''.join(f'<span class="mgn-job-tag">{esc(t)}</span>' for t in tags)
    tag_iter = list(re.finditer(r'(?:<span class="mgn-job-tag">[^<]*</span>)+', s))
    if len(tag_iter) >= 2:
        out, last = [], 0
        for gi, m in enumerate(tag_iter[:2]):
            out.append(s[last:m.start()])
            out.append(_tags_repl(m, tag_groups[gi]))
            last = m.end()
        out.append(s[last:])
        s = ''.join(out)
    else:
        WARN.append(f'job tag groups found {len(tag_iter)}')
    # job2 bullets may have shifted if li count mismatched - bullets2 applied above via all_bullets order
    seg['experience'] = s

    # ---------------- skills ----------------
    s = seg['skills']
    # intro paragraph kept verbatim from the reference style in this block:
    # "Building AI systems that are grounded in evidence, evaluated with real
    #  metrics and deployed for real users." (already the origin text)
    tool_plan = [
        ('Python', None, None), ('LangGraph', 'assets/logos/langgraph.svg', '#ffffff'),
        ('Git', None, None), ('FastAPI', None, None), ('LangChain', None, None),
        ('AWS', 'TEXT:aws', '#232f3e:#ff9900'), ('Chroma', None, None),
        ('Machine Learning', None, None), ('Neo4j', 'TEXT:Neo4j', '#ffffff:#018b00'),
        ('GitHub', None, None), ('PostgreSQL', 'TEXT:PG', '#336791:#ffffff'),
        ('Docker', 'TEXT:Docker', '#ffffff:#2496ed'), ('VS Code', None, None),
        ('RabbitMQ', 'TEXT:RabbitMQ', '#ffffff:#ff6600'), ('Streamlit', None, None),
    ]
    btn_re = re.compile(r'<button class="mgn-tool" style="([^"]*)" data-on="false" aria-label="[^"]+">(.*?)</button>', re.S)
    btns = list(btn_re.finditer(s))
    if len(btns) == 15:
        out, last = [], 0
        for (label, icon, cols), m in zip(tool_plan, btns):
            out.append(s[last:m.start()])
            style_old = m.group(1)
            vars_part = ';'.join(p for p in style_old.split(';') if p.strip().startswith('--'))
            inner = m.group(2)
            if icon is None:
                new_inner = inner  # keep existing img
                new_style = style_old
            elif icon.startswith('TEXT:'):
                bg, fg = cols.split(':')
                new_style = f'background:{bg};color:{fg};' + vars_part
                fsize = 'font-size:11px;' if len(icon) > 8 else ''
                new_inner = f'<span class="mgn-tool-mark" style="{fsize}">{esc(icon[5:])}</span>'
            else:
                bg = cols or '#ffffff'
                new_style = f'background:{bg};color:#111;' + vars_part
                new_inner = f'<img class="mgn-tool-icon" src="{icon}" alt="" draggable="false"/>'
            out.append(f'<button class="mgn-tool" style="{new_style}" data-on="false" aria-label="{H.escape(label, quote=True)}">{new_inner}</button>')
            last = m.end()
        out.append(s[last:])
        s = ''.join(out)
    else:
        WARN.append(f'tool buttons found {len(btns)} != 15')
    if len(btns) == 15:
        # extra logo tiles in the scatter gaps (total 24 tools in the ring)
        extra_tools = [
            ('Java', 'TEXT:Java', '#ffffff:#ed8b00', '77%', '21%', '-5deg', '0.95'),
            ('JavaScript', 'assets/logos/javascript.svg', '#ffffff', '18%', '20%', '6deg', '0.9'),
            ('Node.js', 'assets/logos/nodedotjs.svg', '#ffffff', '48%', '46%', '-4deg', '1'),
            ('Ollama', 'assets/logos/ollama.svg', '#ffffff', '85%', '68%', '5deg', '0.92'),
            ('LangSmith', 'TEXT:LangSmith', '#ffffff:#111111', '17%', '81%', '-6deg', '0.9'),
            ('React', 'assets/logos/react.svg', '#ffffff', '80%', '78%', '4deg', '0.92'),
            ('Next.js', 'assets/logos/nextdotjs.svg', '#ffffff', '40%', '60%', '-3deg', '0.9'),
            ('Redis', 'assets/logos/redis.svg', '#ffffff', '70%', '62%', '7deg', '0.95'),
            ('Vercel', 'assets/logos/vercel.svg', '#ffffff', '57%', '80%', '-5deg', '0.88'),
        ]
        extra_html = ''
        for label, icon, cols, x, y, r_, sc in extra_tools:
            if icon.startswith('TEXT:'):
                bg, fg = cols.split(':') if ':' in cols else (cols, '#111')
                fs = 'font-size:11px;' if len(icon) > 8 else ''
                inner = f'<span class="mgn-tool-mark" style="{fs}">{esc(icon[5:])}</span>'
                style = f'background:{bg};color:{fg};--x:{x};--y:{y};--r:{r_};--s:{sc}'
            else:
                inner = f'<img class="mgn-tool-icon" src="{icon}" alt="" draggable="false"/>'
                style = f'background:{cols};color:#111;--x:{x};--y:{y};--r:{r_};--s:{sc}'
            extra_html += f'<button class="mgn-tool" style="{style}" data-on="false" aria-label="{H.escape(label, quote=True)}">{inner}</button>'
        s = sub(s, '<svg class="mgn-mark" aria-hidden="true" viewBox="0 0 12 12"',
                extra_html + '<svg class="mgn-mark" aria-hidden="true" viewBox="0 0 12 12"', 'tools-extra')
        # enlarge the ring oval pads so every tile sits inside the circle
        s = sub(s, 'viewBox="0 0 12 12" style="left:-6px;top:-6px;width:12px;height:12px"',
                'viewBox="0 0 72 56" style="left:-36px;top:-28px;width:72px;height:56px"', 'skills-oval-pads')
    # books spines
    for old, new in [('REACT: REASON + ACT', 'RAGAS · ES ET AL.'), ('RECIPROCAL RANK FUSION', 'REACT · YAO ET AL.')]:
        s = sub(s, old, new, f'book-{new}')
    # reference-style two-column bullet list, populated from Saket's skill set
    skill_items = [
        'Python', 'JavaScript', 'TypeScript', 'FastAPI', 'Node.js', 'REST APIs', 'RAG', 'GraphRAG', 'LangGraph',
        'LangSmith', 'Agentic AI', 'Prompt Engineering', 'LLM Evaluation (RAGAS)', 'Ollama', 'React', 'Neo4j', 'Docker', 'LangChain',
    ]
    s = sub_re(s, r'<ul class="mgn-skill-list"[^>]*>.*?</ul>',
               '<ul class="mgn-skill-list" data-rise="true">' + ''.join(f'<li>{esc(t)}</li>' for t in skill_items) + '</ul>',
               'skill-list', flags=re.S)
    seg['skills'] = s

    # (CloudFlow AI sheet removed 2026-12-08 — three project sheets remain.)

    def set_stats(s_, stats, label):
        # stats: list of (value, decimals, inner, suffix, label_text)
        pat = re.compile(r'<span class="mgn-count" data-value="[^"]*" data-decimals="[^"]*">[^<]*</span>([^<]*)(<svg.*?</svg>)</span><span class="mgn-stat-l">([^<]*)</span>', re.S)
        ms = list(pat.finditer(s_))
        if len(ms) < len(stats):
            WARN.append(f'{label}: stats found {len(ms)}')
            return s_
        out, last = [], 0
        for (val, dec, inner, suffix, lab), m in zip(stats, ms):
            out.append(s_[last:m.start()])
            out.append(f'<span class="mgn-count" data-value="{val}" data-decimals="{dec}">{inner}</span>{suffix}' + m.group(2) + f'</span><span class="mgn-stat-l">{esc(lab)}</span>')
            last = m.end()
        out.append(s_[last:])
        return ''.join(out)

    def set_challenge(s_, text, label):
        return sub_re(s_, r'(<span class="mgn-challenge-t">).*?(</span>)',
                      lambda m: m.group(1) + esc(text) + m.group(2), label, flags=re.S)

    def set_para(s_, inner_html, label):
        # first p.mgn-p in segment (case copy para comes before challenge)
        return sub_re(s_, r'<p class="mgn-p"[^>]*>.*?</p>', lambda m: '<p class="mgn-p" data-ink="true">' + inner_html + '</p>', label, flags=re.S)

    GH = 'https://github.com/saket0x07'

    def flow_panel(out_name, project):
        """Interactive workflow diagram panel (see scripts/extract-workflow.py)."""
        flow_svg = (ROOT / f'evidence/{out_name}.svg').read_text().strip()
        flow_data = (ROOT / f'evidence/{out_name}.json').read_text().strip()
        return '''<div class="mgn-demo-slot"><div class="mgn-flow" data-flow>
<div class="mgn-flow-bar"><span class="mgn-flow-kicker">Execution workflow</span><span class="mgn-flow-actions"><button type="button" class="mgn-flow-btn mgn-flow-tour" data-flow-tour aria-pressed="false"><span class="mgn-flow-tour-icon" aria-hidden="true">▶</span> trace a run</button><button type="button" class="mgn-flow-btn mgn-flow-zoom" data-flow-expand aria-label="Expand diagram">⤢</button><button type="button" class="mgn-flow-btn mgn-flow-zoom" data-flow-zoom="out" aria-label="Zoom out">−</button><button type="button" class="mgn-flow-btn mgn-flow-zoom" data-flow-zoom="in" aria-label="Zoom in">+</button><button type="button" class="mgn-flow-btn mgn-flow-zoom" data-flow-reset aria-label="Reset view">↺</button></span></div>
<div class="mgn-flow-canvas" data-flow-canvas>''' + flow_svg + '''</div>
<div class="mgn-flow-foot"><p class="mgn-flow-detail" data-flow-detail aria-live="polite">Click a node for what it does and where it lives in the code · drag to pan · scroll to zoom · click the empty space to expand</p><p class="mgn-flow-src" data-flow-src hidden></p></div>
</div>
<dialog class="mgn-flow-dialog" data-flow-dialog aria-label="Execution workflow diagram">
<div class="mgn-flow-dialog-head"><span class="mgn-flow-kicker">Execution workflow · ''' + esc(project) + '''</span><button type="button" class="mgn-flow-dialog-close" data-flow-close aria-label="Close expanded diagram">✕</button></div>
<div class="mgn-flow-dialog-scroll"><div class="mgn-flow-dialog-stage" data-flow-stage></div><div class="mgn-flow-dialog-data" data-flow-data-panel></div></div>
</dialog>
<script type="application/json" data-flow-data>''' + flow_data + '''</script>'''

    def echo_panel():
        """Echo Reach RHS: animated command-centre dashboard (self-contained markup;
        no external scripts, images or URLs — styles in the .mgn-echo block of
        css/style.css, behaviour in the [data-echo] block of js/main.js)."""
        # workflow diagram shown inside the expanded dashboard window, directly
        # under the dashboard when scrolled (scripts/extract-workflow.py ->
        # evidence/echoreach-workflow-dialog.{svg,json}); not on the main sheet
        dlg_svg = (ROOT / 'evidence/echoreach-workflow-dialog.svg').read_text().strip()
        dlg_data = (ROOT / 'evidence/echoreach-workflow-dialog.json').read_text().strip()
        ico_check = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                     '<circle cx="12" cy="12" r="9"/><path d="m8.5 12.5 2.5 2.5 5-5"/></svg>')
        ico_chart = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
                     '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>')
        ico_slider = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
                      '<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/></svg>')
        ico_clock = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
                     '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>')
        ico_pin = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                   '<path d="M12 21s-7-5.5-7-11a7 7 0 1 1 14 0c0 5.5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/></svg>')
        ico_replay = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                      '<path d="M3 12a9 9 0 1 0 2.6-6.3L3 8"/><path d="M3 3v5h5"/></svg>')
        queue_data = [
            ('ER-104', 'AI Engineer (LLM)', 'Northwind Labs', 'Ahmedabad', 'Gmail API · send', 96, 'pending',
             'Hi Priya — saw Northwind shipped its support copilot. My GraphRAG work maps closely: grounded answers with citations, evaluated end-to-end.'),
            ('ER-105', 'GenAI Engineer', 'Vertex AI Studio', 'Pune', 'Gmail API · send', 94, 'pending',
             'Hi Arjun — your agent-observability post struck a chord. I built an eval harness that traces spans, tokens and per-step latency.'),
            ('ER-106', 'Applied AI Engineer', 'DataForge', 'Remote', 'Portal · direct', 92, 'pending',
             'Hi team — DataForge\u2019s remote-first AI stack fits how I work. I ship RAG and agentic workflows as production services, not demos.'),
        ]
        cards = ''
        for i, (cid, role, company, city, channel, match, state, draft) in enumerate(queue_data):
            cards += (f'<article class="mgn-echo-qcard" data-echo-card data-state="{state}" data-echo-company="{esc(company)}" style="--d:{i * 0.12:.2f}s">'
                      f'<div class="mgn-echo-qtop"><span class="mgn-echo-qid">{cid}</span>'
                      f'<span class="mgn-echo-pill" data-st="{state}">Pending Approval</span>'
                      f'<span class="mgn-echo-match">{match}% match</span>'
                      f'<span class="mgn-echo-qbtns" data-echo-qbtns>'
                      f'<button type="button" class="mgn-echo-btn mgn-echo-btn-go" data-echo-act="approve">\u2713 Approve</button>'
                      f'<button type="button" class="mgn-echo-btn mgn-echo-btn-ghost" data-echo-act="skip">Skip</button></span></div>'
                      f'<div class="mgn-echo-qtitle">{esc(role)} <span>at</span> {esc(company)}</div>'
                      f'<div class="mgn-echo-qmeta"><span>{esc(city)}</span><span>{esc(channel)}</span><span>Gemini · personalised</span><span>Resume attached</span></div>'
                      f'<div class="mgn-echo-qdraft"><b>Draft</b> · {esc(draft)}</div></article>')
        bars_data = [('Queued', 25, '#f59e0b'), ('Drafted', 100, '#4f46e5'), ('Sent', 92, '#0284c7'),
                     ('Replied', 19, '#10b981'), ('Retry', 8, '#e11d48')]
        bars = ''.join(f'<div class="mgn-echo-bar"><i style="--h:{h}%;--d:{i * 0.12:.2f}s;--c:{c}"></i></div>'
                       for i, (_, h, c) in enumerate(bars_data))
        bar_labels = ''.join(f'<span>{esc(l)}</span>' for l, _, _ in bars_data)
        legend_data = [('Ahmedabad', 46, '#4f46e5'), ('Pune', 22, '#0284c7'), ('Mumbai', 14, '#10b981'),
                       ('Noida', 10, '#f59e0b'), ('Remote', 8, '#8b5cf6')]
        legend = ''.join(f'<li style="--d:{i * 0.1:.2f}s"><i style="--c:{c}"></i>{esc(n)}<b>{p}%</b></li>'
                         for i, (n, p, c) in enumerate(legend_data))
        rows_data = [('ER-098', 'Northwind Labs', 'Ahmedabad', 'Gmail API', 'sent', 'Sent', '96%'),
                     ('ER-097', 'Vertex AI Studio', 'Pune', 'Gmail API', 'replied', 'Replied', '94%'),
                     ('ER-096', 'DataForge', 'Remote', 'Portal', 'approved', 'Personalised', '92%')]
        rows = ''.join(f'<tr><td>{r[0]}</td><td>{esc(r[1])}</td><td>{esc(r[2])}</td><td>{esc(r[3])}</td>'
                       f'<td><span class="mgn-echo-pill" data-st="{r[4]}">{r[5]}</span></td><td>{r[6]}</td></tr>'
                       for r in rows_data)
        city_chips = ''.join(f'<button type="button" class="mgn-echo-chip{" is-on" if on else ""}" data-echo-chip>{esc(c)}</button>'
                             for c, on in [('Ahmedabad', 1), ('Pune', 1), ('Mumbai', 1), ('Delhi', 0), ('Noida', 1), ('Remote', 1)])
        return f'''<div class="mgn-demo-slot"><div class="mgn-echo" data-echo>
<div class="mgn-echo-head"><span class="mgn-echo-kicker">Outreach dashboard</span><span class="mgn-echo-actions"><span class="mgn-echo-live"><i></i>Live</span><button type="button" class="mgn-flow-btn mgn-flow-zoom" data-echo-expand aria-label="Expand dashboard">\u2922</button></span></div>
<div class="mgn-echo-tabs" role="tablist" aria-label="Echo Reach dashboard views">
<button type="button" class="mgn-echo-tab" data-echo-tab="queue" role="tab">{ico_check}<span>Approval Queue</span><span class="mgn-echo-badge" data-echo-badge>3</span></button>
<button type="button" class="mgn-echo-tab is-on" data-echo-tab="pipeline" role="tab">{ico_chart}<span>Pipeline &amp; Analytics</span></button>
<button type="button" class="mgn-echo-tab" data-echo-tab="schedule" role="tab">{ico_slider}<span>Schedule &amp; Rules</span></button>
</div>
<div class="mgn-echo-views">
<section class="mgn-echo-view" data-echo-view="queue" aria-label="Approval queue">
<div class="mgn-echo-banner"><div><h3>Evening Review &amp; Approval Gate</h3><p>Review Gemini-personalised drafts before anything sends. Approve here, then the 7:30 AM window delivers via the Gmail API queue.</p></div><div class="mgn-echo-actions"><button type="button" class="mgn-echo-btn mgn-echo-btn-go" data-echo-accept>Accept All Pending</button><button type="button" class="mgn-echo-btn mgn-echo-btn-dark" data-echo-copy>Copy Approval</button></div></div>
<div class="mgn-echo-filters">
<button type="button" class="mgn-echo-filter is-on" data-echo-filter="pending">Pending (<span data-echo-n>3</span>)</button>
<button type="button" class="mgn-echo-filter" data-echo-filter="approved">Approved (<span data-echo-n>0</span>)</button>
<button type="button" class="mgn-echo-filter" data-echo-filter="sent">Sent (<span data-echo-n>0</span>)</button>
<button type="button" class="mgn-echo-filter" data-echo-filter="all">All (<span data-echo-n>3</span>)</button>
</div>
<div class="mgn-echo-queue">{cards}</div>
<div class="mgn-echo-empty" data-echo-empty>Nothing here yet — approve a draft and it lands in this list.</div>
</section>
<section class="mgn-echo-view is-on" data-echo-view="pipeline" aria-label="Pipeline and analytics">
<div class="mgn-echo-kpis">
<div class="mgn-echo-kpi" style="--d:0s"><div class="mgn-echo-kpi-l">Contacts Tracked</div><div class="mgn-echo-kpi-v" data-echo-count="248">0</div><div class="mgn-echo-kpi-s">Deduplicated leads</div></div>
<div class="mgn-echo-kpi" style="--d:.1s"><div class="mgn-echo-kpi-l">Personalised</div><div class="mgn-echo-kpi-v" style="color:#4f46e5"><span data-echo-count="92">0</span>%</div><div class="mgn-echo-kpi-s">Gemini-written sends</div></div>
<div class="mgn-echo-kpi" style="--d:.2s"><div class="mgn-echo-kpi-l">Replies Tracked</div><div class="mgn-echo-kpi-v" style="color:#059669" data-echo-count="18">0</div><div class="mgn-echo-kpi-s">Opens · replies · failures</div></div>
<div class="mgn-echo-kpi" style="--d:.3s"><div class="mgn-echo-kpi-l">Response Rate</div><div class="mgn-echo-kpi-v"><span data-echo-count="7.9" data-decimals="1">0</span>%</div><div class="mgn-echo-kpi-s">Replies / sent</div></div>
</div>
<div class="mgn-echo-charts">
<div class="mgn-echo-card"><h3>Pipeline by Status</h3><div class="mgn-echo-bars">{bars}</div><div class="mgn-echo-bar-l">{bar_labels}</div></div>
<div class="mgn-echo-card"><h3>Contacts by City</h3><div class="mgn-echo-donutwrap"><div class="mgn-echo-donut" aria-hidden="true"></div><ul class="mgn-echo-legend">{legend}</ul></div></div>
</div>
<div class="mgn-echo-card"><table class="mgn-echo-table"><thead><tr><th>ID</th><th>Company</th><th>City</th><th>Channel</th><th>Status</th><th>Match</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>
<section class="mgn-echo-view" data-echo-view="schedule" aria-label="Schedule and rules">
<div class="mgn-echo-rules">
<div class="mgn-echo-card mgn-echo-rulebox"><h4>{ico_clock}Daily Cadence &amp; Volume</h4>
<div class="mgn-echo-range-row"><span>Daily target</span><b data-echo-range-val>15 / day</b></div>
<input type="range" min="5" max="30" value="15" data-echo-range aria-label="Daily target jobs"/>
<div class="mgn-echo-range-scale"><span>5</span><span>10–20 recommended</span><span>30</span></div>
<div class="mgn-echo-checks">
<label><input type="checkbox" checked/> Always attach résumé PDF to every draft</label>
<label><input type="checkbox" checked/> Strict approval gate — nothing sends unapproved</label>
<label><input type="checkbox"/> Weekly reply report (Fridays ~6:00 PM)</label>
</div></div>
<div class="mgn-echo-card mgn-echo-rulebox"><h4>{ico_pin}Target Cities</h4>
<p style="margin:0; font-size:11px; color:#64748b">Active hubs — tap to toggle.</p>
<div class="mgn-echo-chips">{city_chips}</div>
<h4 style="margin-top:16px">Send Windows</h4>
<div class="mgn-echo-chips"><button type="button" class="mgn-echo-chip is-on" data-echo-chip>Discovery · 7:00 PM</button><button type="button" class="mgn-echo-chip is-on" data-echo-chip>Approved send · 7:30 AM</button></div>
</div>
</div>
</section>
</div>
<div class="mgn-echo-foot"><span class="mgn-echo-status" data-echo-status aria-live="polite">Gemini is drafting personalised outreach…</span><button type="button" class="mgn-echo-replay" data-echo-replay>{ico_replay}replay</button></div>
</div>
<dialog class="mgn-flow-dialog" data-echo-dialog aria-label="Echo Reach dashboard, expanded">
<div class="mgn-flow-dialog-head"><span class="mgn-flow-kicker">Echo Reach · expanded</span><button type="button" class="mgn-flow-dialog-close" data-echo-close aria-label="Close expanded dashboard">\u2715</button></div>
<div class="mgn-flow-dialog-scroll"><div class="mgn-echo-dialog-stage" data-echo-stage></div><div class="mgn-echo-flow"><div class="mgn-flow" data-flow>
<div class="mgn-flow-bar"><span class="mgn-flow-kicker">Execution workflow · Echo Reach</span><span class="mgn-flow-actions"><button type="button" class="mgn-flow-btn mgn-flow-tour" data-flow-tour aria-pressed="false"><span class="mgn-flow-tour-icon" aria-hidden="true">▶</span> trace a run</button><button type="button" class="mgn-flow-btn mgn-flow-zoom" data-flow-zoom="out" aria-label="Zoom out">−</button><button type="button" class="mgn-flow-btn mgn-flow-zoom" data-flow-zoom="in" aria-label="Zoom in">+</button><button type="button" class="mgn-flow-btn mgn-flow-zoom" data-flow-reset aria-label="Reset view">↺</button></span></div>
<div class="mgn-flow-canvas" data-flow-canvas>{dlg_svg}</div>
<div class="mgn-flow-foot"><p class="mgn-flow-detail" data-flow-detail aria-live="polite">Click a node for what it does and where it lives in the code · drag to pan · scroll to zoom</p><p class="mgn-flow-src" data-flow-src hidden></p></div>
</div><script type="application/json" data-flow-data>{dlg_data}</script></div></div>
</dialog>
'''

    def attach_code_link(s_, label):
        """Move the project's code link next to its third stat (2x2 layout)."""
        m = re.search(r'(<div class="mgn-stats"[^>]*>)(.*?)(</div><div class="mgn-case-links">)(.*?)(</div>)', s_, re.S)
        if not m:
            WARN.append(f'{label}-stats-links: block not found')
            return s_
        code_a = re.search(r'<a class="mgn-visit"[^>]*>code<svg.*?</svg></a>', m.group(4), re.S)
        if not code_a:
            WARN.append(f'{label}-code-link: code anchor not found')
            return s_
        return s_[:m.start()] + m.group(1) + m.group(2) + '<div class="mgn-stat-link">' + code_a.group(0) + '</div></div>' + s_[m.end():]

    # --- case-0: Agent Harness ---
    s = seg['case-0']
    s = sub_re(s, r'(<span class="mgn-write">)01 —[^<]*(</span>)', r'\g<1>01 — Evaluation · Agents, 2026\g<2>', 'c0-kicker')
    s = replace_split(s, 'Clinical Simplifier', 'Agent Harness', 'c0-title')
    s = set_para(s, marked([
        ('Getting an agent to run is easy. Knowing whether it actually works is harder. Agent Harness looks past the final answer and records the full execution trajectory: span trees, LLM calls, tool invocations, token usage, per-step latency and cost. It adds ', None),
        ('schema validation', 'under'), (', ', None), ('LLM-as-a-Judge', 'oval'),
        (' grading and benchmark suites to catch regressions.', None)]), 'c0-para')
    s = set_challenge(s, 'know whether it actually works — past the final answer.', 'c0-challenge')
    s = set_stats(s, [('80', '0', '80', '%', 'cut in manual regression testing'),
                      ('3', '0', '3', '×', 'faster experiment iteration'),
                      ('100', '0', '100', '%', 'of execution captured — traces, calls, cost')], 'c0-stats')
    # stats arrangement (user request): first row 80% + 100%, second row 3x +
    # the code link; the model link is removed. Visual order is set in CSS
    # (the DOM keeps 80, 3x, 100 so the counters stay where they were).
    s = attach_code_link(s, 'c0')
    # RHS: replace the phone demo with the interactive execution-workflow
    # diagram extracted from agent-eval-harness-workflow.html
    # (scripts/extract-workflow.py -> evidence/agent-eval-workflow.{svg,json}).
    s = sub_re(s, r'<div class="mgn-demo-slot">.*?(</div></div></section>)',
               lambda m: flow_panel('agent-eval-workflow', 'Agent Harness') + m.group(1), 'c0-flow', flags=re.S)
    seg['case-0'] = s

    # --- case-1: Knowledge Graph QA ---
    s = seg['case-1']
    s = sub_re(s, r'(<span class="mgn-write">)02 —[^<]*(</span>)', r'\g<1>02 — GraphRAG · Retrieval, 2026\g<2>', 'c1-kicker')
    s = replace_split(s, 'Hybrid RAG', 'Knowledge Graph QA', 'c1-title')
    s = set_para(s, marked([
        ('Vector search finds similar text. Graphs find connections. Standard RAG struggles when an answer depends on relationships between entities across documents. This hybrid GraphRAG system pairs FAISS dense retrieval with Neo4j ', None),
        ('multi-hop reasoning', 'under'),
        ('. Every answer comes with source citations and the ', None),
        ('inference path', 'oval'),
        (' that produced it.', None)]), 'c1-para')
    s = set_challenge(s, "find connections vector search alone can't see.", 'c1-challenge')
    s = set_stats(s, [('2', '0', '2', '×', 'retrieval modes — FAISS dense + Neo4j graph'),
                      ('100', '0', '100', '%', 'answers with citations + inference path'),
                      ('1', '0', '1', '', 'end-to-end pipeline — ingestion to scheduled automation')], 'c1-stats')
    # same 2x2 stat arrangement as Agent Harness: 2x + 1 on row one,
    # 100% + the code link on row two ("live demo" removed)
    s = attach_code_link(s, 'c1')
    # LHS (flipped case): replace the phone demo with the GraphRAG workflow
    # diagram extracted from knowledge-graph-qa.workflow.html
    # (scripts/extract-workflow.py -> evidence/knowledge-graph-workflow.{svg,json}).
    s = sub_re(s, r'<div class="mgn-demo-slot">.*?(</div></div></section>)',
               lambda m: flow_panel('knowledge-graph-workflow', 'Knowledge Graph QA') + m.group(1), 'c1-flow', flags=re.S)
    seg['case-1'] = s

    # --- case-2: Echo Reach ---
    s = seg['case-2']
    s = sub_re(s, r'(<span class="mgn-write">)03 —[^<]*(</span>)', r'\g<1>03 — Agentic AI · Outreach, 2026\g<2>', 'c2-kicker')
    s = replace_split(s, 'Repurpose Agent', 'Echo Reach', 'c2-title')
    s = set_para(s, marked([
        ("Personalised job outreach that doesn't read like automation. Echo Reach generates context-aware outreach with Gemini and sends it through the Gmail API. Work is queued and processed asynchronously with ", None),
        ('RabbitMQ', 'under'),
        (', so no single long-running job can break a campaign. It tracks opens, replies and failures, and ', None),
        ('retries what fails', 'oval'), ('.', None)]), 'c2-para')
    s = set_challenge(s, 'personalisation at scale, without sounding like automation.', 'c2-challenge')
    s = set_stats(s, [('95', '0', '95', '%', 'less manual setup (70–95% faster)'),
                      ('30', '0', '30', '%', 'higher reply rates (15–30%)'),
                      ('100', '0', '100', '%', 'queued, sent, tracked & retried end-to-end')], 'c2-stats')
    # code link sits beside the third stat ("live demo" removed)
    s = attach_code_link(s, 'c2')
    # RHS: replace the phone demo (incl. its URL bar — no URLs/images in the panel)
    # with the animated Echo Reach command-centre dashboard (see echo_panel()).
    s = sub_re(s, r'<div class="mgn-demo-slot">.*?(</div></div></section>)',
               lambda m: echo_panel() + m.group(1), 'c2-echo-panel', flags=re.S)
    # 'also built' line moved to the foot of the last project sheet (user request)
    also = ('<div class="mgn-more mgn-hand" style="margin-top:28px"><span class="mgn-write">also built: Agentic Blog Researcher · '
            'Agentic Hiring Workflow · Resume Scanner · Rolebot · CrewAI automation · QLoRA fine-tuning experiments</span></div>')
    if '</section>' in s:
        _i = s.rfind('</section>')
        s = s[:_i] + also + s[_i:]
    else:
        WARN.append('c2 also-built: no </section> found')
    seg['case-2'] = s

    # ---------------- fun facts ----------------
    s = seg['facts']
    chunk = (ROOT / 'evidence/origin/js/08xiud69o9wut.js').read_text(errors='ignore')
    lp = chunk[chunk.find('let lP='):chunk.find('let lP=') + 5000]
    def doodle_paths(key):
        m = re.search(re.escape(key) + r':\[((?:"[^"]*",?)+)\]', lp)
        if not m:
            return None
        return re.findall(r'"([^"]+)"', m.group(1))
    facts = [
        ("Sports is my game — on the pitch or on the screen, a match I'll happily stay up for.", 'football', 'I play guitar — badly, but with feeling'),
        ("Tea runs my day — it gets me through a long debugging session, and no, coffee isn't a substitute.", 'coffee', 'Football is my first love — on the pitch or on the screen'),
        ('Social media management is my thing — trends, hooks and timing, run like a product.', 'globe', 'Travelled across 7 states in India'),
        ('I edit videos and design for fun — following the latest trends and tool updates, especially AI-generated video.', 'camera', 'Coffee to start the day, tea to end it'),
        ('Sketch & sketching before I build — a rough drawing often tells me more than a spec does.', 'pencil', 'Dogs are my favourite people'),
        ("Music all day — Spotify is always on, there's a song for every mood.", 'headphones', "Spotify is always on — there's a song for every mood"),
    ]
    btn_pat = re.compile(r'<button class="mgn-fact"[^>]*aria-label="[^"]*"[^>]*>(.*?)</button>', re.S)
    fbtns = list(btn_pat.finditer(s))
    if len(fbtns) >= 6:
        out, last = [], 0
        for (text, key, old_text), m in zip(facts, fbtns):
            out.append(s[last:m.start()])
            inner = m.group(1)
            paths = doodle_paths(key)
            if paths:
                svg_inner = ''.join(f'<path class="mgn-draw" pathLength="1" d="{p}"></path>' for p in paths)
                inner = re.sub(r'(<svg viewBox="0 0 64 64" class="mgn-ink"[^>]*>).*?(</svg>)',
                               lambda mm: mm.group(1) + svg_inner + mm.group(2), inner, count=1, flags=re.S)
            if esc(old_text) in inner:
                inner = inner.replace(esc(old_text), esc(text), 1)
            elif old_text in inner:
                inner = inner.replace(old_text, esc(text), 1)
            else:
                # replace the last span's text content
                spans = list(re.finditer(r'(<span[^>]*>)([^<]*)(</span>)', inner))
                if spans:
                    mm = spans[-1]
                    inner = inner[:mm.start()] + mm.group(1) + esc(text) + mm.group(3) + inner[mm.end():]
                else:
                    WARN.append(f'fact text not found for {text[:30]}')
            open_tag = m.group(0)[:m.group(0).find('>') + 1]
            open_tag = re.sub(r'aria-label="[^"]*"', f'aria-label="{H.escape(text + " (draw again)", quote=True)}"', open_tag)
            out.append(open_tag + inner + '</button>')
            last = m.end()
        out.append(s[last:])
        s = ''.join(out)
    else:
        WARN.append(f'fact buttons found {len(fbtns)}')
    seg['facts'] = s

    # ---------------- hobbies ----------------
    s = seg['hobbies']
    # card order: Football, Guitar, Motorsport, Travel, Music
    card_plan = [
        ('weekends', 'match days', 'Football: On the pitch or on the screen.', 'Cricket: A bat, a ball, and a game worth staying up for.',
         'assets/hobbies/football.jpg', 'assets/hobbies/cricket.svg', 'Football — cover screen', 'Cricket — cover screen',
         '>Football<', '>Cricket<', 'On the pitch or on the screen.', 'A bat, a ball, and a game worth staying up for.',
         '>Kick off<', '>Match day<', '>1. Football<', '>1. Cricket<'),
        ('late nights', 'new places', 'Guitar: Badly, but with feeling.', 'Exploring: New places, new experiences, different perspectives.',
         'assets/hobbies/guitar.jpg', 'assets/hobbies/exploring.svg', 'Guitar — cover screen', 'Exploring — cover screen',
         '>Guitar<', '>Exploring<', 'Badly, but with feeling.', 'New places, new experiences, and different perspectives.',
         '>Play<', '>Where next?<', '>2. Guitar<', '>2. Exploring<'),
        ('race sundays', 'late edits', 'Motorsport: MotoGP and F1 race weekends.', 'Editing: Visuals, storytelling and transitions.',
         'assets/hobbies/motorsport.jpg', 'assets/hobbies/editing.svg', 'Motorsport — cover screen', 'Editing — cover screen',
         '>Motorsport<', '>Editing<', 'MotoGP and F1 race weekends.', 'Visuals, storytelling and transitions, turning creative ideas into something you can watch.',
         '>Lights out<', '>Roll it<', '>3. Motorsport<', '>3. Editing<'),
        ('next trip?', 'sketchbook', 'Travel: 7 states of India, and counting.', 'Sketching: Pencil first, ideas later.',
         None, 'assets/hobbies/sketch/sketch1.jpg', 'Travel — cover screen', 'Sketching — cover screen',
         '>Travel<', '>Sketching<', '7 states of India, and counting.', 'Pencil first, ideas later.',
         '>Where next?<', '>Sketch it<', '>4. Travel<', '>4. Sketching<'),
        ('on repeat', 'on repeat', 'Music: Spotify is always on.', 'Music: A song for every mood.',
         'assets/hobbies/spotify.jpg', 'assets/hobbies/music.svg', 'Music — cover screen', 'Music — cover screen',
         '>Music<', '>Music<', None, None, None, None, '>5. Music<', '>5. Music<'),
    ]
    for plan in card_plan:
        old_tag, new_tag, old_face, new_face, old_img, new_img, old_phone, new_phone, old_t, new_t, old_sub, new_sub, old_b, new_b, old_l, new_l = plan
        if old_tag != new_tag:
            s = sub(s, f'<span class="mgn-card-write">{old_tag}</span>', f'<span class="mgn-card-write">{new_tag}</span>', f'hobby-tag-{new_tag}')
        s = sub(s, f'aria-label="{old_face}"', f'aria-label="{new_face}"', f'hobby-face-{new_face[:20]}')
        s = sub(s, f'aria-label="{old_phone}"', f'aria-label="{new_phone}"', f'hobby-phone-{new_phone[:20]}')
        if old_img:
            s = sub(s, f'src="{old_img}"', f'src="{new_img}"', f'hobby-img-{new_img}')
        if old_t and old_t != new_t:
            s = sub(s, old_t, new_t, f'hobby-title-{new_t}')
        if old_sub:
            s = sub(s, old_sub, esc(new_sub), f'hobby-sub-{new_sub[:20]}')
        if old_b:
            s = sub(s, old_b, new_b, f'hobby-btn-{new_b}')
        if old_l != new_l:
            s = sub(s, old_l, new_l, f'hobby-label-{new_l}')
    # Cricket card screen -> 4s photo slideshow (user-supplied photos,
    # processed copies under assets/hobbies/moments/; Instagram chrome
    # cropped off the ROKO screenshot). Title + tagline over each photo,
    # as on the other hobby cards; clicking the card opens the big-screen
    # slideshow dialog below.
    moments = [
        ('csk-2023-photo.jpg', '#3a2f06', '#141003', '50% 50%', 'Dhoni lifting Jadeja after the CSK win in 2023', 'CSK · 2023', 'Dhoni &amp; Jadeja.'),
        ('roko-kneel.jpg', '#0b1f3a', '#06101f', '74% 50%', 'Rohit Sharma and Virat Kohli at the T20 World Cup 2024', 'T20 World Cup 2024', 'Rohit &amp; Kohli.'),
        ('roko-lift.jpg', '#0b1f3a', '#06101f', '50% 50%', 'Rohit Sharma lifting Virat Kohli', 'Champions', 'Rohit &amp; Kohli.'),
    ]
    slides = ''
    dots = ''
    big = ''
    bigdots = ''
    for i, (file, a, b, pos, lab, title, subtitle) in enumerate(moments):
        on = 'true' if i == 0 else 'false'
        slides += (f'<div class="mgn-moment mgn-moment-photo-slide" data-on="{on}" style="--m-a:{a};--m-b:{b}">'
                   f'<img class="mgn-moment-photo" src="assets/hobbies/moments/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                   f'<div class="mgn-moment-copy"><div class="mgn-moment-title">{title}</div>'
                   f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        dots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
        big += (f'<div class="mgn-moment-big" data-on="{on}">'
                f'<img src="assets/hobbies/moments/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                f'<div class="mgn-moment-big-copy"><div class="mgn-moment-title">{title}</div>'
                f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        bigdots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
    dialog_html = ('<dialog class="mgn-moment-dialog" data-moment-dialog aria-label="Cricket moments, big screen">'
                   '<div class="mgn-moment-dialog-head"><span>Cricket moments</span>'
                   f'<span class="mgn-moment-count" data-moment-count>1 / {len(moments)}</span>'
                   '<button type="button" class="mgn-moment-close" data-moment-close aria-label="Close slideshow">✕</button></div>'
                   '<div class="mgn-moment-stage">' + big +
                   '<button type="button" class="mgn-moment-nav" data-moment-prev aria-label="Previous photo">‹</button>'
                   '<button type="button" class="mgn-moment-nav mgn-moment-nav-next" data-moment-next aria-label="Next photo">›</button></div>'
                   '<div class="mgn-moment-big-dots" role="group" aria-label="Cricket moments">' + bigdots + '</div></dialog>')
    moments_html = ('<div class="mgn-moments" data-moments>' + slides +
                    '<div class="mgn-moment-dots" role="group" aria-label="Cricket moments">' + dots + '</div>'
                    '<div class="mgn-status" style="color:#fff"><span>9:41</span><i><s></s>'
                    '<b><u style="width:100%;background:#34c759"></u></b></i></div>' + dialog_html + '</div>')
    s = sub_re(s, r'<img class="mgn-scr-img" src="assets/hobbies/cricket\.svg"[^>]*/>.*?(?=</div><span class="mgn-island">)',
               lambda m: moments_html, 'hobby-moments', flags=re.S)
    # Exploring card screen -> same photo slideshow treatment (user-supplied
    # photos processed under assets/hobbies/explore/; click opens big screen)
    explore = [
        ('explore1.jpg', '50% 50%', 'Sunset over a lake, a silhouetted photographer, and birds on a branch', 'Golden hour', 'Sunsets over still water.'),
        ('explore2.jpg', '50% 50%', 'The red sandstone gateway of the Taj Mahal in Agra', 'Agra', 'The Taj Mahal gateway.'),
        ('explore3.jpg', '50% 50%', 'The Taj Mahal gateway in warm golden light', 'Golden light', 'The darwaza, warmed.'),
        ('explore4.jpg', '50% 50%', 'The Taj Mahal facade with its minarets', 'Taj Mahal', 'Agra, India.'),
        ('explore5.jpg', '50% 50%', 'Silhouette photographing a lake at dusk', 'Dusk frames', 'Capturing the quiet.'),
        ('explore6.jpg', '50% 50%', 'A phone photographing purple flowers held in a hand', 'Through my lens', 'Small things, noticed.'),
        ('explore7.jpg', '50% 50%', 'Interior of a temple hall with stained glass and chandeliers', 'Sacred stillness', 'Temples and quiet halls.'),
        ('explore8.jpg', '50% 50%', 'The giant Hanuman statue at Salangpur at sunset', 'Salangpur', 'King of Salangpur at dusk.'),
        ('explore9.jpg', '50% 50%', 'A person in red sitting by the sea at night facing a lit city skyline', 'Night shores', 'City lights across the water.'),
    ]
    eslides = ''
    edots = ''
    ebig = ''
    ebigdots = ''
    for i, (file, pos, lab, title, subtitle) in enumerate(explore):
        on = 'true' if i == 0 else 'false'
        eslides += (f'<div class="mgn-moment mgn-moment-photo-slide" data-on="{on}">'
                    f'<img class="mgn-moment-photo" src="assets/hobbies/explore/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                    f'<div class="mgn-moment-copy"><div class="mgn-moment-title">{title}</div>'
                    f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        edots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
        ebig += (f'<div class="mgn-moment-big" data-on="{on}">'
                 f'<img src="assets/hobbies/explore/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                 f'<div class="mgn-moment-big-copy"><div class="mgn-moment-title">{title}</div>'
                 f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        ebigdots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
    edialog_html = ('<dialog class="mgn-moment-dialog" data-moment-dialog aria-label="Exploring moments, big screen">'
                    '<div class="mgn-moment-dialog-head"><span>Exploring moments</span>'
                    f'<span class="mgn-moment-count" data-moment-count>1 / {len(explore)}</span>'
                    '<button type="button" class="mgn-moment-close" data-moment-close aria-label="Close slideshow">✕</button></div>'
                    '<div class="mgn-moment-stage">' + ebig +
                    '<button type="button" class="mgn-moment-nav" data-moment-prev aria-label="Previous photo">‹</button>'
                    '<button type="button" class="mgn-moment-nav mgn-moment-nav-next" data-moment-next aria-label="Next photo">›</button></div>'
                    '<div class="mgn-moment-big-dots" role="group" aria-label="Exploring moments">' + ebigdots + '</div></dialog>')
    explore_html = ('<div class="mgn-moments" data-moments>' + eslides +
                    '<div class="mgn-moment-dots" role="group" aria-label="Exploring moments">' + edots + '</div>'
                    '<div class="mgn-status" style="color:#fff"><span>9:41</span><i><s></s>'
                    '<b><u style="width:100%;background:#34c759"></u></b></i></div>' + edialog_html + '</div>')
    s = sub_re(s, r'<img class="mgn-scr-img" src="assets/hobbies/exploring\.svg"[^>]*/>.*?(?=</div><span class="mgn-island">)',
               lambda m: explore_html, 'hobby-explore', flags=re.S)
    # Editing card screen -> same photo slideshow treatment (user-supplied
    # edit-setup photos processed under assets/hobbies/edits/)
    editing = [
        ('edit1.jpg', '50% 50%', 'Phone video editing timeline with audio waveform in black and white', 'On the timeline', 'Cuts, audio, colour.'),
        ('edit2.jpg', '50% 50%', 'Phone on a desk showing a colourful video editing timeline', 'In the edit', 'Stories, frame by frame.'),
        ('edit3.jpg', '50% 50%', 'Phone on a tripod filming with a ring light, in black and white', 'Ready to roll', 'Setup, lights, action.'),
    ]
    dslides = ''
    ddots = ''
    dbig = ''
    dbigdots = ''
    for i, (file, pos, lab, title, subtitle) in enumerate(editing):
        on = 'true' if i == 0 else 'false'
        dslides += (f'<div class="mgn-moment mgn-moment-photo-slide" data-on="{on}">'
                    f'<img class="mgn-moment-photo" src="assets/hobbies/edits/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                    f'<div class="mgn-moment-copy"><div class="mgn-moment-title">{title}</div>'
                    f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        ddots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
        dbig += (f'<div class="mgn-moment-big" data-on="{on}">'
                 f'<img src="assets/hobbies/edits/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                 f'<div class="mgn-moment-big-copy"><div class="mgn-moment-title">{title}</div>'
                 f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        dbigdots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
    ddialog_html = ('<dialog class="mgn-moment-dialog" data-moment-dialog aria-label="Editing moments, big screen">'
                    '<div class="mgn-moment-dialog-head"><span>Editing moments</span>'
                    f'<span class="mgn-moment-count" data-moment-count>1 / {len(editing)}</span>'
                    '<button type="button" class="mgn-moment-close" data-moment-close aria-label="Close slideshow">✕</button></div>'
                    '<div class="mgn-moment-stage">' + dbig +
                    '<button type="button" class="mgn-moment-nav" data-moment-prev aria-label="Previous photo">‹</button>'
                    '<button type="button" class="mgn-moment-nav mgn-moment-nav-next" data-moment-next aria-label="Next photo">›</button></div>'
                    '<div class="mgn-moment-big-dots" role="group" aria-label="Editing moments">' + dbigdots + '</div></dialog>')
    editing_html = ('<div class="mgn-moments" data-moments>' + dslides +
                    '<div class="mgn-moment-dots" role="group" aria-label="Editing moments">' + ddots + '</div>'
                    '<div class="mgn-status" style="color:#fff"><span>9:41</span><i><s></s>'
                    '<b><u style="width:100%;background:#34c759"></u></b></i></div>' + ddialog_html + '</div>')
    s = sub_re(s, r'<img class="mgn-scr-img" src="assets/hobbies/editing\.svg"[^>]*/>.*?(?=</div><span class="mgn-island">)',
               lambda m: editing_html, 'hobby-editing', flags=re.S)
    # Music card screen -> same photo slideshow treatment (user-supplied
    # Spotify screenshots processed under assets/hobbies/music/)
    music = [
        ('track1.jpg', '50% 50%', 'Until I Found You by Stephen Sanchez album cover', 'Until I Found You', 'Stephen Sanchez, on repeat.', 'Stephen Sanchez'),
        ('track2.jpg', '50% 50%', 'Ajab Si by KK and Vishal-Shekhar, film still', 'Ajab Si', 'KK, Vishal-Shekhar.', 'KK, Vishal-Shekhar'),
        ('track3.jpg', '50% 50%', 'Abhi Na Jao Chhod Kar from Hum Dono by Asha Bhosle and Mohammed Rafi', 'Abhi Na Jao Chhod Kar', 'Asha Bhosle, Mohammed Rafi.', 'Asha Bhosle, Mohammed Rafi'),
        ('track4.jpg', '50% 50%', 'Yeh Raaten Yeh Mausam from Dilli ka Thug by Kishore Kumar and Asha Bhosle', 'Yeh Raaten Yeh Mausam', 'Kishore Kumar, Asha Bhosle.', 'Kishore Kumar, Asha Bhosle'),
        ('track5.jpg', '50% 50%', 'Ajib Dastan Hai Yeh by Lata Mangeshkar, Dil Apna Aur Preet Parai poster', 'Ajib Dastan Hai Yeh', 'Lata Mangeshkar.', 'Lata Mangeshkar'),
        ('track6.jpg', '50% 50%', 'Main Tumhara by A.R. Rahman and Jonita Gandhi', 'Main Tumhara', 'A.R. Rahman, Jonita Gandhi.', 'A.R. Rahman, Jonita Gandhi'),
    ]
    mslides = ''
    mdots = ''
    mbig = ''
    mbigdots = ''
    for i, (file, pos, lab, title, subtitle, artist) in enumerate(music):
        on = 'true' if i == 0 else 'false'
        mslides += (f'<div class="mgn-moment mgn-moment-photo-slide" data-on="{on}">'
                    f'<img class="mgn-moment-photo" src="assets/hobbies/music/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                    f'<div class="mgn-moment-copy"><div class="mgn-moment-title">{title}</div>'
                    f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        mdots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
        mbig += (f'<div class="mgn-moment-big" data-on="{on}" data-ptitle="{H.escape(artist, quote=True)} - {H.escape(title, quote=True)}">'
                 f'<img src="assets/hobbies/music/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                 f'<div class="mgn-moment-big-copy"><div class="mgn-moment-title">{title}</div>'
                 f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        mbigdots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
    mplayer_html = ('<div class="mgn-music-overlay" data-music-player>'
                    '<div class="mgn-music-overlay-title" data-music-title>Stephen Sanchez - Until I Found You</div>'
                    '<div class="mgn-music-overlay-row">'
                    '<button type="button" class="mgn-audioc-play" data-music-play aria-label="Play or pause">▶</button>'
                    '<div class="mgn-audioc-wave" data-music-wave role="slider" aria-label="Seek"></div>'
                    '<div class="mgn-audioc-time" data-music-time>00:00-00:00</div></div>'
                    '<div class="mgn-music-overlay-actions">'
                    '<a class="mgn-audioc-pill mgn-music-glasspill" data-music-download href="assets/hobbies/music/audio/track1.mp4" download>⇩ Download</a>'
                    '<button type="button" class="mgn-audioc-pill mgn-music-glasspill" data-music-share>Share</button></div></div>')
    mdialog_html = ('<dialog class="mgn-moment-dialog" data-moment-dialog aria-label="Music moments, big screen">'
                    '<div class="mgn-moment-dialog-head"><span>Music moments</span>'
                    f'<span class="mgn-moment-count" data-moment-count>1 / {len(music)}</span>'
                    '<button type="button" class="mgn-moment-close" data-moment-close aria-label="Close slideshow">✕</button></div>'
                    '<div class="mgn-moment-stage">' + mbig +
                    '<video class="mgn-music-video" data-music-audio playsinline preload="none" poster="assets/hobbies/music/track1.jpg"></video>'
                    + mplayer_html +
                    '<button type="button" class="mgn-moment-nav" data-moment-prev aria-label="Previous song">‹</button>'
                    '<button type="button" class="mgn-moment-nav mgn-moment-nav-next" data-moment-next aria-label="Next song">›</button></div>'
                    '<div class="mgn-music-note" data-music-note></div>' +
                    '<div class="mgn-moment-big-dots" role="group" aria-label="Music moments">' + mbigdots + '</div></dialog>')
    music_html = ('<div class="mgn-moments" data-moments>' + mslides +
                  '<div class="mgn-moment-dots" role="group" aria-label="Music moments">' + mdots + '</div>'
                  '<div class="mgn-status" style="color:#fff"><span>9:41</span><i><s></s>'
                  '<b><u style="width:100%;background:#34c759"></u></b></i></div>' + mdialog_html + '</div>')
    s = sub_re(s, r'<img class="mgn-scr-img mgn-scr-shot" src="assets/hobbies/music\.svg"[^>]*/>.*?(?=</div><span class="mgn-island">)',
               lambda m: music_html, 'hobby-music', flags=re.S)
    # Building card -> Sketching photo slideshow (user-supplied sketches in
    # assets/hobbies/sketch/, curated best-of with duplicates removed;
    # click opens the big-screen slideshow like the other hobby cards)
    sketch = [
        ('sketch1.jpg', '50% 50%', 'Pencil sketch of expressive eyes with tears', 'Eyes', 'Pencil, patience, detail.'),
        ('sketch2.jpg', '50% 50%', 'Spider-Man mask studies in pencil', 'Spider-Man studies', 'Masks, from every angle.'),
        ('sketch3.jpg', '50% 50%', 'Pencil portrait of Charlie Chaplin', 'Chaplin', 'The little tramp, in graphite.'),
        ('sketch4.jpg', '50% 50%', 'Split portrait of Tony Stark and Iron Man in pencil', 'Iron Man', 'Tony Stark, half in armour.'),
        ('sketch5.jpg', '50% 50%', 'Detailed pencil drawing of a dragon', 'Dragon', 'Fire, drawn line by line.'),
        ('sketch6.jpg', '50% 50%', 'Pencil drawing of child Krishna playing the flute', 'Little Krishna', 'Flute, mischief and all.'),
        ('sketch7.jpg', '50% 50%', 'Three pencil panels telling a scene from the Ramayan', 'Ramayan panels', 'A story in three frames.'),
        ('sketch8.jpg', '50% 50%', 'Pencil portrait of Wednesday Addams', 'Wednesday', 'Ink-dark and delightful.'),
        ('sketch9.jpg', '50% 50%', 'A clipboard page covered in doodles and small sketches', 'Doodle sheet', 'Ideas, everywhere at once.'),
    ]
    kslides = ''
    kdots = ''
    kbig = ''
    kbigdots = ''
    for i, (file, pos, lab, title, subtitle) in enumerate(sketch):
        on = 'true' if i == 0 else 'false'
        kslides += (f'<div class="mgn-moment mgn-moment-photo-slide" data-on="{on}">'
                    f'<img class="mgn-moment-photo" src="assets/hobbies/sketch/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                    f'<div class="mgn-moment-copy"><div class="mgn-moment-title">{title}</div>'
                    f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        kdots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
        kbig += (f'<div class="mgn-moment-big" data-on="{on}">'
                 f'<img src="assets/hobbies/sketch/{file}" alt="{H.escape(lab, quote=True)}" loading="lazy" decoding="async" draggable="false" style="object-position:{pos}"/>'
                 f'<div class="mgn-moment-big-copy"><div class="mgn-moment-title">{title}</div>'
                 f'<div class="mgn-moment-sub">{subtitle}</div></div></div>')
        kbigdots += f'<button type="button" data-goto="{i}" data-on="{on}" aria-label="{H.escape(lab, quote=True)}"></button>'
    kdialog_html = ('<dialog class="mgn-moment-dialog" data-moment-dialog aria-label="Sketching moments, big screen">'
                    '<div class="mgn-moment-dialog-head"><span>Sketching moments</span>'
                    f'<span class="mgn-moment-count" data-moment-count>1 / {len(sketch)}</span>'
                    '<button type="button" class="mgn-moment-close" data-moment-close aria-label="Close slideshow">✕</button></div>'
                    '<div class="mgn-moment-stage">' + kbig +
                    '<button type="button" class="mgn-moment-nav" data-moment-prev aria-label="Previous photo">‹</button>'
                    '<button type="button" class="mgn-moment-nav mgn-moment-nav-next" data-moment-next aria-label="Next photo">›</button></div>'
                    '<div class="mgn-moment-big-dots" role="group" aria-label="Sketching moments">' + kbigdots + '</div></dialog>')
    sketch_html = ('<div class="mgn-moments" data-moments>' + kslides +
                   '<div class="mgn-moment-dots" role="group" aria-label="Sketching moments">' + kdots + '</div>'
                   '<div class="mgn-status" style="color:#fff"><span>9:41</span><i><s></s>'
                   '<b><u style="width:100%;background:#34c759"></u></b></i></div>' + kdialog_html + '</div>')
    s = sub_re(s, r'<div class="mgn-collage">.*?(?=</div><span class="mgn-island">)',
               lambda m: sketch_html, 'hobby-sketch', flags=re.S)
    seg['hobbies'] = s

    # ---------------- blog (Medium, generated from evidence/blog.json) ----------------
    blog_data = json.loads((ROOT / 'evidence/blog.json').read_text(encoding='utf-8'))
    def _split_word(w):
        return '<span class="mgn-w" aria-hidden="true">' + ''.join(f'<span class="mgn-c"><span class="mgn-ci">{esc(ch)}</span></span>' for ch in w) + '</span>'
    blog_title = '<span class="mgn-split" aria-label="Blog" role="text">' + _split_word('Blog') + '</span>'
    cards_html = ''
    for post in blog_data['posts']:
        img_html = (f'<div class="mgn-blog-media"><img src="{esc(post["image"])}" alt="" loading="lazy" decoding="async" draggable="false"/></div>' if post.get('image') else '')
        cards_html += (f'<a class="mgn-blog-card" href="{esc(post["link"])}" target="_blank" rel="noreferrer">'
                       f'{img_html}<div class="mgn-blog-body"><div class="mgn-blog-meta">{esc(post["date"])} · {esc(post["read"])}</div>'
                       f'<h3>{esc(post["title"])}</h3><p>{esc(post["excerpt"])}</p>'
                       f'<span class="mgn-blog-go mgn-hand">read on Medium <svg viewBox="0 0 34 16" aria-hidden="true"><path d="M2 8h28M24 2l7 6-7 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'
                       f'</div></a>')
    blog_sheet = ('<section class="mgn-sheet mgn-blogsheet" data-tone="paper" data-sheet="blog" data-sec="" data-label="blog">'
                  '<div class="mgn-grain" aria-hidden="true"></div><div class="mgn-blog">'
                  '<div class="mgn-blog-head"><div class="mgn-hd"><h2 class="mgn-display mgn-h2">' + blog_title + '</h2>'
                  '<svg class="mgn-uline" viewBox="0 0 300 26" aria-hidden="true"><path class="mgn-morph mgn-draw" pathLength="1" d="M4 15C80 12 160 12 296 13" data-from="M4 15C80 12 160 12 296 13" data-to="M4 15C80 12 160 12 296 13"></path></svg></div>'
                  '<div class="mgn-blog-note mgn-hand" data-ink="true"><span class="mgn-write">Notes from building and breaking AI systems</span></div></div>'
                  '<div class="mgn-blog-grid">' + cards_html + '</div>'
                  '<div class="mgn-blog-foot"><a class="mgn-blog-all mgn-hand" href="https://medium.com/@saket0x07" target="_blank" rel="noreferrer">all posts on Medium <svg viewBox="0 0 34 16" aria-hidden="true"><path d="M2 8h28M24 2l7 6-7 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a></div>'
                  '</div></section>')
    # insert sheet right before the thanks sheet (thanks is a segment later in the doc)
    s = seg['thanks']
    seg['thanks'] = blog_sheet + s
    # ---------------- thanks ----------------
    s = seg['thanks']
    s = sub(s, 'src="assets/prabhal-selfie.jpg"', 'src="assets/Saket%20selfie.png"', 'thanks-avatar')
    closings = [
        "I started with rough wireframes and UI design, then moved into code, data analysis and machine learning. Along the way I built web apps, edited videos and drafted content that actually lands. Lately it's been all about prompting and going deeper into language models. What I find most interesting now isn't just making AI work.",
        "It's understanding why it works, spotting when it fails, and making it better.",
        "If your work sits where AI meets engineering, I'd like to connect.",
    ]
    # replace the three closing paragraphs (p elements after the email/links block)
    # paragraphs are the <p> elements containing the origin story text; replace in order by known starts
    starts_old = ['Long ago, though not so very long', 'One evening he wandered down', 'He is still walking that path']
    paras = list(re.finditer(r'<p(?=[\s>])([^>]*)>(.*?)</p>', s, flags=re.S))
    story_paras = [m for m in paras if any(m.group(2).strip().startswith(x) for x in starts_old) or 'Long ago' in m.group(2)]
    if len(story_paras) >= 3:
        out, last = [], 0
        for m, txt in zip(story_paras[:3], closings):
            out.append(s[last:m.start()])
            out.append(f'<p{m.group(1)}>{esc(txt)}</p>')
            last = m.end()
        out.append(s[last:])
        s = ''.join(out)
    else:
        WARN.append(f'thanks story paras found {len(story_paras)}')
        # fallback plain replaces
        s = sub(s, 'Long ago, though not so very long, a boy from the green hills of Northeast India spent his days listening to the quiet language of living things: genes, proteins and the small machinery of cells.', closings[0], 'thanks-p1-fallback')
    # third link X -> Email
    s = sub_re(s, r'<a href="https://x\.com/prabhalmac"[^>]*>X(?=<svg)', '<a href="mailto:saketgupta2707@gmail.com" target="_blank" rel="noreferrer">Email', 'thanks-link-email')
    # add X link just before Email (same hand-drawn mark svg as the Email link)
    def _add_x(m):
        svg = m.group(1)
        return ('<a href="https://x.com/saket0x07" target="_blank" rel="noreferrer">X' + svg + '</a>'
                '<a href="mailto:saketgupta2707@gmail.com" target="_blank" rel="noreferrer">Email' + svg)
    s = sub_re(s, r'<a href="mailto:saketgupta2707@gmail\.com" target="_blank" rel="noreferrer">Email(<svg.*?</svg>)', _add_x, 'thanks-link-x', flags=re.S)
    seg['thanks'] = s

    # ---------------- reassemble ----------------
    segmap = seg
    # case-3 was appended to segs list as new entry (seg dict updated above for others)
    ordered = []
    for name in order:
        ordered.append(segmap[name])
    doc_new = prefix + ''.join(ordered)
    # menu: add Blog as item 11 (Thank you becomes 12) — clone the Thank you li
    _lis = list(re.finditer(r'<li><button[^>]*><small>(\d+)</small>.*?</button></li>', doc_new, re.S))
    if len(_lis) >= 11:
        _last = _lis[-1]
        _blog_li = re.sub(r'<small>\d+</small>', '<small>11</small>', _last.group(0))
        _blog_li = re.sub(r'<span class="mgn-mk">.*?</span>', '<span class="mgn-mk">Blog<svg class="mgn-mark" aria-hidden="true" viewBox="0 0 2 12" style="left:-1px;top:-6px;width:2px;height:12px"><path class="mgn-draw" pathLength="1" d="M2 9C1 5 1 3 1 3Q1 9 0 11"></path></svg></span>', _blog_li, flags=re.S)
        _new_last = re.sub(r'<small>\d+</small>', '<small>12</small>', _last.group(0), count=1)
        doc_new = doc_new[:_last.start()] + _blog_li + _new_last + doc_new[_last.end():]
    # dash cleanup (user request): no em-dashes in built copy. Applied to
    # everything except <script> contents (embedded flow JSON keeps its
    # separators for parsing); numeric/date en-dashes are kept.
    def _dash_clean(part):
        part = part.replace('Certifications</b> —', 'Certifications</b>:')
        part = re.sub(r'\b(\d{2}) — ', r'\g<1> · ', part)
        part = part.replace(' — ', ', ')
        part = re.sub(r'>( )— ', '> ', part)
        return part
    _chunks = re.split(r'(<script\b[^>]*>.*?</script>)', doc_new, flags=re.S)
    doc_new = ''.join(c if c.startswith('<script') else _dash_clean(c) for c in _chunks)
    # script tags: add qrcode before gsap
    doc_new = doc_new.replace('<script src="js/gsap.min.js">', '<script src="js/qrcode.min.js"></script>\n<script src="js/gsap.min.js">', 1)
    IDX.write_text(doc_new, encoding='utf-8')
    print(f'updated index.html ({len(doc_new)} bytes)')
    if WARN:
        print('WARNINGS:')
        for w in WARN:
            print(' -', w)
    else:
        print('no warnings')


if __name__ == '__main__':
    main()
