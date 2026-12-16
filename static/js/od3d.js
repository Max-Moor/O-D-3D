// O&D Impression 3D — interactions (menu, nuage de points 3D, filtres, visionneuse photo, vidéo)
document.documentElement.classList.remove('no-js');

const mb = document.querySelector('.menu-btn');
if (mb) mb.addEventListener('click', () => {
  const o = document.body.classList.toggle('open');
  mb.setAttribute('aria-expanded', o);
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') document.body.classList.remove('open'); });

document.querySelectorAll('[data-year]').forEach(e => e.textContent = new Date().getFullYear());

// Nuages de points : pièces "numérisées" en 3D, rotation auto + rotation à la souris / au doigt
const SHAPES = {
  flange() { const P = [], R1 = 1, R0 = .42, H = .34;
    for (let i = 0; i < 2600; i++) { const a = Math.random() * 6.283, r = R0 + Math.random() * (R1 - R0);
      if ([...Array(6)].some((_, k) => { const ha = k * Math.PI / 3; return Math.hypot(Math.cos(a) * r - Math.cos(ha) * .72, Math.sin(a) * r - Math.sin(ha) * .72) < .11; })) continue;
      P.push([Math.cos(a) * r, (Math.random() < .5 ? 1 : -1) * H * .25, Math.sin(a) * r]); }
    for (let i = 0; i < 900; i++) { const a = Math.random() * 6.283; P.push([Math.cos(a) * R1, (Math.random() - .5) * H * .5, Math.sin(a) * R1]); }
    for (let i = 0; i < 1200; i++) { const a = Math.random() * 6.283; P.push([Math.cos(a) * R0, -Math.random() * H * 1.6, Math.sin(a) * R0]); }
    for (let i = 0; i < 500; i++) { const a = Math.random() * 6.283, r = .25 + Math.random() * .17; P.push([Math.cos(a) * r, -H * 1.6, Math.sin(a) * r]); }
    return P; },
  gear() { const P = [], N = 18, Ri = .72, Ro = .95, Rh = .26, T = .14;
    const prof = a => { const u = ((a / 6.2832 * N) % 1 + 1) % 1; return u < .18 || u > .82 ? Ri : (u > .32 && u < .68 ? Ro : Ri + (Ro - Ri) * (u < .5 ? (u - .18) / .14 : (.82 - u) / .14)); };
    for (let i = 0; i < 3400; i++) { const a = Math.random() * 6.283, rm = prof(a), r = Rh + Math.sqrt(Math.random()) * (rm - Rh);
      if (r > .4 && r < .6 && [...Array(5)].some((_, k) => { const ha = k * 1.2566; return Math.hypot(Math.cos(a) * r - Math.cos(ha) * .5, Math.sin(a) * r - Math.sin(ha) * .5) < .09; })) continue;
      P.push([Math.cos(a) * r, (Math.random() < .5 ? 1 : -1) * T, Math.sin(a) * r]); }
    for (let i = 0; i < 1800; i++) { const a = Math.random() * 6.283, r = prof(a); P.push([Math.cos(a) * r, (Math.random() - .5) * 2 * T, Math.sin(a) * r]); }
    for (let i = 0; i < 500; i++) { const a = Math.random() * 6.283; P.push([Math.cos(a) * Rh, (Math.random() - .5) * 2 * T, Math.sin(a) * Rh]); }
    return P; },
  impeller() { const P = [], B = 8;
    for (let i = 0; i < 1100; i++) { const h = Math.random(), r = .34 - h * .22, a = Math.random() * 6.283; P.push([Math.cos(a) * r, .6 - h * 1.25, Math.sin(a) * r]); }
    for (let i = 0; i < 700; i++) { const a = Math.random() * 6.283, r = .9; P.push([Math.cos(a) * r, .6, Math.sin(a) * r]); }
    for (let i = 0; i < 500; i++) { const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * .9; P.push([Math.cos(a) * r, .62, Math.sin(a) * r]); }
    for (let b = 0; b < B; b++) for (let i = 0; i < 520; i++) { const h = Math.random(), s = Math.random(), rh = .34 - h * .22, rmax = .9 - h * .62, r = rh + s * (rmax - rh);
      const a = b * 6.283 / B + h * 1.3 + s * s * .9; P.push([Math.cos(a) * r, .6 - h * 1.25, Math.sin(a) * r]); }
    for (let b = 0; b < B; b++) for (let i = 0; i < 160; i++) { const h = Math.random(), rmax = .9 - h * .62, a = b * 6.283 / B + h * 1.3 + .9; P.push([Math.cos(a) * rmax, .6 - h * 1.25, Math.sin(a) * rmax]); }
    return P; },
  lattice() { const P = [], N = 3, L = .56, c = 2 * L / N, seg = (p, q, n) => { for (let i = 0; i < n; i++) { const t = Math.random(), j = .008; P.push([p[0] + (q[0] - p[0]) * t + (Math.random() - .5) * j, p[1] + (q[1] - p[1]) * t + (Math.random() - .5) * j, p[2] + (q[2] - p[2]) * t + (Math.random() - .5) * j]); } };
    for (let i = 0; i < N; i++) for (let k = 0; k < N; k++) for (let m = 0; m < N; m++) {
      const o = [-L + i * c, -L + k * c, -L + m * c], ctr = [o[0] + c / 2, o[1] + c / 2, o[2] + c / 2];
      for (let dx = 0; dx < 2; dx++) for (let dy = 0; dy < 2; dy++) for (let dz = 0; dz < 2; dz++) seg(ctr, [o[0] + dx * c, o[1] + dy * c, o[2] + dz * c], 35);
    }
    for (let a = 0; a <= N; a++) for (let b2 = 0; b2 <= N; b2++) { const u = -L + a * c, v = -L + b2 * c; seg([u, v, -L], [u, v, L], 45); seg([u, -L, v], [u, L, v], 45); seg([-L, u, v], [L, u, v], 45); }
    return P; },
  bracket() { const P = [], hole = (u, v, cu, cv, r) => Math.hypot(u - cu, v - cv) < r;
    for (let i = 0; i < 2600; i++) { const u = Math.random() * 1.6 - .8, v = Math.random() * 1 - .5; if (hole(u, v, -.45, 0, .12) || hole(u, v, .2, 0, .12)) continue; P.push([u, -.5 + (Math.random() < .5 ? 0 : .12), v]); }
    for (let i = 0; i < 2200; i++) { const u = Math.random() * 1.1, v = Math.random() * 1 - .5; if (hole(u, v, .65, 0, .13)) continue; P.push([.8 - (Math.random() < .5 ? 0 : .12), -.5 + u, v]); }
    for (let i = 0; i < 900; i++) { const t = Math.random(), s = Math.random() * t; P.push([.68 - t * .5, -.38 + s * .5, (Math.random() < .5 ? -.06 : .06)]); }
    for (let i = 0; i < 700; i++) { const u = Math.random() * 1.6 - .8; P.push([u, -.5 + Math.random() * .12, Math.random() < .5 ? -.5 : .5]); }
    return P; },
  ring() { const P = [], R = .58, r = .09;
    for (let i = 0; i < 3000; i++) { const a = Math.random() * 6.283, b = Math.random() * 6.283; P.push([(R + r * Math.cos(b)) * Math.cos(a), (R + r * Math.cos(b)) * Math.sin(a) + .18, r * Math.sin(b) * 1.8]); }
    for (let i = 0; i < 1500; i++) { const u = Math.random() * 6.283, v = Math.acos(2 * Math.random() - 1), rs = .2; P.push([rs * Math.sin(v) * Math.cos(u), -.68 + rs * Math.cos(v) * .75, rs * Math.sin(v) * Math.sin(u)]); }
    for (let k = 0; k < 6; k++) for (let i = 0; i < 140; i++) { const a = k * 1.047 + .52, h = Math.random(); P.push([Math.cos(a) * (.13 + h * .09), -.42 - h * .3, Math.sin(a) * (.13 + h * .09)]); }
    return P; }
};
function hexA(h, a) { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; }
document.querySelectorAll('canvas[data-shape]').forEach(cv => {
  const ctx = cv.getContext('2d'), pts = (SHAPES[cv.dataset.shape] || SHAPES.flange)(), dc = cv.dataset.color;
  const getCol = () => (!dc || dc === 'ink') ? (getComputedStyle(cv).getPropertyValue('--pt').trim() || '#BFEFFA') : dc;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let t = Math.random() * 10, W, Hh, dpr, ry = 0, rx = -.95, vy = .0064, drag = null, live = false, raf = 0;
  const tilt = cv.dataset.tilt ? +cv.dataset.tilt : -.95; rx = tilt;
  const size = () => { dpr = Math.min(devicePixelRatio || 1, 2); W = cv.clientWidth; Hh = cv.clientHeight; cv.width = W * dpr; cv.height = Hh * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); };
  size(); addEventListener('resize', () => { size(); frame(); });
  cv.style.touchAction = 'pan-y'; cv.style.cursor = 'grab';
  cv.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, ry, rx }; cv.setPointerCapture(e.pointerId); cv.style.cursor = 'grabbing'; });
  cv.addEventListener('pointermove', e => { if (!drag) return; const nry = drag.ry + (e.clientX - drag.x) * .012; vy = (nry - ry) * .6; ry = nry; rx = Math.max(-1.5, Math.min(.4, drag.rx + (e.clientY - drag.y) * .008)); if (!live) frame(); });
  const up = () => { drag = null; cv.style.cursor = 'grab'; };
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  function frame() {
    t += .004;
    if (!drag && !reduce) { vy += (.0064 - vy) * .02; ry += vy; rx += (tilt + Math.sin(t * .7) * .1 - rx) * .02; }
    ctx.clearRect(0, 0, W, Hh);
    const s = Math.min(W, Hh) * .34, cx = W / 2, cy = Hh / 2, cyr = Math.cos(ry), syr = Math.sin(ry), cxr = Math.cos(rx), sxr = Math.sin(rx);
    for (const p of pts) {
      let x = p[0] * cyr - p[2] * syr, z = p[0] * syr + p[2] * cyr, y = p[1];
      const y2 = y * cxr - z * sxr; z = y * sxr + z * cxr;
      const f = 2.6 / (2.6 + z), X = cx + x * s * f, Y = cy + y2 * s * f;
      ctx.fillStyle = hexA(getCol(), (.22 + (1 - (z + 1) / 2) * .7).toFixed(2));
      const r = 1.2 * f; ctx.fillRect(X, Y, r, r);
    }
    if (live && !reduce) raf = requestAnimationFrame(frame);
  }
  new IntersectionObserver(es => es.forEach(e => { live = e.isIntersecting; cancelAnimationFrame(raf); if (live) frame(); }), { rootMargin: '100px' }).observe(cv);
  frame();
});

