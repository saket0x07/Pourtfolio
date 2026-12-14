/* Portfolio behaviour
 *
 * Interactive behaviour for the static portfolio site:
 *  - split-letter heading reveals (.mgn-split / .mgn-title .mgn-ci)
 *  - SVG stroke draws (.mgn-mark, .mgn-uline morph, svg.mgn-ink), fun-fact redraw
 *  - animated counters (.mgn-count[data-value][data-decimals])
 *  - top bar: scroll progress + current-section hand label, index menu overlay
 *  - skills scatter (.mgn-tools.is-scatter) + tool note swap
 *  - cover ink-trail canvas (.mgn-canvas): pen-coloured pointer trail, 950ms fade
 *  - phone-demo replays (.pd): step run/done sequence, marks/metrics on, tabs, replay buttons
 *  - email copy-to-clipboard with .mgn-copied toast, back-to-top, CV button
 * All animations are skipped (final state shown) under prefers-reduced-motion.
 */
(function () {
  'use strict';
  /* QR block (education sheet): static user-supplied QR image, no JS needed */

  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(pointer: fine)').matches;
  var hasIO = 'IntersectionObserver' in window;

  function onceInView(el, cb, opts) {
    if (!hasIO || reduced) { cb(); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { io.disconnect(); cb(); }
      });
    }, Object.assign({ threshold: 0.2 }, opts || {}));
    io.observe(el);
  }
  function textOf(el) { return (el.textContent || '').trim(); }

  /* ---------- split-letter reveals ---------- */
  document.querySelectorAll('.mgn-split, .mgn-title').forEach(function (el) {
    var chars = el.querySelectorAll('.mgn-ci, .mgn-li');
    if (!chars.length) return;
    onceInView(el, function () {
      requestAnimationFrame(function () {
        requestAnimationFrame(function () {
          chars.forEach(function (c, i) {
            c.style.transitionDelay = (i * 26) + 'ms';
            c.classList.add('is-in');
          });
        });
      });
    }, { threshold: 0.25, rootMargin: '0px 0px -8% 0px' });
  });

  /* ---------- scribble marks (.mgn-mark): regenerate like the origin's lM ----------
     Origin SSR ships placeholder paths generated at pad*2 size; its runtime
     measures each mark's parent (ResizeObserver) and REGENERATES the path in
     measured pixel space (seeded jitter), with viewBox = host + pads.
     Generators below are transcribed from the origin bundle (li/la/ls/lM).
     Kind is inferred from the SSR placeholder path geometry:
       box   = multiple subpaths / negative viewBox origin (portrait frames)
       under = path starts at x~=2 near the baseline (word/email underlines)
       oval  = everything else (pill, stats, word circles, skills ring) */
  function lmRng(seed) {
    var t = (0x9e3779b9 ^ Math.floor(9973 * seed)) >>> 0;
    return function () {
      var e = t = (t + 0x6d2b79f5) >>> 0;
      e = Math.imul(e ^ (e >>> 15), 1 | e);
      e ^= e + Math.imul(e ^ (e >>> 7), 61 | e);
      return ((e ^ (e >>> 14)) >>> 0) / 0x100000000;
    };
  }
  function lmLa(n) { return (Math.round(10 * n) / 10).toString(); }
  function lmSmooth(pts) {
    if (pts.length < 2) return '';
    var t = 'M' + lmLa(pts[0][0]) + ' ' + lmLa(pts[0][1]);
    for (var n = 0; n < pts.length - 1; n++) {
      var r = pts[n - 1] || pts[n], i = pts[n], a = pts[n + 1], s = pts[n + 2] || a;
      var o = [i[0] + (a[0] - r[0]) / 6, i[1] + (a[1] - r[1]) / 6];
      var l = [a[0] - (s[0] - i[0]) / 6, a[1] - (s[1] - i[1]) / 6];
      t += 'C' + lmLa(o[0]) + ' ' + lmLa(o[1]) + ' ' + lmLa(l[0]) + ' ' + lmLa(l[1]) + ' ' + lmLa(a[0]) + ' ' + lmLa(a[1]);
    }
    return t;
  }
  function lmOval(u, g, seed) {
    var r = lmRng(seed), cx = u / 2, cy = g / 2;
    var rx = Math.max(4, u / 2 - 3), ry = Math.max(4, g / 2 - 3);
    var start = -2.5 + 0.6 * r(), sweep = 2 * Math.PI * (1.1 + 0.08 * r()), pts = [];
    for (var e = 0; e <= 30; e++) {
      var t = e / 30, ang = start + sweep * t, p = 1.04 - 0.09 * t + (r() - 0.5) * 0.03;
      pts.push([cx + Math.cos(ang) * rx * p, cy + Math.sin(ang) * ry * p + (t - 0.5) * 2]);
    }
    return lmSmooth(pts);
  }
  function lmUnder(u, g, seed) {
    var r = lmRng(seed), base = g - 4, pts = [];
    for (var t = 0; t <= 8; t++) pts.push([2 + (u - 4) * t / 8, base + 1.4 * Math.sin(1.3 * t + 2 * r()) - 0.25 * t]);
    var s = 0.35 + 0.25 * r(), o = pts[pts.length - 1];
    return lmSmooth(pts) + 'Q' + lmLa(o[0] + 3) + ' ' + lmLa(o[1] + 1.5) + ' ' + lmLa(o[0] - 6) + ' ' + lmLa(base + 2.6) + 'L' + lmLa(u * (1 - s)) + ' ' + lmLa(base + 3.2 + r());
  }
  function lmBox(w, h, seed) {
    var r = lmRng(seed);
    function c() { return (r() - 0.5) * 4; }
    return 'M' + lmLa(-6 + c()) + ' ' + lmLa(2 + c()) + 'L' + lmLa(w + 6 + c()) + ' ' + lmLa(c()) +
      'M' + lmLa(w - 2 + c()) + ' ' + lmLa(-6 + c()) + 'L' + lmLa(w + c()) + ' ' + lmLa(h + 6 + c()) +
      'M' + lmLa(w + 6 + c()) + ' ' + lmLa(h - 2 + c()) + 'L' + lmLa(-6 + c()) + ' ' + lmLa(h + c()) +
      'M' + lmLa(2 + c()) + ' ' + lmLa(h + 6 + c()) + 'L' + lmLa(c()) + ' ' + lmLa(-6 + c());
  }
  function lmKind(svg) {
    var path = svg.querySelector('path');
    var d = path ? (path.getAttribute('d') || '') : '';
    var vb = (svg.getAttribute('viewBox') || '').trim().split(/\s+/).map(parseFloat);
    var first = d.match(/M(-?\d*\.?\d+)[ ,](-?\d*\.?\d+)/);
    var fx = first ? parseFloat(first[1]) : 0, fy = first ? parseFloat(first[2]) : 0;
    var gh = vb.length === 4 ? vb[3] : 0;
    if ((d.match(/M/g) || []).length > 1 || vb[0] < 0) return 'box';
    if (fx >= 1.5 && fx <= 2.5 && fy > gh * 0.35) return 'under';
    return 'oval';
  }
  var lmMarks = [];
  document.querySelectorAll('svg.mgn-mark').forEach(function (svg, idx) {
    svg.dataset.lmKind = lmKind(svg);
    svg.dataset.lmSeed = String(idx + 1);
    lmMarks.push(svg);
  });
  function regenMark(svg) {
    var host = svg.parentElement;
    if (!host) return;
    var cs = getComputedStyle(svg);
    var padX = -(parseFloat(cs.left) || 0), padY = -(parseFloat(cs.top) || 0);
    var w = host.offsetWidth || 0, h = host.offsetHeight || 0;
    if (!w || !h) return;
    var u = Math.max(1, w + 2 * padX), g = Math.max(1, h + 2 * padY);
    var kind = svg.dataset.lmKind, seed = parseInt(svg.dataset.lmSeed || '1', 10);
    var path = svg.querySelector('path');
    if (!path) return;
    if (kind === 'box') {
      svg.setAttribute('viewBox', -padX + ' ' + -padY + ' ' + u + ' ' + g);
      path.setAttribute('d', lmBox(w, h, seed));
    } else {
      svg.setAttribute('viewBox', '0 0 ' + u + ' ' + g);
      path.setAttribute('d', kind === 'under' ? lmUnder(u, g, seed) : lmOval(u, g, seed));
    }
    svg.style.width = u + 'px';
    svg.style.height = g + 'px';
    if (path.closest('.mgn-index, .mgn-email, .mgn-links, .mgn-bar-btn')) return; /* CSS hover-draws */
    if (path.dataset.drawn) {
      path.style.removeProperty('stroke-dasharray');
      path.style.removeProperty('stroke-dashoffset');
      path.style.transition = 'none';
    } else if (!reduced) {
      prepPath(path);
    }
  }
  function regenAllMarks() { lmMarks.forEach(regenMark); }
  regenAllMarks();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(regenAllMarks);
  window.addEventListener('load', regenAllMarks);
  if (window.ResizeObserver) {
    lmMarks.forEach(function (svg) {
      var host = svg.parentElement;
      if (!host) return;
      var lastW = 0, lastH = 0;
      new ResizeObserver(function () {
        var w = host.offsetWidth || 0, h = host.offsetHeight || 0;
        if (Math.abs(w - lastW) > 1 || Math.abs(h - lastH) > 1) { lastW = w; lastH = h; regenMark(svg); }
      }).observe(host);
    });
  }

  /* ---------- SVG stroke draws + underline morph ---------- */
  function prepPath(path) {
    try {
      var len = path.getTotalLength();
      path.style.strokeDasharray = String(len);
      path.style.strokeDashoffset = String(len);
      path.style.transition = 'none';
      return len;
    } catch (e) { return 0; }
  }
  function drawPath(path, delayMs) {
    try {
      path.getBoundingClientRect(); /* reflow so the reset paints first */
      path.style.transition = 'stroke-dashoffset 1.1s cubic-bezier(.6,0,.2,1) ' + (delayMs || 0) + 'ms';
      path.style.strokeDashoffset = '0';
      path.dataset.drawn = '1';
    } catch (e) { /* ignore */ }
  }
  function morphPath(path) {
    var from = path.getAttribute('data-from');
    var to = path.getAttribute('data-to') || path.getAttribute('d');
    if (!from || !to || reduced) return;
    var a = from.match(/-?\d*\.?\d+/g), b = to.match(/-?\d*\.?\d+/g);
    if (!a || !b || a.length !== b.length) return;
    var start = null, dur = 650;
    function frame(ts) {
      if (!start) start = ts;
      var p = Math.min(1, (ts - start) / dur);
      var ease = 1 - Math.pow(1 - p, 3);
      var d = to.replace(/-?\d*\.?\d+/g, function (m, off) {
        return (parseFloat(a[frame.i++]) + (parseFloat(m) - parseFloat(a[frame.i - 1])) * ease).toFixed(2);
      });
      frame.i = 0;
      path.setAttribute('d', d);
      if (p < 1) requestAnimationFrame(frame);
    }
    frame.i = 0;
    requestAnimationFrame(frame);
  }
  function drawGroup(paths) {
    paths.forEach(function (p, i) {
      if (p.classList.contains('mgn-morph')) morphPath(p);
      drawPath(p, i * 130);
    });
  }
  if (!reduced && hasIO) {
    document.querySelectorAll('.mgn-mark path, .mgn-uline path, svg.mgn-ink path, .mgn-ink path').forEach(function (path) {
      if (path.closest('.mgn-index, .mgn-email, .mgn-links, .mgn-bar-btn')) return; /* CSS hover-draws */
      prepPath(path);
      var host = path.closest('svg') || path;
      onceInView(host, function () { drawPath(path, 0); }, { threshold: 0.35 });
    });
  }
  /* fun-fact "draw again" buttons */
  document.querySelectorAll('button[aria-label*="(draw again)"]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      if (reduced) return;
      var scope = btn.closest('li') || btn.parentElement;
      var paths = scope.querySelectorAll('path.mgn-draw, path');
      paths.forEach(prepPath);
      drawGroup(Array.prototype.slice.call(paths));
    });
  });

  /* ---------- animated counters ---------- */
  document.querySelectorAll('.mgn-count[data-value]').forEach(function (el) {
    var value = parseFloat(el.getAttribute('data-value')) || 0;
    var decimals = parseInt(el.getAttribute('data-decimals') || '0', 10);
    if (reduced) { el.textContent = value.toFixed(decimals); return; }
    el.textContent = (0).toFixed(decimals);
    onceInView(el, function () {
      var start = null, dur = 1300;
      function frame(ts) {
        if (!start) start = ts;
        var p = Math.min(1, (ts - start) / dur);
        var ease = 1 - Math.pow(1 - p, 3);
        el.textContent = (value * ease).toFixed(decimals);
        if (p < 1) requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    }, { threshold: 0.5 });
  });

  /* ---------- top bar: progress + section label + index menu ---------- */
  var progress = document.querySelector('.mgn-progress');
  var barSec = document.querySelector('.mgn-bar-sec');
  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      if (!progress) return;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      var p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      progress.style.transform = 'scaleX(' + p + ')';
    });
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  if (barSec && hasIO) {
    var secIo = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting && e.target.getAttribute('data-label')) {
          barSec.textContent = e.target.getAttribute('data-label');
        }
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    document.querySelectorAll('section[data-label]').forEach(function (s) { secIo.observe(s); });
  }

  var index = document.querySelector('.mgn-index');
  var sections = Array.prototype.slice.call(document.querySelectorAll('section[data-sheet]'));
  function setIndex(open) {
    if (index) index.setAttribute('data-open', open ? 'true' : 'false');
    document.querySelectorAll('.mgn-bar-btn').forEach(function (b) {
      if (b.hasAttribute('aria-expanded')) b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
  /* origin: the top-center bar button (labelled Curriculum Vitae) toggles the
     contents index; it does not open the PDF (the education pill link does). */
  document.querySelectorAll('.mgn-bar-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      setIndex(!(index && index.getAttribute('data-open') === 'true'));
    });
  });
  if (index) {
    var indexBtns = index.querySelectorAll('li button');
    indexBtns.forEach(function (btn, i) {
      btn.addEventListener('click', function () {
        setIndex(false);
        var target = sections[i];
        if (target) target.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
      });
    });
    index.querySelectorAll('button').forEach(function (btn) {
      if (/close/i.test(textOf(btn))) btn.addEventListener('click', function () { setIndex(false); });
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setIndex(false); });
  }

  /* ---------- CV buttons, email copy, back-to-top ---------- */
  document.querySelectorAll('button').forEach(function (btn) {
    var label = textOf(btn);
    if (/curriculum vitae/i.test(label) && !btn.classList.contains('mgn-bar-btn')) {
      btn.addEventListener('click', function () { window.open('assets/cv.pdf', '_blank'); });
    }
    if (/back to top/i.test(label)) {
      btn.addEventListener('click', function () {
        window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' });
      });
    }
  });
  var emailBtn = document.querySelector('.mgn-email');
  var copied = document.querySelector('.mgn-copied');
  var copyTimer = null;
  if (emailBtn) {
    emailBtn.addEventListener('click', function () {
      var m = textOf(emailBtn).match(/[\w.+-]+@[\w-]+\.[\w.]+/);
      var addr = m ? m[0] : textOf(emailBtn);
      function done() {
        if (!copied) return;
        copied.setAttribute('data-on', 'true');
        clearTimeout(copyTimer);
        copyTimer = setTimeout(function () { copied.setAttribute('data-on', 'false'); }, 2200);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(addr).then(done, done);
      } else {
        var ta = document.createElement('textarea');
        ta.value = addr; document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); } catch (e) { /* clipboard unavailable */ }
        ta.remove(); done();
      }
    });
  }

  /* ---------- skills: scatter layout + tool note swap ---------- */
  var toolsWrap = document.querySelector('.mgn-tools');
  if (toolsWrap) onceInView(toolsWrap, function () {
    toolsWrap.classList.add('is-scatter');
    regenAllMarks(); /* ring mark re-measures against the scattered box */
  }, { threshold: 0.35 });
  var toolNote = document.querySelector('.mgn-tool-note');
  function swapNote(text) {
    if (!toolNote || reduced) { if (toolNote) toolNote.textContent = text; return; }
    var span = document.createElement('span');
    span.className = 'mgn-note-swap';
    span.textContent = text;
    toolNote.textContent = '';
    toolNote.appendChild(span);
  }
  document.querySelectorAll('.mgn-tool').forEach(function (tool) {
    function activate() {
      document.querySelectorAll('.mgn-tool[data-on="true"]').forEach(function (t) { t.setAttribute('data-on', 'false'); });
      tool.setAttribute('data-on', 'true');
      swapNote(tool.getAttribute('aria-label') || '');
    }
    tool.addEventListener('click', activate);
    tool.addEventListener('focus', activate);
    if (finePointer) tool.addEventListener('mouseenter', activate);
  });

  /* ---------- portrait parallax (origin: photo +18/+14px, traits -8/-6px) ---------- */
  (function portraitParallax() {
    var traits = document.querySelector('.mgn-traits');
    if (!traits || !finePointer || reduced) return;
    var photoEl = traits.querySelector('.mgn-portrait');
    var layerEl = traits.children[1] || null;
    [photoEl, layerEl].forEach(function (el) {
      if (el) el.style.transition = 'transform .8s cubic-bezier(.215,.61,.355,1)';
    });
    traits.addEventListener('pointermove', function (e) {
      if (e.pointerType === 'touch') return;
      var r = traits.getBoundingClientRect();
      if (!r.width || !r.height) return;
      var nx = (e.clientX - r.left) / r.width - 0.5;
      var ny = (e.clientY - r.top) / r.height - 0.5;
      if (photoEl) photoEl.style.transform = 'translate(' + (18 * nx) + 'px,' + (14 * ny) + 'px)';
      if (layerEl) layerEl.style.transform = 'translate(' + (-8 * nx) + 'px,' + (-6 * ny) + 'px)';
    });
    traits.addEventListener('pointerleave', function () {
      [photoEl, layerEl].forEach(function (el) { if (el) el.style.transform = ''; });
    });
  })();

  /* ---------- cover ink-trail canvas ---------- */
  (function inkTrail() {
    var canvas = document.querySelector('.mgn-cover .mgn-canvas');
    if (!canvas || reduced || !window.ResizeObserver) return;
    var parent = canvas.parentElement;
    var ctx = canvas.getContext('2d');
    if (!ctx) return;
    var ratio = Math.min(window.devicePixelRatio || 1, 2);
    function resize() {
      canvas.width = Math.round(parent.clientWidth * ratio);
      canvas.height = Math.round(parent.clientHeight * ratio);
    }
    resize();
    var ro = new ResizeObserver(resize);
    ro.observe(parent);
    var pen = (getComputedStyle(parent).getPropertyValue('--mgn-pen') || '').trim() || '#7d84ef';
    var pts = [], raf = 0;
    function clamp01(v) { return Math.max(0, Math.min(1, v)); }
    function draw() {
      raf = 0;
      var now = performance.now();
      while (pts.length && now - pts[0].t > 950) pts.shift();
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = pen;
      for (var i = 1; i < pts.length; i++) {
        var a = pts[i - 1], b = pts[i];
        if (b.gap) continue;
        var left = 1 - (now - b.t) / 950;
        ctx.globalAlpha = 0.9 * clamp01(left);
        ctx.lineWidth = (0.5 + 2.1 * clamp01(left)) * ratio;
        ctx.beginPath();
        ctx.moveTo(a.x * ratio, a.y * ratio);
        ctx.lineTo(b.x * ratio, b.y * ratio);
        ctx.stroke();
      }
      ctx.globalAlpha = 1;
      if (pts.length) raf = requestAnimationFrame(draw);
    }
    function onMove(e) {
      var r = parent.getBoundingClientRect();
      var now = performance.now();
      var last = pts[pts.length - 1];
      pts.push({ x: e.clientX - r.left, y: e.clientY - r.top, t: now, gap: !last || now - last.t > 90 });
      if (!raf) raf = requestAnimationFrame(draw);
    }
    parent.addEventListener('pointermove', onMove);
  })();

  /* ---------- hobbies deal: stacked deck -> spread row (scroll-scrubbed) ----------
     Origin (GSAP ScrollTrigger, transcribed): section is 2.3x viewport height
     with a sticky stage; timeline scrubbed over "top top"->"bottom bottom".
     Each card starts centred on the stage with seeded jitter (li(i+7):
     x±20, y±15-(n-i)*2, rot±14deg, scale .9) and spreads to its row slot,
     power2.inOut, staggered in reverse order (last card first). Card-write
     labels wipe in (clip-path), then card-tag doodles draw. Total ~2.73 units. */
  (function dealCards() {
    var section = document.querySelector('.mgn-deal');
    if (!section || reduced) return;
    var stage = section.querySelector('.mgn-deal-stage');
    var cards = Array.prototype.slice.call(section.querySelectorAll('.mgn-card'));
    var writes = Array.prototype.slice.call(section.querySelectorAll('.mgn-card-write'));
    var tagPaths = Array.prototype.slice.call(section.querySelectorAll('.mgn-card-tag path'));
    if (!stage || !cards.length) return;
    var a = cards.length;
    /* Empirically fitted against the origin at matched scroll offsets:
       its effective timeline length is ~2.55 units (cards done by ~60% of
       the scroll distance), with GSAP power2.inOut (cubic) easing. */
    var T = 2.55;
    var froms = [];
    /* Preferred path: the origin's own engine (GSAP + ScrollTrigger, self-hosted
       in js/gsap.min.js + js/ScrollTrigger.min.js). Timeline transcribed from
       the origin bundle; the rAF replica below is only a no-GSAP fallback. */
    if (window.gsap && window.ScrollTrigger) {
      gsap.registerPlugin(ScrollTrigger);
      function centerDelta(el, axis) {
        var p = el.parentElement;
        return axis === 'x'
          ? p.clientWidth / 2 - (el.offsetLeft + el.offsetWidth / 2)
          : p.clientHeight / 2 - (el.offsetTop + el.offsetHeight / 2);
      }
      var tl = gsap.timeline({
        scrollTrigger: { trigger: section, start: 'top top', end: 'bottom bottom', scrub: 0.7, invalidateOnRefresh: true }
      });
      cards.forEach(function (card, i) {
        var r = lmRng(i + 7);
        var jx = (r() - 0.5) * 40;
        var jy = (r() - 0.5) * 30 - (a - i) * 2;
        var jr = (r() - 0.5) * 28;
        tl.fromTo(card,
          {
            x: function () { return centerDelta(card, 'x') + jx; },
            y: function () { return centerDelta(card, 'y') + jy; },
            rotation: jr, scale: 0.9
          },
          { x: 0, y: 0, rotation: 0, scale: 1, duration: 1, ease: 'power2.inOut' },
          0.25 + (a - 1 - i) * 0.14);
      });
      if (writes.length) {
        tl.fromTo(writes,
          { clipPath: 'inset(-40% 100% -40% -6%)' },
          { clipPath: 'inset(-40% -14% -40% -6%)', duration: 0.5, stagger: 0.08, ease: 'none' },
          '>-0.3');
      }
      if (tagPaths.length) {
        tl.fromTo(tagPaths,
          { strokeDashoffset: 1 },
          { strokeDashoffset: 0, duration: 0.4, stagger: 0.04, ease: 'none' },
          '<0.1');
      }
      tl.to({}, { duration: 0.4 });
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { ScrollTrigger.refresh(); });
      window.addEventListener('load', function () { ScrollTrigger.refresh(); });
      return;
    }
    var tagLens = tagPaths.map(function (p) {
      try {
        var len = p.getTotalLength();
        p.style.strokeDasharray = String(len);
        p.style.strokeDashoffset = String(len);
        p.style.transition = 'none';
        return len;
      } catch (e) { return 0; }
    });
    function measure() {
      cards.forEach(function (c) { c.style.transform = ''; });
      froms = cards.map(function (card, i) {
        var r = lmRng(i + 7);
        var jx = (r() - 0.5) * 40;
        var jy = (r() - 0.5) * 30 - (a - i) * 2;
        var jr = (r() - 0.5) * 28;
        /* origin s(): delta from the card's centre to its parent's centre */
        var p = card.parentElement;
        var sx = p.clientWidth / 2 - (card.offsetLeft + card.offsetWidth / 2);
        var sy = p.clientHeight / 2 - (card.offsetTop + card.offsetHeight / 2);
        return { x: sx + jx, y: sy + jy, r: jr };
      });
    }
    function easeInOut(q) { return q < 0.5 ? 4 * q * q * q : 1 - Math.pow(-2 * q + 2, 3) / 2; }
    function clamp01(v) { return Math.min(1, Math.max(0, v)); }
    function apply(p) {
      var t = p * T;
      cards.forEach(function (card, i) {
        var f = froms[i];
        if (!f) return;
        var s = 0.25 + (a - 1 - i) * 0.14;
        var e = easeInOut(clamp01(t - s));
        var k = 1 - e;
        card.style.transform = 'translate(' + (f.x * k) + 'px,' + (f.y * k) + 'px) rotate(' + (f.r * k) + 'deg) scale(' + (0.9 + 0.1 * e) + ')';
      });
      writes.forEach(function (wEl, i) {
        var q = clamp01((t - (1.51 + i * 0.08)) / 0.5);
        var right = 100 + (-14 - 100) * q;
        wEl.style.clipPath = 'inset(-40% ' + right + '% -40% -6%)';
      });
      tagPaths.forEach(function (path, i) {
        var q = clamp01((t - (1.61 + i * 0.04)) / 0.4);
        path.style.strokeDashoffset = String(tagLens[i] * (1 - q));
      });
    }
    function progressNow() {
      var total = section.offsetHeight - window.innerHeight;
      if (total <= 0) return 0;
      return clamp01(-section.getBoundingClientRect().top / total);
    }
    function nearView() {
      var r = section.getBoundingClientRect();
      return r.bottom > -100 && r.top < window.innerHeight + 100;
    }
    var current = 0, raf = null, lastTs = 0;
    function loop(ts) {
      raf = null;
      var dt = lastTs ? Math.min(0.1, (ts - lastTs) / 1000) : 0.016;
      lastTs = ts;
      var target = progressNow();
      var diff = target - current;
      if (Math.abs(diff) < 0.0004) {
        if (current !== target) { current = target; apply(current); }
        return;
      }
      current += diff * (1 - Math.exp(-dt / 0.22));
      apply(current);
      if (nearView()) raf = requestAnimationFrame(loop);
    }
    function kick() { if (!raf) raf = requestAnimationFrame(loop); }
    measure();
    current = progressNow();
    apply(current);
    window.addEventListener('scroll', kick, { passive: true });
    window.addEventListener('resize', function () { measure(); apply(current); kick(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { measure(); apply(current); });
    window.addEventListener('load', function () { measure(); apply(current); });
    if (nearView()) kick();
  })();

  /* ---------- sheet slide-over: dark sheets clip-reveal over light ones ----------
     Origin (GSAP, verified via REA DOM capture mid-transition):
     .mgn-sheet-bg[data-morph] fromTo clipPath
     inset(80px 4% 0px 4% round 56px) -> inset(0px 0% 0px 0% round 0px),
     ease none, trigger parent sheet, start "top bottom", end "top 8%", scrub 0.5.
     Mid-transition REA DOM read e.g. inset(39.42px 1.971% 0px round 27.59px). */
  if (window.gsap && window.ScrollTrigger && !reduced) {
    gsap.registerPlugin(ScrollTrigger);
    document.querySelectorAll('.mgn-sheet-bg[data-morph="true"]').forEach(function (bg) {
      gsap.fromTo(bg,
        { clipPath: 'inset(80px 4% 0px 4% round 56px)' },
        {
          clipPath: 'inset(0px 0% 0px 0% round 0px)', ease: 'none',
          scrollTrigger: { trigger: bg.parentElement, start: 'top bottom', end: 'top 8%', scrub: 0.5 }
        });
    });
  }

  /* ---------- interactive workflow diagram (.mgn-flow) ----------
     SVG + node metadata come from agent-eval-harness-workflow.html
     (scripts/extract-workflow.py). Adds pan/zoom, node detail cards and a
     guided "trace a run" tour of the main execution path. */
  document.querySelectorAll('[data-flow]').forEach(function (flow) {
    var svg = flow.querySelector('svg');
    var canvas = flow.querySelector('[data-flow-canvas]');
    var detail = flow.querySelector('[data-flow-detail]');
    var srcBox = flow.querySelector('[data-flow-src]');
    var dataEl = flow.parentElement.querySelector('[data-flow-data]');
    var tourBtn = flow.querySelector('[data-flow-tour]');
    if (!svg || !canvas || !dataEl) return;
    var DATA;
    try { DATA = JSON.parse(dataEl.textContent); } catch (e) { return; }
    var vb = svg.viewBox.baseVal;
    var BASE = { x: vb.x, y: vb.y, w: vb.width || 1193, h: vb.height || 674 };
    var view = { x: BASE.x, y: BASE.y, w: BASE.w, h: BASE.h };
    var MIN_W = BASE.w / 4;
    var nodes = Array.prototype.slice.call(svg.querySelectorAll('[data-node-id]'));
    var edges = Array.prototype.slice.call(svg.querySelectorAll('[data-edge-id]'));
    var nodeById = {};
    DATA.nodes.forEach(function (n) { nodeById[n.id] = n; });
    var KINDS = { frontend: 'Frontend', backend: 'Backend', database: 'Database', cloud: 'Cloud', security: 'Security', messagebus: 'Message bus', external: 'External', neutral: 'Neutral' };
    var DEFAULT = detail ? detail.innerHTML : '';
    var selected = null;

    function esc(t) {
      return String(t).replace(/[&<>"]/g, function (c) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
      });
    }
    function clampView() {
      view.w = Math.max(MIN_W, Math.min(BASE.w, view.w));
      view.h = view.w * BASE.h / BASE.w;
      view.x = Math.max(BASE.x, Math.min(BASE.x + BASE.w - view.w, view.x));
      view.y = Math.max(BASE.y, Math.min(BASE.y + BASE.h - view.h, view.y));
    }
    function apply() { svg.setAttribute('viewBox', view.x + ' ' + view.y + ' ' + view.w + ' ' + view.h); }
    function zoomAt(factor, px, py) {
      var nw = Math.max(MIN_W, Math.min(BASE.w, view.w * factor));
      var k = nw / view.w;
      view.x = px - (px - view.x) * k;
      view.y = py - (py - view.y) * k;
      view.w = nw;
      clampView(); apply();
    }

    canvas.addEventListener('wheel', function (e) {
      e.preventDefault();
      var r = svg.getBoundingClientRect();
      var px = view.x + (e.clientX - r.left) / r.width * view.w;
      var py = view.y + (e.clientY - r.top) / r.height * view.h;
      zoomAt(Math.exp((e.deltaY || 0) * 0.0015), px, py);
    }, { passive: false });

    var drag = null, suppressClick = false, lastWasDrag = false;
    canvas.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: false, captured: false };
    });
    canvas.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (!drag.moved && Math.abs(dx) + Math.abs(dy) > 4) {
        drag.moved = true;
        try { canvas.setPointerCapture(e.pointerId); drag.captured = true; } catch (_) {}
      }
      if (!drag.moved || (view.w >= BASE.w - 0.5 && view.h >= BASE.h - 0.5)) return;
      var r = svg.getBoundingClientRect();
      view.x = drag.vx - dx * view.w / r.width;
      view.y = drag.vy - dy * view.h / r.height;
      clampView(); apply();
    });
    function endDrag(e) {
      if (!drag || e.pointerId !== drag.id) return;
      suppressClick = drag.moved;
      if (drag.captured) {
        try { canvas.releasePointerCapture(e.pointerId); } catch (_) {}
      }
      drag = null;
    }
    canvas.addEventListener('pointerup', endDrag);
    canvas.addEventListener('pointercancel', endDrag);
    canvas.addEventListener('click', function (e) {
      if (!suppressClick) return;
      lastWasDrag = true;
      setTimeout(function () { lastWasDrag = false; }, 0);
      suppressClick = false;
      e.stopPropagation(); e.preventDefault();
    }, true);

    function setFocus(id) {
      flow.setAttribute('data-focus', 'true');
      nodes.forEach(function (n) { n.classList.toggle('is-hot', n.getAttribute('data-node-id') === id); });
      edges.forEach(function (ed) {
        ed.classList.toggle('is-hot', ed.getAttribute('data-edge-from') === id || ed.getAttribute('data-edge-to') === id);
      });
    }
    function clearFocus() {
      flow.removeAttribute('data-focus');
      nodes.forEach(function (n) { n.classList.remove('is-hot'); });
      edges.forEach(function (ed) { ed.classList.remove('is-hot'); });
    }
    function showDetail(n) {
      if (!detail) return;
      var kind = KINDS[n.kind] || n.kind || '';
      var html = '<b>' + esc(n.label) + '</b>' + (kind ? '<span class="mgn-flow-kind">' + esc(kind) + '</span>' : '') + ' ' + esc(n.sublabel || '');
      if (n.context) html += '<span class="mgn-flow-ctx">' + esc(n.context) + '</span>';
      detail.innerHTML = html;
      if (srcBox) {
        var srcs = (n.sources || []).filter(function (s) { return s.path; });
        srcBox.innerHTML = srcs.map(function (s) {
          var label = s.path + (s.line ? ':' + s.line + (s.endLine && s.endLine !== s.line ? '-' + s.endLine : '') : '');
          return '<span>' + esc(label) + '</span>';
        }).join('');
        srcBox.hidden = !srcs.length;
      }
    }
    function select(id) {
      stopTour();
      selected = id;
      nodes.forEach(function (n) {
        var on = n.getAttribute('data-node-id') === id;
        n.classList.toggle('is-sel', on);
        n.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      setFocus(id);
      showDetail(nodeById[id] || { label: id });
    }
    function clearSelection() {
      selected = null;
      nodes.forEach(function (n) { n.classList.remove('is-sel'); n.setAttribute('aria-pressed', 'false'); });
      clearFocus();
      if (detail) detail.innerHTML = DEFAULT;
      if (srcBox) { srcBox.innerHTML = ''; srcBox.hidden = true; }
    }
    nodes.forEach(function (n) {
      var id = n.getAttribute('data-node-id');
      n.setAttribute('aria-pressed', 'false');
      n.addEventListener('click', function (e) {
        e.stopPropagation();
        if (suppressClick) return;
        select(id);
      });
      n.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); select(id); }
      });
      n.addEventListener('mouseenter', function () { if (!selected && tourIdx === -1) setFocus(id); });
      n.addEventListener('mouseleave', function () { if (!selected && tourIdx === -1) clearFocus(); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && selected && !(dialog && dialog.open)) clearSelection();
    });

    flow.querySelectorAll('[data-flow-zoom]').forEach(function (b) {
      b.addEventListener('click', function () {
        zoomAt(b.getAttribute('data-flow-zoom') === 'in' ? 0.72 : 1 / 0.72, view.x + view.w / 2, view.y + view.h / 2);
      });
    });
    var resetBtn = flow.querySelector('[data-flow-reset]');
    if (resetBtn) resetBtn.addEventListener('click', function () {
      view = { x: BASE.x, y: BASE.y, w: BASE.w, h: BASE.h };
      apply();
    });

    /* guided tour along the main execution path */
    var TOUR = [
      { node: 'cli_ui', text: 'A run starts from the CLI or the Streamlit UI.' },
      { node: 'suite_files', text: 'Task suites live as YAML/JSON under data/suites.' },
      { node: 'suite_loader', text: 'The loader validates each TaskSpec and saves tasks to SQLite.' },
      { node: 'runner', text: 'The runner picks an adapter from ADAPTER_REGISTRY and loops over tasks.' },
      { node: 'adapter', text: 'The adapter wraps execution in TraceCollector + trace_span: spans, tokens, latency and USD cost.' },
      { node: 'agent_sut', text: 'The agent under test is called over HTTP or in-process.' },
      { node: 'crash_fallback', text: 'Adapter exceptions become a synthetic error result instead of killing the suite.' },
      { node: 'grader_det', text: 'Deterministic checks: keywords, markdown sections, citations, and a loop / termination audit.' },
      { node: 'llm_judge', text: 'The LLM judge runs only for llm_judge* strategies (OpenRouter → Gemini → offline mock).' },
      { node: 'sqlite_db', text: 'GradingResult and TraceEvents are persisted to data/harness.db.' },
      { node: 'dashboards', text: 'Dashboards and the trace viewer read runs and spans back from SQLite.' }
    ];
    /* other diagrams (Knowledge Graph QA, Echo Reach): derive the tour from
       the graph itself — topological order over DATA.edges, text from the
       node metadata — instead of the Agent Harness steps above. */
    if (!TOUR.every(function (s) { return nodeById[s.node]; })) {
      var indeg = {}, adj = {};
      DATA.nodes.forEach(function (n) { indeg[n.id] = 0; adj[n.id] = []; });
      (DATA.edges || []).forEach(function (ed) {
        if (ed.from in indeg && ed.to in indeg) { adj[ed.from].push(ed.to); indeg[ed.to]++; }
      });
      var bfs = DATA.nodes.filter(function (n) { return !indeg[n.id]; }).map(function (n) { return n.id; });
      var order = [];
      while (bfs.length) {
        var cur = bfs.shift(); order.push(cur);
        adj[cur].forEach(function (nx) { if (--indeg[nx] === 0) bfs.push(nx); });
      }
      DATA.nodes.forEach(function (n) { if (order.indexOf(n.id) === -1) order.push(n.id); });
      TOUR = order.map(function (id) {
        var n = nodeById[id];
        return { node: id, text: n.label + ((n.context || n.sublabel) ? ': ' + (n.context || n.sublabel) : '') };
      });
    }
    var tourTimer = null, tourIdx = -1;
    function setTourBtn(on) {
      if (!tourBtn) return;
      tourBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
      var icon = tourBtn.querySelector('.mgn-flow-tour-icon');
      if (icon) icon.textContent = on ? '❚❚' : '▶';
    }
    function stopTour() {
      if (tourTimer) { clearTimeout(tourTimer); tourTimer = null; }
      if (tourIdx === -1) return;
      tourIdx = -1;
      setTourBtn(false);
      nodes.forEach(function (n) { n.classList.remove('is-step'); });
      if (!selected) {
        clearFocus();
        if (detail) detail.innerHTML = DEFAULT;
      }
    }
    function tourStep() {
      tourIdx++;
      if (tourIdx >= TOUR.length) { stopTour(); return; }
      var step = TOUR[tourIdx];
      nodes.forEach(function (n) { n.classList.toggle('is-step', n.getAttribute('data-node-id') === step.node); });
      setFocus(step.node);
      if (detail) detail.innerHTML = '<b>' + (tourIdx + 1) + ' / ' + TOUR.length + '</b> ' + esc(step.text);
      if (srcBox) { srcBox.innerHTML = ''; srcBox.hidden = true; }
      tourTimer = setTimeout(tourStep, reduced ? 2600 : 1900);
    }
    if (tourBtn) tourBtn.addEventListener('click', function () {
      if (tourTimer) { stopTour(); return; }
      clearSelection();
      setTourBtn(true);
      tourIdx = -1;
      tourStep();
    });

    /* expanded window: the same diagram moves into a modal with the full data */
    var slot = flow.parentElement;
    var dialog = slot.querySelector('[data-flow-dialog]');
    var stage = dialog ? dialog.querySelector('[data-flow-stage]') : null;
    var dataPanel = dialog ? dialog.querySelector('[data-flow-data-panel]') : null;
    var expandBtn = flow.querySelector('[data-flow-expand]');
    var dataBuilt = false;

    function buildDataPanel() {
      if (dataBuilt || !dataPanel) return;
      dataBuilt = true;
      var html = '<div class="mgn-flow-data-grid">';
      (DATA.cards || []).forEach(function (c) {
        html += '<article class="mgn-flow-card"><h3>' + esc(c.title) + '</h3><ul>' +
          c.items.map(function (i) { return '<li>' + esc(i) + '</li>'; }).join('') + '</ul></article>';
      });
      html += '</div>';
      /* Knowledge Graph QA (case-1): node index omitted — unnecessary detail */
      var sheetEl = flow.closest ? flow.closest('[data-sheet]') : null;
      if (!(sheetEl && sheetEl.getAttribute('data-sheet') === 'case-1')) {
        html += '<h3 class="mgn-flow-data-title">Node index <span>' + DATA.nodes.length +
          ' nodes · ' + DATA.edges.length + ' relations</span></h3><ol class="mgn-flow-node-list">';
        DATA.nodes.forEach(function (n) {
          var srcs = (n.sources || []).filter(function (s) { return s.path; });
          html += '<li class="mgn-flow-node"><button type="button" data-flow-jump="' + esc(n.id) +
            '"><b>' + esc(n.label) + '</b><span>' + esc(KINDS[n.kind] || n.kind || 'node') + '</span><p>' +
            esc(n.sublabel) + '</p><em>' + esc(n.context) + '</em></button>';
          if (srcs.length) {
            html += '<ul class="mgn-flow-node-src">' + srcs.map(function (s) {
              var label = s.path + (s.line ? ':' + s.line + (s.endLine && s.endLine !== s.line ? '-' + s.endLine : '') : '');
              return '<li><span>' + esc(label) + '</span></li>';
            }).join('') + '</ul>';
          }
          html += '</li>';
        });
        html += '</ol>';
      }
      dataPanel.innerHTML = html;
      dataPanel.querySelectorAll('[data-flow-jump]').forEach(function (b) {
        b.addEventListener('click', function () {
          select(b.getAttribute('data-flow-jump'));
          if (stage) stage.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
        });
      });
    }
    function openDialog() {
      if (!dialog || dialog.open) return;
      buildDataPanel();
      if (stage) stage.appendChild(flow);
      flow.classList.add('is-expanded');
      document.documentElement.classList.add('mgn-flow-lock');
      if (typeof dialog.showModal === 'function') dialog.showModal();
      else dialog.setAttribute('open', '');
      var closeBtn = dialog.querySelector('[data-flow-close]');
      if (closeBtn) closeBtn.focus({ preventScroll: true });
    }
    function closeDialog() {
      if (!dialog || !dialog.open) return;
      if (typeof dialog.close === 'function') dialog.close();
      else dialog.removeAttribute('open');
    }
    function restoreFlow() {
      if (!flow.classList.contains('is-expanded')) return;
      flow.classList.remove('is-expanded');
      slot.appendChild(flow);
      document.documentElement.classList.remove('mgn-flow-lock');
      if (expandBtn) expandBtn.focus({ preventScroll: true });
    }
    if (dialog) {
      dialog.addEventListener('close', restoreFlow);
      dialog.addEventListener('click', function (e) { if (e.target === dialog) closeDialog(); });
      dialog.querySelectorAll('[data-flow-close]').forEach(function (b) {
        b.addEventListener('click', closeDialog);
      });
    }
    if (expandBtn) expandBtn.addEventListener('click', openDialog);
    canvas.addEventListener('click', function (e) {
      if (lastWasDrag) { lastWasDrag = false; return; }
      if (dialog && dialog.open) return;
      if (e.target.closest && e.target.closest('[data-node-id]')) return;
      openDialog();
    });
  });

  /* ---------- phone demos (.pd): replay sequences ---------- */
  document.querySelectorAll('.pd').forEach(function (demo) {
    var steps = demo.querySelectorAll('.pd-step');
    var toggles = demo.querySelectorAll('[data-on]');
    var outs = demo.querySelectorAll('.pd-out');
    var timers = [];
    function clearTimers() { timers.forEach(clearTimeout); timers = []; }
    function reset() {
      clearTimers();
      steps.forEach(function (s) { s.removeAttribute('data-state'); });
      toggles.forEach(function (t) {
        if (!t.closest('.pd-tabs')) t.setAttribute('data-on', 'false');
      });
      outs.forEach(function (o) { o.setAttribute('data-wait', 'false'); });
      demo.querySelectorAll('.pd-btn').forEach(function (b) { b.setAttribute('data-pressed', 'false'); });
    }
    function run() {
      reset();
      var stepMs = reduced ? 0 : 620;
      var total = Math.max(steps.length, toggles.length);
      outs.forEach(function (o) { o.setAttribute('data-wait', 'true'); });
      for (var k = 0; k < total; k++) {
        (function (i) {
          timers.push(setTimeout(function () {
            var s = steps[i];
            if (s) {
              s.setAttribute('data-state', 'run');
              timers.push(setTimeout(function () { s.setAttribute('data-state', 'done'); }, reduced ? 0 : 520));
            }
            var t = toggles[i];
            if (t && !t.closest('.pd-tabs')) t.setAttribute('data-on', 'true');
            if (i === total - 1) outs.forEach(function (o) { o.setAttribute('data-wait', 'false'); });
          }, i * stepMs));
        })(k);
      }
      if (reduced) outs.forEach(function (o) { o.setAttribute('data-wait', 'false'); });
    }
    demo.querySelectorAll('.pd-btn').forEach(function (b) {
      b.addEventListener('click', function () {
        b.setAttribute('data-pressed', 'true');
        setTimeout(function () { b.setAttribute('data-pressed', 'false'); run(); }, reduced ? 0 : 350);
      });
    });
    demo.querySelectorAll('button').forEach(function (b) {
      if (/replay/i.test(textOf(b))) b.addEventListener('click', run);
    });
    demo.querySelectorAll('.pd-tabs button').forEach(function (tab) {
      tab.addEventListener('click', function () {
        tab.parentElement.querySelectorAll('button').forEach(function (t) { t.setAttribute('data-on', 'false'); });
        tab.setAttribute('data-on', 'true');
      });
    });
    onceInView(demo, run, { threshold: 0.35 });
  });

  /* ---------- cricket moments: 4s slideshow on the hobbies card ---------- */
  document.querySelectorAll('[data-moments]').forEach(function (box) {
    var slides = Array.prototype.slice.call(box.querySelectorAll('.mgn-moment'));
    var dots = Array.prototype.slice.call(box.querySelectorAll('.mgn-moment-dots button'));
    if (!slides.length) return;
    var i = 0, timer = null, noAuto = false;
    function show(n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.setAttribute('data-on', k === i ? 'true' : 'false'); });
      dots.forEach(function (d, k) { d.setAttribute('data-on', k === i ? 'true' : 'false'); });
    }
    function start() { if (timer || reduced || noAuto) return; timer = setInterval(function () { show(i + 1); }, 4000); }
    function stop() { if (timer) { clearInterval(timer); timer = null; } }
    dots.forEach(function (d) {
      d.addEventListener('click', function () {
        show(+d.getAttribute('data-goto'));
        stop(); start();
      });
    });
    /* click the cricket card -> big-screen slideshow (auto-advances, arrows/dots/keys) */
    var dialog = box.querySelector('[data-moment-dialog]');
    if (dialog) {
      var bigSlides = Array.prototype.slice.call(dialog.querySelectorAll('.mgn-moment-big'));
      var bigDots = Array.prototype.slice.call(dialog.querySelectorAll('.mgn-moment-big-dots button'));
      var countEl = dialog.querySelector('[data-moment-count]');
      var bi = 0, bigTimer = null;
      function showBig(n) {
        bi = (n + bigSlides.length) % bigSlides.length;
        bigSlides.forEach(function (s, k) { s.setAttribute('data-on', k === bi ? 'true' : 'false'); });
        bigDots.forEach(function (d, k) { d.setAttribute('data-on', k === bi ? 'true' : 'false'); });
        if (countEl) countEl.textContent = (bi + 1) + ' / ' + bigSlides.length;
      }
      function startBig() { if (bigTimer || reduced || noAuto) return; bigTimer = setInterval(function () { showBig(bi + 1); }, 4000); }
      function stopBig() { if (bigTimer) { clearInterval(bigTimer); bigTimer = null; } }
      box.addEventListener('click', function (e) {
        if (e.target.closest && e.target.closest('.mgn-moment-dots')) return;
        if (e.target.closest && e.target.closest('[data-moment-dialog]')) return;
        if (dialog.open) return;
        if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', '');
        showBig(i);
        stop();
        if (!player) startBig();
      });
      var closeB = dialog.querySelector('[data-moment-close]');
      if (closeB) closeB.addEventListener('click', function () { dialog.close(); });
      dialog.addEventListener('click', function (e) {
        if (e.target === dialog) dialog.close();
      });
      dialog.addEventListener('close', function () { stopBig(); show(bi); start(); });
      var prevB = dialog.querySelector('[data-moment-prev]');
      var nextB = dialog.querySelector('[data-moment-next]');
      if (prevB) prevB.addEventListener('click', function () { showBig(bi - 1); stopBig(); startBig(); });
      if (nextB) nextB.addEventListener('click', function () { showBig(bi + 1); stopBig(); startBig(); });
      bigDots.forEach(function (d) { d.addEventListener('click', function () { showBig(+d.getAttribute('data-goto')); stopBig(); startBig(); }); });
      dialog.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') { showBig(bi + 1); stopBig(); startBig(); }
        if (e.key === 'ArrowLeft') { showBig(bi - 1); stopBig(); startBig(); }
      });
      /* music player (music card only): plays local videos named trackN.mp4
         in assets/hobbies/music/audio/, synced with the slideshow */
      var player = dialog.querySelector('[data-music-player]');
      var audio = dialog.querySelector('[data-music-audio]');
      if (player && audio) {
        noAuto = true; /* music section: no auto-swipe, manual navigation only */
        stop();
        var coverEl = dialog.querySelector('[data-music-cover]');
        var blurEl = dialog.querySelector('[data-music-blur]');
        var titleEl = dialog.querySelector('[data-music-title]');
        var artistEl = dialog.querySelector('[data-music-artist]');
        var playBtn = dialog.querySelector('[data-music-play]');
        var seekEl = dialog.querySelector('[data-music-seek]');
        var curEl = dialog.querySelector('[data-music-cur]');
        var durEl = dialog.querySelector('[data-music-dur]');
        var timeEl = dialog.querySelector('[data-music-time]');
        var waveEl = dialog.querySelector('[data-music-wave]');
        var downloadEl = dialog.querySelector('[data-music-download]');
        var shareBtn = dialog.querySelector('[data-music-share]');
        var pPrev = dialog.querySelector('[data-music-prev]');
        var pNext = dialog.querySelector('[data-music-next]');
        var noteEl = dialog.querySelector('[data-music-note]');
        var bars = [];
        function fmt(t) { if (!isFinite(t) || t < 0) return '0:00'; var m = Math.floor(t / 60), s = Math.floor(t % 60); return m + ':' + (s < 10 ? '0' : '') + s; }
        function fmt2(t) { if (!isFinite(t) || t < 0) return '00:00'; var m = Math.floor(t / 60), s = Math.floor(t % 60); return (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s; }
        function buildWave(seed) {
          if (!waveEl) return;
          waveEl.innerHTML = ''; bars = [];
          for (var k = 0; k < 72; k++) {
            var v = Math.sin((k + 1) * 12.9898 + seed * 78.233) * 43758.5453;
            var frac = (v - Math.floor(v)) * 0.72 + Math.sin(k * 0.35 + seed) * 0.12 + 0.28;
            var bar = document.createElement('i');
            bar.style.height = Math.max(14, Math.min(100, Math.round(frac * 100))) + '%';
            waveEl.appendChild(bar); bars.push(bar);
          }
        }
        function playAudio() {
          var pr = audio.play();
          if (pr && pr.catch) pr.catch(function () {
            playBtn.textContent = '▶';
            if (noteEl) noteEl.textContent = 'No video file yet. Add track' + (bi + 1) + '.mp4 to assets/hobbies/music/audio/ to play this song.';
          });
        }
        function syncPlayer(autoplay) {
          var wantSrc = 'assets/hobbies/music/audio/track' + (bi + 1) + '.mp4';
          if (audio.getAttribute('src') !== wantSrc && (autoplay || audio.getAttribute('src'))) {
            audio.setAttribute('src', wantSrc);
            audio.load();
          }
          if (audio.tagName === 'VIDEO') {
            audio.style.display = '';
            var bimg = bigSlides[bi] ? bigSlides[bi].querySelector('img') : null;
            if (bimg) audio.poster = bimg.getAttribute('src');
          }
          audio.load();
          if (coverEl) coverEl.setAttribute('src', 'assets/hobbies/music/cover' + (bi + 1) + '.jpg');
          if (blurEl) blurEl.setAttribute('src', 'assets/hobbies/music/cover' + (bi + 1) + '.jpg');
          if (downloadEl) downloadEl.setAttribute('href', 'assets/hobbies/music/audio/track' + (bi + 1) + '.mp4');
          var copy = bigSlides[bi] ? bigSlides[bi].querySelector('.mgn-moment-big-copy') : null;
          if (copy && titleEl && copy.children[0]) titleEl.textContent = copy.children[0].textContent;
          if (copy && artistEl && copy.children[1]) artistEl.textContent = copy.children[1].textContent;
          if (bigSlides[bi] && bigSlides[bi].getAttribute('data-ptitle') && titleEl) titleEl.textContent = bigSlides[bi].getAttribute('data-ptitle');
          if (seekEl) seekEl.value = 0;
          if (curEl) curEl.textContent = '0:00';
          if (durEl) durEl.textContent = '0:00';
          if (timeEl) timeEl.textContent = '00:00-00:00';
          buildWave(bi);
          if (autoplay) playAudio();
        }
        var _showBig = showBig;
        showBig = function (n) { var was = !audio.paused || dialog.open; _showBig(n); syncPlayer(was); };
        playBtn.addEventListener('click', function () {
          if (audio.paused) {
            var want = 'assets/hobbies/music/audio/track' + (bi + 1) + '.mp4';
            if (audio.getAttribute('src') !== want) syncPlayer(true);
            else playAudio();
          }
          else { audio.pause(); }
        });
        audio.addEventListener('play', function () { playBtn.textContent = '❚❚'; });
        audio.addEventListener('pause', function () { playBtn.textContent = '▶'; });
        audio.addEventListener('loadedmetadata', function () {
          if (durEl) durEl.textContent = fmt(audio.duration);
          if (timeEl) timeEl.textContent = fmt2(audio.currentTime) + '-' + fmt2(audio.duration);
        });
        audio.addEventListener('timeupdate', function () {
          if (audio.duration && seekEl) seekEl.value = Math.round((audio.currentTime / audio.duration) * 1000);
          if (curEl) curEl.textContent = fmt(audio.currentTime);
          if (timeEl) timeEl.textContent = fmt2(audio.currentTime) + '-' + fmt2(audio.duration);
          if (audio.duration && bars.length) {
            var fr = audio.currentTime / audio.duration;
            bars.forEach(function (b, k) { b.classList.toggle('is-on', k / bars.length < fr); });
          }
        });
        if (waveEl) waveEl.addEventListener('click', function (e) {
          if (!audio.duration) return;
          var r = waveEl.getBoundingClientRect();
          audio.currentTime = ((e.clientX - r.left) / r.width) * audio.duration;
        });
        if (shareBtn) shareBtn.addEventListener('click', function () {
          var url = window.location.href.split('#')[0];
          function done() { if (noteEl) { noteEl.textContent = 'Link copied to clipboard.'; setTimeout(function () { noteEl.textContent = ''; }, 2200); } }
          if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, done);
        });
        if (pPrev) pPrev.addEventListener('click', function () { showBig(bi - 1); stopBig(); startBig(); });
        if (pNext) pNext.addEventListener('click', function () { showBig(bi + 1); stopBig(); startBig(); });
        buildWave(0);
        audio.addEventListener('ended', function () { showBig(bi + 1); playAudio(); });
        audio.addEventListener('error', function () {
          if (audio.tagName === 'VIDEO') audio.style.display = 'none';
          playBtn.textContent = '▶';
          if (noteEl && audio.getAttribute('src')) noteEl.textContent = 'No video file yet. Add track' + (bi + 1) + '.mp4 to assets/hobbies/music/audio/ to play this song.';
        });
        if (seekEl) seekEl.addEventListener('input', function () {
          if (audio.duration) audio.currentTime = (seekEl.value / 1000) * audio.duration;
        });
        dialog.addEventListener('close', function () { audio.pause(); });
      }
    }
    if (hasIO) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { if (e.isIntersecting) start(); else stop(); });
      }, { threshold: 0.25 });
      io.observe(box);
    } else {
      start();
    }
  });

  /* ---------- Echo Reach dashboard: tabs, animated KPIs/charts, approval queue ---------- */
  document.querySelectorAll('[data-echo]').forEach(function (root) {
    var tabs = Array.prototype.slice.call(root.querySelectorAll('[data-echo-tab]'));
    var views = {};
    root.querySelectorAll('[data-echo-view]').forEach(function (v) { views[v.getAttribute('data-echo-view')] = v; });
    var badge = root.querySelector('[data-echo-badge]');
    var statusEl = root.querySelector('[data-echo-status]');
    var statusIdx = 0, statusTimer = null, liveTimer = null, liveIdx = 0, inView = false;
    var STATUS_LINES = [
      'Gemini is drafting personalised outreach…',
      'RabbitMQ queue · delivering the next batch…',
      'Tracking opens, replies and failures…',
      'Failed sends are queued for retry…'
    ];
    function setStatus(msg) {
      if (!statusEl) return;
      statusEl.classList.add('is-swap');
      setTimeout(function () { statusEl.textContent = msg; statusEl.classList.remove('is-swap'); }, reduced ? 0 : 260);
    }
    function countUp(el) {
      var target = parseFloat(el.getAttribute('data-echo-count')) || 0;
      var dec = parseInt(el.getAttribute('data-decimals') || '0', 10);
      if (reduced) { el.textContent = target.toFixed(dec); return; }
      var t0 = null, dur = 1300;
      function step(t) {
        if (!t0) t0 = t;
        var p = Math.min((t - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
        el.textContent = (target * e).toFixed(dec);
        if (p < 1) requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    }
    function playPipeline() {
      root.classList.remove('is-in');
      void root.offsetWidth; /* restart CSS animations */
      root.classList.add('is-in');
      root.querySelectorAll('[data-echo-count]').forEach(countUp);
    }
    /* tabs */
    function showTab(name) {
      tabs.forEach(function (t) { t.classList.toggle('is-on', t.getAttribute('data-echo-tab') === name); });
      Object.keys(views).forEach(function (k) { views[k].classList.toggle('is-on', k === name); });
      if (name === 'pipeline') playPipeline();
      if (name === 'queue') restartCards();
    }
    tabs.forEach(function (t) {
      t.addEventListener('click', function () { showTab(t.getAttribute('data-echo-tab')); });
    });
    /* queue: statuses, filters, actions */
    var cards = Array.prototype.slice.call(root.querySelectorAll('[data-echo-card]'));
    var filters = Array.prototype.slice.call(root.querySelectorAll('[data-echo-filter]'));
    var emptyEl = root.querySelector('[data-echo-empty]');
    function cardState(c) { return c.getAttribute('data-state'); }
    function refreshCounts(pop) {
      var pending = cards.filter(function (c) { return cardState(c) === 'pending'; }).length;
      if (badge) {
        badge.textContent = pending;
        if (pop && !reduced) { badge.classList.remove('is-pop'); void badge.offsetWidth; badge.classList.add('is-pop'); }
      }
      filters.forEach(function (f) {
        var n = f.querySelector('[data-echo-n]');
        if (!n) return;
        var k = f.getAttribute('data-echo-filter');
        n.textContent = k === 'all' ? cards.length : cards.filter(function (c) { return cardState(c) === k; }).length;
      });
      applyFilter();
    }
    function applyFilter() {
      var active = root.querySelector('[data-echo-filter].is-on');
      var k = active ? active.getAttribute('data-echo-filter') : 'all';
      var shown = 0;
      cards.forEach(function (c) {
        var show = k === 'all' || cardState(c) === k;
        c.classList.toggle('is-hidden', !show);
        if (show) shown++;
      });
      if (emptyEl) emptyEl.classList.toggle('is-on', shown === 0);
    }
    function restartCards() {
      cards.forEach(function (c) { c.style.animation = 'none'; void c.offsetWidth; c.style.animation = ''; });
      applyFilter();
    }
    function setCardState(c, state, label) {
      c.setAttribute('data-state', state);
      c.classList.toggle('is-skipped', state === 'skipped');
      var pill = c.querySelector('.mgn-echo-pill');
      if (pill) { pill.setAttribute('data-st', state); pill.textContent = label; }
      var btns = c.querySelector('[data-echo-qbtns]');
      if (btns) {
        btns.innerHTML = '';
        if (state === 'pending') {
          btns.innerHTML = '<button type="button" class="mgn-echo-btn mgn-echo-btn-go" data-echo-act="approve">&#10003; Approve</button>' +
                           '<button type="button" class="mgn-echo-btn mgn-echo-btn-ghost" data-echo-act="skip">Skip</button>';
        } else if (state === 'approved') {
          btns.innerHTML = '<button type="button" class="mgn-echo-btn mgn-echo-btn-dark" data-echo-act="send">&#9993; Mark sent</button>' +
                           '<button type="button" class="mgn-echo-btn mgn-echo-btn-ghost" data-echo-act="skip">Skip</button>';
        }
      }
      refreshCounts(true);
    }
    root.addEventListener('click', function (e) {
      var actBtn = e.target.closest ? e.target.closest('[data-echo-act]') : null;
      if (actBtn) {
        var card = actBtn.closest('[data-echo-card]');
        var company = card ? (card.getAttribute('data-echo-company') || 'this contact') : 'this contact';
        if (actBtn.getAttribute('data-echo-act') === 'approve') {
          setCardState(card, 'approved', 'Approved');
          setStatus('Approved ' + company + ' for the morning window ✓');
        } else if (actBtn.getAttribute('data-echo-act') === 'send') {
          setCardState(card, 'sent', 'Sent');
          setStatus('Sent to ' + company + ' via Gmail API ✓');
        } else if (actBtn.getAttribute('data-echo-act') === 'skip') {
          setCardState(card, 'skipped', 'Skipped');
          setStatus('Skipped ' + company);
        }
        return;
      }
      var f = e.target.closest ? e.target.closest('[data-echo-filter]') : null;
      if (f) {
        filters.forEach(function (x) { x.classList.toggle('is-on', x === f); });
        restartCards();
        return;
      }
      var chip = e.target.closest ? e.target.closest('[data-echo-chip]') : null;
      if (chip) { chip.classList.toggle('is-on'); return; }
    });
    var acceptBtn = root.querySelector('[data-echo-accept]');
    if (acceptBtn) acceptBtn.addEventListener('click', function () {
      var n = 0;
      cards.forEach(function (c) { if (cardState(c) === 'pending') { setCardState(c, 'approved', 'Approved'); n++; } });
      refreshCounts(true);
      setStatus(n ? 'Approved ' + n + ' contacts for the 7:30 AM window ✓' : 'No pending contacts to approve');
    });
    var copyBtn = root.querySelector('[data-echo-copy]');
    if (copyBtn) copyBtn.addEventListener('click', function () {
      var lines = cards.filter(function (c) { return cardState(c) === 'approved'; })
        .map(function (c) { return '- ' + (c.getAttribute('data-echo-company') || '') + ' (' + (c.querySelector('.mgn-echo-qtitle') ? c.querySelector('.mgn-echo-qtitle').textContent.trim() : '') + ')'; });
      var msg = lines.length
        ? 'Send approved outreach for tomorrow 7:30 AM (Gmail API, RabbitMQ queue):\n' + lines.join('\n')
        : 'Approve at least one contact first.';
      function done() {
        var old = copyBtn.textContent;
        copyBtn.textContent = 'Copied ✓';
        setStatus(lines.length ? 'Approval list copied, ready for the morning run ✓' : 'Nothing approved yet, approve a contact first');
        setTimeout(function () { copyBtn.textContent = old; }, 1800);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(msg).then(done, done);
      } else { done(); }
    });
    /* schedule: range label */
    var range = root.querySelector('[data-echo-range]');
    var rangeVal = root.querySelector('[data-echo-range-val]');
    if (range && rangeVal) range.addEventListener('input', function () {
      rangeVal.textContent = range.value + ' / day';
    });
    /* replay + rotating status + live scan (paused when off-screen / reduced) */
    var replayBtn = root.querySelector('[data-echo-replay]');
    if (replayBtn) replayBtn.addEventListener('click', function () {
      playPipeline();
      setStatus('Replaying the campaign…');
    });
    /* expanded window (same treatment as the workflow panels on projects 1 & 2):
       the dashboard moves into a <dialog>; the interactive Echo Reach workflow
       card sits inside the same dialog directly underneath the dashboard
       (reached by scrolling) — it is not shown on the main sheet. */
    var slot = root.parentNode;
    var dialog = slot ? slot.querySelector('[data-echo-dialog]') : null;
    var expandBtn = root.querySelector('[data-echo-expand]');
    function openEcho() {
      if (!dialog || !dialog.showModal) return;
      var stage = dialog.querySelector('[data-echo-stage]');
      if (stage) stage.appendChild(root);
      root.classList.add('is-expanded');
      document.documentElement.classList.add('mgn-flow-lock');
      dialog.showModal();
      playPipeline();
    }
    if (expandBtn) expandBtn.addEventListener('click', openEcho);
    if (dialog) {
      var closeBtn = dialog.querySelector('[data-echo-close]');
      if (closeBtn) closeBtn.addEventListener('click', function () { dialog.close(); });
      dialog.addEventListener('click', function (e) {
        var r = dialog.getBoundingClientRect();
        if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
      });
      dialog.addEventListener('close', function () {
        if (slot) slot.insertBefore(root, dialog);
        root.classList.remove('is-expanded');
        document.documentElement.classList.remove('mgn-flow-lock');
      });
    }
    function startLoops() {
      if (reduced || statusTimer) return;
      statusTimer = setInterval(function () {
        statusIdx = (statusIdx + 1) % STATUS_LINES.length;
        setStatus(STATUS_LINES[statusIdx]);
      }, 3400);
      liveTimer = setInterval(function () {
        var visible = cards.filter(function (c) { return !c.classList.contains('is-hidden'); });
        if (!visible.length || !views.queue || !views.queue.classList.contains('is-on')) return;
        cards.forEach(function (c) { c.classList.remove('is-live'); });
        liveIdx = (liveIdx) % visible.length;
        visible[liveIdx].classList.add('is-live');
        liveIdx++;
      }, 2600);
    }
    function stopLoops() {
      if (statusTimer) { clearInterval(statusTimer); statusTimer = null; }
      if (liveTimer) { clearInterval(liveTimer); liveTimer = null; }
    }
    if (hasIO) {
      var io2 = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          inView = e.isIntersecting;
          if (inView) { playPipeline(); startLoops(); } else { stopLoops(); }
        });
      }, { threshold: 0.25 });
      io2.observe(root);
    } else {
      playPipeline();
    }
    refreshCounts(false);
  });

  /* ---------- hobbies travel video: play only while visible ---------- */
  document.querySelectorAll('video').forEach(function (v) {
    if (!hasIO) { if (!reduced) v.play().catch(function () {}); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (reduced) return;
        if (e.isIntersecting) v.play().catch(function () {}); else v.pause();
      });
    }, { threshold: 0.25 });
    io.observe(v);
  });
})();
