// Animations de C-Studio : moteur commun (plan _docs/plan_animations_cstudio.md), lots 0 à 5.
(function () {
  'use strict';

  var root = document.documentElement;
  var SVGNS = 'http://www.w3.org/2000/svg';
  var KEY_MODE = 'cstudio.animations';
  var MODES = ['full', 'subtle', 'none'];
  var MAX_LOOPS = 16;
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var Fx = window.Fx = { hooks: { agentState: [] }, t0: performance.now() };

  /* ---------- Rôles : le SEUL endroit où renseigner les vrais sélecteurs (voir 3.7) ---------- */
  var ROLES = Fx.ROLES = {
    app:       { sel: '.app' },
    logo:      { sel: '[data-ui="logo"]' },
    panel:     { sel: '.side, #content, #chat', layer: false },
    navIcon:   { sel: '.side button[data-groupe]', layer: true },
    btn:       { sel: '.action, .launch', layer: true },
    sendBtn:   { sel: '#chat-envoyer' },
    card:      { sel: '.cards > .card', layer: true },
    details:   { sel: '.arbre details' },
    foldArrow: { sel: null },
    badge:     { sel: null, layer: true },
    agentCard: { sel: null, layer: true },
    statusDot: { sel: '.monde-point' },
    stepSeg:   { sel: '.consoles-pas', layer: true }
  };
  Fx.SWITCH_HOST = '.top';
  Fx.SWITCH_BTN_CLASS = '';

  Fx.q = function (role) { var r = ROLES[role]; return r && r.sel ? document.querySelector(r.sel) : null; };
  Fx.qa = function (role) { var r = ROLES[role]; return r && r.sel ? Array.prototype.slice.call(document.querySelectorAll(r.sel)) : []; };
  function dashed(n) { return n.replace(/[A-Z]/g, function (c) { return '-' + c.toLowerCase(); }); }

  /* ---------- Mode d'animation ---------- */
  function stored() { try { var v = localStorage.getItem(KEY_MODE); return MODES.indexOf(v) >= 0 ? v : null; } catch (e) { return null; } }
  function systemMode() { return (mq && mq.matches) ? 'none' : 'full'; }
  function apply(m) {
    if (root.getAttribute('data-anim') === m) return;
    root.setAttribute('data-anim', m);
    document.dispatchEvent(new CustomEvent('fx:mode', { detail: { mode: m } }));
  }
  Fx.mode = function () { return root.getAttribute('data-anim') || 'full'; };
  Fx.setMode = function (m) {
    if (MODES.indexOf(m) < 0) return;
    try { localStorage.setItem(KEY_MODE, m); } catch (e) {}
    apply(m);
    if (m !== 'full') Fx.skipSpec();
  };
  apply(stored() || systemMode());   // exécuté dès le chargement : pas de clignotement
  if (mq && mq.addEventListener) mq.addEventListener('change', function () { if (!stored()) apply(systemMode()); });
  window.addEventListener('storage', function (e) { if (e.key === KEY_MODE) apply(stored() || systemMode()); });

  /* ---------- Type d'entrée courant (souris / clavier / manette) ---------- */
  Fx.setInput = function (kind) { if (root.getAttribute('data-input') !== kind) root.setAttribute('data-input', kind); };
  document.addEventListener('pointerdown', function () { Fx.setInput('mouse'); }, true);
  document.addEventListener('keydown', function () { Fx.setInput('kbd'); }, true);

  /* ---------- Onglet du navigateur masqué : pause des boucles ---------- */
  document.addEventListener('visibilitychange', function () { root.toggleAttribute('data-fx-hidden', document.hidden); });

  /* ---------- Lancer une animation ponctuelle par classe ---------- */
  var tm = new WeakMap();
  Fx.play = function (el, cls, ms, after) {
    if (!el || Fx.mode() === 'none') return;
    var m = tm.get(el) || {};
    clearTimeout(m[cls]);
    el.classList.remove(cls);
    void el.offsetWidth;                       // relance l'animation (un seul élément à la fois)
    el.classList.add(cls);
    m[cls] = setTimeout(function () { el.classList.remove(cls); if (after) after(); }, ms);
    tm.set(el, m);
  };

  /* ---------- Couche d'effets décorative ---------- */
  Fx.layer = function (el) {
    var l = el.querySelector(':scope > .fx-layer');
    if (l) return l;
    if (getComputedStyle(el).position === 'static') el.classList.add('fx-rel');
    l = document.createElement('span');
    l.className = 'fx-layer';
    l.setAttribute('aria-hidden', 'true');
    l.innerHTML = '<i class="fx-halo"></i><i class="fx-flash"></i><i class="fx-ring"></i><i class="fx-dot"></i>';
    el.appendChild(l);
    return l;
  };

  /* Éclat bref : o.ms durée, o.flat fond uni (messages), o.out fondu seul (sans pic) */
  Fx.flash = function (el, o) {
    if (!el || Fx.mode() === 'none') return;
    o = o || {};
    var f = Fx.layer(el).querySelector('.fx-flash');
    f.style.setProperty('--fx-flash-ms', (o.ms || 400) + 'ms');
    if (o.flat) f.style.setProperty('--fx-flash-bg', 'rgba(248, 181, 33, .35)'); else f.style.removeProperty('--fx-flash-bg');
    Fx.play(f, o.out ? 'fx-go-out' : 'fx-go-pulse', o.ms || 400);
  };

  /* ---------- Boucles : seulement à l'écran, 16 au plus ---------- */
  var live = new Set();
  function refreshLive() { var n = 0; live.forEach(function (el) { el.classList.toggle('fx-live', n < MAX_LOOPS); n++; }); }
  var io = window.IntersectionObserver ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (e.isIntersecting) live.add(e.target);
      else { live.delete(e.target); e.target.classList.remove('fx-live'); }
    });
    refreshLive();
  }) : null;
  Fx.watchLoop = function (el, on) {
    if (!el) return;
    if (!io) { el.classList.toggle('fx-live', !!on); return; }
    if (on) io.observe(el);
    else { io.unobserve(el); live.delete(el); el.classList.remove('fx-live'); refreshLive(); }
  };

  /* ---------- Moments spectaculaires : file d'attente, délai de rejeu, interruption ---------- */
  var queue = [], running = null, last = {}, startedAt = 0, padRaf = 0, padPrev = {};
  function snapshot() {
    var m = {}, pads = navigator.getGamepads ? navigator.getGamepads() : [];
    for (var i = 0; i < pads.length; i++) { var p = pads[i]; if (!p) continue; for (var b = 0; b < p.buttons.length; b++) if (p.buttons[b].pressed) m[i + ':' + b] = 1; }
    return m;
  }
  function padTick() {            // tourne uniquement pendant un moment spectaculaire
    var now = snapshot(), k;
    for (k in now) if (!padPrev[k]) { padPrev = now; Fx.skipSpec(); return; }
    padPrev = now; padRaf = requestAnimationFrame(padTick);
  }
  function onInput() { if (performance.now() - startedAt > 300) Fx.skipSpec(); }   // ne bloque rien : aucun preventDefault
  function watchStart() {
    startedAt = performance.now(); padPrev = snapshot();
    document.addEventListener('keydown', onInput, true);
    document.addEventListener('pointerdown', onInput, true);
    if (navigator.getGamepads) padRaf = requestAnimationFrame(padTick);
  }
  function watchStop() {
    document.removeEventListener('keydown', onInput, true);
    document.removeEventListener('pointerdown', onInput, true);
    cancelAnimationFrame(padRaf);
  }
  function next() {
    if (running || !queue.length) return;
    var item = queue.shift(), finished = false, guard;
    running = item; last[item.id] = Date.now();
    watchStart();
    item.done = function () {
      if (finished) return; finished = true; clearTimeout(guard);
      running = null; watchStop(); next();
    };
    guard = setTimeout(function () { Fx.skipSpec(); }, item.opts.max || 12000);
    try { item.cancel = item.run(item.done); } catch (e) { item.done(); }
  }
  /* run(done) lance le moment et renvoie une fonction d'annulation.
     opts : cooldown (ms, 60000 par défaut), fallback (état fixe si non joué), anyMode (jouer aussi hors « complètes »), max (garde-fou). */
  Fx.spec = function (id, run, opts) {
    opts = opts || {};
    var cd = opts.cooldown == null ? 60000 : opts.cooldown;
    var blocked = (Fx.mode() !== 'full' && !opts.anyMode) || (last[id] && Date.now() - last[id] < cd);
    if (blocked) { if (opts.fallback) opts.fallback(); return false; }
    queue.push({ id: id, run: run, opts: opts });
    next();
    return true;
  };
  Fx.skipSpec = function () {
    queue.length = 0;
    if (!running) return;
    var r = running;
    try { if (typeof r.cancel === 'function') r.cancel(); } catch (e) {}
    r.done();
  };

  /* ---------- Rôles : pose des classes fx-* et des calques ---------- */
  Fx.scan = function (scope) {
    scope = scope || document;
    Object.keys(ROLES).forEach(function (name) {
      var r = ROLES[name];
      if (!r.sel) return;
      var list = [], cls = 'fx-' + dashed(name);
      if (scope.nodeType === 1 && scope.matches(r.sel)) list.push(scope);
      Array.prototype.push.apply(list, scope.querySelectorAll(r.sel));
      list.forEach(function (el) {
        el.classList.add(cls);
        if (r.layer) Fx.layer(el);
      });
    });
  };
  var pending = [], raf = 0;
  function flush() { raf = 0; var nodes = pending; pending = []; nodes.forEach(function (n) { if (n.isConnected) Fx.scan(n); }); }
  Fx.observe = function () {
    if (!window.MutationObserver || Fx._mo) return;
    Fx._mo = new MutationObserver(function (muts) {
      muts.forEach(function (m) {
        m.addedNodes.forEach(function (n) {
          if (n.nodeType !== 1 || n.hasAttribute('data-fx-ignore') || n.closest('.fx-layer')) return;
          pending.push(n);
        });
      });
      if (pending.length && !raf) raf = requestAnimationFrame(flush);
    });
    Fx._mo.observe(document.body, { childList: true, subtree: true });
  };

  /* ---------- Interrupteur « Animations » ---------- */
  Fx.mountSwitch = function (host) {
    if (!host || host.querySelector('.fx-switch')) return;
    var wrap = document.createElement('div');
    wrap.className = 'fx-switch';
    wrap.setAttribute('role', 'group');
    wrap.setAttribute('aria-label', 'Animations');
    var lab = document.createElement('span');
    lab.className = 'fx-switch-label';
    lab.textContent = 'Animations :';
    wrap.appendChild(lab);
    var defs = [['full', 'Complètes'], ['subtle', 'Discrètes'], ['none', 'Aucune']];
    var btns = defs.map(function (d) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'fx-switch-btn ' + Fx.SWITCH_BTN_CLASS;
      b.textContent = d[1];
      b.setAttribute('data-mode', d[0]);
      b.addEventListener('click', function () { Fx.setMode(d[0]); });   // le focus reste sur le bouton cliqué
      wrap.appendChild(b);
      return b;
    });
    function sync() { btns.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-mode') === Fx.mode())); }); }
    document.addEventListener('fx:mode', sync);
    sync();
    host.appendChild(wrap);
  };

  /* ---------- Outil de contrôle (console) ---------- */
  Fx.debug = {
    /* Lancer AVANT de déclencher une animation, sans toucher au clavier ni à la souris. */
    watch: function (ms) {
      var se = document.scrollingElement, max = 0, focusEvents = 0, start = document.activeElement, frames = 0, slow = 0, t0 = performance.now(), prev = t0;
      function f() { focusEvents++; }
      document.addEventListener('focusin', f, true);
      (function tick(t) {
        frames++; if (t - prev > 20) slow++; prev = t;
        var over = Math.max(se.scrollHeight - window.innerHeight, se.scrollWidth - window.innerWidth);
        if (over > max) max = over;
        if (t - t0 < (ms || 5000)) requestAnimationFrame(tick);
        else {
          document.removeEventListener('focusin', f, true);
          console.log({ debordementMaxPx: max, changementsDeFocus: focusEvents, focusInchange: document.activeElement === start, images: frames, imagesLentes: slow });
        }
      })(t0);
    },
    /* Animations réellement en cours (doit être 0 en mode « aucune » et sur un écran inactif). */
    running: function () { return document.getAnimations().filter(function (a) { return a.playState === 'running'; }).length; }
  };

  /* ---------- Démarrage ---------- */
  document.addEventListener('DOMContentLoaded', function () {
    Fx.scan(document);
    Fx.observe();
    if (Fx.SWITCH_HOST) Fx.mountSwitch(document.querySelector(Fx.SWITCH_HOST));
    if (Fx.intro) Fx.intro();                 // défini au lot 5
  });

  /* ===== LOT 1 : début ===== */
  Fx.tab = function (pane, icon, banner) {
    Fx.qa('navIcon').forEach(function (i) { i.removeAttribute('data-active'); });
    if (icon) icon.setAttribute('data-active', 'true');
    Fx.play(pane, 'fx-tab-in', 160);
    if (banner && Fx.brush) Fx.brush(banner);
  };

  /* P1 + P2 : corps = élément qui se déroule ; ouvert = booléen ; o.arrow, o.top (hauteur d'en-tête pour <details>), o.delay */
  Fx.fold = function (body, open, o) {
    o = o || {};
    if (o.arrow) o.arrow.setAttribute('data-open', open ? 'true' : 'false');
    if (!open || !body || Fx.mode() === 'none') return;
    if (getComputedStyle(body).position === 'static') body.classList.add('fx-rel');
    body.style.setProperty('--fx-top', (o.top || 0) + 'px');
    body.style.setProperty('--fx-h', body.offsetHeight + 'px');
    body.style.setProperty('--fx-delay', (o.delay || 0) + 'ms');
    Fx.play(body, 'fx-unfolding', 260 + (o.delay || 0), function () {
      body.style.removeProperty('--fx-top'); body.style.removeProperty('--fx-h'); body.style.removeProperty('--fx-delay');
    });
  };
  
  /* <details> : écouteur automatique, seulement après une action de l'utilisateur */
  var lastAct = 0, tBatch = [], tRaf = 0;
  ['click', 'keydown'].forEach(function (t) { document.addEventListener(t, function () { lastAct = performance.now(); }, true); });
  document.addEventListener('toggle', function (e) {
    var d = e.target;
    if (!(d instanceof HTMLDetailsElement) || !d.classList.contains('fx-details')) return;
    if (performance.now() - lastAct > 500) return;
    tBatch.push(d);
    if (tRaf) return;
    tRaf = requestAnimationFrame(function () {
      var list = tBatch; tBatch = []; tRaf = 0;
      var many = list.length > 12;                  // dépliage massif : pas d'animation
      list.forEach(function (d, i) {
        var s = d.querySelector(':scope > summary');
        var arrow = d.querySelector(':scope > summary .fx-fold-arrow');
        Fx.fold(many ? null : d, d.open, { arrow: arrow, top: s ? s.offsetHeight : 0, delay: (Fx.mode() === 'full' && list.length > 1) ? Math.min(i, 5) * 30 : 0 });
      });
    });
  }, true);
  /* ===== LOT 1 : fin ===== */
  /* ===== LOT 2 : début ===== */
  /* V1 : coche */
  Fx.check = function (el, linger) {
    if (!el) return;
    var layer = Fx.layer(el), old = layer.querySelector('.fx-check');
    if (old) old.remove();
    var s = document.createElementNS(SVGNS, 'svg');
    s.setAttribute('class', 'fx-check'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true');
    s.innerHTML = '<circle cx="12" cy="12" r="11"/><path d="M6.5 12.5l3.8 3.8 7.2-7.6"/>';
    layer.appendChild(s);
    setTimeout(function () { s.remove(); }, linger || 1400);
  };
  Fx.ok = function (el) { Fx.flash(el, { ms: 400 }); Fx.check(el, 1400); };
  
  /* V2 */
  Fx.error = function (el) { if (!el) return; Fx.layer(el); el.setAttribute('data-fx-error', 'true'); Fx.play(el, 'fx-shake-go', 300); };
  Fx.clearError = function (el) { if (el) el.removeAttribute('data-fx-error'); };
  
  /* M1 (M5 s'y ajoute au lot 6 via data-urgent) */
  Fx.message = function (el, o) {
    if (!el) return;
    o = o || {};
    if (o.urgent) el.setAttribute('data-urgent', 'true');
    Fx.flash(el, { out: true, flat: true, ms: 1200 });
    Fx.play(el, 'fx-msg-go', o.urgent ? 400 : 200);
  };
  
  /* M2 (le lot 5 enrichit Fx.badge pour N1) */
  Fx.pop = function (el) { Fx.play(el, 'fx-pop-go', 300); };
  Fx.badge = function (el) { if (el) { Fx.layer(el); Fx.pop(el); } };
  
  /* A2 + socle des états d'agent (les lots 4 et 6 s'y accrochent) */
  Fx._deferred = new Map();
  Fx.agentState = function (els, state, o) {
    o = o || {};
    var list = (els && els.nodeType) ? [els] : Array.prototype.slice.call(els || []);
    if (Fx._lock && !o.demo) { list.forEach(function (el) { Fx._deferred.set(el, [state, o]); }); return; }   // démo en cours (lot 6)
    list.forEach(function (el) {
      var prev = el.getAttribute('data-agent-state');
      if (prev === state) return;
      el.setAttribute('data-agent-state', state);
      Fx.watchLoop(el, state === 'working');
      if (el.classList.contains('fx-nav-icon') || el.classList.contains('fx-agent-card')) Fx.layer(el);
      if (!o.silent && Fx.mode() !== 'none') Fx.hooks.agentState.forEach(function (h) { h(el, prev, state, o); });
    });
  };
  Fx.flushDeferred = function () { var m = Fx._deferred; Fx._deferred = new Map(); m.forEach(function (v, el) { Fx.agentState(el, v[0], v[1]); }); };
  /* ===== LOT 2 : fin ===== */
  /* ===== LOT 3 : début ===== */
  /* P3 : sections custom */
  Fx.foldAll = function (items, open) {
    items.forEach(function (it, i) {
      Fx.fold(it.body, open, { arrow: it.arrow, top: it.top || 0, delay: (open && Fx.mode() === 'full') ? Math.min(i, 5) * 30 : 0 });
    });
  };
  
  /* T4 */
  Fx.pill = function (bar, active) {
    if (!bar || !active) return;
    if (getComputedStyle(bar).position === 'static') bar.classList.add('fx-rel');
    var s = bar.querySelector(':scope > .fx-slider'), first = false;
    if (!s) { s = document.createElement('span'); s.className = 'fx-slider'; s.setAttribute('aria-hidden', 'true'); bar.appendChild(s); first = true; }
    if (first) s.style.transition = 'none';
    s.style.width = active.offsetWidth + 'px';
    s.style.height = active.offsetHeight + 'px';
    s.style.transform = 'translate(' + active.offsetLeft + 'px,' + active.offsetTop + 'px)';
    if (first) { void s.offsetWidth; s.style.transition = ''; }
  };
  
  /* M3 */
  Fx.attention = function (icon, on) {
    if (!icon) return;
    if (on) {
      if (icon.getAttribute('data-attention') === 'true') return;
      Fx.layer(icon); icon.setAttribute('data-attention', 'true'); Fx.play(icon, 'fx-beat-go', 2400);
    } else icon.removeAttribute('data-attention');
  };
  
  /* M4 : écouteur automatique, ne gêne pas le clic */
  document.addEventListener('click', function (e) {
    var r = ROLES.sendBtn;
    if (!r.sel || !e.target.closest) return;
    var b = e.target.closest(r.sel);
    if (b) Fx.flash(b, { ms: 200 });
  }, true);
  
  /* V3 */
  Fx.step = function (bar, n) {
    if (!bar || !ROLES.stepSeg.sel) return;
    Array.prototype.forEach.call(bar.querySelectorAll(ROLES.stepSeg.sel), function (s, i) {
      Fx.layer(s); s.setAttribute('data-done', i < n ? 'true' : 'false');
    });
  };
  
  /* V4 */
  Fx.busy = function (el, on) {
    if (!el) return;
    var sp = el.querySelector(':scope > .fx-spinner');
    clearTimeout(el._fxBusy);
    if (on) {
      el.setAttribute('aria-busy', 'true'); el.classList.add('is-busy');
      if (!sp) { sp = document.createElement('span'); sp.className = 'fx-spinner'; sp.setAttribute('aria-hidden', 'true'); sp.textContent = '↻'; el.insertBefore(sp, el.firstChild); }
      el._fxBusy = setTimeout(function () { Fx.busy(el, false); }, 30000);
    } else {
      el.removeAttribute('aria-busy'); el.classList.remove('is-busy'); if (sp) sp.remove();
    }
  };
  
  /* N2 + N3 */
  Fx.seen = function (el) {
    if (!el || el.getAttribute('data-new') !== 'true') return;
    el.setAttribute('data-new', 'seen');
    setTimeout(function () { if (el.getAttribute('data-new') === 'seen') el.removeAttribute('data-new'); }, 300);
  };
  Fx.newItem = function (el) {
    if (!el) return;
    Fx.layer(el); el.setAttribute('data-new', 'true'); Fx.play(el, 'fx-new-go', 4000);
    var seen = function () { el.removeEventListener('pointerenter', seen); el.removeEventListener('focusin', seen); Fx.seen(el); };
    setTimeout(function () { el.addEventListener('pointerenter', seen); el.addEventListener('focusin', seen); }, 600);
  };
  /* ===== LOT 3 : fin ===== */
  /* ===== LOT 4 : début ===== */
  Fx.emberOut = function (el, ms) {
    el.style.setProperty('--fx-ember-ms', ms + 'ms');
    Fx.play(el, 'fx-ember-go', ms);
  };
  Fx.hooks.agentState.push(function (el, prev, next, o) {
    if (!el.classList.contains('fx-agent-card')) return;
    if (next === 'working') { Fx.flash(el, { ms: 400 }); return; }                              // A4
    if (prev !== 'working') return;
    if (next === 'done' && o.important && Fx.milestone && Fx.milestone(el)) return;           // A6 (lot 5) prend la main
    Fx.emberOut(el, next === 'done' ? 600 : 300);                                              // A5 : 600 ms ; A7 : 300 ms
    if (next === 'done') Fx.check(el, 1400);                                                   // A5 : coche
  });
  /* ===== LOT 4 : fin ===== */
  /* ===== LOT 5 : début ===== */
  var KEY_INTRO = 'cstudio.intro.done';
  var introPlayed = false;
  try { introPlayed = sessionStorage.getItem(KEY_INTRO) === '1'; } catch (e) {}
  if (Fx.mode() === 'full' && !introPlayed) {
    root.classList.add('fx-intro-pending');                       // rideau dès le premier affichage
    Fx._introGuard = setTimeout(function () { root.classList.remove('fx-intro-pending'); }, 3500);
  }
  
  /* O2 / D1 : tracé d'un cadre (el = élément cadré) */
  Fx.trace = function (el, ms, delay) {
    if (!el || Fx.mode() !== 'full') return;
    var w = el.offsetWidth, h = el.offsetHeight;
    if (!w || !h) return;
    var svg = document.createElementNS(SVGNS, 'svg'), rect = document.createElementNS(SVGNS, 'rect');
    svg.setAttribute('class', 'fx-trace'); svg.setAttribute('width', w); svg.setAttribute('height', h);
    svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); svg.setAttribute('aria-hidden', 'true');
    rect.setAttribute('x', 1); rect.setAttribute('y', 1); rect.setAttribute('width', w - 2); rect.setAttribute('height', h - 2); rect.setAttribute('rx', 6);
    svg.appendChild(rect);
    svg.style.setProperty('--fx-len', Math.round(2 * (w + h)) + 'px');
    svg.style.setProperty('--fx-trace-ms', (ms || 1200) + 'ms');
    svg.style.setProperty('--fx-trace-delay', (delay || 0) + 'ms');
    Fx.layer(el).appendChild(svg);
    setTimeout(function () { svg.remove(); }, (ms || 1200) + (delay || 0) + 500);
  };
  
  /* O1 + O2 + O3 */
  Fx.intro = function () {
    clearTimeout(Fx._introGuard);
    if (introPlayed) { root.classList.remove('fx-intro-pending'); return; }
    introPlayed = true;
    try { sessionStorage.setItem(KEY_INTRO, '1'); } catch (e) {}
    if (Fx.mode() === 'subtle') Fx.play(Fx.q('app'), 'fx-fade-go', 160);
    if (Fx.mode() !== 'full') { root.classList.remove('fx-intro-pending'); return; }
    Fx.spec('intro', function (done) {
      var nodes = [], anim = null, panels = Fx.qa('panel');
      root.classList.add('fx-intro-run');
      panels.forEach(function (p, i) { p.style.setProperty('--fx-i', i); Fx.trace(p, 1200, 900); });
      var halo = document.createElement('div');
      halo.className = 'fx-intro-halo'; halo.setAttribute('aria-hidden', 'true'); halo.setAttribute('data-fx-ignore', '');
      document.body.appendChild(halo); nodes.push(halo);
      var logo = Fx.q('logo'), r = logo ? logo.getBoundingClientRect() : null;
      if (r && r.width > 0) {
        var S = Math.min(2.4, (window.innerWidth * 0.5) / r.width);
        var tx = window.innerWidth / 2 - (r.left + r.width * S / 2), ty = window.innerHeight / 2 - (r.top + r.height * S / 2);
        var c = logo.cloneNode(true);
        c.removeAttribute('id');
        Array.prototype.forEach.call(c.querySelectorAll('[id]'), function (n) { n.removeAttribute('id'); });
        c.setAttribute('aria-hidden', 'true'); c.setAttribute('inert', ''); c.setAttribute('data-fx-ignore', '');
        c.style.cssText += ';position:fixed;margin:0;left:' + r.left + 'px;top:' + r.top + 'px;width:' + r.width + 'px;height:' + r.height + 'px;z-index:2147483001;pointer-events:none;transform-origin:0 0;';
        document.body.appendChild(c); nodes.push(c);
        var big = 'translate(' + tx + 'px,' + ty + 'px) scale(' + S + ')', home = 'translate(0,0) scale(1)';
        anim = c.animate([
          { transform: big, opacity: 0, offset: 0 },
          { transform: big, opacity: 1, offset: 0.34 },
          { transform: big, opacity: 1, offset: 0.40, easing: 'cubic-bezier(.65,0,.35,1)' },
          { transform: home, opacity: 1, offset: 0.66 },
          { transform: home, opacity: 0, offset: 0.78 },
          { transform: home, opacity: 0, offset: 1 }
        ], { duration: 2500, fill: 'both' });
      }
      var t = setTimeout(end, 2500);
      function end() {
        clearTimeout(t);
        if (anim) anim.cancel();
        nodes.forEach(function (n) { n.remove(); });
        panels.forEach(function (p) { p.style.removeProperty('--fx-i'); });
        Array.prototype.forEach.call(document.querySelectorAll('.fx-trace'), function (n) { n.remove(); });
        root.classList.remove('fx-intro-run', 'fx-intro-pending');
        done();
      }
      return end;
    }, { max: 4000, fallback: function () { root.classList.remove('fx-intro-pending'); } });
  };
  
  var baseBadge = Fx.badge;
  Fx.badge = function (el, o) {
    baseBadge(el);
    if (!el || !(o && o.discover)) return;
    el.setAttribute('data-discover', 'true');
    Fx.spec('badge:' + (o.id || 'x'), function (done) {
      el.classList.add('fx-badge-burst');
      var t = setTimeout(end, 1500);
      function end() { clearTimeout(t); el.classList.remove('fx-badge-burst'); done(); }
      return end;
    });
  };
  Fx.badgeSeen = function (el) { if (el) el.removeAttribute('data-discover'); };
  
  function milestoneNow(card, done) {
    var layer = Fx.layer(card), sparks = [], i, s;
    card.classList.add('fx-milestone');
    for (i = 0; i < 14; i++) {
      s = document.createElement('b');
      s.className = 'fx-spark';
      s.style.left = (10 + Math.random() * 80) + '%';
      s.style.setProperty('--sx', Math.round(Math.random() * 80 - 40) + 'px');
      s.style.setProperty('--sd', Math.round(1100 + Math.random() * 600) + 'ms');
      s.style.setProperty('--sdel', Math.round(Math.random() * 400) + 'ms');
      layer.appendChild(s); sparks.push(s);
    }
    var t = setTimeout(end, 2000);
    function end() { clearTimeout(t); card.classList.remove('fx-milestone'); sparks.forEach(function (n) { n.remove(); }); if (done) done(); }
    return end;
  }
  Fx.milestone = function (card) {
    if (Fx.mode() === 'full' && Fx._lock) { milestoneNow(card); return true; }     // pendant la démo D2 (déjà dans un moment spectaculaire)
    Fx.spec('milestone', function (done) { return milestoneNow(card, done); },
      { fallback: function () { Fx.emberOut(card, 600); Fx.check(card, 1400); } });
    return true;                                                                  // « géré » : le hook du lot 4 ne rejoue pas A5
  };
  /* ===== LOT 5 : fin ===== */
  /* ===== LOT 6 : début ===== */
  /* ===== LOT 6 : fin ===== */
  /* ===== FIN DES LOTS ===== */
})();
