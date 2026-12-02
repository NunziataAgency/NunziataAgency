#!/usr/bin/env node
// Rendu des carrousels Order & Chaos.
// Usage : node carrousels/outils/rendu.mjs carrousels/projets/<dossier> [--slides 1,3]
// Lit <dossier>/carrousel.json, écrit <dossier>/apercu.html et <dossier>/export/slide-XX.png + planche.png
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { resolve, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const ICI = dirname(fileURLToPath(import.meta.url));
const MOTEUR = resolve(ICI, '../moteur');
const MARQUE = resolve(ICI, '../marque');
const fichierMarque = n => existsSync(join(MARQUE, n)) ? 'file://' + join(MARQUE, n) : null;

const args = process.argv.slice(2);
const dossier = resolve(args.find(a => !a.startsWith('--')) || '.');
const opt = n => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : null; };
const optSlides = opt('slides') ? opt('slides').split(',').map(Number) : null;
const data = JSON.parse(readFileSync(join(dossier, 'carrousel.json'), 'utf8'));
const marque = { nom: 'ORDER & CHAOS', court: 'O&C', ...(data.marque || {}) };
const theme = opt('theme') || data.theme || 'jaune';
const signature = opt('signature') || data.signature || 'texte';
const sortie = opt('sortie') || (opt('theme') ? theme : '');
const LOGO = { noir: fichierMarque('logo-noir.png'), blanc: fichierMarque('logo-blanc.png'), hexagone: fichierMarque('hexagone.png'), hexaDetoure: fichierMarque('hexagone-detoure.png'), coulures: fichierMarque('coulures-batiment.png') };
const logoImg = (couleur, cls) => LOGO[couleur] ? `<img class="${cls}" src="${LOGO[couleur]}" alt="Order &amp; Chaos">` : null;

// coulures de peinture jaune, générées (graine fixe = rendu identique à chaque fois)
function coulures(W, H, n, graine = 7, x0 = 0, x1 = W) {
  let g = graine; const rnd = () => (g = (g * 16807) % 2147483647) / 2147483647;
  let d = '';
  for (let k = 0; k < n; k++) {
    const x = x0 + rnd() * (x1 - x0), w = 6 + rnd() * 26, l = H * (0.25 + rnd() * 0.75), t = w * (0.8 + rnd());
    d += `M${x.toFixed(1)},0 L${(x + w).toFixed(1)},0 L${(x + w).toFixed(1)},${(l - t).toFixed(1)} Q${(x + w * 0.7).toFixed(1)},${(l - t * 0.3).toFixed(1)} ${(x + w * 0.45).toFixed(1)},${l.toFixed(1)} Q${(x + w * 0.1).toFixed(1)},${(l - t * 0.5).toFixed(1)} ${x.toFixed(1)},${(l - t * 1.1).toFixed(1)} Z `;
  }
  return `<svg class="coulures" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><path d="${d}" fill="#FED730"/></svg>`;
}

// ---------- texte : **gras**, ==surligné==, lignes vides = paragraphes ----------
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const insec = s => s.replace(/ (?=(?:[$%€»:?!]|M\$|Md\$|M€|Md€|M\b))/g, '&nbsp;').replace(/« /g, '«&nbsp;').replace(/ &amp; /g, '&nbsp;&amp;&nbsp;').replace(/(\d) (\d{3})/g, '$1&nbsp;$2');
const inline = s => insec(esc(s)).replace(/==(.+?)==/g, '<mark>$1</mark>').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
const paras = s => String(s ?? '').split(/\n\s*\n/).map(p => `<p>${inline(p.trim())}</p>`).join('');
const logo = n => esc(n).replace('&amp;', '<i>&amp;</i>');

// ---------- visuels ----------
const image = (src, alt) => {
  if (src && existsSync(join(dossier, src))) return `<img src="${esc(src)}" alt="">`;
  return `<div class="emplacement"><span>PHOTO À AJOUTER<br><br>${esc(alt || src || '')}</span></div>`;
};
const FLECHE = `<svg width="64" height="40" viewBox="0 0 64 40"><path d="M0 20 H54 M38 4 L56 20 L38 36" fill="none" stroke="#0A0A0A" stroke-width="7"/></svg>`;

