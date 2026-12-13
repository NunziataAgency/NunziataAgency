#!/usr/bin/env node
// Rendu "style Order & Chaos" des carrousels (identité propre, pas une copie de NBS).
// Identité : noir + jaune #FED730, titres Anton en capitales, photos passées en noir & blanc
// avec des coulures de peinture jaune (comme le visuel-clé), barre noire en haut, pied « SWIPE → ».
// Usage : node carrousels/outils/rendu-oc.mjs carrousels/projets/<dossier>
// Lit <dossier>/carrousel.json ; écrit apercu.html, export/slide-XX.png et export/planche.png
//
// Champs globaux : titre, numero (ex. « N°043 »), date (ex. « 13.12.2026 »), pied_couverture.
// Types de slides :
//   couverture : rubrique, etiquette (sticker penché, ex. BREAKING), titre, sous_titre, image, fond:"noir"
//   point      : numero (gros chiffre), rubrique, titre, texte, retenir (encadré « À RETENIR »), image
//   chiffre    : rubrique, titre, chiffre, legende_chiffre, texte, image (fond noir quadrillé)
//   classement : bandeau, rang, nom, chiffre, texte, image
//   avis       : etiquette (défaut « L'AVIS O&C »), titre, texte, bande (ruban en bas)
//   cta        : titre, texte, une (titre affiché dans le téléphone)
// Texte : **gras**, ==surligné jaune==, lignes vides = paragraphes, "→ " en début de ligne = puce.
// image : { src, description, source, position } ; sans src, un encart « PHOTO À AJOUTER » s'affiche.
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);

const dossier = resolve(process.argv[2] || '.');
const data = JSON.parse(readFileSync(join(dossier, 'carrousel.json'), 'utf8'));
const n = data.slides.length;

const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const insec = s => s.replace(/ (?=[$%€»:?!…])/g, '&nbsp;').replace(/« /g, '«&nbsp;').replace(/(\d) (\d{3})/g, '$1&nbsp;$2').replace(/ (M\$|Md\$|M€|Md€|m\b)/g, '&nbsp;$1');
const inline = s => insec(esc(s)).replace(/==(.+?)==/g, '<mark>$1</mark>').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
const paras = s => s ? String(s).split(/\n\s*\n/).map(p => {
  const t = p.trim();
  return t.startsWith('→') ? `<p class="puce">${inline(t.replace(/^→\s*/, ''))}</p>` : `<p>${inline(t)}</p>`;
}).join('') : '';

// coulures de peinture jaune (graine fixe : rendu identique à chaque fois)
function coulures(W, H, nb, graine = 7, x0 = 0, x1 = W) {
  let g = graine; const rnd = () => (g = (g * 16807) % 2147483647) / 2147483647;
  let d = '';
  for (let k = 0; k < nb; k++) {
    const x = x0 + rnd() * (x1 - x0), w = 8 + rnd() * 26, l = H * (0.3 + rnd() * 0.7), t = w * (0.8 + rnd());
    d += `M${x.toFixed(1)},0 L${(x + w).toFixed(1)},0 L${(x + w).toFixed(1)},${(l - t).toFixed(1)} Q${(x + w * 0.7).toFixed(1)},${(l - t * 0.3).toFixed(1)} ${(x + w * 0.45).toFixed(1)},${l.toFixed(1)} Q${(x + w * 0.1).toFixed(1)},${(l - t * 0.5).toFixed(1)} ${x.toFixed(1)},${(l - t * 1.1).toFixed(1)} Z `;
  }
  return `<svg class="coulures" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><path d="${d}" fill="#FED730"/></svg>`;
}

const LOGO = `<span class="logo">ORDER <i>&amp;</i> CHAOS</span>`;
const haut = (droite, gauche = '') => `<header class="haut">${LOGO}${gauche ? `<span class="mono milieu">${esc(gauche)}</span>` : ''}<span class="mono">${esc(droite)}</span></header>`;
const pos = i => `${String(i + 1).padStart(2, '0')} / ${String(n).padStart(2, '0')}`;
const barre = i => `<span class="barre">${Array.from({ length: n }, (_, k) => `<i class="${k <= i ? 'on' : ''}"></i>`).join('')}</span>`;
const pied = (i, fin = false) => fin
  ? `<footer class="pied"><span class="mono">ORDERCHAOS.EU</span><span class="mono">MARDI &amp; VENDREDI · 5 MIN</span></footer>`
  : `<footer class="pied"><span class="mono">@ORDER_ANDCHAOS</span>${barre(i)}<span class="swipe">SWIPE →</span></footer>`;