// Ruche : zoom sur le logo survolé
const hexes = [...document.querySelectorAll('.hex')];
hexes.forEach(h => {
  h.addEventListener('mouseenter', () => { h.classList.add('on'); hexes.forEach(o => o !== h && o.classList.add('dim')); });
  h.addEventListener('mouseleave', () => hexes.forEach(o => o.classList.remove('on', 'dim')));
});

// Visionneuse photo
document.querySelectorAll('.gal-i').forEach(a => a.addEventListener('click', e => {
  e.preventDefault();
  const lb = document.createElement('div'); lb.className = 'lb';
  lb.innerHTML = '<img alt="" src="' + a.dataset.full + '">';
  lb.addEventListener('click', () => lb.remove());
  document.addEventListener('keydown', function k(ev) { if (ev.key === 'Escape') { lb.remove(); document.removeEventListener('keydown', k); } });
  document.body.appendChild(lb);
}));

// Matériaux (accueil) : filtre par technologie
(function () {
  const root = document.getElementById('mring'); if (!root) return;
  const groups = [...root.querySelectorAll('.mgroup')];
  root.querySelectorAll('.mr-filters button').forEach(b => b.addEventListener('click', () => {
    root.querySelectorAll('.mr-filters button').forEach(x => x.classList.toggle('on', x === b));
    groups.forEach(g => { g.hidden = b.dataset.f !== 'all' && g.dataset.t !== b.dataset.f; });
  }));
})();

