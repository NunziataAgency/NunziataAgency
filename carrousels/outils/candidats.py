#!/usr/bin/env python3
"""Cherche des photos libres de droits (Pixabay si PIXABAY_KEY est défini, puis Wikimedia Commons) pour chaque slide d'un carrousel.

Usage : python3 candidats.py <carrousel.json> <dossier_sortie> [nb_par_slide=12]

Pour chaque slide qui a une image, on lance la recherche « image.recherche »
(plusieurs requêtes possibles, séparées par « | », alternées pour varier les sujets), on garde les JPEG/PNG d'au
moins 1000 px de large, on télécharge la vignette 1280 px proposée par l'API et
on écrit <dossier>/<uid>-NN.jpg + <dossier>/candidats.json :
  { "<uid>": [ {"f": "<uid>-01.jpg", "credit": "...", "licence": "CC BY-SA 4.0", "page": "https://..."} ] }
Rythme volontairement lent (pause entre requêtes, attente sur 429) pour respecter Commons.
"""
import json, os, re, subprocess, sys, time, html, hashlib, shutil, urllib.parse
from pathlib import Path
from io import BytesIO
from PIL import Image

API = 'https://commons.wikimedia.org/w/api.php'
PAUSE = 2.5


def curl(url, binaire=False):
    for essai in range(4):
        r = subprocess.run(['curl', '-s', '-L', '--max-time', '40', '-w', '\n%{http_code}', url], capture_output=True)
        corps, code = r.stdout.rsplit(b'\n', 1)
        if code == b'200':
            return corps if binaire else corps.decode('utf-8', 'replace')
        if code == b'429':
            time.sleep(20 * (essai + 1))
            continue
        return None
    return None


def propre(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s or '')).strip()
    return re.sub(r'\s+', ' ', s)[:80]


def chercher(q, n):
    p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': 'filetype:bitmap ' + q,
         'gsrnamespace': '6', 'gsrlimit': '20', 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata',
         'iiurlwidth': '1280', 'iiextmetadatafilter': 'Artist|LicenseShortName'}
    txt = curl(API + '?' + urllib.parse.urlencode(p))
    time.sleep(PAUSE)
    if not txt:
        return []
    pages = sorted(json.loads(txt).get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 99))
    out = []
    for pg in pages:
        ii = (pg.get('imageinfo') or [{}])[0]
        if ii.get('mime') not in ('image/jpeg', 'image/png') or ii.get('width', 0) < 1000 or not ii.get('thumburl'):
            continue
        md = ii.get('extmetadata', {})
        out.append({'url': ii['thumburl'], 'page': ii.get('descriptionurl', ''),
                    'auteur': propre(md.get('Artist', {}).get('value')), 'licence': propre(md.get('LicenseShortName', {}).get('value'))})
        if len(out) >= n:
            break
    return out


UNSPLASH_KEY = os.environ.get('UNSPLASH_KEY', '').strip()


def chercher_unsplash(q, n, orientation=None):
    """Unsplash (photos HD gratuites, usage commercial OK). Clé « Access Key » dans UNSPLASH_KEY."""
    if not UNSPLASH_KEY:
        return []
    p = {'query': q[:100], 'per_page': '30', 'content_filter': 'high', 'client_id': UNSPLASH_KEY}
    if orientation in ('portrait', 'landscape'):
        p['orientation'] = orientation
    txt = curl('https://api.unsplash.com/search/photos?' + urllib.parse.urlencode(p))
    if not txt:
        return []
    out = []
    for r in json.loads(txt).get('results', []):
        if r.get('width', 0) < 1600 or not r.get('urls', {}).get('raw'):
            continue
        if re.search(r'\b(ai|3d)[- ]?(generated|render)|\brender\b', ' '.join(t.get('title', '') for t in r.get('tags', [])) + ' ' + (r.get('alt_description') or ''), re.I):
            continue
        u = r['urls']['raw'] + '&w=2160&q=85&fm=jpg&fit=max'
        nom = propre((r.get('user') or {}).get('name', ''))
        out.append({'url': u, 'page': (r.get('links') or {}).get('html', ''), 'auteur': nom + ' / Unsplash', 'licence': 'Licence Unsplash',
                    'dl': (r.get('links') or {}).get('download_location', '')})
    return out[:n]


PIXABAY_KEY = os.environ.get('PIXABAY_KEY', '').strip()