function photo(img, i, { drips = true, cls = '' } = {}) {
  if (!img) return '';
  const src = img.src && existsSync(join(dossier, img.src)) ? img.src : null;
  const dr = drips ? coulures(1080, 300, 9, 5 + i * 13, 60, 1000) : '';
  if (src) return `<div class="photo ${cls}"><img src="${esc(src)}" style="${img.position ? `object-position:${img.position}` : ''}" alt="">${dr}</div>`;
  return `<div class="photo vide ${cls}">${dr}<div class="encart"><span class="tag">📷 PHOTO À AJOUTER · passée en noir &amp; blanc</span><b>${esc(img.description)}</b>${img.source ? `<em>Où la trouver : ${esc(img.source)}</em>` : ''}</div></div>`;
}
const RUB = s => s.rubrique ? `<span class="rubrique">${inline(s.rubrique)}</span>` : '';

function slide(s, i) {
  switch (s.type) {
    case 'couverture': {
      const noir = s.fond === 'noir';
      return `<section class="slide couverture${noir ? ' noir grille' : ''}">${haut([data.numero, data.date].filter(Boolean).join(' · '))}
        <div class="corps">${s.etiquette ? `<div class="sticker">${inline(s.etiquette)}</div>` : RUB(s)}<h1>${inline(s.titre)}</h1>${s.sous_titre ? `<div class="sous">${inline(s.sous_titre)}</div>` : ''}</div>
        ${photo(s.image, i)}
        <footer class="pied couv">${esc(data.pied_couverture || 'SWIPE → ★ L’ESSENTIEL EN 2 MIN ★ SWIPE →')}</footer></section>`;
    }
    case 'point':
      return `<section class="slide point">${haut(pos(i), s.rubrique)}
        <div class="corps">${s.numero ? `<div class="num">${esc(s.numero)}</div>` : ''}<h2>${inline(s.titre)}</h2><div class="txt">${paras(s.texte)}</div>
        ${s.retenir ? `<div class="retenir"><span class="mono">À RETENIR</span>${inline(s.retenir)}</div>` : ''}</div>
        ${photo(s.image, i, { drips: false, cls: 'cadre' })}${pied(i)}</section>`;
    case 'chiffre':
      return `<section class="slide chiffre noir grille">${haut(pos(i), s.rubrique)}
        <div class="corps"><h2>${inline(s.titre)}</h2></div>
        <div class="bloc"><div class="gros${String(s.chiffre).length > 5 ? ' long' : ''}">${inline(s.chiffre)}</div><div class="leg">${inline(s.legende_chiffre)}</div></div>
        <div class="corps bas"><div class="txt">${paras(s.texte)}</div></div>
        ${photo(s.image, i, { cls: 'basse' })}${pied(i)}</section>`;
    case 'classement':
      return `<section class="slide classement">${haut(pos(i), s.bandeau)}
        <div class="corps"><div class="tete"><span class="rang">${esc(s.rang)}</span><h2>${inline(s.nom)}</h2></div>
        ${s.chiffre ? `<div class="gros">${inline(s.chiffre)}</div>` : ''}<div class="txt">${paras(s.texte)}</div></div>
        ${photo(s.image, i)}${pied(i)}</section>`;
    case 'avis':
      return `<section class="slide avis noir grille">${haut(pos(i))}
        <div class="corps"><div class="sticker">${inline(s.etiquette || 'L’AVIS O&C')}</div><h2>${inline(s.titre)}</h2><div class="txt">${paras(s.texte)}</div></div>
        <div class="ruban"><span>${(esc(s.bande || 'SOYEZ CHAOTIQUE') + ' ★ ').repeat(8)}</span></div>${pied(i)}</section>`;
    case 'cta':
      return `<section class="slide cta">${haut(pos(i))}
        <div class="corps"><h2>${inline(s.titre)}</h2><div class="txt">${paras(s.texte)}</div></div>
        <div class="tel"><div class="ecran"><div class="nl-tete">ORDER <i>&amp;</i> CHAOS</div>${coulures(270, 60, 6, 9, 10, 250)}
          <div class="nl-date">Mardi · 5 min de lecture</div><div class="nl-t">${esc(s.une || 'Le rapport stratégique de la semaine')}</div>
          ${'<div class="l"></div>'.repeat(3)}<div class="l c"></div><div class="nl-s">1/ LE SIGNAL DE LA SEMAINE</div>${'<div class="l"></div>'.repeat(3)}<div class="l c"></div></div></div>
        ${pied(i, true)}</section>`;
  }
  throw new Error('type inconnu : ' + s.type);
}