// Grilles équilibrées : 4 éléments → 2 + 2, 6 → 3 + 3, 5 → 3 + 2…
document.querySelectorAll('.grid.g3, .grid.g4').forEach(g => {
  const n = g.children.length, c = g.classList.contains('g4') ? 4 : 3;
  if (n <= c) return;
  const rows = Math.ceil(n / c), cols = Math.ceil(n / rows);
  if (cols !== c) { g.dataset.cols = cols; g.style.setProperty('--cols', cols); }
});

// Vidéo de l'atelier (fond de l'accueil) : lecture auto en sourdine, pause / son
(function () {
  const v = document.getElementById('atelierVid'); if (!v) return;
  const f = v.closest('[data-vid]') || v.parentElement, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let userPaused = reduce;
  if (reduce) { v.removeAttribute('autoplay'); v.pause(); }
  const sync = () => f.classList.toggle('paused', v.paused);
  v.addEventListener('play', sync); v.addEventListener('pause', sync); sync();
  // la vidéo ne démarre qu'une fois la page chargée : l'affiche (poster) s'affiche d'abord, sans ralentir le chargement
  const go = () => new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting && !userPaused) v.play().catch(() => {}); else if (!e.isIntersecting) v.pause(); }), { threshold: .2 }).observe(v);
  const c = navigator.connection || {}, slow = c.saveData || /(^|-)2g|3g/.test(c.effectiveType || '');
  if (slow) userPaused = true;   // connexion lente ou mode économie de données : on garde l'affiche
  const later = () => setTimeout(() => ('requestIdleCallback' in window ? requestIdleCallback(go, { timeout: 2500 }) : go()), 1200);
  if (document.readyState === 'complete') later(); else addEventListener('load', later, { once: true });
  const pb = f.querySelector('[data-act="play"]'), sb = f.querySelector('[data-act="sound"]');
  if (pb) pb.addEventListener('click', () => { if (v.paused) { userPaused = false; v.play(); } else { userPaused = true; v.pause(); } });
  if (sb) sb.addEventListener('click', () => { v.muted = !v.muted; f.classList.toggle('sound', !v.muted); if (!v.muted && v.paused) { userPaused = false; v.play(); } });
})();


