#!/usr/bin/env node
// Rendu « éditorial sombre » des carrousels O&C, inspiré de la mise en page d'Aktionnaire :
// fonds noirs, photos qui se fondent dans le noir, texte blanc avec mots-clés en gras,
// gros chiffres et citations en italique serif, intertitres (« Dans les faits », « Bref. »),
// mot-marque ORDER & CHAOS en bas au centre.
// Usage : node carrousels/outils/rendu-sombre.mjs carrousels/projets/<dossier>
// Types : couverture (titre, sous_titre = « On t'explique → », etiquette, image)
//         texte (intertitre, texte, image, fond:"blanc")
//         citation (texte au-dessus, citation, source, image plein cadre)
//         cta (titre, texte, fond : blanc par défaut) : téléphone avec la vraie newsletter
// data.fond_defaut:"blanc" → les slides texte sont blanches sauf fond:"noir"
// Texte : **gras**, ==jaune==, lignes vides = paragraphes, "→ " = puce.
// image : { src, description, source, annotation, position } ; sans src → encart « PHOTO À AJOUTER ».
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);

const dossier = resolve(process.argv[2] || '.');
const data = JSON.parse(readFileSync(join(dossier, 'carrousel.json'), 'utf8'));
const n = data.slides.length;
const BANNIERE = (() => { const f = new URL('../marque/banniere-metro.png', import.meta.url).pathname; return existsSync(f) ? f : null; })();
// écran du téléphone : bannière de la newsletter, titre d'article lisible, puis lignes de texte illisibles
const ligne = w => `<div class="l" style="width:${w}%"></div>`;
const puce = ws => `<div class="pu"><i></i><div>${ws.map(ligne).join('')}</div></div>`;
const ecran = une => {
  // une : un titre ou une liste de titres d'articles ("1/ …", "2/ …"), chacun suivi de lignes illisibles
  const titres = Array.isArray(une) ? une : [une || '1/ Le business le plus scandaleux d\'Internet'];
  const blocs = [[[100, 96, 100, 62], [100, 92, 70]], [[98, 100, 88, 45], [100, 80]]];
  return `${BANNIERE ? `<img class="ban" src="file://${BANNIERE}" alt="">` : ''}` + titres.map((t, i) => `<div class="nl-t">${esc(t)}</div>${(titres.length > 1 ? blocs[i % 2] : [...blocs[0], ...blocs[1]]).map(puce).join('')}`).join('');
};

const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const insec = s => s.replace(/ &amp; /g, '&nbsp;&amp;&nbsp;').replace(/≈ /g, '≈&nbsp;').replace(/ ≈/g, '&nbsp;≈').replace(/ (?=[$%€»:?!…])/g, '&nbsp;').replace(/« /g, '«&nbsp;').replace(/(\d) (\d{3})/g, '$1&nbsp;$2');
const inline = s => insec(esc(s)).replace(/==(.+?)==/g, '<em class="j">$1</em>').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
const paras = s => s ? String(s).split(/\n\s*\n/).map(p => {
  const t = p.trim();
  return t.startsWith('→') ? `<p class="puce">${inline(t.replace(/^→\s*/, ''))}</p>` : `<p>${inline(t)}</p>`;
}).join('') : '';

