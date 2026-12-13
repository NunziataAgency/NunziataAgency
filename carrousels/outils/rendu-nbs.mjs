#!/usr/bin/env node
// Rendu "format NBS" des carrousels Order & Chaos.
// Usage : node carrousels/outils/rendu-nbs.mjs carrousels/projets/<dossier>
// Lit <dossier>/carrousel.json ; écrit <dossier>/apercu.html, <dossier>/export/slide-XX.png et planche.png
// Types de slides : couverture, texte_image, texte (centré), classement, cta.
// Options : couverture.etiquette (bandeau jaune au-dessus du titre, ex. « BREAKING »),
//   rubrique (intertitre au-dessus du texte : « DANS LES FAITS », « POURQUOI ? »),
//   fond:"sombre" (texte_image sur fond noir), bandeau (titre fixe en haut d'une slide de classement),
//   data.compteur:true (affiche « 3/9 » en haut à droite).
// Texte : **gras**, ==surligné jaune==, lignes vides = paragraphes, "→ " en début de ligne = puce flèche.
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);

const dossier = resolve(process.argv[2] || '.');
const data = JSON.parse(readFileSync(join(dossier, 'carrousel.json'), 'utf8'));

const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const insec = s => s.replace(/ (?=[$%€»:?!…])/g, '&nbsp;').replace(/« /g, '«&nbsp;').replace(/(\d) (\d{3})/g, '$1&nbsp;$2').replace(/ (M\$|Md\$|M€|Md€)/g, '&nbsp;$1');
const inline = s => insec(esc(s)).replace(/==(.+?)==/g, '<mark>$1</mark>').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
const paras = s => String(s ?? '').split(/\n\s*\n/).map(p => {
  const t = p.trim();
  if (t === '---') return '<hr>';
  return t.startsWith('→') ? `<p class="puce">${inline(t)}</p>` : `<p>${inline(t)}</p>`;
}).join('');

// capture de la vraie newsletter (bannière métro) affichée dans le téléphone de la dernière slide
const ECRAN = (() => { const f = new URL('../marque/newsletter-mobile.png', import.meta.url).pathname; return existsSync(f) ? f : null; })();
const LOGO = `<div class="logo">ORDER <i>&amp;</i> CHAOS</div>`;
const BADGE = `<div class="badge">O<i>&amp;</i>C</div>`;

function visuel(img, sombre) {
  if (!img) return '';
  const src = img.src && existsSync(join(dossier, img.src)) ? img.src : null;
  const leg = img.legende ? `<div class="legende">${esc(img.legende)}</div>` : '';
  const cls = img.format === 'encadre' ? ' encadre' : '';
  if (src) return `<div class="visuel${cls}" style="${img.position ? `--pos:${img.position}` : ''}"><img src="${esc(src)}" alt="">${leg}</div>`;
  return `<div class="visuel${cls} vide${sombre ? ' sombre' : ''}"><div class="encart"><span class="tag">📷 PHOTO À AJOUTER</span><b>${esc(img.description)}</b>${img.source ? `<em>Où la trouver : ${esc(img.source)}</em>` : ''}</div>${leg}</div>`;
}

const RUB = s => s.rubrique ? `<div class="rubrique">${inline(s.rubrique)}</div>` : '';
const CPT = (i, n) => data.compteur && i > 0 ? `<div class="compteur">${i + 1}/${n}</div>` : '';
function slide(s, i, n) {
  switch (s.type) {
    case 'couverture': return `<section class="slide couverture">${visuel(s.image, true)}<div class="voile"></div>${LOGO}
      <div class="bas">${s.etiquette ? `<div class="etiquette">${inline(s.etiquette)}</div>` : ''}<h1>${inline(s.titre)}</h1>${s.sous_titre ? `<div class="sous">${inline(s.sous_titre)}<span class="rond">➜</span></div>` : ''}</div></section>`;
    case 'texte_image': return `<section class="slide texte-image${s.fond === 'sombre' ? ' sombre' : ''}">${CPT(i, n)}<div class="txt">${RUB(s)}${paras(s.texte)}</div>${visuel(s.image, s.fond === 'sombre')}${BADGE}</section>`;
    case 'classement': return `<section class="slide classement">${CPT(i, n)}${s.bandeau ? `<div class="bandeau">${inline(s.bandeau)}</div>` : ''}
      <div class="tete"><span class="rang">${esc(s.rang)}</span><span class="nom">${inline(s.nom)}</span></div>
      <div class="gros">${inline(s.chiffre)}</div><div class="txt">${paras(s.texte)}</div>${visuel(s.image)}${BADGE}</section>`;
    case 'texte': return `<section class="slide texte-seul">${CPT(i, n)}<div class="txt">${RUB(s)}${paras(s.texte)}</div>${s.signature ? `<div class="fin"><hr><p class="merci">${inline(s.signature)}</p>${LOGO}</div>` : ''}</section>`;
    case 'cta': return `<section class="slide cta"><h2>${inline(s.titre)}</h2><div class="txt">${paras(s.texte)}</div>
      <div class="tel"><div class="ecran">${ECRAN ? `<img src="file://${ECRAN}" alt="">` : `<div class="nl-tete">Order &amp; Chaos</div><div class="nl-t">${esc(s.une || 'Le rapport stratégique de la semaine')}</div>${'<div class="l"></div>'.repeat(4)}`}</div></div>${BADGE}</section>`;
  }
  throw new Error('type inconnu : ' + s.type);
}

