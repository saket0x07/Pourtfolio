#!/usr/bin/env python3
"""Assemble the recreation site from REA evidence of the origin page.

Inputs (evidence/origin/):
  index.html   - origin HTML captured 2026-12-07 (Next.js SSR output)
  main.css     - origin stylesheet chunk (Tailwind preflight + utilities)
  style-0.css  - origin embedded design system (.mgn-*)
  style-1.css  - origin embedded phone-demo styles (.pd-*, repeated 3x in origin)

Outputs (project root):
  index.html, css/base.css, css/style.css
JS behaviour lives in js/main.js (hand-written, not generated here).

Re-running this after refreshing evidence/origin/ rebuilds the static site
with the same fonts, palette, layout and animations as the origin.
Content/copy edits for later phases should be made in js/main.js-driven
markup = the generated index.html; simplest workflow is: edit the generated
index.html directly once built, and only re-run this script to re-sync
design/structure from a fresh origin capture.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = ROOT / "evidence" / "origin"


def main() -> None:
    html = (ORIGIN / "index.html").read_text(encoding="utf-8")

    title_m = re.search(r"<title>(.*?)</title>", html, re.S)
    desc_m = re.search(r'<meta name="description" content="([^"]*)"', html)
    title = title_m.group(1) if title_m else "Saket Gupta · Portfolio"
    description = desc_m.group(1) if desc_m else ""

    # --- body markup: the mgn-root subtree, up to the first <script> ---
    root_at = html.find('class="mgn-root"')
    start = html.rfind("<div", 0, root_at)
    end = html.find("<script", start)
    fragment = html[start:end]

    # embedded <style> blocks move to css/style.css (linked, not inline)
    fragment = re.sub(r"<style[^>]*>.*?</style>", "", fragment, flags=re.S)
    # drop any stray preload <link>s inside the fragment
    fragment = re.sub(r"<link[^>]*>", "", fragment)
    # React SSR text-separator comments
    fragment = fragment.replace("<!-- -->", "")
    # origin-absolute asset URLs -> local assets/
    fragment = re.sub(r'(src|href|poster)="/(?!/)', r'\1="assets/', fragment)
    fragment = re.sub(r'srcset="([^"]*)"',
                      lambda m: 'srcset="' + m.group(1).replace('="/', '="assets/').replace(", /", ", assets/") + '"',
                      fragment)

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="icon" type="image/jpeg" href="assets/favicon.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@400;500;600;700&amp;family=DM+Serif+Display:ital@0;1&amp;family=Poppins:wght@300;400;500;600&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/base.css">
<link rel="stylesheet" href="css/style.css">
<script>document.documentElement.classList.add('js');</script>
</head>
<body>
{fragment}
<script src="js/gsap.min.js"></script>
<script src="js/ScrollTrigger.min.js"></script>
<script src="js/main.js"></script>
</body>
</html>
"""

    (ROOT / "css").mkdir(exist_ok=True)
    (ROOT / "index.html").write_text(doc, encoding="utf-8")
    (ROOT / "css" / "base.css").write_text((ORIGIN / "main.css").read_text(encoding="utf-8"), encoding="utf-8")

    style0 = (ORIGIN / "style-0.css").read_text(encoding="utf-8")
    style1 = (ORIGIN / "style-1.css").read_text(encoding="utf-8")
    enhancements = """
/* --- recreation enhancements (js/main.js): initial states for JS-driven reveals.
       Applied only when JS runs (.js on <html>) so the no-JS page shows final state. --- */
.js .mgn-split .mgn-ci,
.js .mgn-title .mgn-ci {
  transform: translateY(115%) rotate(3deg);
  transition: transform .8s cubic-bezier(.19,.72,.22,1);
}
.js .mgn-split .mgn-ci.is-in,
.js .mgn-title .mgn-ci.is-in { transform: none; }
@media (prefers-reduced-motion: reduce) {
  .js .mgn-split .mgn-ci,
  .js .mgn-title .mgn-ci { transform: none !important; transition: none; }
}
/* content-update additions: QR dial + text-mark tool tiles */
#qrbox { width: 100%; aspect-ratio: 1; display: grid; place-items: center; }
#qrbox img, #qrbox canvas, #qrbox table { width: 100% !important; height: auto !important; }
.mgn-tool-mark {
  display: flex; align-items: center; justify-content: center;
  width: 58%; height: 58%; font-weight: 600; font-size: clamp(10px, 1.5cqi, 15px);
  line-height: 1; text-align: center; pointer-events: none;
}
/* wider level column so 'professional' / 'conversational' fit beside the bar */
.mgn-lang { grid-template-columns: 6.5em 7.5em minmax(0, 1fr); }
/* skills sheet fits one screen: tighter padding/heading, smaller ring,
   intro+toolkit on one row, skill list full-width in 4 columns */
.mgn-sheet[data-sheet="skills"] { padding-top: 52px; padding-bottom: 24px; }
.mgn-sheet[data-sheet="skills"] .mgn-h2 { font-size: clamp(48px, 6.2cqi, 92px); }
.mgn-sheet[data-sheet="skills"] .mgn-tools.is-scatter { width: min(100%, 475px); margin-top: 12px; }
.mgn-sheet[data-sheet="skills"] .mgn-tool { width: clamp(42px, 3.9cqi, 56px); }
.mgn-sheet[data-sheet="skills"] .mgn-skills-low { grid-template-columns: 1fr; gap: 12px; margin-top: 20px; }
.mgn-sheet[data-sheet="skills"] .mgn-skills-low > div { display: flex; align-items: center; gap: 28px; }
.mgn-sheet[data-sheet="skills"] .mgn-skills-low > div .mgn-p { margin: 0; }
.mgn-sheet[data-sheet="skills"] .mgn-skill-list { columns: 4; column-gap: 26px; }
.mgn-sheet[data-sheet="skills"] .mgn-skill-list li { padding: 4px 0 4px 16px; font-size: clamp(12px, .95cqi, 14px); }
@media (max-width: 700px) {
  .mgn-sheet[data-sheet="skills"] .mgn-skill-list { columns: 2; }
  .mgn-sheet[data-sheet="skills"] .mgn-skills-low > div { flex-direction: column; align-items: flex-start; gap: 8px; }
}
@media (max-width: 480px) {
  .mgn-sheet[data-sheet="skills"] .mgn-skill-list { columns: 1; }
}
/* project titles on one line inside their half-width column */
.mgn-case-title { font-size: clamp(30px, 4cqi, 70px); line-height: .95; }
.mgn-case-title .mgn-split { white-space: nowrap; }
.mgn-case-title .mgn-w { white-space: nowrap; }

/* --- interactive workflow diagram (Agent Harness RHS) ---------------------
   The SVG is lifted from agent-eval-harness-workflow.html by
   scripts/extract-workflow.py; these rules restate the workflow page's
   "classic" light-theme diagram styles inside our own scope. */
.mgn-flow{
  --flow-mask:#fff; --flow-grid:#e9edf2;
  --flow-text:#111827; --flow-muted:#5b6474;
  --flow-lane:rgba(248,250,252,.65); --flow-lane-stroke:#cbd5e1;
  --flow-arrow:#64748b; --flow-arrow-em:#059669; --flow-arrow-sec:#b43b57; --flow-arrow-dash:#6d4fc2;
  --flow-frontend:#0891b2; --flow-backend:#059669; --flow-database:#7c3aed; --flow-cloud:#d97706;
  --flow-security:#e11d48; --flow-messagebus:#ea580c; --flow-external:#64748b;
  position:relative; display:flex; flex-direction:column; width:100%; max-width:680px; margin:0 auto;
  background:#fbf8f1; border:1px solid color-mix(in oklab,var(--mgn-ink) 18%,var(--mgn-paper));
  border-radius:16px; overflow:hidden; box-shadow:0 26px 54px -40px rgba(24,24,30,.55);
}
.mgn-flow-bar{display:flex; align-items:center; gap:10px; padding:9px 13px; border-bottom:1px solid color-mix(in oklab,var(--mgn-ink) 12%,var(--mgn-paper)); background:color-mix(in oklab,var(--mgn-ink) 4%,#fbf8f1)}
.mgn-flow-kicker{font-size:10.5px; letter-spacing:.09em; text-transform:uppercase; font-weight:600; color:color-mix(in oklab,var(--mgn-ink) 62%,var(--mgn-paper))}
.mgn-flow-actions{margin-left:auto; display:flex; align-items:center; gap:3px}
.mgn-flow-btn{display:inline-flex; align-items:center; gap:5px; padding:4px 9px; border-radius:999px; font-size:11px; letter-spacing:.02em; color:var(--mgn-ink); border:1px solid transparent; transition:background .2s,border-color .2s,color .2s}
.mgn-flow-btn:hover,.mgn-flow-btn:focus-visible{background:#fff; border-color:color-mix(in oklab,var(--mgn-ink) 18%,var(--mgn-paper))}
.mgn-flow-btn[aria-pressed=true]{background:var(--mgn-pen); border-color:var(--mgn-pen); color:#fff}
.mgn-flow-tour-icon{font-size:9px; line-height:1}
.mgn-flow-zoom{width:24px; height:24px; padding:0; justify-content:center; font-size:14px; line-height:1}
.mgn-flow-canvas{position:relative; overflow:hidden; cursor:grab; touch-action:none; background:var(--flow-mask)}
.mgn-flow-canvas:active{cursor:grabbing}
.mgn-flow-canvas svg{display:block; width:100%; height:auto; font-family:var(--mgn-body)}
.mgn-flow-foot{padding:11px 14px 12px; border-top:1px solid color-mix(in oklab,var(--mgn-ink) 12%,var(--mgn-paper)); background:color-mix(in oklab,var(--mgn-ink) 3%,#fbf8f1); min-height:64px}
.mgn-flow-detail{margin:0; font-size:12px; line-height:1.55; color:color-mix(in oklab,var(--mgn-ink) 80%,var(--mgn-paper))}
.mgn-flow-detail b{font-weight:600; color:var(--mgn-ink)}
.mgn-flow-kind{display:inline-block; margin-left:7px; padding:0 7px; border-radius:999px; font-size:9.5px; letter-spacing:.06em; text-transform:uppercase; border:1px solid color-mix(in oklab,var(--mgn-ink) 24%,var(--mgn-paper)); color:color-mix(in oklab,var(--mgn-ink) 70%,var(--mgn-paper)); vertical-align:1px}
.mgn-flow-ctx{display:block; margin-top:2px; font-size:11px; color:color-mix(in oklab,var(--mgn-ink) 55%,var(--mgn-paper))}
.mgn-flow-src{display:flex; flex-wrap:wrap; gap:3px 16px; margin:7px 0 0; font-size:11px}
.mgn-flow-src span{color:color-mix(in oklab,var(--mgn-ink) 62%,var(--mgn-paper))}

/* diagram surface (origin: classic preset, light theme) */
.mgn-flow svg text{font-family:inherit}
.mgn-flow .c-mask{fill:var(--flow-mask); stroke:none}
.mgn-flow .c-grid{stroke:var(--flow-grid); fill:none}
.mgn-flow .c-lane{fill:var(--flow-lane); stroke:var(--flow-lane-stroke); stroke-dasharray:none}
.mgn-flow .c-security-group{fill:transparent; stroke:color-mix(in srgb,var(--flow-security) 58%,var(--flow-lane-stroke)); stroke-dasharray:4 3}
.mgn-flow .c-frontend{fill:color-mix(in srgb,var(--flow-frontend) 15%,var(--flow-mask)); stroke:var(--flow-frontend)}
.mgn-flow .c-backend{fill:color-mix(in srgb,var(--flow-backend) 18%,var(--flow-mask)); stroke:var(--flow-backend)}
.mgn-flow .c-database{fill:color-mix(in srgb,var(--flow-database) 20%,var(--flow-mask)); stroke:var(--flow-database)}
.mgn-flow .c-cloud{fill:color-mix(in srgb,var(--flow-cloud) 18%,var(--flow-mask)); stroke:var(--flow-cloud)}
.mgn-flow .c-security{fill:color-mix(in srgb,var(--flow-security) 15%,var(--flow-mask)); stroke:var(--flow-security)}
.mgn-flow .c-messagebus{fill:color-mix(in srgb,var(--flow-messagebus) 15%,var(--flow-mask)); stroke:var(--flow-messagebus)}
.mgn-flow .c-external{fill:color-mix(in srgb,var(--flow-external) 18%,var(--flow-mask)); stroke:var(--flow-external)}
.mgn-flow .a-default{stroke:var(--flow-arrow); fill:none}
.mgn-flow .a-emphasis{stroke:var(--flow-arrow-em); fill:none}
.mgn-flow .a-security{stroke:var(--flow-arrow-sec); fill:none; stroke-dasharray:5,5}
.mgn-flow .a-dashed{stroke:var(--flow-arrow-dash); fill:none; stroke-dasharray:4,4}
.mgn-flow .m-default{fill:var(--flow-arrow)}
.mgn-flow .m-emphasis{fill:var(--flow-arrow-em)}
.mgn-flow .m-security{fill:var(--flow-arrow-sec)}
.mgn-flow .m-dashed{fill:var(--flow-arrow-dash)}
.mgn-flow .t-primary{fill:var(--flow-text)}
.mgn-flow .t-muted{fill:var(--flow-muted)}
.mgn-flow .t-backend{fill:var(--flow-backend)}
.mgn-flow .t-database{fill:var(--flow-database)}
.mgn-flow .t-messagebus{fill:var(--flow-messagebus)}
.mgn-flow .t-security{fill:var(--flow-security)}
.mgn-flow .t-edge-emphasis{fill:var(--flow-arrow-em)}
.mgn-flow .t-edge-dashed{fill:var(--flow-arrow-dash)}
.mgn-flow .t-edge-security{fill:var(--flow-arrow-sec)}
.mgn-flow .semantic-sigil{fill:none; stroke:currentColor; stroke-width:1.35; stroke-linecap:round; stroke-linejoin:round; opacity:.76; pointer-events:none}
.mgn-flow .semantic-sigil>*{vector-effect:non-scaling-stroke}
.mgn-flow .semantic-sigil .sigil-fill{fill:currentColor; stroke:none}
.mgn-flow .s-backend{color:var(--flow-backend)}
.mgn-flow .s-database{color:var(--flow-database)}
.mgn-flow .s-frontend{color:var(--flow-frontend)}
.mgn-flow .s-cloud{color:var(--flow-cloud)}
.mgn-flow .s-security{color:var(--flow-security)}
.mgn-flow .s-messagebus{color:var(--flow-messagebus)}
.mgn-flow .s-external{color:var(--flow-external)}
.mgn-flow [data-node-id]>rect:not(.c-mask){stroke-width:1.25px}
.mgn-flow [data-graph-role=structural-frame-label-mask]{rx:5px; fill:color-mix(in srgb,var(--flow-cloud) 10%,var(--flow-mask)); stroke:color-mix(in srgb,var(--flow-cloud) 38%,var(--flow-mask)); stroke-width:.8px}
.mgn-flow .phase-rule{opacity:.5; stroke-dasharray:none}
.mgn-flow .phase-chip{stroke:var(--flow-lane-stroke); stroke-width:.75px}
.mgn-flow g[data-edge-from]>rect.c-mask{rx:7px; stroke:var(--flow-lane-stroke); stroke-width:.75px}

/* interaction states */
.mgn-flow [data-node-id]{cursor:pointer; transition:opacity .25s ease}
.mgn-flow [data-node-id]>rect:not(.c-mask){transition:stroke-width .2s ease,filter .2s ease}
.mgn-flow [data-node-id]:hover>rect:not(.c-mask),
.mgn-flow [data-node-id]:focus-visible>rect:not(.c-mask),
.mgn-flow [data-node-id].is-hot>rect:not(.c-mask){stroke-width:2.2px; filter:drop-shadow(0 2px 6px rgba(17,24,39,.18))}
.mgn-flow [data-edge-id]{transition:opacity .25s ease,stroke-width .2s ease}
.mgn-flow[data-focus=true] [data-node-id]{opacity:.32}
.mgn-flow[data-focus=true] [data-node-id].is-hot{opacity:1}
.mgn-flow[data-focus=true] [data-edge-id]{opacity:.13}
.mgn-flow[data-focus=true] [data-edge-id].is-hot{opacity:1}
.mgn-flow [data-node-id].is-sel>rect:not(.c-mask){stroke-width:2.6px}
@keyframes mgn-flow-glow{from{filter:drop-shadow(0 0 0 rgba(125,132,239,0))}to{filter:drop-shadow(0 0 7px rgba(125,132,239,.8))}}
.mgn-flow [data-node-id].is-step>rect:not(.c-mask){animation:mgn-flow-glow 1s ease-in-out infinite alternate}
@media (prefers-reduced-motion:reduce){
  .mgn-flow [data-node-id],.mgn-flow [data-edge-id],.mgn-flow [data-node-id]>rect:not(.c-mask){transition:none}
  .mgn-flow [data-node-id].is-step>rect:not(.c-mask){animation:none; stroke-width:2.6px}
}
@container (max-width:520px){
  .mgn-flow-kicker{font-size:9.5px}
  .mgn-flow-btn{font-size:10px; padding:3px 7px}
  .mgn-flow-zoom{width:22px; height:22px}
}

/* Agent Harness sheet: give the interactive diagram more of the spread */
@container (min-width:861px){
  .mgn-case-wrap[data-sheet="case-0"] .mgn-case{grid-template-columns:minmax(0,.86fr) minmax(0,1.25fr)}
  .mgn-case-wrap[data-sheet="case-0"] .mgn-demo-slot{max-width:none}
  /* case-1 is flipped (copy on the right), so the wider column is the first one */
  .mgn-case-wrap[data-sheet="case-1"] .mgn-case{grid-template-columns:minmax(0,1.25fr) minmax(0,.86fr)}
  .mgn-case-wrap[data-sheet="case-1"] .mgn-demo-slot{max-width:none}
}

/* expanded diagram window */
.mgn-flow-dialog{width:min(1180px,94vw); max-width:none; height:min(93vh,1040px); margin:auto; padding:0; border:1px solid color-mix(in oklab,var(--mgn-ink) 22%,var(--mgn-paper)); border-radius:18px; background:#f6f1e7; color:var(--mgn-ink); box-shadow:0 50px 140px -50px rgba(10,10,20,.6); overflow:hidden}
.mgn-flow-dialog::backdrop{background:rgba(18,18,24,.62); backdrop-filter:blur(3px)}
.mgn-flow-dialog[open]{display:flex; flex-direction:column}
.mgn-flow-dialog-head{display:flex; align-items:center; gap:12px; padding:11px 16px; border-bottom:1px solid color-mix(in oklab,var(--mgn-ink) 12%,var(--mgn-paper)); background:color-mix(in oklab,var(--mgn-ink) 4%,#fbf8f1); flex:none}
.mgn-flow-dialog-close{margin-left:auto; width:30px; height:30px; border-radius:999px; display:grid; place-items:center; font-size:13px; border:1px solid transparent; transition:background .2s,border-color .2s}
.mgn-flow-dialog-close:hover,.mgn-flow-dialog-close:focus-visible{background:#fff; border-color:color-mix(in oklab,var(--mgn-ink) 18%,var(--mgn-paper))}
.mgn-flow-dialog-scroll{flex:1; min-height:0; overflow:auto; padding:clamp(12px,1.8vw,26px); display:flex; flex-direction:column; gap:22px; scrollbar-width:thin; overscroll-behavior:contain}
.mgn-flow-dialog-stage .mgn-flow{max-width:none; box-shadow:none}
.mgn-flow.is-expanded{max-width:none}
.mgn-flow.is-expanded [data-flow-expand]{display:none}
html.mgn-flow-lock{overflow:hidden}
.mgn-flow-data-title{margin:2px 0 10px; font-size:13px; letter-spacing:.04em; text-transform:uppercase; font-weight:600; color:color-mix(in oklab,var(--mgn-ink) 80%,var(--mgn-paper)); display:flex; align-items:baseline; gap:10px; flex-wrap:wrap}
.mgn-flow-data-title span{font-size:11px; letter-spacing:.02em; text-transform:none; font-weight:400; color:color-mix(in oklab,var(--mgn-ink) 55%,var(--mgn-paper))}
.mgn-flow-data-grid{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px}
.mgn-flow-card{background:#fbf8f1; border:1px solid color-mix(in oklab,var(--mgn-ink) 14%,var(--mgn-paper)); border-radius:12px; padding:13px 16px}
.mgn-flow-card h3{margin:0 0 7px; font-size:13.5px; font-weight:600}
.mgn-flow-card ul{margin:0; padding-left:17px; font-size:12.5px; line-height:1.55; color:color-mix(in oklab,var(--mgn-ink) 78%,var(--mgn-paper))}
.mgn-flow-card li+li{margin-top:5px}
.mgn-flow-node-list{list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px}
.mgn-flow-node{background:#fbf8f1; border:1px solid color-mix(in oklab,var(--mgn-ink) 14%,var(--mgn-paper)); border-radius:12px; padding:10px 12px; display:flex; flex-direction:column; gap:6px}
.mgn-flow-node>button{text-align:left; display:grid; gap:2px; width:100%}
.mgn-flow-node b{font-size:13px; font-weight:600}
.mgn-flow-node>button>span{font-size:9.5px; letter-spacing:.07em; text-transform:uppercase; color:color-mix(in oklab,var(--mgn-ink) 55%,var(--mgn-paper))}
.mgn-flow-node p{margin:0; font-size:12px; line-height:1.4; color:color-mix(in oklab,var(--mgn-ink) 80%,var(--mgn-paper))}
.mgn-flow-node em{display:block; font-style:normal; font-size:10.5px; color:color-mix(in oklab,var(--mgn-ink) 50%,var(--mgn-paper))}
.mgn-flow-node>button:hover b,.mgn-flow-node>button:focus-visible b{color:var(--mgn-pen)}
.mgn-flow-node-src{list-style:none; margin:0; padding:0; display:flex; flex-wrap:wrap; gap:3px 12px; font-size:10.5px}
.mgn-flow-node-src span{color:color-mix(in oklab,var(--mgn-ink) 62%,var(--mgn-paper))}
@media (max-width:860px){
  .mgn-flow-data-grid,.mgn-flow-node-list{grid-template-columns:minmax(0,1fr)}
  .mgn-flow-dialog{width:96vw; height:94vh}
}

/* project stats: two-column arrangement (first two on row one, third stat +
   the code link on row two). Applies to Agent Harness and Knowledge Graph QA. */
.mgn-case-wrap:is([data-sheet="case-0"],[data-sheet="case-1"]) .mgn-stat:nth-child(1){order:1}
.mgn-case-wrap:is([data-sheet="case-0"],[data-sheet="case-1"]) .mgn-stat:nth-child(3){order:2}
.mgn-case-wrap:is([data-sheet="case-0"],[data-sheet="case-1"]) .mgn-stat:nth-child(2){order:3}
.mgn-case-wrap:is([data-sheet="case-0"],[data-sheet="case-1"],[data-sheet="case-2"]) .mgn-stat-link{order:4; display:flex; align-items:center}
.mgn-case-wrap:is([data-sheet="case-0"],[data-sheet="case-1"],[data-sheet="case-2"]) .mgn-stat-link .mgn-visit{margin-top:0}
@container (min-width:861px){
  .mgn-case-wrap:is([data-sheet="case-0"],[data-sheet="case-1"],[data-sheet="case-2"]) .mgn-stats{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:clamp(22px,2.8cqi,38px) clamp(16px,2.2cqi,30px); align-items:start}
  .mgn-case-wrap:is([data-sheet="case-0"],[data-sheet="case-1"],[data-sheet="case-2"]) .mgn-stat{max-width:none}
}

/* fun-facts sheet fits one screen: tighter sheet padding/heading and a
   more compact 3x2 fact grid (icons, text, gaps) */
.mgn-sheet[data-sheet="facts"]{padding-top:clamp(58px,6cqi,84px);padding-bottom:clamp(24px,3cqi,42px)}
.mgn-sheet[data-sheet="facts"] .mgn-h2{font-size:clamp(44px,7cqi,112px)}
.mgn-sheet[data-sheet="facts"] .mgn-facts-note{font-size:clamp(18px,1.9cqi,27px);margin-bottom:.25em}
.mgn-sheet[data-sheet="facts"] .mgn-facts-note svg{width:56px;height:40px}
.mgn-sheet[data-sheet="facts"] .mgn-fact-grid{margin-top:clamp(18px,2.4cqi,34px);gap:clamp(16px,2.4cqi,30px) clamp(18px,3cqi,44px)}
.mgn-sheet[data-sheet="facts"] .mgn-fact{gap:6px}
.mgn-sheet[data-sheet="facts"] .mgn-fact svg{width:clamp(44px,5.2cqi,76px)}
.mgn-sheet[data-sheet="facts"] .mgn-fact-t{font-size:clamp(16px,1.75cqi,26px)}
.mgn-sheet[data-sheet="facts"] .mgn-fact:nth-child(3n+2){transform:translateY(clamp(8px,1.4cqi,24px))}
.mgn-sheet[data-sheet="facts"] .mgn-fact:nth-child(3n){transform:translateY(clamp(-6px,-.6cqi,-2px))}

/* hobbies phone cards: origin sizing (REA capture ev_6d360a56…): width
   clamp(78px,14.2cqi,210px) from the origin rules above, uncapped — at
   1280×720 the cards measure 181×388px, matching the origin screenshot. */

/* cricket card: 4s slideshow of four cricket moments (original artwork) */
.mgn-moments{position:absolute;inset:0;overflow:hidden}
.mgn-moment{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:flex-end;padding:8cqw 8cqw 10cqw;background:linear-gradient(165deg,var(--m-a),var(--m-b));opacity:0;transition:opacity .8s ease;pointer-events:none}
.mgn-moment[data-on=true]{opacity:1;pointer-events:auto}
.mgn-moment-art{position:absolute;left:50%;top:9cqw;translate:-50% 0;width:70%;height:auto}
.mgn-moment-photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.mgn-moments{cursor:pointer}
.mgn-moment-photo-slide .mgn-moment-copy{position:absolute;left:0;right:0;bottom:0;z-index:1;padding:22cqw 8cqw 12cqw;background:linear-gradient(to top,rgba(0,0,0,.66),rgba(0,0,0,0));color:#fff}
.mgn-moment-dialog{width:min(640px,94vw);max-height:94vh;margin:auto;padding:0;border:0;border-radius:18px;background:#0b0b0d;color:#fff;overflow:hidden;box-shadow:0 40px 120px -40px rgba(0,0,0,.7)}
.mgn-moment-dialog::backdrop{background:rgba(8,8,12,.74);backdrop-filter:blur(3px)}
.mgn-moment-dialog-head{display:flex;align-items:center;gap:12px;padding:11px 16px;font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.mgn-moment-count{margin-left:auto;color:#a8a29e;font-weight:500;letter-spacing:.02em;text-transform:none}
.mgn-moment-close{width:30px;height:30px;border-radius:99px;display:grid;place-items:center;background:rgba(255,255,255,.1);color:#fff;font-size:13px}
.mgn-moment-close:hover{background:rgba(255,255,255,.2)}
.mgn-moment-stage{position:relative;aspect-ratio:4/4.6;max-height:76vh;margin:0 14px;border-radius:12px;overflow:hidden;background:#17171a}
.mgn-moment-big{position:absolute;inset:0;opacity:0;transition:opacity .55s ease;pointer-events:none}
.mgn-moment-big[data-on=true]{opacity:1}
.mgn-moment-big img{width:100%;height:100%;object-fit:cover;display:block}
.mgn-moment-big-copy{position:absolute;left:0;right:0;bottom:0;padding:44px 20px 16px;background:linear-gradient(to top,rgba(0,0,0,.68),rgba(0,0,0,0))}
.mgn-moment-big-copy .mgn-moment-title{font-size:26px}
.mgn-moment-big-copy .mgn-moment-sub{font-size:13px}
.mgn-moment-nav{position:absolute;top:50%;translate:0 -50%;width:38px;height:38px;border-radius:99px;background:rgba(10,10,14,.55);color:#fff;font-size:22px;line-height:1;display:grid;place-items:center;z-index:2}
.mgn-moment-nav:hover{background:rgba(10,10,14,.8)}
.mgn-moment-nav[data-moment-prev]{left:10px}
.mgn-moment-nav-next{right:10px}
.mgn-moment-big-dots{display:flex;justify-content:center;gap:7px;padding:13px 0 15px}
.mgn-moment-big-dots button{width:8px;height:8px;border-radius:99px;background:rgba(255,255,255,.35);padding:0;transition:width .3s,background .3s}
.mgn-moment-big-dots button[data-on=true]{width:22px;background:#fff}
.mgn-music-overlay{position:absolute;left:0;right:0;bottom:0;z-index:3;padding:38px 16px 12px;background:linear-gradient(to top,rgba(0,0,0,.62),rgba(0,0,0,0));pointer-events:none;text-align:left}
.mgn-music-overlay-title{font-size:16px;font-weight:700;line-height:1.2;text-shadow:0 2px 10px rgba(0,0,0,.6);margin-bottom:8px}
.mgn-music-overlay-row{display:flex;align-items:center;gap:12px}
.mgn-music-overlay-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:10px}
.mgn-music-glasspill{background:rgba(255,255,255,.16);backdrop-filter:blur(8px);pointer-events:auto}
.mgn-music-glasspill:hover{background:rgba(255,255,255,.28)}
.mgn-audioc-time{font-size:11px;color:rgba(255,255,255,.85);letter-spacing:.04em;flex:none}
.mgn-audioc-play{width:48px;height:48px;flex:none;border-radius:99px;background:rgba(255,255,255,.92);color:#111;font-size:17px;display:grid;place-items:center;transition:transform .15s,background .2s;pointer-events:auto}
.mgn-audioc-play:hover{transform:scale(1.06);background:#fff}
.mgn-audioc-wave{flex:1;height:44px;display:flex;align-items:center;gap:2px;cursor:pointer;pointer-events:auto}
.mgn-audioc-wave i{flex:1;min-width:2px;background:rgba(255,255,255,.45);border-radius:2px}
.mgn-audioc-wave i.is-on{background:#fff}
.mgn-audioc-pill{display:inline-flex;align-items:center;gap:6px;padding:8px 16px;border-radius:99px;background:#17171c;color:#fff;font-size:12px;font-weight:600;letter-spacing:.03em;text-decoration:none}
.mgn-music-note{padding:2px 16px 12px;font-size:11px;color:#f0b429}
.mgn-music-note:empty{display:none}
.mgn-moment-dialog:has([data-music-player]){width:min(960px,96vw)}
.mgn-moment-dialog:has([data-music-player]) .mgn-moment-stage{aspect-ratio:16/9;max-height:62vh;margin:0 14px;background:#000}
.mgn-moment-dialog:has([data-music-player]) .mgn-moment-nav{background:rgba(255,255,255,.16);backdrop-filter:blur(8px)}
.mgn-moment-dialog:has([data-music-player]) .mgn-moment-nav:hover{background:rgba(255,255,255,.3)}
.mgn-music-video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#000;z-index:1}
@media (prefers-reduced-motion:reduce){.mgn-moment-big{transition:none}}
.mgn-moment-copy{position:relative;color:#fff}
.mgn-moment-title{font-family:var(--mgn-display);font-size:15cqw;line-height:.95}
.mgn-moment-sub{font-size:4.6cqw;opacity:.86;margin-top:3cqw;line-height:1.35}
.mgn-moment-dots{position:absolute;left:0;right:0;bottom:3.2cqw;display:flex;justify-content:center;align-items:center;gap:1.8cqw;z-index:2}
.mgn-moment-dots button{width:2cqw;height:2cqw;border-radius:99px;background:rgba(255,255,255,.45);padding:0;transition:width .3s,background .3s}
.mgn-moment-dots button[data-on=true]{width:6cqw;background:#fff}
@media (prefers-reduced-motion:reduce){.mgn-moment{transition:none}}
/* blog sheet (Medium posts): paper cards linking out to Medium */
.mgn-blog{max-width:1400px;margin:0 auto;width:100%}
.mgn-blog-head{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap}
.mgn-blog-note{font-size:clamp(19px,1.9cqi,27px);max-width:14em;line-height:1.15;margin-bottom:.6em}
.mgn-blog-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,2.4cqi,34px);margin-top:clamp(22px,3cqi,44px)}
.mgn-blog-card{display:flex;flex-direction:column;background:#fbf8f1;border:1px solid color-mix(in oklab,var(--mgn-ink) 16%,var(--mgn-paper));border-radius:14px;overflow:hidden;color:var(--mgn-ink);text-decoration:none;transition:transform .35s cubic-bezier(.22,1,.36,1),box-shadow .35s}
.mgn-blog-card:hover,.mgn-blog-card:focus-visible{transform:translateY(-5px);box-shadow:0 22px 44px -26px rgba(20,20,30,.45)}
.mgn-blog-media{aspect-ratio:16/8.5;overflow:hidden;background:color-mix(in oklab,var(--mgn-ink) 8%,var(--mgn-paper))}
.mgn-blog-media img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .6s cubic-bezier(.22,1,.36,1)}
.mgn-blog-card:hover .mgn-blog-media img{transform:scale(1.05)}
.mgn-blog-body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
.mgn-blog-meta{font-size:11px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted)}
.mgn-blog-body h3{margin:0;font-family:var(--mgn-display);font-size:clamp(19px,1.8cqi,25px);line-height:1.12;font-weight:400}
.mgn-blog-body p{margin:0;font-size:13px;line-height:1.55;color:var(--muted);flex:1}
.mgn-blog-go{display:inline-flex;align-items:center;gap:8px;font-size:clamp(17px,1.6cqi,22px);color:var(--mgn-pen)}
.mgn-blog-go svg{width:30px;height:14px;transition:transform .3s}
.mgn-blog-card:hover .mgn-blog-go svg{transform:translateX(5px)}
.mgn-blog-foot{display:flex;justify-content:flex-end;margin-top:clamp(20px,3cqi,36px)}
.mgn-blog-all{display:inline-flex;align-items:center;gap:8px;font-size:clamp(19px,1.9cqi,26px);color:var(--mgn-pen);text-decoration:none}
.mgn-blog-all svg{width:32px;height:15px;transition:transform .3s}
.mgn-blog-all:hover svg{transform:translateX(5px)}
@container (max-width:860px){
  .mgn-blog-grid{grid-template-columns:minmax(0,1fr)}
/* blog sheet (Medium posts): paper cards linking out to Medium */


/* Echo Reach RHS: command-centre dashboard (self-contained, no external assets) */
@container (min-width:861px){
  .mgn-case-wrap[data-sheet="case-2"] .mgn-case{grid-template-columns:minmax(0,.86fr) minmax(0,1.25fr)}
  .mgn-case-wrap[data-sheet="case-2"] .mgn-demo-slot{max-width:none}
}
.mgn-echo{--ec-ink:#0f172a; --ec-mut:#64748b; --ec-line:#e2e8f0; --ec-indigo:#4f46e5; --ec-sky:#0284c7; --ec-em:#059669; --ec-amber:#d97706; --ec-rose:#e11d48; position:relative; display:flex; flex-direction:column; width:min(760px,100%); aspect-ratio:760/540; margin:0 auto; background:#f8fafc; border:1px solid color-mix(in oklab,var(--mgn-ink) 20%,var(--mgn-paper)); border-radius:16px; overflow:hidden; box-shadow:0 26px 54px -40px rgba(24,24,30,.55); color:var(--ec-ink); font-family:var(--mgn-body,Poppins,system-ui,sans-serif); font-size:13px; line-height:1.45; text-align:left}
.mgn-echo button{font:inherit; cursor:pointer}
/* head bar: same light style as the workflow panels on projects 1 & 2 (.mgn-flow-bar) */
.mgn-echo-head{display:flex; align-items:center; gap:10px; padding:9px 13px; border-bottom:1px solid color-mix(in oklab,var(--mgn-ink) 12%,var(--mgn-paper)); background:color-mix(in oklab,var(--mgn-ink) 4%,#fbf8f1)}
.mgn-echo-kicker{font-size:10.5px; letter-spacing:.09em; text-transform:uppercase; font-weight:600; color:color-mix(in oklab,var(--mgn-ink) 62%,var(--mgn-paper))}
.mgn-echo-actions{margin-left:auto; display:flex; align-items:center; gap:3px}
.mgn-echo-live{display:inline-flex; align-items:center; gap:6px; margin-right:6px; font-size:10.5px; font-weight:600; letter-spacing:.05em; text-transform:uppercase; color:#059669}
.mgn-echo-live i{width:8px; height:8px; border-radius:99px; background:#34d399; animation:mgn-echo-pulse 1.8s ease-out infinite}
@keyframes mgn-echo-pulse{0%{box-shadow:0 0 0 0 rgba(52,211,153,.55)}70%{box-shadow:0 0 0 8px rgba(52,211,153,0)}100%{box-shadow:0 0 0 0 rgba(52,211,153,0)}}
.mgn-echo-tabs{display:flex; flex-wrap:wrap; align-items:center; gap:6px; padding:9px 14px; background:#fff; border-bottom:1px solid var(--ec-line)}
.mgn-echo-tab{display:inline-flex; align-items:center; gap:6px; padding:6px 11px; border-radius:9px; border:1px solid transparent; background:transparent; color:#475569; font-size:12px; font-weight:500; transition:background .25s,color .25s,transform .15s}
.mgn-echo-tab svg{width:14px; height:14px}
.mgn-echo-tab:hover{background:#f1f5f9; color:var(--ec-ink)}
.mgn-echo-tab:active{transform:scale(.97)}
.mgn-echo-tab.is-on{background:#1e293b; color:#fff}
.mgn-echo-badge{display:inline-grid; place-items:center; min-width:19px; height:19px; padding:0 5px; border-radius:99px; background:#f59e0b; color:#0f172a; font-size:10.5px; font-weight:700; transition:transform .3s}
.mgn-echo-badge.is-pop{animation:mgn-echo-pop .45s cubic-bezier(.34,1.56,.64,1)}
@keyframes mgn-echo-pop{35%{transform:scale(1.45)}}
.mgn-echo-views{padding:14px; flex:1; min-height:0; overflow-y:auto; scrollbar-width:thin}
.mgn-echo-head,.mgn-echo-tabs,.mgn-echo-foot{flex:none}
.mgn-echo-view{display:none}
.mgn-echo-view.is-on{display:block; animation:mgn-echo-in .35s ease both}
@keyframes mgn-echo-in{from{opacity:0; transform:translateY(8px)}to{opacity:1; transform:none}}
.mgn-echo-kpis{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:10px; margin-bottom:12px}
.mgn-echo-kpi{background:#fff; border:1px solid var(--ec-line); border-radius:12px; padding:11px 12px; opacity:0; transform:translateY(10px)}
.mgn-echo.is-in .mgn-echo-kpi{animation:mgn-echo-up .55s ease forwards; animation-delay:calc(var(--d,0s))}
@keyframes mgn-echo-up{to{opacity:1; transform:none}}
.mgn-echo-kpi-l{font-size:9.5px; font-weight:700; letter-spacing:.09em; text-transform:uppercase; color:var(--ec-mut)}
.mgn-echo-kpi-v{font-size:24px; font-weight:700; line-height:1.15; margin-top:2px}
.mgn-echo-kpi-s{font-size:10.5px; color:var(--ec-mut)}
.mgn-echo-charts{display:grid; grid-template-columns:minmax(0,1.15fr) minmax(0,1fr); gap:10px; margin-bottom:12px}
.mgn-echo-card{background:#fff; border:1px solid var(--ec-line); border-radius:12px; padding:12px 14px}
.mgn-echo-card h3{margin:0 0 10px; font-size:12px; font-weight:600}
.mgn-echo-bars{display:flex; align-items:flex-end; gap:10px; height:112px; padding-top:4px; border-bottom:1px solid var(--ec-line)}
.mgn-echo-bar{flex:1; display:flex; flex-direction:column; justify-content:flex-end; height:100%}
.mgn-echo-bar i{display:block; width:100%; max-height:100%; height:3%; border-radius:5px 5px 0 0; background:var(--c,#4f46e5); transition:height 1s cubic-bezier(.22,1,.36,1); transition-delay:calc(var(--d,0s))}
.mgn-echo.is-in .mgn-echo-bar i{height:var(--h)}
.mgn-echo-bar-l{display:flex; gap:10px; margin-top:7px}
.mgn-echo-bar-l span{flex:1; text-align:center; font-size:9.5px; color:var(--ec-mut); white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.mgn-echo-donutwrap{display:flex; align-items:center; gap:16px}
.mgn-echo-donut{position:relative; width:104px; height:104px; flex:none; border-radius:99px; background:conic-gradient(var(--ec-indigo) 0 46%, var(--ec-sky) 46% 68%, var(--ec-em) 68% 82%, #f59e0b 82% 92%, #8b5cf6 92% 100%); -webkit-mask:radial-gradient(circle, transparent 56%, #000 57%); mask:radial-gradient(circle, transparent 56%, #000 57%); opacity:0; transform:scale(.75) rotate(-24deg); transition:opacity .7s ease,transform .9s cubic-bezier(.34,1.4,.64,1)}
.mgn-echo.is-in .mgn-echo-donut{opacity:1; transform:none}
.mgn-echo-donut:hover{transform:scale(1.05)}
.mgn-echo-legend{list-style:none; margin:0; padding:0; display:grid; gap:4px; font-size:11px; color:#475569}
.mgn-echo-legend li{display:flex; align-items:center; gap:7px; opacity:0; transform:translateX(8px)}
.mgn-echo.is-in .mgn-echo-legend li{animation:mgn-echo-up .45s ease forwards; animation-delay:calc(.15s + var(--d,0s))}
.mgn-echo-legend i{width:9px; height:9px; border-radius:3px; background:var(--c)}
.mgn-echo-legend b{margin-left:auto; color:var(--ec-ink); font-weight:600}
.mgn-echo-table{width:100%; border-collapse:collapse; font-size:11.5px}
.mgn-echo-table th{font-size:9.5px; letter-spacing:.08em; text-transform:uppercase; color:var(--ec-mut); text-align:left; padding:0 8px 7px 0}
.mgn-echo-table td{padding:7px 8px 7px 0; border-top:1px solid #f1f5f9; color:#334155; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:170px}
.mgn-echo-table td:first-child{font-family:ui-monospace,monospace; color:#94a3b8; font-size:10.5px}
.mgn-echo-pill{display:inline-block; padding:2px 8px; border-radius:99px; font-size:10px; font-weight:600; border:1px solid}
.mgn-echo-pill[data-st="pending"]{background:#fef3c7; color:#92400e; border-color:#fcd34d}
.mgn-echo-pill[data-st="approved"]{background:#e0e7ff; color:#3730a3; border-color:#a5b4fc}
.mgn-echo-pill[data-st="sent"]{background:#e0f2fe; color:#075985; border-color:#7dd3fc}
.mgn-echo-pill[data-st="replied"]{background:#d1fae5; color:#065f46; border-color:#6ee7b7}
.mgn-echo-pill[data-st="skipped"]{background:#f1f5f9; color:#64748b; border-color:#cbd5e1}
/* queue view */
.mgn-echo-banner{display:flex; flex-wrap:wrap; align-items:center; gap:10px; background:#fff; border:1px solid var(--ec-line); border-radius:12px; padding:12px 14px; margin-bottom:10px}
.mgn-echo-banner h3{margin:0; font-size:13px}
.mgn-echo-banner p{margin:2px 0 0; font-size:11px; color:var(--ec-mut); max-width:42ch}
.mgn-echo-actions{margin-left:auto; display:flex; gap:7px; flex-wrap:wrap}
.mgn-echo-btn{display:inline-flex; align-items:center; gap:5px; padding:6px 11px; border-radius:9px; border:1px solid transparent; font-size:11.5px; font-weight:600; transition:transform .15s,background .2s,color .2s}
.mgn-echo-btn:active{transform:scale(.96)}
.mgn-echo-btn-go{background:var(--ec-em); color:#fff}
.mgn-echo-btn-go:hover{background:#047857}
.mgn-echo-btn-dark{background:#0f172a; color:#fff}
.mgn-echo-btn-dark:hover{background:#1e293b}
.mgn-echo-btn-ghost{background:#f1f5f9; color:#334155}
.mgn-echo-btn-ghost:hover{background:#e2e8f0}
.mgn-echo-filters{display:flex; gap:7px; margin-bottom:10px}
.mgn-echo-filter{padding:4px 10px; border-radius:99px; border:1px solid var(--ec-line); background:#fff; font-size:11px; font-weight:600; color:#475569; transition:all .2s}
.mgn-echo-filter.is-on{background:#fef3c7; border-color:#fcd34d; color:#92400e}
.mgn-echo-queue{display:grid; gap:9px}
.mgn-echo-qcard{background:#fff; border:1px solid var(--ec-line); border-radius:12px; padding:11px 13px; transition:border-color .3s,box-shadow .3s,opacity .4s,transform .4s}
.mgn-echo-qcard.is-live{border-color:var(--ec-indigo); box-shadow:0 0 0 3px rgba(79,70,229,.16),0 8px 20px -12px rgba(15,23,42,.35)}
.mgn-echo-qcard.is-skipped{opacity:.42}
.mgn-echo-qcard.is-skipped .mgn-echo-qtitle{text-decoration:line-through}
.mgn-echo-qcard.is-hidden{display:none}
.mgn-echo-view.is-on .mgn-echo-qcard:not(.is-hidden){animation:mgn-echo-up .5s ease both; animation-delay:calc(var(--d,0s))}
.mgn-echo-qtop{display:flex; flex-wrap:wrap; align-items:center; gap:6px}
.mgn-echo-qid{font-family:ui-monospace,monospace; font-size:10px; color:#94a3b8}
.mgn-echo-match{padding:2px 7px; border-radius:99px; background:#ecfdf5; border:1px solid #a7f3d0; color:#047857; font-size:10px; font-weight:700}
.mgn-echo-qbtns{margin-left:auto; display:flex; gap:6px}
.mgn-echo-qtitle{margin:5px 0 2px; font-size:13.5px; font-weight:600}
.mgn-echo-qtitle span{color:#94a3b8; font-weight:400}
.mgn-echo-qmeta{display:flex; flex-wrap:wrap; gap:4px 13px; font-size:11px; color:var(--ec-mut)}
.mgn-echo-qdraft{margin-top:9px; background:#f8fafc; border:1px solid #eef2f7; border-radius:9px; padding:8px 10px; font-size:11px; color:#475569}
.mgn-echo-qdraft b{color:var(--ec-ink)}
.mgn-echo-empty{display:none; border:1.5px dashed #cbd5e1; border-radius:12px; padding:26px; text-align:center; color:var(--ec-mut); font-size:12px; background:#fff}
.mgn-echo-empty.is-on{display:block; animation:mgn-echo-in .3s ease both}
/* schedule view */
.mgn-echo-rules{display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:10px}
.mgn-echo-rulebox h4{margin:0 0 10px; font-size:12px; display:flex; align-items:center; gap:7px}
.mgn-echo-rulebox h4 svg{width:15px; height:15px; color:var(--ec-indigo)}
.mgn-echo-range-row{display:flex; align-items:center; justify-content:space-between; font-size:12px; font-weight:500}
.mgn-echo-range-row b{color:var(--ec-indigo)}
.mgn-echo input[type=range]{width:100%; accent-color:var(--ec-indigo); margin:8px 0 2px}
.mgn-echo-range-scale{display:flex; justify-content:space-between; font-size:10px; color:#94a3b8}
.mgn-echo-chips{display:flex; flex-wrap:wrap; gap:6px; margin-top:6px}
.mgn-echo-chip{padding:4px 10px; border-radius:99px; border:1px solid #cbd5e1; background:#fff; font-size:11px; font-weight:500; color:#64748b; transition:all .2s}
.mgn-echo-chip:hover{border-color:var(--ec-indigo); color:var(--ec-indigo)}
.mgn-echo-chip.is-on{background:var(--ec-indigo); border-color:var(--ec-indigo); color:#fff}
.mgn-echo-checks{display:grid; gap:8px; margin-top:12px; padding-top:11px; border-top:1px solid #f1f5f9; font-size:11.5px; color:#475569}
.mgn-echo-checks label{display:flex; align-items:center; gap:8px; cursor:pointer}
.mgn-echo-checks input{width:15px; height:15px; accent-color:var(--ec-indigo); cursor:pointer}
.mgn-echo-foot{display:flex; align-items:center; gap:10px; padding:9px 16px; background:#fff; border-top:1px solid var(--ec-line); font-size:11px}
.mgn-echo-status{color:var(--ec-mut); transition:opacity .3s}
.mgn-echo-status.is-swap{opacity:0}
.mgn-echo-replay{margin-left:auto; display:inline-flex; align-items:center; gap:5px; padding:4px 10px; border-radius:99px; border:1px solid var(--ec-line); background:#f8fafc; font-size:11px; font-weight:600; color:#475569; transition:all .2s}
.mgn-echo-replay:hover{border-color:var(--ec-indigo); color:var(--ec-indigo)}
.mgn-echo-replay:active svg{animation:mgn-echo-spin .5s ease}
.mgn-echo-replay svg{width:12px; height:12px}
@keyframes mgn-echo-spin{to{transform:rotate(-360deg)}}
/* expand button reuses .mgn-flow-btn/.mgn-flow-zoom (same as projects 1 & 2) */
.mgn-echo.is-expanded{max-width:none}
.mgn-echo.is-expanded [data-echo-expand]{display:none}
.mgn-echo-dialog-stage .mgn-echo{width:100%; max-width:none; aspect-ratio:auto; margin:0}
.mgn-echo-dialog-stage .mgn-echo-views{overflow:visible}
/* inside the expanded dashboard window: workflow card (same 760px .mgn-flow
   card as inline) sits directly under the dashboard, reached by scrolling */
.mgn-echo-flow{margin-top:18px}
.mgn-echo-flow .mgn-flow{max-width:none}
@container (max-width:560px){
  .mgn-echo-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
  .mgn-echo-charts,.mgn-echo-rules{grid-template-columns:minmax(0,1fr)}
  .mgn-echo-view{transition:none}
}
@media (prefers-reduced-motion:reduce){
  .mgn-echo *, .mgn-echo *::before, .mgn-echo *::after{animation-duration:.01ms !important; animation-iteration-count:1 !important; transition-duration:.01ms !important}
  .mgn-echo-kpi,.mgn-echo-legend li{opacity:1; transform:none}
  .mgn-echo-donut{opacity:1; transform:none}
}
"""
    (ROOT / "css" / "style.css").write_text(
        style0 + "\n/* phone-demo styles (origin repeated this block 3x; deduped) */\n" + style1 + enhancements,
        encoding="utf-8",
    )
    print(f"built index.html ({len(doc)} bytes), css/base.css, css/style.css")


if __name__ == "__main__":
    main()