function graph(g) {
  const W = 860, H = g.hauteur || 360, padL = 20, padR = 20, padT = 70, padB = 70;
  const pts = g.points;
  const ys = pts.map(p => p.y).concat(g.repere ? [g.repere.y] : []);
  const min = Math.min(...ys) * 0.85, max = Math.max(...ys) * 1.05;
  const X = i => padL + (W - padL - padR) * (pts.length === 1 ? 0.5 : i / (pts.length - 1));
  const Y = v => padT + (H - padT - padB) * (1 - (v - min) / (max - min));
  const reels = pts.filter(p => !p.projection);
  const ligne = reels.map((p, i) => `${i ? 'L' : 'M'}${X(pts.indexOf(p))},${Y(p.y)}`).join(' ');
  const aire = `${ligne} L${X(pts.indexOf(reels.at(-1)))},${H - padB} L${X(0)},${H - padB} Z`;
  const proj = pts.filter(p => p.projection).map(p => {
    const a = reels.at(-1);
    return `<path d="M${X(pts.indexOf(a))},${Y(a.y)} L${X(pts.indexOf(p))},${Y(p.y)}" stroke="#0A0A0A" stroke-width="5" stroke-dasharray="14 12" fill="none"/>`;
  }).join('');
  const repere = g.repere ? `<line x1="${padL}" x2="${W - padR}" y1="${Y(g.repere.y)}" y2="${Y(g.repere.y)}" stroke="#999" stroke-width="3" stroke-dasharray="6 8"/>
    <text x="${W - padR}" y="${Y(g.repere.y) - 12}" text-anchor="end" font-family="JetBrains Mono" font-size="22" fill="#6B6B6B">${esc(g.repere.label)}</text>` : '';
  const pointsSvg = pts.map((p, i) => {
    const x = X(i), y = Y(p.y), anc = i === 0 ? 'start' : i === pts.length - 1 ? 'end' : 'middle';
    return `<circle cx="${x}" cy="${y}" r="${p.fort ? 14 : 10}" fill="${p.projection ? '#fff' : (p.fort ? '#F5C300' : '#0A0A0A')}" stroke="#0A0A0A" stroke-width="5"/>
      <text x="${x}" y="${y - 28}" text-anchor="${anc}" font-family="Anton" font-size="46" fill="#0A0A0A">${esc(p.valeur)}</text>
      <text x="${x}" y="${H - padB + 44}" text-anchor="${anc}" font-family="Inter" font-weight="600" font-size="24" fill="#6B6B6B">${esc(p.label)}</text>`;
  }).join('');
  return `<div class="graph"><svg width="100%" viewBox="0 0 ${W} ${H}">
    <path d="${aire}" fill="#F5C300" opacity=".28"/>${repere}
    <path d="${ligne}" stroke="#0A0A0A" stroke-width="6" fill="none" stroke-linejoin="round"/>${proj}${pointsSvg}</svg></div>`;
}

function bloc(b) {
  if (!b) return '';
  switch (b.type) {
    case 'stats': return `<div class="cartes n${b.items.length}" style="grid-template-columns:repeat(${b.items.length},1fr)">${b.items.map(it =>
      `<div class="carte ${it.fort ? 'forte' : ''}"><div class="lab">${inline(it.label)}</div><div class="val">${esc(it.valeur)}</div>${it.delta ? `<span class="delta ${it.negatif ? 'neg' : ''}">${esc(it.delta)}</span>` : ''}</div>`).join('')}</div>`;
    case 'fleche': return `<div class="fleche">${[b.de, b.vers].map((c, i) =>
      `<div class="carte ${c.fort ? 'forte' : ''}"><h3>${inline(c.titre)}</h3><p>${inline(c.texte)}</p></div>${i === 0 ? `<div class="sep">${FLECHE}</div>` : ''}`).join('')}</div>`;
    case 'etapes': return `<div class="etapes">${b.items.map((c, i) =>
      `<div class="carte ${c.fort ? 'forte' : ''}"><div class="n">${String(i + 1).padStart(2, '0')}</div><h3>${inline(c.titre)}</h3><p>${inline(c.texte)}</p></div>${i < b.items.length - 1 ? `<div class="sep">${FLECHE}</div>` : ''}`).join('')}</div>`;
    case 'date': return `<div class="date"><div class="cal"><div class="m">${esc(b.mois)}</div><div class="j">${esc(b.jour)}</div></div><div class="info"><div class="val">${esc(b.valeur)}</div><div class="lab">${inline(b.label)}</div></div></div>`;
    case 'graph': return graph(b);
    default: return '';
  }
}

