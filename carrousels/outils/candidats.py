#!/usr/bin/env python3
"""Cherche des photos libres de droits (Wikimedia Commons) pour chaque slide d'un carrousel.

Usage : python3 candidats.py <carrousel.json> <dossier_sortie> [nb_par_slide=12]

Pour chaque slide qui a une image, on lance la recherche « image.recherche »
(plusieurs requêtes possibles, séparées par « | »), on garde les JPEG/PNG d'au
moins 1000 px de large, on télécharge la vignette 1280 px proposée par l'API et
on écrit <dossier>/<uid>-NN.jpg + <dossier>/candidats.json :
  { "<uid>": [ {"f": "<uid>-01.jpg", "credit": "...", "licence": "CC BY-SA 4.0", "page": "https://..."} ] }
Rythme volontairement lent (pause entre requêtes, attente sur 429) pour respecter Commons.
"""
import json, re, subprocess, sys, time, html, urllib.parse
from pathlib import Path
from io import BytesIO
from PIL import Image

API = 'https://commons.wikimedia.org/w/api.php'
PAUSE = 1.5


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
         'gsrnamespace': '6', 'gsrlimit': '40', 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata',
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
        trouves, vus = [], set()
        for q in reqs:
            for c in chercher(q, n):
                if c['url'] not in vus:
                    vus.add(c['url']); trouves.append(c)
        trouves = trouves[:n]
        liste = []
        for i, c in enumerate(trouves, 1):
            b = curl(c['url'], binaire=True)
            time.sleep(PAUSE)
            if not b:
                continue
            try:
                im = Image.open(BytesIO(b)).convert('RGB')
            except Exception:
                continue
            im.thumbnail((1280, 1280))
            nom = f'{uid}-{i:02d}.jpg'
            im.save(dest / nom, quality=84)
            credit = 'Photo : ' + (c['auteur'] or 'Wikimedia Commons') + (f" · {c['licence']}" if c['licence'] else '')
            liste.append({'f': nom, 'credit': credit, 'licence': c['licence'], 'page': c['page']})
        manif[uid] = liste
        manif_f.write_text(json.dumps(manif, ensure_ascii=False, indent=1))
        print(f'{uid} : {len(liste)} photos ({" | ".join(reqs)})', flush=True)


if __name__ == '__main__':
    main()
