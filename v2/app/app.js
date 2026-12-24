(() => {
"use strict";
const D = JSON.parse(document.getElementById("donnees").textContent);
const PROB = D.gens.some(g => g.probable); // la page compte-t-elle des liens « probables à plus de 90 % » ?
const { P, U, S, L } = D, RACINE = D.racine, SITE = D.site, PRENOM = SITE.prenom;
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const esc = t => String(t ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const calme = matchMedia("(prefers-reduced-motion:reduce)").matches;
const mobile = () => innerWidth <= 900;

const NIVEAUX = {
  acte: "Lu sur un acte", base: "Relevé dans un index d'archives", probable: "Probable à plus de 90 %", indice: "Déduit de plusieurs indices", arbre: "Repris d'un arbre en ligne",
  famille: "Mémoire familiale", vide: "Inconnu", vivant: "Personne vivante"
};
const nom = p => [p.pr, p.no].filter(Boolean).join(" ");
const de = t => (/^[AEIOUYÉÈÊH]/i.test(t) ? "d'" : "de ") + t;
const dates = p => p.viv ? "" : p.na && p.de ? `${p.na} – ${p.de}` : p.na ? `né${p.sx === "F" ? "e" : ""} ${/^\d/.test(p.na) ? "en " : ""}${p.na}` : p.de ? `mort${p.sx === "F" ? "e" : ""} ${/^\d/.test(p.de) ? "en " : ""}${p.de}` : "dates inconnues";
const rond = n => {
  const f = { acte: '<circle cx="6" cy="6" r="5" fill="currentColor"/>',
    base: '<circle cx="6" cy="6" r="4.4" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M6 1.6a4.4 4.4 0 0 0 0 8.8z" fill="currentColor"/>',
    probable: '<path d="M6 .8 11.6 10.9H.4z" fill="currentColor"/>',
    indice: '<path d="M6 1.4 11 10.4H1z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>',
    arbre: '<circle cx="6" cy="6" r="4.3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="2.2 1.7"/>',
    famille: '<path d="M6 1 11 6 6 11 1 6z" fill="none" stroke="currentColor" stroke-width="1.5"/>',
    vide: '<path d="M2 6h8" stroke="currentColor" stroke-width="1.5"/>',
    vivant: '<circle cx="6" cy="6" r="4.4" fill="none" stroke="currentColor" stroke-width="1.4"/>' }[n] || "";
  return `<svg class="nv" viewBox="0 0 12 12" role="img" aria-label="${NIVEAUX[n]}">${f}</svg>`;
};
const tranche = t => /^Retenu/.test(t) ? esc(t) : `Pour trancher&nbsp;: ${esc(t.charAt(0).toLowerCase() + t.slice(1))}`;
const preuve = n => `<span class="preuve">${rond(n)}${NIVEAUX[n]}</span>`;

/* parenté */
const parents = id => {
  const u = U[P[id].pu]; if (!u) return [null, null];
  return [u.p.find(x => P[x].sx === "M") || null, u.p.find(x => P[x].sx !== "M") || null];
};
const chaine = id => { // de la personne de départ à id
  const r = [id]; let c = id;
  while (c !== RACINE) {
    const s = P[c].so; if (!s) return null;
    c = Object.keys(P).find(k => P[k].so === (s >> 1)); r.unshift(c);
  }
  return r;
};
const lienVers = id => { const c = chaine(id); return c && c.length > 1 ? P[c[c.length - 2]].f : null; };
const probable = id => { const f = lienVers(id); return !!f && f.niveau === "probable"; };
const prouve = id => { const f = lienVers(id); return !f || f.niveau === "acte" || f.niveau === "vivant"; };
const parSosa = Object.fromEntries(Object.values(P).filter(p => p.so).map(p => [p.so, p.id]));
const cousinage = id => { // lien d'un collatéral avec la personne de la lignée directe qui est de sa génération
  let rang = [id], a = null, d = 0;
  while (rang.length && !a) { rang = [...new Set(rang.flatMap(x => parents(x).filter(Boolean)))]; d++; a = rang.filter(x => P[x].so).sort((x, y) => P[x].ge - P[y].ge)[0]; }
  if (!a) return "";
  const f = P[id].sx === "F", e = f ? "e" : "", g = P[a].ge - d;
  if (g < 0) return P[a].ge === 1 ? `${f ? "Nièce" : "Neveu"} ${de(PRENOM)}` : `Descendant${e} d'un cousin ${de(PRENOM)}`;
  const x = de(g ? nom(P[parSosa[P[a].so >> d]]) : PRENOM);
  return d === 1 ? `${f ? "Sœur" : "Frère"} ${x}` : d === 2 ? `Cousin${e} germain${e} ${x}` : d === 3 ? `Cousin${e} issu${e} de germain ${x}` : `Cousin${e} au ${2 * d}ᵉ degré ${x}`;
};
const parente = p => {
  if (p.id === RACINE) return "Point de départ de l'arbre";
  if (!p.so) {
    const c = cousinage(p.id), q = (p.u || []).flatMap(u => U[u].p).filter(x => x !== p.id);
    return c || (q.length ? `${p.sx === "F" ? "Épouse" : "Époux"} ${de(nom(P[q.find(x => P[x].so) || q[0]]))}` : "Parenté collatérale");
  }
  const f = p.sx === "F";
  if (p.ge === 1) return `${f ? "Mère" : "Père"} ${de(PRENOM)}`;
  if (p.ge === 2) return `${f ? "Grand-mère" : "Grand-père"} ${de(PRENOM)}`;
  if (p.ge <= 5) return (p.ge === 3 ? "Arrière" : Array(p.ge - 2).fill("arrière").join("-").replace(/^a/, "A")) + (f ? "-grand-mère" : "-grand-père") + " " + de(PRENOM);
  return `Ancêtre à la ${p.ge}ᵉ génération`;
};

/* index : qui est cité par quel acte */
const cites = {};
for (const p of Object.values(P)) {
  const vus = new Set([...(p.ev || []).flatMap(e => e.s || []), ...((p.f && p.f.sources) || [])]);
  for (const s of vus) (cites[s] = cites[s] || []).push(p.id);
}

/* adresse : #/vue/arg;p=personne;s=acte */
const lireAdresse = () => {
  const [ch, ...ps] = decodeURIComponent(location.hash.replace(/^#\/?/, "")).split(";");
  const [vue, arg] = ch.split("/");
  return { vue: vue || "eventail", arg: arg || "", ...Object.fromEntries(ps.map(x => x.split("="))) };
};
const adresse = o => `#/${o.vue}${o.arg ? "/" + o.arg : ""}${o.p ? ";p=" + o.p : ""}${o.s ? ";s=" + o.s : ""}`;
let ici = lireAdresse();
const aller = o => { const h = adresse({ ...ici, ...o }); if (h !== location.hash) location.hash = h; };
const aP = (id, txt, cl = "puce") => `<a class="${cl} b-${P[id].b}" href="${adresse({ ...ici, p: id, s: "" })}" data-p="${id}">${cl === "puce" ? "<i></i>" : ""}${txt || esc(nom(P[id]))}</a>`;
const aS = (id, txt) => `<a class="lien" href="#" data-s="${id}">${txt || esc(S[id].co)}</a>`;

document.addEventListener("click", e => {
  const a = e.target.closest("[data-p],[data-s]"); if (!a || e.metaKey || e.ctrlKey) return;
  e.preventDefault();
  if (a.dataset.p) aller({ p: a.dataset.p, s: "" }); else aller({ s: a.dataset.s });
});

/* ------------------------------------------------------------ éventail */
const EV = { preuves: false, annee: null, k: 1, x: 0, y: 0, premier: true, minuterie: 0 };
let introduction = "";
const TAU = Math.PI / 180, R0 = 56;
const ep = g => [0, 60, 68, 76, 88, 90, 88, 86, 86, 82, 82, 82][g] || 82;
const RAY = [R0]; for (let g = 1; g <= 12; g++) RAY[g] = RAY[g - 1] + ep(g);
const Rmax = RAY[Math.max(...Object.values(P).map(p => p.ge || 0))];
const cellules = [];
(() => {
  const poids = id => { const a = parents(id).filter(Boolean); return a.length ? a.reduce((s, x) => s + poids(x), 0) : 1; };
  const pose = (id, g, a0, a1) => {
    cellules.push({ id, g, a0, a1 });
    const [pe, me] = parents(id); if (!pe && !me) return;
    let part;
    if (!pe) part = .3; else if (!me) part = .7;
    else { const x = poids(pe) ** .64, y = poids(me) ** .64; part = x / (x + y); }
    const m = a0 + (a1 - a0) * part;
    pe ? pose(pe, g + 1, a0, m) : cellules.push({ id: null, de: id, g: g + 1, a0, a1: m });
    me ? pose(me, g + 1, m, a1) : cellules.push({ id: null, de: id, g: g + 1, a0: m, a1 });
  };
  pose(RACINE, 0, -92, 92);
})();
const pol = (r, a) => [r * Math.sin(a * TAU), -r * Math.cos(a * TAU)].map(v => v.toFixed(1)).join(" ");
const secteur = (r0, r1, a0, a1) => { const l = a1 - a0 > 180 ? 1 : 0; return `M${pol(r0, a0)}L${pol(r1, a0)}A${r1} ${r1} 0 ${l} 1 ${pol(r1, a1)}L${pol(r0, a1)}A${r0} ${r0} 0 ${l} 0 ${pol(r0, a0)}Z`; };
const mesure = (() => { const c = document.createElement("canvas").getContext("2d"); return (t, f, w = 500) => { c.font = `${w} ${f}px "Bricolage Grotesque",sans-serif`; return c.measureText(t).width; }; })();

function etiquette(c) {
  const r0 = RAY[c.g - 1], r1 = RAY[c.g], rm = (r0 + r1) / 2, th = (c.a0 + c.a1) / 2;
  const arc = (c.a1 - c.a0) * TAU * rm, ep = r1 - r0;
  if (!c.id) return arc > 20 ? `<text transform="rotate(${th}) translate(0 ${-rm + 4})" text-anchor="middle" font-size="14">?</text>` : "";
  const p = P[c.id], an = p.viv ? "" : [p.na, p.de].some(Boolean) ? `${(p.na || "?").replace("vers ", "v. ")}–${(p.de || "").replace("avant ", "av. ").replace("vers ", "v. ")}`.replace(/–$/, "") : "";
  const mots = p.pr.split(" "), variantes = [p.pr, mots.slice(0, 2).join(" "), mots[0]].filter(Boolean);
  const choisir = (place, f) => variantes.find(v => mesure(v, f) <= place);
  // à plat si l'arc est assez large, sinon le long du rayon
  for (let f = c.g <= 3 ? 16 : 13.5; f >= 11; f -= .5) {
    const pr = choisir(arc - 14, f), okNom = mesure(p.no, f, 600) <= arc - 14;
    if (pr !== undefined && okNom && arc > ep * .82 && (pr === p.pr || f <= 11.5)) {
      const ann = mesure(an, f - 1.5) <= arc - 12 ? an : "", l = [pr, p.no, ann].filter(Boolean), h = f * 1.18, y0 = -(l.length - 1) * h / 2 + f * .34;
      return `<text transform="rotate(${th.toFixed(2)}) translate(0 ${-rm.toFixed(1)})" text-anchor="middle" font-size="${f}">` + l.map((t, k) => `<tspan x="0" y="${(y0 + k * h).toFixed(1)}"${k === l.length - 1 && ann ? ' class="an" font-size="' + (f - 1.5) + '"' : k === l.length - (ann ? 2 : 1) ? ' font-weight="600"' : ""}>${esc(t)}</tspan>`).join("") + "</text>";
    }
  }
  const large = (c.a1 - c.a0) * TAU * (r0 * .8 + r1 * .2) - 3, place = ep - 13;
  const nl = large >= 36 ? 3 : large >= 23 ? 2 : large >= 12 ? 1 : 0; if (!nl) return "";
  let f = Math.min(12.5, large / (nl * 1.13));
  let l = nl === 1 ? [p.no || p.pr] : nl === 2 ? [null, p.no] : [null, p.no, an];
  for (; f > 7.5; f -= .5) {
    if (l[0] === null || nl > 1) { const v = choisir(place, f) ; l[0] = v === undefined ? null : v; }
    if ((nl === 1 || l[0] !== null) && mesure(p.no, f, 600) <= place) break;
  }
  if (nl > 1 && l[0] == null) l[0] = p.pr ? p.pr.split(" ")[0] : "";
  l = l.filter(t => t && (t !== an || mesure(t, f) <= place + 8));
  const rot = th >= 0 ? th - 90 : th + 90, x = th >= 0 ? rm : -rm, h = f * 1.14, y0 = -(l.length - 1) * h / 2 + f * .34;
  return `<text transform="rotate(${rot.toFixed(2)}) translate(${x.toFixed(1)} 0)" text-anchor="middle" font-size="${f}">` + l.map((t, k) => `<tspan x="0" y="${(y0 + k * h).toFixed(1)}"${t === an ? ` class="an" font-size="${Math.min(f, f * (place - 4) / mesure(t, f)).toFixed(1)}"` : t === p.no ? ' font-weight="600"' : ""}>${esc(t)}</tspan>`).join("") + "</text>";
}

function vueEventail(v) {
  const c = cellules.map(c => {
    if (!c.id) return `<g class="cell inconnue" style="--g:${c.g}"><path class="fond" d="${secteur(RAY[c.g - 1] + 2, RAY[c.g] - 2, c.a0, c.a1)}"/>${etiquette(c)}</g>`;
    const p = P[c.id];
    if (!c.g) return `<g class="cell b-racine" style="--g:0" data-id="${c.id}" data-p="${c.id}" tabindex="0" role="button" aria-label="${esc(nom(p))}, point de départ"><path class="fond" d="${secteur(0, R0, -92, 92)}"/><text text-anchor="middle" font-size="16" font-weight="600" y="-17">${esc(PRENOM)}</text></g>`;
    const r0 = RAY[c.g - 1], r1 = RAY[c.g];
    return `<g class="cell b-${p.b}${prouve(c.id) ? "" : probable(c.id) ? " pb" : " np"}" style="--g:${c.g}" data-id="${c.id}" data-p="${c.id}" tabindex="0" role="button" aria-label="${esc(nom(p))}, ${esc(dates(p) || "personne vivante")}"><path class="fond" d="${secteur(r0, r1, c.a0, c.a1)}"/><path class="bord" d="${secteur(r1 - 5, r1 - 1.2, c.a0, c.a1)}"/>${etiquette(c)}</g>`;
  }).join("");
  const att = D.prochaines.filter(x => x.n > 1).map(x => {
    const k = cellules.find(c => c.id === x.p), a = (k.a0 + k.a1) / 2, [X, Y] = pol(RAY[k.g], a).split(" ");
    return `<g class="attente" transform="translate(${X} ${Y})"><circle r="15"/><text y="4.6">${x.n}</text></g>`;
  }).join("");
  const largeur = Rmax * 2 + 30, haut = Rmax + 18, bas = 44;
  v.innerHTML = `<div class="eventail">
    <div class="toile">
      <svg viewBox="${-largeur / 2} ${-haut} ${largeur} ${haut + bas}" aria-label="Éventail des ancêtres ${de(PRENOM)}">
        <defs><pattern id="hachures" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="#F8F9F7"/><path d="M0 0V7" stroke="#D3D7D1" stroke-width="2.4"/></pattern><pattern id="points" width="7" height="7" patternUnits="userSpaceOnUse"><rect width="7" height="7" fill="#F8F9F7"/><circle cx="3.5" cy="3.5" r="1.5" fill="#8E9694"/></pattern></defs>
        <g class="plan">${c}${att}</g>
      </svg>
      <div class="intro"><h1>${esc(SITE.accroche)}</h1><p>${D.gens.reduce((s, g) => s + g.vivant + g.acte + g.probable + g.autre, 0)} ancêtres retrouvés pour ${esc(PRENOM)}. ${D.complets ? `Pour ${D.complets}, chaque lien jusqu'à lui est appuyé sur un acte. Les autres restent à vérifier.` : esc(SITE.resume)}</p></div>
      <div class="outils">
        <button class="bouton" type="button" id="b-preuves" aria-pressed="${EV.preuves}">Preuves</button>
        <div class="zoom"><button type="button" data-z=".77" aria-label="Dézoomer">−</button><button type="button" data-z="1.3" aria-label="Zoomer">+</button><button type="button" data-z="0">Tout voir</button></div>
        <div class="legende" id="legende"></div>
      </div>
    </div>
    <div class="regle">
      <button class="jouer" type="button" aria-label="Faire défiler les années"></button>
      <output><b></b><small></small></output>
      <div class="piste"></div>
      <div class="fait" aria-live="polite"></div>
    </div></div>`;
  const svg = $(".toile>svg", v), plan = $(".plan", v), toile = $(".toile", v);
  if (EV.premier && !calme) { svg.classList.add("pousse"); setTimeout(() => svg.classList.remove("pousse"), 1600); }
  if (EV.premier && mobile()) { EV.k = 2.5; EV.x = 0; EV.y = 0; }
  EV.premier = false;

  /* zoom et déplacement, en unités du dessin */
  const poser = () => plan.setAttribute("transform", `translate(${EV.x} ${EV.y}) scale(${EV.k})`);
  const versDessin = (cx, cy) => { const m = svg.getScreenCTM().inverse(); return [cx * m.a + m.e, cy * m.d + m.f]; };
  const zoomer = (f, cx, cy) => {
    const k = Math.min(9, Math.max(.8, EV.k * f)), [X, Y] = versDessin(cx, cy), q = k / EV.k;
    EV.x = X - (X - EV.x) * q; EV.y = Y - (Y - EV.y) * q; EV.k = k; poser();
  };
  toile.addEventListener("wheel", e => { e.preventDefault(); if (e.ctrlKey || Math.abs(e.deltaY) > Math.abs(e.deltaX)) zoomer(Math.exp(-e.deltaY * (e.ctrlKey ? .012 : .0022)), e.clientX, e.clientY); else { EV.x -= e.deltaX / svg.getScreenCTM().a; poser(); } }, { passive: false });
  const doigts = new Map(); let parcouru = 0;
  toile.addEventListener("pointerdown", e => { if (e.target.closest(".outils")) return; doigts.set(e.pointerId, [e.clientX, e.clientY]); parcouru = 0; });
  addEventListener("pointermove", toile._bouge = e => {
    if (!doigts.has(e.pointerId)) return;
    const av = doigts.get(e.pointerId), s = svg.getScreenCTM().a;
    if (doigts.size === 1) { EV.x += (e.clientX - av[0]) / s; EV.y += (e.clientY - av[1]) / s; poser(); }
    else {
      const o = [...doigts].find(([i]) => i !== e.pointerId)[1], d0 = Math.hypot(av[0] - o[0], av[1] - o[1]), d1 = Math.hypot(e.clientX - o[0], e.clientY - o[1]);
      if (d0 > 5) zoomer(d1 / d0, (e.clientX + o[0]) / 2, (e.clientY + o[1]) / 2);
    }
    parcouru += Math.hypot(e.clientX - av[0], e.clientY - av[1]); doigts.set(e.pointerId, [e.clientX, e.clientY]);
  });
  const leve = e => doigts.delete(e.pointerId); addEventListener("pointerup", leve); addEventListener("pointercancel", leve);
  nettoyer = () => { removeEventListener("pointermove", toile._bouge); removeEventListener("pointerup", leve); removeEventListener("pointercancel", leve); clearInterval(EV.minuterie); EV.minuterie = 0; bulle(); };
  toile.addEventListener("click", e => { if (parcouru > 6) { e.stopPropagation(); e.preventDefault(); } }, true);
  $$(".zoom button", v).forEach(b => b.onclick = () => {
    const f = +b.dataset.z; if (!f) { EV.k = 1; EV.x = EV.y = 0; return poser(); }
    const r = toile.getBoundingClientRect(); zoomer(f, r.left + r.width / 2, r.top + r.height * .62);
  });
  svg.addEventListener("keydown", e => { const g = e.target.closest("[data-id]"); if (g && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); aller({ p: g.dataset.id }); } });
  svg.addEventListener("pointermove", e => {
    const g = e.pointerType === "mouse" && !doigts.size && e.target.closest("[data-id]"); if (!g) return bulle();
    const p = P[g.dataset.id], f = lienVers(p.id);
    bulle(e, `<b>${esc(nom(p))}</b>${esc(dates(p) || parente(p))}${f && f.niveau !== "vivant" ? `<br><span>Lien&nbsp;: ${NIVEAUX[f.niveau].toLowerCase()}</span>` : ""}`);
  });
  svg.addEventListener("pointerleave", () => bulle());

  /* preuves */
  const bp = $("#b-preuves", v);
  const majPreuves = () => {
    svg.classList.toggle("mode-preuves", EV.preuves); bp.setAttribute("aria-pressed", EV.preuves);
    if (mobile()) { const t = $(".intro p", v); introduction = introduction || t.textContent; t.textContent = EV.preuves ? "En couleur, le lien est lu sur un acte. Hachuré, il n'est pas encore prouvé. Le nombre compte les ancêtres qui dépendent d'un lien à prouver." : introduction; }
    $("#legende", v).innerHTML = EV.preuves
      ? `<span>lu sur un acte<i class="b-racine"></i></span>${PROB ? `<span>probable à plus de 90 %<svg width="16" height="11"><rect width="16" height="11" rx="3" fill="url(#points)" stroke="#C9CDC8"/></svg></span>` : ""}<span>pas encore prouvé<svg width="16" height="11"><rect width="16" height="11" rx="3" fill="url(#hachures)" stroke="#C9CDC8"/></svg></span><span>ancêtres suspendus à ce lien<svg width="18" height="18"><circle cx="9" cy="9" r="9" fill="#1A1C1E"/><text x="9" y="13" text-anchor="middle" font-size="11" fill="#fff">30</text></svg></span>`
      : SITE.familles.map(([k, n]) => `<span>${n}<i class="b-${k}"></i></span>`).join("");
  };
  bp.onclick = () => { EV.preuves = !EV.preuves; majPreuves(); };

  /* règle des années */
  const A0 = 1620, A1 = 2026, anc = Object.values(P).filter(p => p.so > 1 && p.vie);
  const vit = (p, a) => a >= p.vie[0] && a <= p.vie[1] ? (((p.vie[2] && a < p.vie[0] + 6) || (p.vie[3] && a > Math.max(p.vie[0] + 40, dernier(p)))) ? "peut" : "sur") : null;
  const dernier = p => Math.max(p.vie[0], ...(p.ev || []).filter(e => e.a && e.k !== "death").map(e => e.a));
  const pas = []; for (let a = A0; a <= A1; a += 2) { const l = anc.map(p => vit(p, a)); pas.push([a, l.filter(x => x === "sur").length, l.filter(Boolean).length]); }
  const mx = Math.max(...pas.map(x => x[2])), X = a => (a - A0) / (A1 - A0) * 1000, Y = n => 38 - n / mx * 34;
  const aire = i => `M0 38L${pas.map(x => `${X(x[0]).toFixed(1)} ${Y(x[i]).toFixed(1)}`).join("L")}L1000 38Z`;
  const piste = $(".piste", v);
  piste.innerHTML = `<svg viewBox="0 0 1000 38" preserveAspectRatio="none" aria-hidden="true"><path class="aire2" d="${aire(2)}"/><path class="aire" d="${aire(1)}"/><path class="curseur" vector-effect="non-scaling-stroke" d="M0 0V38" visibility="hidden"/></svg>
    <input type="range" min="${A0}" max="${A1}" value="${EV.annee || A1}" aria-label="Année"><div class="axe">${[1650, 1700, 1750, 1800, 1850, 1900, 1950, 2000].filter((a, i) => !mobile() || i % 2).map(a => `<span style="left:${X(a) / 10}%">${a}</span>`).join("")}</div>`;
  const inp = $("input", piste), sortie = $("output", v), fait = $(".fait", v), bj = $(".jouer", v);
  const majAnnee = () => {
    const a = EV.annee; svg.classList.toggle("mode-annee", !!a);
    const cur = $(".curseur", piste); cur.setAttribute("visibility", a ? "visible" : "hidden");
    if (!a) { $("b", sortie).textContent = "Qui vivait quand\u00a0?"; $("small", sortie).textContent = "Glissez sur les années"; fait.textContent = ""; $$(".cell.vit", svg).forEach(g => g.classList.remove("vit", "peut")); }
    else {
      cur.setAttribute("d", `M${X(a)} 0V38`); inp.value = a; let n = 0;
      $$(".cell[data-id]", svg).forEach(g => { const p = P[g.dataset.id], s = p.viv ? (a >= 1950 ? "sur" : null) : p.vie && vit(p, a); g.classList.toggle("vit", !!s); g.classList.toggle("peut", s === "peut"); if (s && p.so > 1 && !p.viv) n++; });
      $("b", sortie).textContent = a; $("small", sortie).textContent = n ? `${n} ancêtre${n > 1 ? "s" : ""} connu${n > 1 ? "s" : ""} en vie` : "aucun ancêtre décédé en vie";
      const f = D.faits.filter(f => a >= f.debut - (f.debut === f.fin ? 1 : 0) && a <= f.fin + (f.debut === f.fin ? 1 : 0)).sort((x, y) => (x.fin - x.debut) - (y.fin - y.debut))[0];
      fait.textContent = f ? `${f.debut === f.fin ? f.debut : f.debut + "-" + f.fin}, ${f.titre.charAt(0).toLowerCase() + f.titre.slice(1)}. ${f.texte}` : "";
    }
    bj.innerHTML = EV.minuterie ? '<svg viewBox="0 0 14 14"><path d="M2 1h4v12H2zM8 1h4v12H8z"/></svg>' : a ? '<svg viewBox="0 0 14 14"><path d="m2 2 10 10M12 2 2 12" stroke="currentColor" stroke-width="2.2"/></svg>' : '<svg viewBox="0 0 14 14"><path d="M3 1v12l10-6z"/></svg>';
    bj.setAttribute("aria-label", EV.minuterie ? "Arrêter" : a ? "Revenir à toutes les années" : "Faire défiler les années");
  };
  inp.oninput = () => { clearInterval(EV.minuterie); EV.minuterie = 0; EV.annee = +inp.value; majAnnee(); };
  bj.onclick = () => {
    if (EV.minuterie) { clearInterval(EV.minuterie); EV.minuterie = 0; }
    else if (EV.annee) EV.annee = null;
    else { EV.annee = 1640; EV.minuterie = setInterval(() => { EV.annee += 1; if (EV.annee >= A1) { clearInterval(EV.minuterie); EV.minuterie = 0; EV.annee = null; } majAnnee(); }, 85); }
    majAnnee();
  };
  poser(); majPreuves(); majAnnee(); majChemin();
}
function majChemin() {
  const svg = $(".toile>svg"); if (!svg) return;
  const c = ici.p && chaine(ici.p); svg.classList.toggle("mode-chemin", !!c);
  $$(".cell", svg).forEach(g => g.classList.toggle("chemin", !!c && c.includes(g.dataset.id)));
}
function bulle(e, html) {
  const b = $("#bulle"); if (!e) { b.hidden = true; return; }
  b.innerHTML = html; b.hidden = false; const r = b.getBoundingClientRect();
  b.style.left = Math.min(e.clientX + 14, innerWidth - r.width - 8) + "px"; b.style.top = (e.clientY + 18 + r.height > innerHeight ? e.clientY - r.height - 12 : e.clientY + 18) + "px";
}

/* --------------------------------------------------------------- fiche */
let onglet = "vie";
const evenement = e => {
  const t = e.k === "marriage" ? `Mariage${e.avec ? " avec " + aP(e.avec, null, "lien") : ""}` : e.k === "military" || e.k === "civic" || e.k === "occupation" || e.k === "residence" || e.k === "propriete" || e.k === "religion" ? esc(e.v || e.t) : e.t;
  return `<li>${rond(e.n)}<div>${e.d ? `<time>${esc(e.d)}</time>` : ""}<b>${t}</b>${e.l && e.k !== "religion" ? `<small>${esc(e.l)}</small>` : ""}${e.o ? `<small>${esc(e.o)}</small>` : ""}${e.x ? "<small>Déduit de l'acte, qui ne le dit pas directement.</small>" : ""}${e.s ? `<div class="renvois">${e.s.map(s => aS(s)).join("")}</div>` : ""}</div></li>`;
};
function fiche() {
  const f = $("#fiche"), p = P[ici.p]; document.body.classList.toggle("avec-fiche", !!p);
  if (!p) { f.hidden = true; f.innerHTML = ""; return; }
  const zone = (SITE.zones || {})[p.b] || "artois"; // pays d'avant l'arrivée dans les mines
  const epoque = p.vie ? D.faits.filter(x => x.fin >= p.vie[0] && x.debut <= p.vie[1] && (x.zone === zone || (zone !== "artois" && p.ge <= 3 && x.debut > 1929))) : [];
  const cons = (p.u || []).map(u => ({ u: U[u], q: U[u].p.find(x => x !== p.id) }));
  const [pe, me] = parents(p.id), freres = p.pu ? U[p.pu].e.filter(x => x !== p.id) : [];
  const ch = chaine(p.id), contra = D.contradictions.filter(c => c.personnes.includes(p.id));
  const corps = {
    vie: () => p.viv ? `<p class="encart">Cette personne est vivante&nbsp;: seul son nom est affiché.</p>` :
      `${p.notes ? `<p class="f-notes">${esc(p.notes)}</p>` : ""}${contra.map(c => `<div class="encart"><b>${esc(c.titre)}</b><br>${esc(c.texte)} ${tranche(c.tranche)}</div>`).join("")}<ul class="faits">${(p.ev || []).map(evenement).join("") || "<li><span></span><div>Aucun fait daté pour l'instant.</div></li>"}</ul>
       ${epoque.length ? `<h3>À la même époque</h3><ul class="epoque">${epoque.map(x => `<li><b>${x.debut === x.fin ? x.debut : x.debut + "-" + x.fin}</b> <a class="lien" href="${x.url}" target="_blank" rel="noopener">${esc(x.titre)}</a>. ${esc(x.texte)}</li>`).join("")}</ul>` : ""}`,
    famille: () => `${pe || me ? `<h3>Parents</h3><div class="puces">${[pe, me].filter(Boolean).map(x => aP(x)).join("")}</div>` : `<h3>Parents</h3><p class="preuve">Inconnus à ce jour</p>`}
      ${cons.map(c => `${c.q ? `<h3>${P[c.q].sx === "F" ? "Épouse" : "Époux"}${c.u.m ? `, ${/^\d{4}$/.test(c.u.m) ? "en " : /^(vers|entre|avant)/.test(c.u.m) ? "" : "le "}${c.u.m}` : ""}</h3><div class="puces">${aP(c.q)}</div>` : ""}${c.u.e.length ? `<h3>Enfant${c.u.e.length > 1 ? "s" : ""}</h3><div class="puces">${c.u.e.map(x => aP(x)).join("")}</div>${SITE.vues.includes("cousins") ? `<p class="suite"><a class="lien" href="${adresse({ vue: "cousins", arg: c.u.id })}">Voir toute leur descendance</a></p>` : ""}` : ""}`).join("")}
      ${freres.length ? `<h3>Frères et sœurs</h3><div class="puces">${freres.map(x => aP(x)).join("")}</div>` : ""}${p.va ? `<h3>Autres graphies</h3><p>${p.va.map(esc).join(", ")}</p>` : ""}`,
    preuves: () => {
      const m = (id, f) => `<li>${rond(f.niveau)}<b>${esc(nom(P[id]))}</b> ${P[id].sx === "F" ? "fille" : "fils"} ${U[P[id].pu].p.map(x => esc(de(nom(P[x])))).join(" et ")}<p>${esc(f.preuve)}</p>${f.sources && f.niveau !== "vivant" ? `<div class="renvois">${f.sources.map(s => aS(s)).join("")}</div>` : ""}</li>`;
      let h = "";
      if (ch) {
        const l = ch.slice(0, -1), faible = l.find(x => !["acte", "vivant"].includes(P[x].f.niveau));
        h += l.length ? `<p class="encart">${faible ? `La chaîne casse à <b>${esc(nom(P[faible]))}</b>&nbsp;: aucun acte lu ne dit encore qui étaient ses parents.` : "Chaque lien jusqu'à " + esc(PRENOM) + " est appuyé sur un document. Ceux des personnes vivantes ne sont pas publiés."}</p><h3>${esc(de(PRENOM).replace(/^d/, "D"))} à ${esc(p.pr || p.no)}</h3><ol class="maillons">${l.map(x => m(x, P[x].f)).join("")}</ol>` : "";
        if (p.f && p.id !== RACINE) h += `<h3>Et au-dessus</h3><ol class="maillons">${m(p.id, p.f)}</ol>`;
      } else if (p.f) h += `<ol class="maillons">${m(p.id, p.f)}</ol>`;
      const act = Object.keys(cites).filter(s => cites[s].includes(p.id) && S[s].n === "acte");
      return (h || "<p>Aucun lien de filiation à prouver pour cette personne.</p>") + (act.length && !p.viv ? `<h3>Actes où on la trouve</h3><div class="renvois">${act.map(s => aS(s)).join("")}</div>` : "");
    }
  };
  const l = lienVers(p.id);
  f.className = "b-" + p.b; f.hidden = false; f.scrollTop = 0;
  f.innerHTML = `<div class="f-tete${p.ph ? " photo" : ""}">${p.ph ? `<img src="${p.ph}" alt="">` : ""}<div><h2>${esc(nom(p))}${p.nv ? ' <span class="neuf">Nouveau</span>' : ""}</h2><p>${[dates(p), parente(p)].filter(Boolean).map(esc).join("<br>")}</p>${l && l.niveau !== "vivant" ? `<p>${preuve(l.niveau)}</p>` : ""}</div><button class="fermer" type="button" aria-label="Fermer la fiche">×</button></div>
    <div class="onglets" role="tablist">${[["vie", "Vie"], ["famille", "Famille"], ["preuves", "Preuves"]].map(([k, n]) => `<button type="button" role="tab" data-o="${k}" aria-selected="${k === onglet}">${n}</button>`).join("")}</div><div class="f-corps" role="tabpanel">${corps[onglet]()}</div>`;
  $(".fermer", f).onclick = () => aller({ p: "" });
  $$(".onglets button", f).forEach(b => b.onclick = () => { onglet = b.dataset.o; $$(".onglets button", f).forEach(x => x.setAttribute("aria-selected", x === b)); $(".f-corps", f).innerHTML = corps[onglet](); f.scrollTop = 0; });
}

/* --------------------------------------------------------------- actes */
const GENRES = { tous: "Tout", eglise: "Église", civil: "État civil", recensement: "Recensements", armee: "Armée", terre: "Terres et assemblées", photo: "Photos", autre: "Bases et papiers" };
const genre = s => ({ "parish-record": "eglise", "civil-record": "civil", census: "recensement", "military-record": "armee", "land-record": "terre", "assembly-record": "terre" }[s.ty] || "autre");
let filtre = "tous";
function vueActes(v) {
  const l = [...Object.values(S).map(s => ({ id: s.id, a: s.a || 9999, g: genre(s), s })), ...D.photos.map((f, i) => ({ id: "photo" + i, a: [1928, 1933, 1935, 1946, 1951][i] || 1940, g: "photo", f }))].sort((x, y) => x.a - y.a || (x.id < y.id ? -1 : 1));
  const cnt = k => k === "tous" ? l.length : l.filter(x => x.g === k).length;
  v.innerHTML = `<div class="page"><h1>Les documents</h1><p class="chapo">Tout ce qui parle de la famille, du plus ancien au plus récent. Ouvrez un acte pour le voir en grand et lire sa transcription.</p>
    <div class="filtres">${Object.entries(GENRES).filter(([k]) => cnt(k)).map(([k, n]) => `<button class="bouton" type="button" data-f="${k}" aria-pressed="${k === filtre}">${n} <span>${cnt(k)}</span></button>`).join("")}</div><div class="mur"></div></div>`;
  const mur = () => {
    // colonnes remplies par la plus courte : l'ordre du temps se lit de gauche à droite
    const m = $(".mur", v), nb = Math.max(2, Math.min(4, Math.floor(m.clientWidth / 230))), cols = Array.from({ length: nb }, () => ({ h: 0, t: "" }));
    l.filter(x => filtre === "tous" || x.g === filtre).forEach(x => { const im = x.f || (x.s.im && x.s.im[0]), c = cols.reduce((a, b) => b.h < a.h - .02 ? b : a); c.h += (im ? im.h / im.w : .35) + .42; c.t += carteDe(x); });
    m.innerHTML = cols.map(c => `<div>${c.t}</div>`).join("");
  };
  const carteDe = x => x.f
    ? `<button class="carte" type="button" data-s="${x.id}"><div class="im"><img src="${x.f.v}" width="${x.f.w}" height="${x.f.h}" loading="lazy" alt=""></div><h3>${esc(x.f.ti)}</h3><p>${esc(x.f.no)}</p></button>`
    : `<button class="carte" type="button" data-s="${x.id}"><div class="im">${x.s.im ? `<img src="${x.s.im[0].v}" width="${x.s.im[0].w}" height="${x.s.im[0].h}" loading="lazy" alt="">` : `<div class="tx">${esc(x.s.de || x.s.ti)}</div>`}</div><h3>${esc(x.s.co)}</h3><p>${rond(x.s.n)}${esc(x.s.d || "")}${x.s.nv ? '<span class="neuf">Nouveau</span>' : ""}</p></button>`;
  $$(".filtres button", v).forEach(b => b.onclick = () => { filtre = b.dataset.f; $$(".filtres button", v).forEach(x => x.setAttribute("aria-pressed", x === b)); mur(); });
  mur();
}

/* -------------------------------------------------------- visionneuse */
let avantV = null, finV = null;
function visionneuse() {
  const z = $("#visionneuse"), id = ici.s;
  if (finV) { finV(); finV = null; }
  const ph = /^photo(\d)$/.exec(id || ""), s = ph ? null : S[id];
  if (!s && !ph) { if (!z.hidden) { z.hidden = true; z.innerHTML = ""; document.body.style.overflow = ""; if (avantV && avantV.isConnected) avantV.focus(); } return; }
  if (z.hidden) avantV = document.activeElement;
  const f = ph && D.photos[+ph[1]], im = ph ? [f] : s.im || [];
  let vue = 0, texte = "tr";
  z.hidden = false; document.body.style.overflow = "hidden";
  z.innerHTML = `<div class="v-image">${im.length ? '<img alt="">' : `<div class="v-vide"><div><p>Ce document n'est pas une image du dossier.</p>${s.url ? `<p><a class="lien" href="${s.url}" target="_blank" rel="noopener">L'ouvrir en ligne</a></p>` : ""}</div></div>`}
      ${im.length > 1 ? `<div class="v-vues">${im.map((x, i) => `<button type="button" data-i="${i}" aria-pressed="${!i}" aria-label="Vue ${i + 1}"><img src="${x.v}" alt=""></button>`).join("")}</div>` : ""}
      ${im.length ? '<div class="v-outils"><button type="button" data-z=".75" aria-label="Dézoomer">−</button><button type="button" data-z="1.33" aria-label="Zoomer">+</button><button type="button" data-z="0">Ajuster</button><a target="_blank" rel="noopener">Original</a></div>' : ""}</div>
    <div class="v-texte"><header><h2>${esc(ph ? f.ti : s.ti)}</h2><button class="fermer" type="button" aria-label="Fermer">×</button></header>
      ${ph ? `<p class="ci">${esc(f.no)}</p>` : `<p class="ci">${[s.de, s.ci].filter(Boolean).map(esc).join("<br>")}</p>${preuve(s.n)}${s.no ? `<p class="note">${esc(s.no)}</p>` : ""}<p class="ci v-leg"></p>
      ${s.to ? '<div class="choix"><button type="button" data-t="tr" aria-pressed="true">Lecture moderne</button><button type="button" data-t="to" aria-pressed="false">Texte d\'époque</button></div>' : ""}${s.tr ? `<div class="trans">${esc(s.tr)}</div>` : ""}${s.tn ? `<p class="tn">${esc(s.tn)}</p>` : ""}
      ${cites[id] ? `<h3>Qui apparaît ici</h3><div class="puces">${cites[id].map(x => aP(x)).join("")}</div>` : ""}${s.url && im.length ? `<h3>En ligne</h3><a class="lien" href="${s.url}" target="_blank" rel="noopener">Voir le registre</a>` : ""}`}</div>`;
  $(".fermer", z).onclick = () => aller({ s: "" }); $(".fermer", z).focus({ preventScroll: true });
  $$(".choix button", z).forEach(b => b.onclick = () => { texte = b.dataset.t; $$(".choix button", z).forEach(x => x.setAttribute("aria-pressed", x === b)); $(".trans", z).textContent = s[texte]; });
  const touche = e => {
    if (e.key === "Escape" && !$("#recherche").open) { e.stopPropagation(); aller({ s: "" }); }
    if (e.key === "Tab") { const l = $$("button,a[href]", z).filter(x => x.offsetParent), a = document.activeElement; if (e.shiftKey ? a === l[0] : a === l[l.length - 1]) { e.preventDefault(); l[e.shiftKey ? l.length - 1 : 0].focus(); } }
  };
  addEventListener("keydown", touche, true); finV = () => removeEventListener("keydown", touche, true);
  if (!im.length) return;
  const boite = $(".v-image", z), img = $(".v-image>img", z); let k = 1, x = 0, y = 0;
  const poser = () => img.style.transform = `translate(${x}px,${y}px) scale(${k})`;
  const ajuster = () => { const r = boite.getBoundingClientRect(), w = img.naturalWidth, h = img.naturalHeight; if (!w) return; const g = im.length > 1 && !mobile() ? 84 : 12; k = Math.min((r.width - g - 12) / w, (r.height - 24) / h); x = g + (r.width - g - 12 - w * k) / 2; y = (r.height - h * k) / 2; poser(); };
  const montrer = i => { vue = i; img.src = im[i].src; img.alt = im[i].l || (ph ? f.ti : s.ti); $(".v-outils a", z).href = im[i].src; const g = $(".v-leg", z); if (g) g.textContent = im[i].l || ""; $$(".v-vues button", z).forEach((b, j) => b.setAttribute("aria-pressed", j === i)); };
  img.onload = ajuster; $$(".v-vues button", z).forEach(b => b.onclick = () => montrer(+b.dataset.i)); montrer(0);
  const zoomer = (q, cx, cy) => { const r = boite.getBoundingClientRect(), X = cx - r.left, Y = cy - r.top; q = Math.min(8, Math.max(.05, k * q)) / k; x = X - (X - x) * q; y = Y - (Y - y) * q; k *= q; poser(); };
  $$(".v-outils button", z).forEach(b => b.onclick = () => { const q = +b.dataset.z, r = boite.getBoundingClientRect(); q ? zoomer(q, r.left + r.width / 2, r.top + r.height / 2) : ajuster(); });
  boite.addEventListener("wheel", e => { e.preventDefault(); zoomer(Math.exp(-e.deltaY * (e.ctrlKey ? .012 : .0022)), e.clientX, e.clientY); }, { passive: false });
  const d = new Map();
  boite.addEventListener("pointerdown", e => { if (e.target.closest("button,a")) return; d.set(e.pointerId, [e.clientX, e.clientY]); boite.setPointerCapture(e.pointerId); });
  boite.addEventListener("pointermove", e => { const a = d.get(e.pointerId); if (!a) return; if (d.size === 1) { x += e.clientX - a[0]; y += e.clientY - a[1]; poser(); } else { const o = [...d].find(([i]) => i !== e.pointerId)[1], d0 = Math.hypot(a[0] - o[0], a[1] - o[1]); if (d0 > 5) zoomer(Math.hypot(e.clientX - o[0], e.clientY - o[1]) / d0, (e.clientX + o[0]) / 2, (e.clientY + o[1]) / 2); } d.set(e.pointerId, [e.clientX, e.clientY]); });
  for (const t of ["pointerup", "pointercancel"]) boite.addEventListener(t, e => d.delete(e.pointerId));
}

/* ------------------------------------------------------------- cousins */
/* Descendance d'un couple, de gauche à droite. La lignée directe reste sur la première ligne ; ses frères et sœurs descendent dessous. */
for (const u in U) U[u].id = u;
const enfants = id => (P[id].u || []).flatMap(u => U[u].e);
const an4 = x => +(/\d{4}/.exec(x || "") || [0])[0];
const issue = id => { // pourquoi une branche s'arrête
  const p = P[id], s = D.desc[id]; if (enfants(id).length || p.viv) return null;
  if (s) return s;
  return p.na && p.de && an4(p.de) - an4(p.na) < 15 ? { e: "sans", t: `Mort${p.sx === "F" ? "e" : ""} enfant` } : an4(p.na) >= 1900 ? { e: "recent" } : { e: "cherche" };
};
const lignee = []; for (let c = RACINE; c && P[c].pu; c = parents(c)[0]) lignee.push(P[c].pu);
while (lignee.length && U[lignee[lignee.length - 1]].e.length < 2) lignee.pop();
const replies = new Set(), pliees = new Set(); // branches fermées ; couples déjà ouverts une fois
function descendants(u) { // [id, profondeur], sans compter deux fois un mariage entre cousins
  const vus = new Set(), l = [], va = (id, d) => { if (vus.has(id)) return; vus.add(id); l.push([id, d]); enfants(id).forEach(x => va(x, d + 1)); };
  U[u].e.forEach(x => va(x, 1)); return l;
}
const epoux = u => [...U[u].p].sort((a, b) => (P[a].sx === "F") - (P[b].sx === "F"));
const couple = u => epoux(u).map(x => esc(P[x].pr || P[x].no)).join(" et ") + (U[u].ma ? ` <small>${U[u].ma}</small>` : "");
function vueCousins(v) {
  const u = U[ici.arg] && U[ici.arg].e.length ? ici.arg : SITE.cousins, tete = U[u], tous = descendants(u), vus = new Set();
  const pliables = tous.map(x => x[0]).filter(id => !P[id].so && enfants(id).length);
  if (!pliees.has(u)) { pliees.add(u); if (tous.length > 40) pliables.forEach(id => replies.add(id)); else pliables.forEach(id => replies.delete(id)); }
  const suite = id => { const s = new Set(), va = x => enfants(x).forEach(y => { if (!s.has(y)) { s.add(y); va(y); } }); va(id); return s.size; };
  const direct = tete.p.map(x => P[x]).find(p => p.so), niveau = direct ? direct.ge : 0;
  const ouverts = tous.map(([id]) => id).filter(id => (issue(id) || {}).e === "cherche" || (issue(id) || {}).e === "piste");
  const carte = (id, cl = "") => {
    const p = P[id], q = (p.u || []).map(x => U[x]).map(x => [x.p.find(y => y !== id), x.m]).filter(x => x[0]), s = issue(id), n = enfants(id).length;
    return `<div class="ca${p.so ? " dir" : ""}${cl}"><a class="ca-n" href="${adresse({ ...ici, p: id, s: "" })}" data-p="${id}">${esc(p.pr)} <b>${esc(p.no)}</b></a>
      <small>${p.f && !p.viv ? rond(p.f.niveau) : ""}${p.viv ? "Personne vivante" : esc(dates(p))}</small>
      ${q.map(([x, m]) => `<small class="ca-q">× <a href="${adresse({ ...ici, p: x, s: "" })}" data-p="${x}">${esc(nom(P[x]))}</a>${m && !P[x].viv ? `, ${an4(m) || ""}` : ""}</small>`).join("")}
      ${s && s.e === "sans" ? `<small class="ca-s">${esc(s.t)}</small>` : s && s.e === "recent" ? `<small class="ca-s">Suite trop récente</small>` : ""}
      ${n ? `<button type="button" class="pli" data-pli="${id}" aria-expanded="${!replies.has(id)}" aria-label="${replies.has(id) ? "Montrer" : "Cacher"} les enfants ${esc(de(nom(p)))}">${replies.has(id) ? "+" + suite(id) : "−"}</button>` : ""}</div>`;
  };
  const noeud = id => {
    if (vus.has(id)) return `<li class="${P[id].so ? "dir" : ""}">${carte(id, " deja")}</li>`; vus.add(id);
    const e = [...enfants(id)].sort((a, b) => !!P[b].so - !!P[a].so || (an4(P[a].na) || 9999) - (an4(P[b].na) || 9999)), s = issue(id);
    return `<li class="${P[id].so ? "dir" : ""}">${carte(id)}${e.length && !replies.has(id) ? `<ul>${e.map(noeud).join("")}</ul>` : ""}${s && (s.e === "cherche" || s.e === "piste") ? `<ul><li class="ouvert"><div class="ca vide">${s.e === "piste" ? "Une piste, pas encore de preuve" : "Descendance à chercher"}</div></li></ul>` : ""}</li>`;
  };
  const prof = Math.max(...tous.map(x => x[1])), viv = tous.filter(([id]) => P[id].viv).length;
  const col = d => { const g = niveau - d; return !direct ? "" : g < 0 ? "Après " + esc(PRENOM) : `Génération ${esc(de(g ? P[parSosa[direct.so >> d]].pr : PRENOM))}`; };
  const rangs = [...new Set(ouverts)].sort((a, b) => tous.find(x => x[0] === b)[1] - tous.find(x => x[0] === a)[1]);
  v.innerHTML = `<div class="cousins"><div class="co-tete"><h1>Les descendants ${epoux(u).map(x => esc(de(nom(P[x])))).join(" et ")}</h1>
      <p class="chapo">${tous.length} descendant${tous.length > 1 ? "s" : ""} connu${tous.length > 1 ? "s" : ""}${viv ? `, dont ${viv} vivant${viv > 1 ? "s" : ""}` : ""}. ${ouverts.length ? `${ouverts.length} branche${ouverts.length > 1 ? "s" : ""} s'arrête${ouverts.length > 1 ? "nt" : ""} faute de document&nbsp;: d'autres cousins sont sans doute derrière.` : "Aucune branche ouverte."}${pliables.some(x => replies.has(x)) ? " Le chiffre noir compte les descendants repliés." : ""}</p>
      <div class="filtres" role="group" aria-label="Couple de départ">${lignee.slice(1).map(x => `<a class="bouton" href="${adresse({ vue: "cousins", arg: x })}"${x === u ? ' aria-current="true"' : ""}>${couple(x)}</a>`).join("")}
        ${pliables.length ? `<button class="bouton" type="button" id="b-plis">${pliables.some(x => replies.has(x)) ? "Tout déplier" : "Tout replier"}</button>` : ""}<select class="bouton" aria-label="Partir d'un autre couple"><option value="">Un autre couple…</option>${Object.values(U).filter(x => x.e.length > 1 && x.p.some(y => P[y].so > 1) && !lignee.includes(x.id)).map(x => [epoux(x.id).map(y => nom(P[y])).join(" et "), x.id]).sort((a, b) => a[0].localeCompare(b[0], "fr")).map(([t, x]) => `<option value="${x}"${x === u ? " selected" : ""}>${esc(t)}</option>`).join("")}</select></div></div>
    <div class="co-arbre" tabindex="0" role="region" aria-label="Arbre des descendants"><div class="cols"><span>Couple de départ</span>${Array.from({ length: prof }, (_, i) => `<span${niveau === i + 1 ? ' class="moi"' : ""}>${col(i + 1)}</span>`).join("")}</div>
      <ul class="desc"><li class="dir"><div class="ca dir souche">${epoux(u).map(x => `<a class="ca-n" href="${adresse({ ...ici, p: x, s: "" })}" data-p="${x}">${esc(P[x].pr)} <b>${esc(P[x].no)}</b></a><small>${esc(dates(P[x]))}</small>`).join("")}</div><ul>${[...tete.e].sort((a, b) => !!P[b].so - !!P[a].so || (an4(P[a].na) || 9999) - (an4(P[b].na) || 9999)).map(noeud).join("")}</ul></li></ul></div>
    <div class="page co-bas">${rangs.length ? `<section><h2>Où chercher la suite</h2><p>Les branches ouvertes, des plus proches ${esc(de(PRENOM))} aux plus anciennes.</p><ul class="lignes">${rangs.map((id, k) => { const s = issue(id), der = (P[id].ev || []).filter(e => e.a && e.k !== "death").pop(); return `${k === 12 ? `</ul><details class="co-plus"><summary>${rangs.length - 12} branches plus anciennes</summary><ul class="lignes">` : ""}<li><span class="st">${s.e === "piste" ? "Piste" : "À chercher"}</span><div><h3>${aP(id, null, "lien")}</h3><p>${esc(cousinage(id))}, ${esc(dates(P[id]))}. ${s.t ? esc(s.t) : der ? `Dernière trace&nbsp;: ${esc(der.t.toLowerCase())}, ${esc(der.d || der.a)}.` : ""}</p>${s.s ? `<div class="renvois">${s.s.map(x => aS(x)).join("")}</div>` : ""}</div></li>`; }).join("")}</ul>${rangs.length > 12 ? "</details>" : ""}</section>` : ""}
      <p class="co-note">Une personne vivante n'a ici que son prénom et son nom, et n'est pas recherchée en ligne. Pour les générations récentes, la famille est la meilleure source.</p></div></div>`;
  $$("[data-pli]", v).forEach(b => b.onclick = () => { const id = b.dataset.pli, z = $(".co-arbre", v), x = z.scrollLeft, y = scrollY; replies.has(id) ? replies.delete(id) : replies.add(id); vueCousins(v); $(".co-arbre", v).scrollLeft = x; scrollTo(0, y); const c = $(`[data-pli="${CSS.escape(id)}"]`, v); if (c) c.focus({ preventScroll: true }); });
  const bp = $("#b-plis", v); if (bp) bp.onclick = () => { const ouvrir = pliables.some(x => replies.has(x)); pliables.forEach(x => ouvrir ? replies.delete(x) : replies.add(x)); const y = scrollY; vueCousins(v); scrollTo(0, y); $("#b-plis", v).focus({ preventScroll: true }); };
  $("select", v).onchange = e => e.target.value && aller({ arg: e.target.value });
}

/* --------------------------------------------------------------- frise */
let epoqueVisible = true;
function vueFrise(v) {
  const l = [...D.frise.map(x => ({ ...x, tri: x.a + .5 })), ...D.faits.map(f => ({ fond: 1, a: f.debut, tri: f.debut + .4, f }))].sort((x, y) => x.tri - y.tri || ((x.date || "") < (y.date || "") ? -1 : 1));
  v.innerHTML = `<div class="page"><h1>De 1687 à 2008</h1><p class="chapo">Les moments que l'on peut montrer, chacun avec son document. En gris, ce qui se passait autour.</p>
    <div class="filtres"><button class="bouton" type="button" aria-pressed="${epoqueVisible}">Faits d'époque</button></div>
    <div class="frise${epoqueVisible ? "" : " sans-epoque"}">${l.map(x => x.fond ? `<div class="moment fond"><div class="an">${x.f.debut}${x.f.fin !== x.f.debut ? "-" + x.f.fin : ""}</div><div class="tx"><a class="lien" href="${x.f.url}" target="_blank" rel="noopener">${esc(x.f.titre)}</a>. ${esc(x.f.texte)}</div></div>`
      : `<article class="moment"><div class="an">${x.a}${x.d.length > 4 ? `<small>${esc(x.d.replace(/ \d{4}$/, ""))}</small>` : ""}</div>${S[x.source].im ? `<button class="vg" type="button" data-s="${x.source}" aria-label="Voir : ${esc(S[x.source].co)}"><img src="${S[x.source].im[0].v}" loading="lazy" alt=""></button>` : `<div class="renvois">${aS(x.source)}</div>`}<div class="tx"><h2>${esc(x.titre)}${x.nouveau ? ' <span class="neuf">Nouveau</span>' : ""}</h2><p>${esc(x.texte)}</p><div class="puces">${x.personnes.map(i => aP(i)).join("")}</div></div></article>`).join("")}</div></div>`;
  const b = $(".filtres button", v); b.onclick = () => { epoqueVisible = !epoqueVisible; b.setAttribute("aria-pressed", epoqueVisible); $(".frise", v).classList.toggle("sans-epoque", !epoqueVisible); };
}

/* --------------------------------------------------------------- lieux */
const parLieu = {};
for (const p of Object.values(P)) for (const e of p.ev || []) if (e.g) (parLieu[e.g] = parLieu[e.g] || []).push({ p: p.id, e });
let carte = null, jusque = 2026;
function vueLieux(v) {
  v.innerHTML = `<div class="lieux"><div id="carte"></div><div class="l-regle"><b></b><input type="range" min="1640" max="2026" value="${jusque}" aria-label="Montrer les faits jusqu'à cette année"><div class="puces">${SITE.cadres.map((c, i) => `<button class="bouton" type="button" data-c="${i}">${esc(c[0])}</button>`).join("")}</div></div><div class="l-liste"></div></div>`;
  const inp = $("input", v), liste = $(".l-liste", v), marq = {};
  const faits = k => (parLieu[k] || []).filter(x => (x.e.a || 0) <= jusque && (x.e.a || jusque === 2026));
  if (!window.L && document.readyState !== "complete") addEventListener("load", () => { if (montee === "lieux") vueLieux(v); }, { once: true });
  if (window.L && L_ok()) {
    carte = window.L.map("carte", { zoomControl: true, scrollWheelZoom: true, attributionControl: true });
    window.L.tileLayer("https://{s}.tile.openstreetmap.fr/osmfr/{z}/{x}/{y}.png", { maxZoom: 18, attribution: "© OpenStreetMap France" }).addTo(carte);
    for (const [k, l] of Object.entries(L)) {
      if (!parLieu[k]) continue;
      marq[k] = window.L.marker([l.lat, l.lon], { title: l.nom, alt: l.nom, keyboard: true }).bindTooltip(l.nom, { direction: "top" }).on("click", () => aller({ arg: k })).addTo(carte);
    }
  } else $("#carte", v).innerHTML = '<p class="page">La carte a besoin d\'internet. La liste des lieux reste disponible.</p>';
  const cadrer = k => carte && carte.fitBounds(SITE.cadres[k][1], { animate: !calme });
  $$("[data-c]", v).forEach(b => b.onclick = () => cadrer(b.dataset.c));
  const maj = () => {
    $(".l-regle b", v).textContent = jusque === 2026 ? "Toutes les années" : `Jusqu'en ${jusque}`;
    for (const k in marq) {
      const n = faits(k).length, t = Math.round(20 + Math.sqrt(n) * (mobile() ? 1.9 : 3)); marq[k].setOpacity(n ? 1 : 0);
      marq[k].setIcon(window.L.divIcon({ className: "", iconSize: [t, t], html: `<div class="bulle-lieu${ici.arg === k ? " actif" : ""}" style="width:${t}px;height:${t}px">${n || ""}</div>` })); marq[k].setZIndexOffset(ici.arg === k ? 2000 : 1000 - n * 5);
    }
    if (L[ici.arg]) {
      const l = L[ici.arg], f = faits(ici.arg).sort((x, y) => (x.e.a || 9999) - (y.e.a || 9999)), gens = [...new Set(f.map(x => x.p))];
      liste.innerHTML = `<button class="lien" type="button" id="tous-lieux">Tous les lieux</button><h2 style="margin-top:14px">${esc(l.nom)}</h2><p class="preuve">${esc(l.pays)}, ${f.length} fait${f.length > 1 ? "s" : ""}, ${gens.length} personne${gens.length > 1 ? "s" : ""}</p>
        <ul class="chrono" style="margin-top:16px">${f.map(x => `<li><span>${/^vers/.test(x.e.d || "") ? "v. " : ""}${x.e.a || ""}</span><div>${aP(x.p, null, "lien")}<small>${esc(x.e.k === "occupation" || x.e.k === "propriete" || x.e.k === "civic" ? x.e.v : x.e.t)}</small></div></li>`).join("")}</ul>`;
      $("#tous-lieux", v).onclick = () => aller({ arg: "" });
    } else liste.innerHTML = `<h2>Où ils ont vécu</h2><p class="preuve" style="margin:7px 0 16px">${Object.keys(parLieu).length} lieux, comptés en faits datés</p>` + Object.keys(parLieu).map(k => [k, faits(k).length]).filter(x => x[1]).sort((x, y) => y[1] - x[1]).map(([k, n]) => `<button class="rang" type="button" data-l="${k}"><b>${esc(L[k].nom)}</b><span>${n}</span></button>`).join("");
    $$("[data-l]", v).forEach(b => b.onclick = () => aller({ arg: b.dataset.l }));
  };
  inp.oninput = () => { jusque = +inp.value; maj(); };
  majLieu = () => { maj(); if (carte && L[ici.arg]) carte.setView([L[ici.arg].lat, L[ici.arg].lon], Math.max(carte.getZoom(), 11), { animate: !calme }); };
  if (carte) { if (L[ici.arg]) carte.setView([L[ici.arg].lat, L[ici.arg].lon], 11); else cadrer(0); }
  const suivi = new ResizeObserver(() => { if (!carte) return; carte.invalidateSize({ animate: false }); });
  suivi.observe($("#carte", v));
  maj(); nettoyer = () => { suivi.disconnect(); if (carte) { carte.remove(); carte = null; } majLieu = null; };
}
const L_ok = () => typeof window.L.map === "function";
let majLieu = null;

/* --------------------------------------------------------------- récit */
const faitsPar = Object.fromEntries(D.faits.map(f => [f.id, f]));
const balises = t => esc(t).replace(/\[\[([psc]):([a-zA-Z0-9_]+)\|([^\]]+)\]\]/g, (_, g, id, x) => g === "p" ? aP(id, x, "lien lp") : g === "s" ? aS(id, x) : `<a class="lien" href="${faitsPar[id].url}" target="_blank" rel="noopener" title="${esc(faitsPar[id].texte)}">${x}</a>`);
function vueRecit(v) {
  v.innerHTML = `<div class="recit"><div class="sommaire">${D.recit.map(c => `<a href="#/recit/${c.id}" data-ch="${c.id}">${esc(c.titre)}<small>${c.periode}</small></a>`).join("")}</div>
    <article><h1>D'une marque au bas d'un acte à un arbre dessiné à la main</h1><p class="chapo">Chaque phrase soulignée mène à une personne ou au document qui la prouve. Ce que l'on ignore est dit.</p>
    ${D.recit.map(c => `<section class="chap" id="ch-${c.id}"><h2>${esc(c.titre)}</h2><p class="per">${c.periode}</p>
      ${c.image ? `<figure><button type="button"${S[c.image].im[0].w / S[c.image].im[0].h > 2.2 ? ' class="bande"' : ""} data-s="${c.image}" aria-label="Voir : ${esc(S[c.image].co)}"><img src="${S[c.image].im[0].src}" loading="lazy" alt=""${c.cadre ? ` style="object-position:${c.cadre}"` : ""}></button><figcaption>${esc(S[c.image].ti)}</figcaption></figure>` : ""}
      ${c.blocs.map(b => b.t ? `<p class="t">${balises(b.t)}</p>` : `<div class="doute"><b>Ce que l'on ne sait pas</b>${balises(b.doute)}</div>`).join("")}</section>`).join("")}</article></div>`;
  const ob = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) $$(".sommaire a", v).forEach(a => a.dataset.ch === e.target.id.slice(3) ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current")); }), { rootMargin: "-20% 0px -70% 0px" });
  $$(".chap", v).forEach(c => ob.observe(c)); nettoyer = () => ob.disconnect();
  if (ici.arg) versChapitre();
}
const versChapitre = () => { const c = $("#ch-" + CSS.escape(ici.arg || "")); if (c) c.scrollIntoView({ behavior: calme ? "auto" : "smooth" }); };

/* ------------------------------------------------------------- enquête */
function vueEnquete(v) {
  const G = ["", "Parents", "Grands-parents", "Arrière-grands-parents"], mx = Math.max(...D.gens.map(g => g.vivant + g.acte + g.probable + g.autre)), total = D.gens.reduce((s, g) => s + g.acte, 0), aP_ = D.gens.reduce((s, g) => s + g.autre, 0), pr_ = D.gens.reduce((s, g) => s + g.probable, 0);
  const ST = { trouve: "Trouvé", corrige: "Corrigé", "pas-trouve": "Pas trouvé", bloque: "Bloqué", "a-suivre": "À suivre" };
  v.innerHTML = `<div class="page enq"><h1>Où en est l'enquête</h1><p class="chapo">Ce qui est prouvé, ce qui ne l'est pas, et l'acte qui ferait le plus avancer l'arbre.</p>
    <section><h2>${total} ancêtres prouvés, ${pr_ ? `${pr_} probables, ` : ""}${aP_} à vérifier</h2><p>Un ancêtre est prouvé quand un document lu nomme le lien avec son enfant. ${D.complets ? `${D.complets} le sont de bout en bout, jusqu'à ${esc(PRENOM)} ; les ${total - D.complets} autres dépendent d'un maillon encore ouvert plus bas.` : esc(SITE.resume)}</p>
      <div class="gens">${D.gens.map(g => { const n = g.acte + g.vivant; return `<div><span>${G[g.g] || g.g + "ᵉ génération"}</span><span class="bar" title="${n} prouvés, ${g.probable} probables, ${g.autre} à vérifier">${n ? `<i style="width:${n / mx * 74}%"></i>` : ""}${g.probable ? `<i class="p" style="width:${g.probable / mx * 74}%"></i>` : ""}${g.autre ? `<i class="a" style="width:${g.autre / mx * 74}%"></i>` : ""}<em>${[g.vivant && `${g.vivant} vivant${g.vivant > 1 ? "s" : ""}`, g.acte && `${g.acte} prouvé${g.acte > 1 ? "s" : ""}`, g.probable && `${g.probable} probable${g.probable > 1 ? "s" : ""}`, g.autre && `${g.autre} à vérifier`].filter(Boolean).join(", ")}</em></span></div>`; }).join("")}</div>
      <div class="cles"><span><i></i>Lu sur un acte</span>${pr_ ? `<span><i class="p"></i>Probable à plus de 90 % : plusieurs sources concordent, l'acte reste à lire</span>` : ""}<span><i class="a"></i>À vérifier : index, indices, arbre en ligne ou mémoire familiale</span></div></section>
    <section><h2>Les prochaines preuves</h2><p>Les liens où la chaîne casse, classés par nombre d'ancêtres qui en dépendent.</p>
      <ul class="priorites">${D.prochaines.map(x => { const d = D.demandes.find(d => d.prouve === x.p); return `<li><div class="nb">${x.n}<small>ancêtre${x.n > 1 ? "s" : ""}</small></div><div><h3>Qui étaient les parents ${/^[AEIOUYÉÈH]/i.test(P[x.p].pr) ? "d'" : "de "}${esc(nom(P[x.p]))}&nbsp;?</h3><p>${d ? `À lire&nbsp;: ${esc(d.acte.charAt(0).toLowerCase() + d.acte.slice(1))}, ${esc(d.lieu)}, ${esc(d.date)}. ${esc(d.pourquoi)}${d.url ? ` <a class="lien" href="${d.url}" target="_blank" rel="noopener">Voir le registre</a>` : ""}` : "Acte à identifier : son mariage ou son baptême."}</p><div class="puces">${aP(x.p)}</div></div></li>`; }).join("")}</ul>
      ${D.demandes.filter(d => !d.prouve).length ? `<h3 style="margin-top:26px">Autres actes utiles</h3><ul class="lignes">${D.demandes.filter(d => !d.prouve).map(d => `<li><span class="st">À demander</span><div><b>${esc(d.acte)}</b>, ${esc(d.lieu)}, ${esc(d.date)}<p>${esc(d.pourquoi)}</p>${d.url ? `<a class="lien" href="${d.url}" target="_blank" rel="noopener">Le registre aux archives de Rzeszów</a>` : ""}</div></li>`).join("")}</ul>` : ""}</section>
    <section><h2>Le carnet</h2><p>Ce qui a été cherché, trouvé, corrigé, ou pas trouvé.</p><ul class="lignes">${D.journal.map(j => `<li><span class="st st-${j.statut}">${ST[j.statut]}</span><div><h3>${esc(j.titre)}</h3><p>${esc(j.texte)}</p>${j.sources || j.liens ? `<div class="renvois">${(j.sources || []).map(s => aS(s)).join("")}${(j.liens || []).map(x => `<a class="lien" href="${x.url}" target="_blank" rel="noopener">${esc(x.titre)}</a>`).join("")}</div>` : ""}${j.personnes.length ? `<div class="puces">${j.personnes.map(p => aP(p)).join("")}</div>` : ""}</div></li>`).join("")}</ul></section>
    <section><h2>Les documents qui se contredisent</h2><ul class="lignes" style="margin-top:16px">${D.contradictions.map(c => `<li><span class="st">${/^Retenu/.test(c.tranche) ? "Tranché" : "Ouvert"}</span><div><h3>${esc(c.titre)}</h3><p>${esc(c.texte)}</p><p class="tranche">${tranche(c.tranche)}</p><div class="puces">${c.personnes.map(p => aP(p)).join("")}</div></div></li>`).join("")}</ul></section>
    <section><h2>Ce que le contrôle automatique signale</h2><p>À chaque construction, un programme cherche les dates impossibles ou douteuses. Il signale, il ne corrige pas.</p><ul class="lignes">${D.alertes.map(a => `<li><span class="st">${/^Expliqué/.test(a.note) ? "Expliqué" : "À vérifier"}</span><div>${esc(a.texte)}${a.note ? `<p class="tranche">${esc(a.note.replace(/^Expliqué : /, "").replace(/^./, c => c.toUpperCase()))}</p>` : ""}</div></li>`).join("")}</ul></section></div>`;
}

/* ----------------------------------------------------------- recherche */
const plat = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ł/g, "l").replace(/Ł/g, "L").replace(/\u00a0/g, " ").toLowerCase();
const index = [
  ...Object.values(P).map(p => ({ t: nom(p), d: dates(p) || "vivant", c: "b-" + p.b, k: plat(nom(p) + " " + (p.va || []).join(" ")), o: { p: p.id, s: "" }, r: p.so ? 0 : 1 })),
  ...Object.values(S).map(s => ({ t: s.co, d: "document", k: plat(s.ti + " " + s.co), o: { s: s.id }, r: 2 })),
  ...Object.keys(parLieu).map(k => ({ t: L[k].nom, d: L[k].pays, k: plat(L[k].nom), o: { vue: "lieux", arg: k, p: "", s: "" }, r: 2 })),
  ...D.recit.map(c => ({ t: c.titre, d: "récit, " + c.periode, k: plat(c.titre), o: { vue: "recit", arg: c.id, p: "", s: "" }, r: 3 }))
];
const dial = $("#recherche"), q = $("#q"), res = $("#resultats"); let choix = 0, trouves = [];
const chercher = () => {
  const m = plat(q.value).split(/\s+/).filter(Boolean);
  trouves = index.filter(x => m.every(w => x.k.includes(w))).sort((a, b) => a.r - b.r || (m[0] ? a.k.indexOf(m[0]) - b.k.indexOf(m[0]) : 0)).slice(0, 40); choix = 0;
  res.innerHTML = trouves.length ? trouves.map((x, i) => `<li><button type="button" class="${x.c || ""}" data-i="${i}" aria-selected="${!i}"><i></i>${esc(x.t)}<span>${esc(x.d)}</span></button></li>`).join("") : `<p>Rien pour «&nbsp;${esc(q.value)}&nbsp;». Essayez un nom de famille ou une commune.</p>`;
};
const ouvrirR = () => { if (dial.open) return; dial.showModal(); q.value = ""; chercher(); q.focus(); };
const valider = i => { const x = trouves[i]; if (!x) return; dial.close(); aller(x.o); };
$("#ouvrir-recherche").onclick = ouvrirR; q.oninput = chercher;
res.onclick = e => { const b = e.target.closest("[data-i]"); if (b) valider(+b.dataset.i); };
dial.onclick = e => { if (e.target === dial) dial.close(); };
q.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); valider(choix); } const d = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); choix = Math.max(0, Math.min(trouves.length - 1, choix + d)); $$("button", res).forEach((b, i) => { b.setAttribute("aria-selected", i === choix); if (i === choix) b.scrollIntoView({ block: "nearest" }); }); } };
addEventListener("keydown", e => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); ouvrirR(); }
  if (e.key === "Escape" && !dial.open && !ici.s && ici.p) aller({ p: "" });
});

/* ------------------------------------------------------------- routage */
const VUES = { eventail: vueEventail, cousins: vueCousins, actes: vueActes, frise: vueFrise, lieux: vueLieux, recit: vueRecit, enquete: vueEnquete };
const TITRES = { eventail: "Éventail", cousins: "Cousins", actes: "Actes", frise: "Frise", lieux: "Lieux", recit: "Récit", enquete: "Enquête" };
let nettoyer = null, montee = null;
function suivre() {
  const av = ici; ici = lireAdresse(); if (!SITE.vues.includes(ici.vue)) ici.vue = "eventail"; if (!P[ici.p]) ici.p = ""; bulle();
  if (montee !== ici.vue) {
    if (nettoyer) { nettoyer(); nettoyer = null; }
    montee = ici.vue; VUES[montee]($("#vue")); scrollTo(0, 0);
    if (montee === "recit" && ici.arg) versChapitre();
    $$("nav a").forEach(a => a.dataset.vue === montee ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
    document.title = `${TITRES[montee]} · ${SITE.titre}`;
  } else if (av.arg !== ici.arg) { if (montee === "lieux" && majLieu) majLieu(); if (montee === "recit") versChapitre(); if (montee === "cousins") { vueCousins($("#vue")); scrollTo(0, 0); } }
  fiche(); visionneuse(); majChemin();
}
addEventListener("hashchange", suivre);
matchMedia("(max-width:900px)").addEventListener("change", () => { // l'éventail se recadre quand on passe du téléphone au bureau
  Object.assign(EV, { k: 1, x: 0, y: 0, premier: true }); montee = null; suivre();
});
Promise.race([document.fonts ? document.fonts.load('500 14px "Bricolage Grotesque"').catch(() => {}) : 0, new Promise(r => setTimeout(r, 1200))]).then(suivre);
})();