function slideHTML(s, i, total) {
  const num = `<div class="compteur">${i + 1} / ${total}</div>`;
  const badge = (signature === 'hexagone' && logoImg('hexaDetoure', 'signature hexa')) || logoImg('noir', 'signature') || `<div class="badge"><span>${logo(marque.court)}</span></div>`;
  if (s.type === 'couverture' && theme === 'coulures') {
    const photo = s.image && existsSync(join(dossier, s.image));
    const visuel = photo ? `<img class="nb" src="${esc(s.image)}" alt="">${coulures(1080, 560, 16, 11, 200, 880)}` : `<img src="${LOGO.coulures}" alt="">`;
    return `<section class="slide couverture">${logoImg('noir', 'logo-img') || ''}
      <div class="haut"><h1>${inline(s.titre)}</h1>${s.sous_titre ? `<div class="sous">${inline(s.sous_titre)}<span class="fl">▶</span></div>` : ''}</div>
      <div class="visuel">${visuel}</div></section>`;
  }
  if (s.type === 'couverture') {
    const visuel = s.image && existsSync(join(dossier, s.image)) ? image(s.image) : (s.repli ? repliCouverture(s.repli) : image(s.image, s.image_alt));
    return `<section class="slide couverture"><div class="visuel">${visuel}</div><div class="voile"></div>
      ${logoImg('blanc', 'logo-img') || `<div class="logo">${logo(marque.nom)}</div>`}
      <div class="bas"><h1>${inline(s.titre)}</h1>${s.sous_titre ? `<div class="sous">${inline(s.sous_titre)}<span class="fl">▶</span></div>` : ''}</div></section>`;
  }
  if (s.type === 'cta' && theme === 'coulures') {
    return `<section class="slide cta">${num}${LOGO.hexagone ? `<img class="hexagone" src="${LOGO.hexagone}" alt="">` : ''}
      <div class="zone"><div class="alerte">${inline(s.titre)}</div><div class="texte">${paras(s.texte)}</div>
      <div class="commente">💬 Commente « <em>${esc(s.mot_cle)}</em> »${s.suite ? ' ' + inline(s.suite) : ''}</div></div></section>`;
  }
  if (s.type === 'cta') {
    return `<section class="slide cta">${num}<div class="zone"><div class="alerte">${inline(s.titre)}</div><div class="texte">${paras(s.texte)}</div>
      <div class="commente">💬 Commente « <em>${esc(s.mot_cle)}</em> »${s.suite ? ' ' + inline(s.suite) : ''}</div></div>
      <div class="tel"><div class="ecran"><div class="barre">${logoImg('blanc', 'logo-tel') || logo(marque.nom)}</div><div class="corps">
        <div class="t">${inline(s.newsletter_titre || '')}</div><div class="s">${esc(s.newsletter_meta || '')}</div>
        <div class="h">1/ ${esc(s.newsletter_sujet || '')}</div><div class="hl"></div>
        <div class="l"></div><div class="l"></div><div class="l c"></div><div class="h">2/ …</div><div class="l"></div><div class="l c"></div>
      </div></div></div></section>`;
  }
  const avecImage = !!s.image;
  const deco = theme === 'coulures' ? coulures(300, 118, 6, 3 + i * 5, 0, 280) : '';
  return `<section class="slide contenu ${avecImage ? 'avec-image' : ''}">${deco}${num}
    <div class="zone">${s.titre ? `<h2>${inline(s.titre)}</h2>` : ''}<div class="texte">${paras(s.texte)}</div>${s.bloc ? `<div class="bloc">${bloc(s.bloc)}</div>` : ''}</div>
    ${avecImage ? `<div class="image">${image(s.image, s.image_alt)}</div>` : ''}${avecImage ? '' : badge}</section>`;
}