(() => {
  const f = document.querySelector('form[name="devis"]');
  if (!f) return;
  f.addEventListener('submit', () => {
    try {
      const v = n => (f.elements[n] && f.elements[n].value || '').trim();
      const techs = [...f.querySelectorAll('input[name="techno"]:checked')].map(i => i.closest('label').textContent.trim()).join(', ');
      const file = ['fichier', 'fichier2'].map(n => f.elements[n] && f.elements[n].files && f.elements[n].files[0] ? f.elements[n].files[0].name : '').filter(Boolean).join(', ');
      const sel = f.elements.delai; const delai = sel && sel.value ? sel.options[sel.selectedIndex].text : '';
      const msg = v('message');
      sessionStorage.setItem('od3d-demande', JSON.stringify({ nom: [v('prenom'), v('nom')].filter(Boolean).join(' '), email: v('email'), societe: v('societe'), techno: techs, quantite: v('quantite'), delai, fichier: file, message: msg.length > 220 ? msg.slice(0, 220) + '…' : msg }));
    } catch (e) {}
  });
})();

// fichiers joints : prévient tout de suite si un fichier dépasse 15 Mo
(() => {
  const ins = ["f", "f2"].map(id => document.getElementById(id)).filter(Boolean), err = document.getElementById("f-err");
  if (!ins.length || !err) return;
  const tooBig = () => ins.find(f => f.files[0] && f.files[0].size > 15 * 1024 * 1024);
  ins.forEach(f => f.addEventListener("change", () => { err.hidden = !tooBig(); }));
  ins[0].form && ins[0].form.addEventListener("submit", e => { const b = tooBig(); if (b) { e.preventDefault(); err.hidden = false; b.focus(); } });
})();