const fichierMarque = f => { const p = new URL('../marque/' + f, import.meta.url).pathname; return existsSync(p) ? 'file://' + p : null; };
const LOGO_B = fichierMarque('logo-blanc-plein.png'), LOGO_N = fichierMarque('logo-noir.png');
// logo Order & Chaos (fichiers de carrousels/marque) : blanc sur photo ou fond noir, noir sur fond blanc
const MARQUE = LOGO_B ? `<img class="marque" src="${LOGO_B}" alt="Order &amp; Chaos">` : `<div class="marque">ORDER &amp; CHAOS</div>`;
function photo(img, cls = '') {
  if (!img) return '';
  const src = img.src && existsSync(join(dossier, img.src)) ? img.src : null;
  const ann = img.annotation ? `<div class="annot">${esc(img.annotation)} ↓</div>` : '';
  const cred = img.credit ? `<div class="credit">${esc(img.credit)}</div>` : '';
  if (src) return `<div class="photo ${cls}"><img src="${esc(src)}" style="${img.position ? `object-position:${img.position}` : ''}" alt="">${ann}${cred}</div>`;
  return `<div class="photo vide ${cls}">${ann}<div class="encart"><span class="tag">📷 PHOTO À AJOUTER</span><b>${esc(img.description)}</b>${img.source ? `<em>Où la trouver : ${esc(img.source)}</em>` : ''}</div></div>`;
}

function slide(s) {
  switch (s.type) {
    case 'couverture':
      return `<section class="slide couverture">${photo(s.image, 'plein')}<div class="voile"></div>${LOGO_B ? `<img class="logo-couv" src="${LOGO_B}" alt="Order &amp; Chaos">` : `<div class="carre">O<i>&amp;</i>C</div>`}
        <div class="bas">${s.etiquette ? `<div class="etiquette">${esc(s.etiquette)}</div>` : ''}<h1>${inline(s.titre)}</h1>${s.sous_titre ? `<div class="sous">${inline(s.sous_titre).replace(/([→↓])/g, '<span class="fl">$1</span>')}</div>` : ''}</div></section>`;
    case 'texte': {
      const blanc = (s.fond || data.fond_defaut || 'noir') === 'blanc';
      return `<section class="slide texte${blanc ? ' blanc' : ''}"><div class="txt">${s.intertitre ? `<h2>${inline(s.intertitre)}</h2>` : ''}${paras(s.texte)}</div>
        ${photo(s.image, blanc ? 'net' : 'fondu')}${MARQUE}</section>`;
    }
    case 'citation':
      return `<section class="slide citation">${photo(s.image, 'plein')}<div class="voile"></div>
        <div class="cit">${s.texte ? `<div class="txt">${paras(s.texte)}</div>` : ''}<blockquote>${inline(s.citation)}</blockquote>${s.source ? `<div class="src">${inline(s.source)}</div>` : ''}</div>${MARQUE}</section>`;
    case 'cta':
      // Dernière slide : titre, texte, bouton d'action, téléphone entier en bas, pas de logo
      return `<section class="slide cta">${s.etiquette ? `<div class="eti">${inline(s.etiquette)}</div>` : ''}${s.titre ? `<h2>${inline(s.titre)}</h2>` : ''}<div class="txt">${paras(s.texte)}</div>
        ${s.bouton ? `<div class="bt"><span>${inline(s.bouton)}</span>${s.sous_bouton ? `<small>${inline(s.sous_bouton)}</small>` : ''}</div>` : ''}
        <div class="tel"><div class="encoche"></div><div class="ecran">${ecran(s.une)}</div></div></section>`;
  }
  throw new Error('type inconnu : ' + s.type);
}