// Couverture sans photo : graphique plein cadre sur fond noir
function repliCouverture(r) {
  const W = 1080, H = 1350, pts = r.points;
  const min = Math.min(...pts.map(p => p.y)) * 0.8, max = Math.max(...pts.map(p => p.y)) * 1.08;
  const X = i => 90 + (W - 180) * i / (pts.length - 1), Y = v => 250 + 430 * (1 - (v - min) / (max - min));
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${X(i)},${Y(p.y)}`).join(' ');
  const grille = Array.from({ length: 12 }, (_, k) => `<line x1="0" x2="${W}" y1="${k * 120}" y2="${k * 120}" stroke="#1E1E1E" stroke-width="2"/><line y1="0" y2="${H}" x1="${k * 120}" x2="${k * 120}" stroke="#1E1E1E" stroke-width="2"/>`).join('');
  return `<svg width="1080" height="1350" viewBox="0 0 ${W} ${H}"><rect width="${W}" height="${H}" fill="#0A0A0A"/>${grille}
    <text x="90" y="236" font-family="JetBrains Mono" font-size="30" fill="#F5C300" letter-spacing="3">${esc(r.ticker || '')}</text>
    <path d="${d} L${X(pts.length - 1)},760 L${X(0)},760 Z" fill="#F5C300" opacity=".14"/>
    <path d="${d}" stroke="#F5C300" stroke-width="9" fill="none" stroke-linejoin="round"/>
    ${pts.map((p, i) => `<circle cx="${X(i)}" cy="${Y(p.y)}" r="15" fill="#0A0A0A" stroke="#F5C300" stroke-width="7"/>
      <text x="${X(i)}" y="${i === 0 ? Y(p.y) + 80 : Y(p.y) - 34}" text-anchor="${i === 0 ? 'start' : i === pts.length - 1 ? 'end' : 'middle'}" font-family="Anton" font-size="54" fill="#FFFFFF">${esc(p.valeur)}</text>`).join('')}
  </svg>`;
}

// ---------- assemblage ----------
const cssTheme = theme !== 'jaune' && existsSync(join(MOTEUR, `theme-${theme}.css`)) ? readFileSync(join(MOTEUR, `theme-${theme}.css`), 'utf8') : '';
const css = (readFileSync(join(MOTEUR, 'theme.css'), 'utf8') + cssTheme).replace('{{POLICES}}', 'file://' + join(MOTEUR, 'polices'));
const total = data.slides.length;
const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>${esc(data.titre)}</title><style>${css}</style></head>
<body class="apercu theme-${theme} sig-${signature}">${data.slides.map((s, i) => slideHTML(s, i, total).replace('<section ', `<section id="s${i + 1}" `)).join('\n')}</body></html>`;
const nomApercu = sortie ? `apercu-${sortie}.html` : 'apercu.html';
writeFileSync(join(dossier, nomApercu), html);

const { chromium } = require('playwright');
const navigateur = await chromium.launch();
const page = await navigateur.newPage({ viewport: { width: 1080, height: 1350 } });
await page.goto('file://' + join(dossier, nomApercu));
await page.evaluate(() => document.fonts.ready);

// contrôle des débordements
const alertes = await page.evaluate(() => {
  const out = [];
  document.querySelectorAll('.slide').forEach((sl, i) => {
    const r = sl.getBoundingClientRect();
    sl.querySelectorAll('.zone, .bas').forEach(el => {
      const e = el.getBoundingClientRect();
      if (e.bottom > r.bottom - 40 && !sl.classList.contains('cta')) out.push(`slide ${i + 1} : le texte touche le bas`);
    });
    const zone = sl.querySelector('.contenu .zone');
    if (zone) { const kids = [...zone.children]; const last = kids.at(-1)?.getBoundingClientRect(); const z = zone.getBoundingClientRect();
      if (last && last.bottom > z.bottom + 2) out.push(`slide ${i + 1} : le contenu dépasse la zone de ${Math.round(last.bottom - z.bottom)} px`); }
  });
  return [...new Set(out)];
});

const exp = sortie ? join(dossier, 'export', sortie) : join(dossier, 'export'); mkdirSync(exp, { recursive: true });
const fichiers = [];
for (let i = 1; i <= total; i++) {
  if (optSlides && !optSlides.includes(i)) continue;
  const f = join(exp, `slide-${String(i).padStart(2, '0')}.png`);
  await page.locator(`#s${i}`).screenshot({ path: f });
  fichiers.push(f);
}
// planche d'aperçu
const cols = Math.min(4, total), lignes = Math.ceil(total / cols), w = 360, h = 450, g = 24;
const planche = `<html><body style="margin:0;background:#1a1a1a;padding:${g}px;display:grid;grid-template-columns:repeat(${cols},${w}px);gap:${g}px">${Array.from({ length: total }, (_, i) => `<img src="file://${join(exp, `slide-${String(i + 1).padStart(2, '0')}.png`)}" style="width:${w}px;height:${h}px">`).join('')}</body></html>`;
await page.setViewportSize({ width: cols * w + (cols + 1) * g, height: lignes * h + (lignes + 1) * g });
await page.setContent(planche); await page.waitForTimeout(300);
await page.screenshot({ path: join(exp, 'planche.png') });
await navigateur.close();

console.log(`✔ ${fichiers.length} slide(s) → ${exp}`);
if (alertes.length) { console.log('⚠ À corriger :'); alertes.forEach(a => console.log('  - ' + a)); } else console.log('✔ Aucun débordement détecté');