// boutons principaux « aimantés » au survol (ordinateur uniquement, coupé si animations réduites)
(() => {
  if (!matchMedia("(hover:hover) and (pointer:fine)").matches || matchMedia("(prefers-reduced-motion:reduce)").matches) return;
  document.addEventListener("pointermove", e => {
    const b = e.target.closest && e.target.closest(".btn-p");
    document.querySelectorAll(".btn-p.mag").forEach(x => { if (x !== b) { x.style.translate = ""; x.classList.remove("mag"); } });
    if (!b) return;
    const r = b.getBoundingClientRect(), dx = (e.clientX - r.left - r.width / 2) / r.width, dy = (e.clientY - r.top - r.height / 2) / r.height;
    b.classList.add("mag"); b.style.translate = `${(dx * 8).toFixed(1)}px ${(dy * 6).toFixed(1)}px`;
  }, { passive: true });
  document.addEventListener("pointerleave", () => document.querySelectorAll(".btn-p.mag").forEach(x => { x.style.translate = ""; x.classList.remove("mag"); }));
})();

// bouton d'envoi : indicateur de chargement pendant l'envoi du formulaire
(() => {
  document.querySelectorAll("form.form").forEach(f => f.addEventListener("submit", e => {
    setTimeout(() => { if (!e.defaultPrevented) { const b = f.querySelector("[type=submit]"); b && b.classList.add("is-loading"); } }, 0);
  }));
  addEventListener("pageshow", () => document.querySelectorAll(".is-loading").forEach(b => b.classList.remove("is-loading")));
})();

// en-tête : ombre et flou dès qu'on fait défiler ; barre de lecture sur les longues pages
(() => {
  const top = document.querySelector(".top"); if (!top) return;
  const on = () => top.classList.toggle("scrolled", scrollY > 8);
  addEventListener("scroll", on, { passive: true }); on();
  if (document.documentElement.scrollHeight > innerHeight * 3 && !document.querySelector(".scrollbar")) {
    const b = document.createElement("div"); b.className = "scrollbar"; b.setAttribute("aria-hidden", "true"); document.body.appendChild(b);
  }
})();

// lueur qui suit la souris sur le bloc « Prochaine étape » (ordinateur uniquement)
(() => {
  if (!matchMedia("(hover:hover) and (pointer:fine)").matches || matchMedia("(prefers-reduced-motion:reduce)").matches) return;
  document.querySelectorAll(".panel.cta").forEach(p => p.addEventListener("pointermove", e => {
    const r = p.getBoundingClientRect(); p.style.setProperty("--mx", (e.clientX - r.left) + "px"); p.style.setProperty("--my", (e.clientY - r.top) + "px");
  }, { passive: true }));
})();