def chercher_pixabay(q, n, orientation='all'):
    """Banque Pixabay (licence libre, usage commercial OK, sans attribution). Clé gratuite dans PIXABAY_KEY."""
    if not PIXABAY_KEY:
        return []
    p = {'key': PIXABAY_KEY, 'q': q[:100], 'image_type': 'photo', 'per_page': '40', 'safesearch': 'true', 'orientation': orientation}
    txt = curl('https://pixabay.com/api/?' + urllib.parse.urlencode(p))
    if not txt:
        return []
    out = []
    for hit in json.loads(txt).get('hits', []):
        if hit.get('imageWidth', 0) < 1000 or not hit.get('largeImageURL'):
            continue
        if re.search(r'\bai[- ]generated\b|\bgenerated\b|\bai art\b|\bdigital art\b|\brender', hit.get('tags', ''), re.I):
            continue  # pas d'images générées par IA
        out.append({'url': hit['largeImageURL'], 'page': hit.get('pageURL', ''), 'auteur': propre(hit.get('user', '')) + ' / Pixabay', 'licence': 'Licence Pixabay'})
    return out[:n]


def main():
    src, dest = Path(sys.argv[1]), Path(sys.argv[2])
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    data = json.loads(src.read_text())
    dest.mkdir(parents=True, exist_ok=True)
    manif_f = dest / 'candidats.json'
    manif = json.loads(manif_f.read_text()) if manif_f.exists() else {}
    for s in data['slides']:
        img, uid = s.get('image'), s.get('uid')
        if not img or not uid:
            continue
        reqs = [x.strip() for x in (img.get('recherche') or img.get('description') or '').split('|') if x.strip()]
        # on alterne les requêtes pour varier les sujets (q1, q2, q3, q1, q2…)
        # Pixabay d'abord (rapide, beau), Wikimedia Commons en complément (personnes, lieux, archives)
        orient = 'vertical' if s.get('type') in ('couverture', 'citation') else 'horizontal'  # photo plein cadre = verticale, sinon nette
        if UNSPLASH_KEY:
            par_q = [chercher_unsplash(q, n, 'portrait' if orient == 'vertical' else 'landscape') for q in reqs]
        else:
            par_q = [chercher_pixabay(q, n, orient) for q in reqs]
        if sum(len(r) for r in par_q) < n:  # pas assez sur Pixabay (personnes, lieux précis) : complément Commons
            par_q = [a + chercher(q, n) for a, q in zip(par_q, reqs)]
        trouves, vus = [], set()
        for rang in range(n):
            for q, res in zip(reqs, par_q):
                if rang < len(res) and res[rang]['url'] not in vus:
                    vus.add(res[rang]['url']); trouves.append(dict(res[rang], q=q))
        trouves = trouves[:n]
        cache = dest.parent / '_cache'; cache.mkdir(exist_ok=True)
        liste = []
        for c in trouves:
            credit = 'Photo : ' + (c['auteur'] or 'Wikimedia Commons') + (f" · {c['licence']}" if c['licence'] else '')
            cle = hashlib.sha1(c['url'].encode()).hexdigest()
            cf = cache / (cle + '.jpg')
            nom = f'{uid}-{cle[:10]}-{len(liste) + 1:02d}.jpg'  # nom unique : une photo déjà choisie ne change jamais
            if not cf.exists():
                b = curl(c['url'], binaire=True)
                time.sleep(PAUSE if 'wikimedia' in c['url'] else 0.3)
                if not b:
                    continue
                try:
                    im = Image.open(BytesIO(b)).convert('RGB')
                except Exception:
                    continue
                im.thumbnail((2160, 2160) if 'unsplash' in c['url'] else (1280, 1280))
                im.save(cf, quality=86)
            shutil.copyfile(cf, dest / nom)
            liste.append({'f': nom, 'credit': credit, 'licence': c['licence'], 'page': c['page'], 'q': c['q']})
        deja = {x['f'] for x in liste}
        manif[uid] = (liste + [o for o in manif.get(uid, []) if o.get('f') not in deja])[:30]  # on garde les anciennes propositions à la suite
        manif_f.write_text(json.dumps(manif, ensure_ascii=False, indent=1))
        print(f'{uid} : {len(liste)} photos ({" | ".join(reqs)})', flush=True)


if __name__ == '__main__':
    main()