const css = `
*{margin:0;padding:0;box-sizing:border-box}
body{background:#1a1a1a;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;background:#000;color:#fff;margin-bottom:40px}
b{font-weight:800}
em.j{font-style:normal;color:#FED730;font-weight:800}
.txt p{font-size:36px;line-height:1.42;font-weight:400;margin-bottom:30px}
.txt p:last-child{margin-bottom:0}
.txt p.puce{padding-left:40px;position:relative}
.txt p.puce::before{content:'•';position:absolute;left:6px;font-weight:800}
.txt h2{font-size:48px;font-weight:800;line-height:1.15;margin-bottom:28px}
.marque{position:absolute;left:0;right:0;bottom:44px;text-align:center;font-size:20px;letter-spacing:.32em;font-weight:500;color:#fff;z-index:6;text-shadow:0 1px 8px rgba(0,0,0,.6)}
img.marque{left:50%;right:auto;transform:translateX(-50%);height:54px;filter:drop-shadow(0 1px 6px rgba(0,0,0,.55))}
.logo-couv{position:absolute;top:52px;right:56px;z-index:3;height:84px;filter:drop-shadow(0 1px 8px rgba(0,0,0,.5))}
.logo-cta{display:block;height:70px;margin:0 auto 40px}
.credit{position:absolute;left:24px;bottom:14px;z-index:5;font-size:15px;color:rgba(255,255,255,.75);text-shadow:0 1px 4px rgba(0,0,0,.8);max-width:520px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.plein .credit{bottom:auto;top:18px;left:24px}
/* photos */
.photo{position:absolute;left:0;right:0;bottom:0;overflow:hidden;background:#111}
.photo img{width:100%;height:100%;object-fit:cover}
.photo.plein{top:0}
.photo.fondu{height:58%;-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 28%);mask-image:linear-gradient(to bottom,transparent 0,#000 28%)}
.photo.net{height:52%}
.vide{background:repeating-linear-gradient(135deg,#1d1d1f 0 26px,#18181a 26px 52px);display:grid;place-items:center}
.encart{max-width:760px;text-align:center;display:flex;flex-direction:column;gap:14px;align-items:center;border:3px dashed #777;border-radius:16px;padding:30px 40px;color:#ddd;background:rgba(0,0,0,.4)}
.encart .tag{font-family:'JetBrains Mono',monospace;font-size:22px;letter-spacing:.08em;color:#FED730}
.encart b{font-size:32px;line-height:1.3}
.encart em{font-size:22px;color:#999}
.blanc .vide{background:repeating-linear-gradient(135deg,#ECECEE 0 26px,#E4E4E7 26px 52px)}
.blanc .encart{color:#222;border-color:#999;background:rgba(255,255,255,.8)}
.blanc .encart em{color:#666}
.blanc .encart .tag{color:#111}
.blanc .annot{color:#111;text-shadow:none}
.blanc .marque:not(img){color:#111;text-shadow:none}
.plein .encart{margin-top:-260px}
.annot{position:absolute;right:120px;top:22%;z-index:4;font-family:Caladea,serif;font-style:italic;font-size:30px;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.8)}
/* couverture */
.voile{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 35%,rgba(0,0,0,.7) 64%,rgba(0,0,0,.92) 100%);z-index:2}
.carre{position:absolute;top:56px;right:56px;z-index:3;width:92px;height:92px;border:3px solid #fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:28px;letter-spacing:.02em}
.carre i{font-style:normal;color:#FED730}
.couverture .bas{position:absolute;left:80px;right:80px;bottom:110px;z-index:3}
.couverture h1{font-size:74px;line-height:1.14;font-weight:800;letter-spacing:-.01em}
.couverture .sous{margin-top:40px;text-align:right;font-family:Caladea,serif;font-style:italic;font-size:40px}
.fl{font-family:Inter,sans-serif;font-style:normal}
.etiquette{display:inline-block;background:#FED730;color:#000;font-weight:800;font-size:28px;letter-spacing:.12em;padding:8px 16px;margin-bottom:28px}
/* texte */
.texte .txt{position:relative;z-index:3;padding:96px 90px 0}
.texte.blanc .txt{background:#fff;color:#111;padding:90px 90px 70px;min-height:48%}
.texte.blanc{display:flex;flex-direction:column}
.texte.blanc .photo.net{position:relative;flex:1;height:auto}
/* citation */
.citation .cit .txt{margin-bottom:34px}
.citation .cit .txt p{font-size:34px}
.citation .cit{position:absolute;left:90px;right:90px;bottom:150px;z-index:3}
.citation blockquote{font-family:Caladea,serif;font-style:italic;font-weight:700;font-size:96px;line-height:1.05}
.citation .src{margin-top:24px;font-family:Caladea,serif;font-style:italic;font-size:28px;color:#ccc}
.citation .voile{background:linear-gradient(180deg,rgba(0,0,0,0) 25%,rgba(0,0,0,.75) 55%,rgba(0,0,0,.95) 100%)}
/* cta */
.cta{background:#fff;color:#111;text-align:center}
.cta .eti{display:inline-block;margin:84px auto 0;font-size:24px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;background:#111;color:#FED730;padding:10px 20px;border-radius:40px}
.cta h2{font-size:66px;line-height:1.12;font-weight:900;letter-spacing:-.02em;padding:90px 90px 0}
.cta h2 em.j{color:#111;background:linear-gradient(transparent 60%,#FED730 60%,#FED730 94%,transparent 94%);font-style:normal}
.cta .txt{padding:30px 110px 0}
.cta .txt p{font-size:36px;line-height:1.45;color:#333;margin-bottom:26px}
.cta .txt b{color:#111;font-weight:800}
.cta .bt{margin-top:36px;display:flex;flex-direction:column;align-items:center;gap:12px}
.cta .bt span{background:#FED730;color:#111;font-size:36px;font-weight:800;padding:20px 42px;border-radius:60px;box-shadow:0 10px 0 #111}
.cta .bt small{font-size:24px;color:#777}
.tel{position:absolute;left:50%;transform:translateX(-50%);bottom:-30px;width:370px;height:740px;border-radius:52px;background:#111;padding:13px;box-shadow:0 28px 60px rgba(0,0,0,.22)}
.encoche{position:absolute;top:22px;left:50%;transform:translateX(-50%);width:96px;height:24px;border-radius:14px;background:#111;z-index:2}
.ecran{width:100%;height:100%;border-radius:44px;background:#fff;overflow:hidden}
.ecran{padding:46px 22px 0}
.ecran .ban{width:100%;display:block}
.nl-t{font-family:'Instrument Sans',Inter,sans-serif;font-weight:700;font-size:23px;line-height:1.3;color:#030712;margin:22px 0 14px}
.pu{display:flex;gap:10px;margin-bottom:14px}
.pu i{flex:none;width:6px;height:6px;border-radius:50%;background:#030712;margin-top:5px}
.pu div{flex:1}
.l{height:10px;background:#D9D9DE;border-radius:5px;margin-bottom:8px}
`;
const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>${esc(data.titre)}</title><style>${css}</style></head><body>${data.slides.map((s, i) => slide(s).replace('<section ', `<section id="s${i + 1}" `)).join('\n')}</body></html>`;
writeFileSync(join(dossier, 'apercu.html'), html);

const { chromium } = require('playwright');
const nav = await chromium.launch();
const page = await nav.newPage({ viewport: { width: 1080, height: 1350 } });
await page.goto('file://' + join(dossier, 'apercu.html'));
await page.evaluate(() => document.fonts.ready);
const alertes = await page.evaluate(() => [...document.querySelectorAll('.slide')].flatMap((sl, i) => {
  const out = []; const r = sl.getBoundingClientRect();
  const t = sl.querySelector('.texte .txt'), ph = sl.querySelector('.texte .photo');
  if (t && ph && t.getBoundingClientRect().bottom > ph.getBoundingClientRect().top + ph.getBoundingClientRect().height * 0.3) out.push(`slide ${i + 1} : texte trop long, il mange la photo`);
  const tel = sl.querySelector('.tel'), ct = sl.querySelector('.cta .bt') || sl.querySelector('.cta .txt');
  if (tel && ct && ct.getBoundingClientRect().bottom > tel.getBoundingClientRect().top - 20) out.push(`slide ${i + 1} : texte qui touche le téléphone`);
    sl.querySelectorAll('.bas,.cit').forEach(e => { if (e.getBoundingClientRect().top < r.top + 160) out.push(`slide ${i + 1} : titre trop long`); });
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