// lumière qui suit la souris sur les cartes, grille d'en-tête, inclinaison des tuiles (ordinateur uniquement)
(() => {
  if (!matchMedia("(hover:hover) and (pointer:fine)").matches || matchMedia("(prefers-reduced-motion:reduce)").matches) return;
  const ZONES = ".grid,.ecomap,.needs,.dq-grid,.rspecs,.vsl,.faq";
  const CARDS = ".lcard,.panel,.ecot,.need,.dq-card";
  const prep = z => {
    if (z.dataset.gl) return; z.dataset.gl = 1; z.classList.add("gl-zone");
    [...z.children].filter(c => c.matches(CARDS)).forEach(c => { c.classList.add("glhost"); const s = document.createElement("span"); s.className = "glx"; s.setAttribute("aria-hidden", "true"); c.appendChild(s); });
  };
  let raf = 0, ev = null;
  document.addEventListener("pointermove", e => { ev = e; if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
  function tick() {
    raf = 0; const e = ev, t = e.target;
    const z = t.closest && t.closest(ZONES);
    if (z) { prep(z); z.querySelectorAll(":scope > .glhost > .glx").forEach(g => { const r = g.getBoundingClientRect(); g.style.setProperty("--mx", (e.clientX - r.left) + "px"); g.style.setProperty("--my", (e.clientY - r.top) + "px"); }); }
    const h = t.closest && t.closest(".phero");
    if (h) { let g = h.querySelector(":scope > .hgrid"); if (!g) { g = document.createElement("div"); g.className = "hgrid"; g.setAttribute("aria-hidden", "true"); h.prepend(g); } const r = h.getBoundingClientRect(); g.style.setProperty("--mx", (e.clientX - r.left) + "px"); g.style.setProperty("--my", (e.clientY - r.top) + "px"); }
    const tile = t.closest && t.closest(".htile");
    document.querySelectorAll(".htile.tilt").forEach(x => { if (x !== tile) { x.style.transform = ""; x.classList.remove("tilt"); } });
    if (tile) { const r = tile.getBoundingClientRect(), dx = (e.clientX - r.left) / r.width - .5, dy = (e.clientY - r.top) / r.height - .5; tile.classList.add("tilt"); tile.style.transform = `rotateX(${(-dy * 6).toFixed(2)}deg) rotateY(${(dx * 7).toFixed(2)}deg) translateZ(0)`; }
  }
  document.addEventListener("pointerleave", () => document.querySelectorAll(".htile.tilt").forEach(x => { x.style.transform = ""; x.classList.remove("tilt"); }));
})();

/* ---------- Options d'accessibilité (taille du texte, contraste, lecture simplifiée, animations, espacement) ---------- */
(function(){
  const btn=document.querySelector('.a11y-btn');if(!btn)return;
  const H=document.documentElement,lang=H.lang||'fr';
  const T={
    fr:{t:"Accessibilité",size:"Taille du texte",n:"Normal",contrast:"Contraste renforcé",cd:"Textes et bordures plus foncés, liens soulignés",simple:"Lecture simplifiée",sd:"Masque les petites mentions et agrandit les textes importants",motion:"Arrêter les animations",md:"Supprime les effets, l'intro et la vidéo",spacing:"Texte plus espacé",spd:"Plus d'espace entre lettres, mots et lignes",reset:"Réinitialiser",close:"Fermer"},
    en:{t:"Accessibility",size:"Text size",n:"Normal",contrast:"Higher contrast",cd:"Darker text and borders, underlined links",simple:"Simplified reading",sd:"Hides small labels and enlarges important text",motion:"Stop animations",md:"Removes effects, intro and video",spacing:"Wider text spacing",spd:"More space between letters, words and lines",reset:"Reset",close:"Close"},
    nl:{t:"Toegankelijkheid",size:"Tekstgrootte",n:"Normaal",contrast:"Hoger contrast",cd:"Donkerdere tekst en randen, onderstreepte links",simple:"Vereenvoudigd lezen",sd:"Verbergt kleine labels en vergroot belangrijke tekst",motion:"Animaties stoppen",md:"Verwijdert effecten, intro en video",spacing:"Ruimere tekst",spd:"Meer ruimte tussen letters, woorden en regels",reset:"Herstellen",close:"Sluiten"},
    de:{t:"Barrierefreiheit",size:"Textgröße",n:"Normal",contrast:"Höherer Kontrast",cd:"Dunklerer Text und Rahmen, unterstrichene Links",simple:"Vereinfachtes Lesen",sd:"Blendet kleine Hinweise aus und vergrößert wichtige Texte",motion:"Animationen stoppen",md:"Entfernt Effekte, Intro und Video",spacing:"Größere Abstände",spd:"Mehr Abstand zwischen Buchstaben, Wörtern und Zeilen",reset:"Zurücksetzen",close:"Schließen"}
  }[lang.slice(0,2)]||null;
  if(!T)return;
  let S={};try{S=JSON.parse(localStorage.getItem('odA11y')||'{}')}catch(e){}
  const p=document.createElement('div');p.id='a11y';p.className='a11y-panel';p.setAttribute('role','dialog');p.setAttribute('aria-label',T.t);p.hidden=true;
  const tg=(k,l,d)=>`<label class="a11y-opt"><input type="checkbox" data-k="${k}"><span><b>${l}</b><small>${d}</small></span></label>`;
  p.innerHTML=`<div class="a11y-h"><strong>${T.t}</strong><button type="button" class="a11y-x" aria-label="${T.close}">×</button></div>
  <fieldset class="a11y-size"><legend>${T.size}</legend><button type="button" data-s="0">${T.n}</button><button type="button" data-s="1">A+</button><button type="button" data-s="2">A++</button></fieldset>
  ${tg('simple',T.simple,T.sd)}${tg('contrast',T.contrast,T.cd)}${tg('spacing',T.spacing,T.spd)}${tg('motion',T.motion,T.md)}
  <button type="button" class="a11y-reset">${T.reset}</button>`;
  document.body.appendChild(p);
  function apply(){
    [...H.classList].filter(c=>c.indexOf('a11y-')===0).forEach(c=>H.classList.remove(c));
    for(const k in S)if(S[k])H.classList.add('a11y-'+k+(S[k]>1?S[k]:''));
    try{localStorage.setItem('odA11y',JSON.stringify(S))}catch(e){}
    p.querySelectorAll('[data-s]').forEach(b=>b.setAttribute('aria-pressed',String((S.text||0)==+b.dataset.s)));
    p.querySelectorAll('input[data-k]').forEach(i=>i.checked=!!S[i.dataset.k]);
    document.querySelectorAll('video').forEach(v=>{if(S.motion||S.simple){v.pause();v.removeAttribute('autoplay')}});
  }
  p.addEventListener('click',e=>{
    const s=e.target.closest('[data-s]');if(s){S.text=+s.dataset.s;apply();}
    if(e.target.closest('.a11y-reset')){S={};apply();}
    if(e.target.closest('.a11y-x'))close();
  });
  p.addEventListener('change',e=>{const i=e.target.closest('input[data-k]');if(i){S[i.dataset.k]=i.checked?1:0;apply();}});
  function open(){p.hidden=false;btn.setAttribute('aria-expanded','true');(p.querySelector('[aria-pressed="true"]')||p.querySelector('button')).focus()}
  function close(){p.hidden=true;btn.setAttribute('aria-expanded','false');btn.focus()}
  btn.addEventListener('click',()=>p.hidden?open():close());
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!p.hidden)close()});
  document.addEventListener('click',e=>{if(!p.hidden&&!p.contains(e.target)&&!btn.contains(e.target))p.hidden=true,btn.setAttribute('aria-expanded','false')});
  apply();
})();

/* pied de page : « Voir plus / Voir moins » */
document.querySelectorAll('.fmore-btn').forEach(b=>b.addEventListener('click',()=>{const u=b.previousElementSibling,o=b.getAttribute('aria-expanded')==='true';u.hidden=o;b.setAttribute('aria-expanded',String(!o))}));