const J = '#FED730', N = '#0A0A0A';
const css = `
*{margin:0;padding:0;box-sizing:border-box}
body{background:#1a1a1a;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;background:#F4F2EC;color:${N};display:flex;flex-direction:column;margin-bottom:40px}
.noir{background:${N};color:#fff}
.grille{background-image:linear-gradient(#1c1c1c 2px,transparent 2px),linear-gradient(90deg,#1c1c1c 2px,transparent 2px);background-size:72px 72px}
mark{background:${J};color:${N};padding:0 .12em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
b{font-weight:800}
.mono{font-family:ui-monospace,'DejaVu Sans Mono',monospace;font-size:22px;letter-spacing:.1em;text-transform:uppercase}
/* barre du haut / pied */
.haut{flex:none;height:96px;background:${N};color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 48px;gap:24px;border-bottom:4px solid ${J};position:relative;z-index:4}
.haut .mono{color:${J}}
.haut .milieu{margin-left:auto;border:2px solid ${J};padding:6px 12px}
.logo{font-family:Anton,Impact,sans-serif;font-size:42px;letter-spacing:.02em;line-height:1}
.logo i,.nl-tete i{font-style:normal;color:${J}}
.pied{flex:none;height:88px;background:${N};color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 48px;gap:30px;position:relative;z-index:4}
.pied .mono{color:#bbb;font-size:20px}
.swipe{font-family:Anton,Impact,sans-serif;font-size:40px;color:${J};letter-spacing:.03em}
.barre{display:flex;gap:8px;flex:1;max-width:420px}
.barre i{flex:1;height:10px;border:2px solid ${J}}
.barre i.on{background:${J}}
.pied.couv{background:${J};color:${N};font-family:Anton,Impact,sans-serif;font-size:40px;letter-spacing:.04em;justify-content:center;white-space:nowrap}
/* titres */
h1,h2{font-family:Anton,Impact,sans-serif;font-weight:400;text-transform:uppercase;line-height:1.04;letter-spacing:.005em}
h1 mark,h2 mark{padding:0 .1em;background:linear-gradient(transparent 13%,${J} 13%,${J} 93%,transparent 93%)}
.cta h2 mark{background:linear-gradient(transparent 13%,${N} 13%,${N} 93%,transparent 93%)!important}
.rubrique{display:inline-block;align-self:flex-start;background:${N};color:${J};font-family:ui-monospace,monospace;font-size:24px;letter-spacing:.12em;padding:8px 14px;margin-bottom:28px;text-transform:uppercase}
.noir .rubrique{background:${J};color:${N}}
.txt p{font-size:34px;line-height:1.38;font-weight:500;margin-bottom:22px}
.txt p:last-child{margin-bottom:0}
.txt p.puce{padding-left:46px;position:relative}
.txt p.puce::before{content:'→';position:absolute;left:0;font-weight:800;color:${N};background:${J};width:34px;text-align:center;line-height:1.2;top:4px}
.noir .txt p{color:#E8E8E8}
/* photos : noir & blanc + coulures */
.photo{position:relative;flex:1;min-height:0;overflow:hidden;background:#222}
.photo img{width:100%;height:100%;object-fit:cover;filter:grayscale(1) contrast(1.15)}
.photo .coulures{position:absolute;left:0;top:0;width:100%;height:46%;z-index:2}
.vide{background:repeating-linear-gradient(135deg,#d6d6d6 0 26px,#cbcbcb 26px 52px);display:grid;place-items:center}
.noir .vide{background:repeating-linear-gradient(135deg,#2a2a2a 0 26px,#232323 26px 52px)}
.encart{position:relative;z-index:3;max-width:820px;text-align:center;display:flex;flex-direction:column;gap:14px;align-items:center;border:4px dashed ${N};padding:26px 36px;background:rgba(255,255,255,.88);color:${N}}
.encart .tag{font-family:ui-monospace,monospace;font-size:20px;letter-spacing:.06em}
.encart b{font-size:32px;line-height:1.25}
.encart em{font-size:22px;color:#555}
/* couverture */
.couverture .corps{flex:none;padding:56px 64px 40px;display:flex;flex-direction:column}
.couverture h1{font-size:136px}
.couverture .sous{margin-top:26px;font-size:36px;font-weight:600;line-height:1.3;max-width:900px}
.couverture .photo{border-top:6px solid ${N}}
.couverture.noir .photo{border-top-color:${J}}
.sticker{position:absolute;z-index:6;background:${J};color:${N};font-family:Anton,Impact,sans-serif;font-size:52px;letter-spacing:.04em;padding:12px 26px 8px;transform:rotate(-6deg);box-shadow:8px 8px 0 ${N};line-height:1;border:4px solid ${N}}
.couverture .sticker{position:relative;align-self:flex-start;margin:6px 0 34px 6px}
/* point */
.point .corps{flex:none;padding:44px 64px 34px;display:flex;flex-direction:column}
.point .num{font-family:Anton,Impact,sans-serif;font-size:190px;line-height:.85;color:${J};-webkit-text-stroke:5px ${N};margin-bottom:22px}
.point h2{font-size:84px;margin-bottom:28px}
.retenir{margin-top:30px;background:${N};color:#fff;font-size:30px;line-height:1.35;font-weight:600;padding:22px 28px;box-shadow:12px 12px 0 ${J};display:flex;flex-direction:column;gap:8px}
.retenir .mono{color:${J};font-size:20px}
.photo.cadre{margin:0 76px 52px 64px;border:5px solid ${N};box-shadow:14px 14px 0 ${J};min-height:300px;overflow:hidden}
/* chiffre */
.chiffre .corps{flex:none;padding:50px 64px 36px}
.chiffre h2{font-size:92px}
.chiffre .bloc{flex:none;background:${J};color:${N};display:flex;align-items:center;gap:36px;padding:30px 64px}
.chiffre .gros{font-family:Anton,Impact,sans-serif;font-size:210px;line-height:.9;white-space:nowrap}
.chiffre .gros.long{font-size:150px}
.chiffre .leg{flex:1;min-width:0;font-size:34px;font-weight:700;line-height:1.3;border-left:5px solid ${N};padding-left:30px}
.chiffre .corps.bas{padding-top:40px;flex:1}
.chiffre .photo.basse{flex:1.3}
.photo.basse{border-top:5px solid ${J}}
/* classement */
.classement .corps{flex:none;padding:48px 64px 36px}
.classement .tete{display:flex;align-items:center;gap:32px;margin-bottom:20px}
.classement .rang{flex:none;font-family:Anton,Impact,sans-serif;font-size:150px;line-height:1;background:${J};border:5px solid ${N};box-shadow:10px 10px 0 ${N};padding:6px 26px 0;min-width:150px;text-align:center}
.classement h2{font-size:92px}
.classement .gros{font-family:Anton,Impact,sans-serif;font-size:100px;line-height:1;margin:12px 0 22px}
.classement .photo{border-top:6px solid ${N}}
/* avis */
.avis .corps{flex:1;display:flex;flex-direction:column;justify-content:center;padding:60px 72px 160px;position:relative}
.avis .sticker{position:relative;align-self:flex-start;margin-bottom:56px;font-size:46px}
.avis h2{font-size:104px;margin-bottom:40px}
.avis .txt p{font-size:36px}
.ruban{position:absolute;left:-60px;right:-60px;bottom:150px;background:${J};color:${N};transform:rotate(-4deg);padding:16px 0 10px;white-space:nowrap;overflow:hidden;font-family:Anton,Impact,sans-serif;font-size:44px;letter-spacing:.05em;border-top:4px solid ${N};border-bottom:4px solid ${N}}
/* cta */
.cta{background:${J}}
.cta .corps{flex:none;padding:56px 72px 0;text-align:center}
.cta h2{font-size:118px;margin-bottom:28px}
.cta h2 mark{color:${J}}
.cta .txt p{font-size:34px;font-weight:600}
.tel{margin:40px auto 0;width:330px;flex:1;min-height:0;border-radius:52px 52px 0 0;background:${N};padding:16px 16px 0;box-shadow:16px 0 0 rgba(0,0,0,.15)}
.ecran{width:100%;height:100%;border-radius:38px 38px 0 0;background:#fff;padding:46px 26px;overflow:hidden;position:relative}
.ecran .coulures{position:absolute;left:30px;top:84px;width:270px;height:60px}
.nl-tete{font-family:Anton,Impact,sans-serif;font-size:32px;text-align:center;padding-bottom:6px;border-bottom:3px solid ${N}}
.nl-date{font-size:15px;color:#888;text-align:center;margin:40px 0 18px}
.nl-t{font-family:Anton,Impact,sans-serif;font-size:28px;line-height:1.05;text-transform:uppercase;margin-bottom:16px}
.nl-s{font-size:14px;font-weight:800;background:${J};display:inline-block;padding:2px 6px;margin:16px 0 12px}
.l{height:11px;background:#E6E6EA;border-radius:6px;margin-bottom:10px}.l.c{width:60%}
`;
const police = new URL('../moteur/polices/Anton-Regular.woff2', import.meta.url).pathname;
const fontFace = existsSync(police) ? `@font-face{font-family:Anton;src:url("file://${police}")}` : '';
const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>${esc(data.titre)}</title><style>${fontFace}${css}</style></head><body>${data.slides.map((s, i) => slide(s, i).replace('<section ', `<section id="s${i + 1}" `)).join('\n')}</body></html>`;
writeFileSync(join(dossier, 'apercu.html'), html);

const { chromium } = require('playwright');
const nav = await chromium.launch();
const page = await nav.newPage({ viewport: { width: 1080, height: 1350 } });
await page.goto('file://' + join(dossier, 'apercu.html'));
await page.evaluate(() => document.fonts.ready);
const alertes = await page.evaluate(() => [...document.querySelectorAll('.slide')].flatMap((sl, i) => {
  const out = [];
  const pied = sl.querySelector('.pied')?.getBoundingClientRect();
  sl.querySelectorAll('.corps').forEach(c => { if (pied && c.getBoundingClientRect().bottom > pied.top + 1) out.push(`slide ${i + 1} : le texte touche le pied de page`); });
  const ph = sl.querySelector('.photo'); if (ph && ph.getBoundingClientRect().height < 260) out.push(`slide ${i + 1} : photo écrasée (${Math.round(ph.getBoundingClientRect().height)} px), raccourcir le texte`);
  const tel = sl.querySelector('.tel'); if (tel && tel.getBoundingClientRect().height < 330) out.push(`slide ${i + 1} : téléphone écrasé, raccourcir le texte`);
  sl.querySelectorAll('h1,h2,.gros,.bloc').forEach(h => { if (h.scrollWidth > h.clientWidth + 2) out.push(`slide ${i + 1} : titre trop large`); });
  return out;
}));
const exp = join(dossier, 'export'); mkdirSync(exp, { recursive: true });
for (let i = 1; i <= n; i++) await page.locator(`#s${i}`).screenshot({ path: join(exp, `slide-${String(i).padStart(2, '0')}.png`) });
const cols = Math.min(5, n), lig = Math.ceil(n / cols), w = 324, h = 405, g = 20;
await page.setViewportSize({ width: cols * w + (cols + 1) * g, height: lig * h + (lig + 1) * g });
await page.setContent(`<body style="margin:0;background:#1a1a1a;padding:${g}px;display:grid;grid-template-columns:repeat(${cols},${w}px);gap:${g}px">${Array.from({ length: n }, (_, i) => `<img src="file://${join(exp, `slide-${String(i + 1).padStart(2, '0')}.png`)}" style="width:${w}px;height:${h}px">`).join('')}</body>`);
await page.waitForTimeout(400);
await page.screenshot({ path: join(exp, 'planche.png') });
await nav.close();
console.log(`✔ ${n} slides → ${exp}`);
console.log(alertes.length ? '⚠ ' + alertes.join('\n⚠ ') : '✔ Aucun débordement');