const css = `
*{margin:0;padding:0;box-sizing:border-box}
body{background:#1a1a1a;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;background:#F6F6F7;color:#141414;display:flex;flex-direction:column;margin-bottom:40px}
mark{background:linear-gradient(transparent 8%,#FED730 8%,#FED730 92%,transparent 92%);color:#0A0A0A;font-weight:700;padding:0 4px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
b{font-weight:700}
.logo{display:inline-block;background:#0A0A0A;color:#fff;font-family:Anton,Impact,sans-serif;font-size:34px;letter-spacing:.03em;padding:10px 16px 8px;border:3px solid #fff;outline:3px solid #0A0A0A;line-height:1}
.logo i,.badge i{font-style:normal;color:#FED730}
.badge{position:absolute;right:40px;bottom:40px;min-width:96px;height:86px;padding:0 12px;white-space:nowrap;background:#0A0A0A;color:#fff;font-family:Anton,Impact,sans-serif;font-size:32px;display:flex;align-items:center;justify-content:center;border-radius:12px;border:3px solid #fff;z-index:5}
.visuel{position:relative;flex:1;min-height:420px;overflow:hidden}
.visuel img{width:100%;height:100%;object-fit:cover;object-position:var(--pos,center)}
.legende{position:absolute;left:40px;bottom:40px;max-width:760px;background:rgba(0,0,0,.55);color:#fff;font-style:italic;font-size:24px;padding:6px 12px;border-radius:6px}
.vide{background:repeating-linear-gradient(135deg,#E4E4E8 0 26px,#DCDCE1 26px 52px);display:grid;place-items:center}
.vide.sombre{background:repeating-linear-gradient(135deg,#2a2a2a 0 26px,#232323 26px 52px)}
.encart{max-width:760px;text-align:center;display:flex;flex-direction:column;gap:18px;align-items:center;border:4px dashed #9a9aa3;border-radius:18px;padding:36px 44px;background:rgba(255,255,255,.75)}
.sombre .encart{background:rgba(0,0,0,.35);border-color:#FED730;color:#fff;margin-top:-380px}
.encart .tag{font-family:ui-monospace,monospace;font-size:24px;letter-spacing:.08em;color:#6b6b75}
.sombre .encart .tag{color:#FED730}
.encart b{font-size:36px;line-height:1.3}
.encart em{font-size:24px;color:#6b6b75}
.sombre .encart em{color:#ccc}
/* couverture */
.couverture{background:#111}
.couverture .visuel{position:absolute;inset:0}
.couverture .voile{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 38%,rgba(0,0,0,.75) 66%,rgba(0,0,0,.95) 100%)}
.couverture .logo{position:absolute;top:44px;left:44px;z-index:3}
.couverture .bas{position:absolute;left:72px;right:72px;bottom:80px;color:#fff;z-index:3}
.couverture h1{font-size:80px;line-height:1.14;font-weight:800;letter-spacing:-.015em}
.couverture h1 mark{padding:0 8px}
.couverture .sous{margin-top:34px;font-size:34px;font-weight:500;display:flex;align-items:center;gap:16px}
.rond{width:46px;height:46px;border-radius:50%;background:#fff;color:#0A0A0A;display:grid;place-items:center;font-size:26px;font-weight:800}
/* texte + image */
.txt p{font-size:36px;line-height:1.42;font-weight:500;margin-bottom:30px}
.txt p:last-child{margin-bottom:0}
.txt p.puce{margin-bottom:18px}
.texte-image .txt{padding:90px 90px 0;flex:1;min-height:0}
/* mesuré sur 391 slides NBS : la photo démarre à 51 % de la hauteur et va jusqu'en bas, pleine largeur */
.texte-image .visuel{flex:none;height:662px;min-height:0}
/* visuel encadré (capture, graphique, logo) : ~37 % de la hauteur, avec marges */
.texte-image .visuel.encadre{height:500px;margin:0 90px 120px;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.12);background-color:#fff}
/* texte seul */
.texte-seul{justify-content:center;text-align:center;padding:90px 110px}
.texte-seul .txt p{font-weight:600}
.texte-seul hr,.txt hr{width:150px;border:0;border-top:3px solid #141414;margin:44px auto}
.texte-seul .merci{font-style:italic;font-size:32px;font-weight:500;margin-bottom:30px}
/* options */
.etiquette{display:inline-block;background:#FED730;color:#0A0A0A;font-family:Anton,Impact,sans-serif;font-size:38px;letter-spacing:.04em;padding:8px 18px 6px;margin-bottom:26px;line-height:1}
.rubrique{display:inline-block;background:#0A0A0A;color:#FED730;font-family:Anton,Impact,sans-serif;font-size:30px;letter-spacing:.06em;padding:8px 16px 6px;margin-bottom:30px;line-height:1}
.texte-seul .rubrique{margin-bottom:44px}
.compteur{position:absolute;top:40px;right:44px;font-size:26px;font-weight:700;color:#8a8a93;z-index:5}
.texte-image.sombre{background:#0E0E10;color:#F2F2F2}
.texte-image.sombre .rubrique{background:#FED730;color:#0A0A0A}
/* classement */
.classement .bandeau{background:#0A0A0A;color:#fff;font-size:30px;font-weight:700;text-align:center;padding:26px 90px 24px}
.classement .bandeau mark{color:#0A0A0A}
.classement .tete{display:flex;align-items:baseline;gap:26px;padding:56px 90px 0}
.classement .rang{font-family:Anton,Impact,sans-serif;font-size:120px;line-height:.9;color:#0A0A0A;background:#FED730;padding:10px 20px 4px}
.classement .nom{font-size:58px;font-weight:800;line-height:1.1}
.classement .gros{padding:30px 90px 0;font-size:92px;font-weight:800;letter-spacing:-.02em;line-height:1}
.classement .txt{padding:24px 90px 0;flex:1;min-height:0}
.classement .txt p{font-size:32px}
.classement .visuel{flex:none;height:560px;min-height:0}
/* cta */
.cta{align-items:center;text-align:center;padding:110px 100px 0}
.cta h2{font-size:58px;line-height:1.15;font-weight:800;margin-bottom:44px}
.cta .txt p{font-size:36px}
.tel{margin-top:56px;width:330px;height:640px;border-radius:52px;background:#0A0A0A;padding:16px;box-shadow:0 30px 60px rgba(0,0,0,.25)}
.ecran{width:100%;height:100%;border-radius:40px;background:#fff;text-align:left;overflow:hidden}
.ecran img{width:100%;display:block;padding-top:34px}
.nl-tete{font-family:Anton,Impact,sans-serif;font-size:30px;text-align:center;border-bottom:3px solid #FED730;padding-bottom:10px}
.nl-date{font-size:15px;color:#888;text-align:center;margin:10px 0 22px}
.nl-t{font-size:21px;font-weight:800;line-height:1.25;margin-bottom:16px}
.nl-s{font-size:14px;font-weight:800;color:#0A0A0A;background:#FED730;display:inline-block;padding:2px 6px;margin:18px 0 12px}
.l{height:11px;background:#E6E6EA;border-radius:6px;margin-bottom:10px}.l.c{width:60%}
`;
const fontFace = existsSync(resolve(dossier, '../../moteur/polices/Anton-Regular.woff2')) ? `@font-face{font-family:Anton;src:url("file://${resolve(dossier, '../../moteur/polices/Anton-Regular.woff2')}")}` : '';
const n = data.slides.length;
const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>${esc(data.titre)}</title><style>${fontFace}${css}</style></head><body>${data.slides.map((s, i) => slide(s, i, n).replace('<section ', `<section id="s${i + 1}" `)).join('\n')}</body></html>`;
writeFileSync(join(dossier, 'apercu.html'), html);

const { chromium } = require('playwright');
const nav = await chromium.launch();
const page = await nav.newPage({ viewport: { width: 1080, height: 1350 } });
await page.goto('file://' + join(dossier, 'apercu.html'));
await page.evaluate(() => document.fonts.ready);
const alertes = await page.evaluate(() => [...document.querySelectorAll('.slide')].flatMap((sl, i) => {
  const out = []; const r = sl.getBoundingClientRect();
  const t = sl.querySelector('.texte-image .txt, .classement .txt'); if (t && t.scrollHeight > t.clientHeight + 2) out.push(`slide ${i + 1} : texte trop long pour la moitié haute`);
  sl.querySelectorAll('.txt,.bas,.tel').forEach(e => { if (e.getBoundingClientRect().bottom > r.bottom - 10) out.push(`slide ${i + 1} : déborde en bas`); });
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
