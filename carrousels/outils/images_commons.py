#!/usr/bin/env python3
"""Trouve et télécharge les photos d'un carrousel sur Wikimedia Commons (photos libres de droits).

Usage :
  python3 carrousels/outils/images_commons.py carrousels/projets/<dossier>            # toutes les slides sans photo
  python3 carrousels/outils/images_commons.py carrousels/projets/<dossier> --slide 3 --choix 2   # autre résultat pour la slide 3
  python3 carrousels/outils/images_commons.py carrousels/projets/<dossier> --refaire  # recherche à nouveau partout

Chaque image du carrousel.json peut avoir un champ "recherche" (mots-clés en anglais de préférence,
ex. "Elon Musk 2022"). Sans ce champ, la "description" est utilisée.
Le script écrit images/slide-XX.jpg, remplit image.src et image.credit (auteur + licence, à afficher),
et garde les 8 meilleurs candidats dans images/candidats.json pour pouvoir changer de photo.
"""
import argparse, html, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = 'https://commons.wikimedia.org/w/api.php'
UA = 'OCCarrousels/1.0 (carousel layout tool)'
FORMATS_OK = ('image/jpeg', 'image/png', 'image/webp')
MIN_PX = 2000  # haute définition seulement : le grand côté fait au moins 2000 px


def get(url, binaire=False, essais=3):
    # Wikimedia limite le débit : une requête à la fois, une pause entre deux, et on attend si on nous le demande
    for k in range(essais):
        time.sleep(2)
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
            return data if binaire else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == essais - 1:
                raise
            attente = min(int(e.headers.get('Retry-After') or 30), 120)
            print(f'  trop de requêtes, pause de {attente} s', file=sys.stderr)
            time.sleep(attente)


def propre(txt):
    txt = re.sub(r'<[^>]+>', '', txt or '')
    return html.unescape(re.sub(r'\s+', ' ', txt)).strip()


def chercher(requete, largeur=1600, n=20):
    params = {
        'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6,
        'gsrsearch': f'{requete} filetype:bitmap', 'gsrlimit': n,
        'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': largeur,
    }
    d = get(API + '?' + urllib.parse.urlencode(params))
    pages = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
    out = []
    for p in pages:
        ii = (p.get('imageinfo') or [{}])[0]
        if ii.get('mime') not in FORMATS_OK or max(ii.get('width', 0), ii.get('height', 0)) < MIN_PX or min(ii.get('width', 0), ii.get('height', 0)) < 1000 or ii.get('size', 0) > 25e6:
            continue
        m = ii.get('extmetadata', {})
        licence = propre(m.get('LicenseShortName', {}).get('value'))
        auteur = propre(m.get('Artist', {}).get('value'))[:60] or 'auteur inconnu'
        out.append({
            'titre': p['title'], 'url': ii['url'], 'octets': ii.get('size', 0), 'page': ii.get('descriptionurl'),
            'largeur': ii['width'], 'hauteur': ii['height'], 'licence': licence, 'auteur': auteur,
            'credit': f'Photo : {auteur} / Wikimedia Commons ({licence})' if licence else f'Photo : {auteur} / Wikimedia Commons',
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dossier')
    ap.add_argument('--slide', type=int, help='numéro de slide (1 = couverture)')
    ap.add_argument('--choix', type=int, default=1, help='prendre le n-ième résultat')
    ap.add_argument('--refaire', action='store_true')
    a = ap.parse_args()

    dossier = Path(a.dossier).resolve()
    fjson = dossier / 'carrousel.json'
    data = json.loads(fjson.read_text())
    (dossier / 'images').mkdir(exist_ok=True)
    fcand = dossier / 'images' / 'candidats.json'
    candidats = json.loads(fcand.read_text()) if fcand.exists() else {}

    for i, s in enumerate(data['slides'], 1):
        img = s.get('image')
        if not img or (a.slide and a.slide != i):
            continue
        if img.get('src') and not (a.refaire or a.slide):
            continue
        requete = img.get('recherche') or img.get('description', '')
        try:
            res = chercher(requete)
        except Exception as e:  # réseau, quota…
            print(f'slide {i} : recherche impossible ({e})', file=sys.stderr)
            continue
        candidats[str(i)] = [{k: r[k] for k in ('titre', 'page', 'licence', 'auteur')} for r in res[:8]]
        if len(res) < a.choix:
            print(f'slide {i} : rien trouvé pour « {requete} »')
            continue
        r = res[a.choix - 1]
        nom = f'images/slide-{i:02d}.jpg'
        # fichier original (upload.wikimedia.org), réduit ici à 1600 px de large au plus
        from io import BytesIO
        from PIL import Image
        im = Image.open(BytesIO(get(r['url'], binaire=True))).convert('RGB')
        if im.width > 2160:
            im = im.resize((2160, round(im.height * 2160 / im.width)), Image.LANCZOS)
        im.save(dossier / nom, quality=92)
        img['src'], img['credit'], img['page_source'] = nom, r['credit'], r['page']
        print(f'slide {i} : {r["titre"]}  [{r["licence"]}]')

    fcand.write_text(json.dumps(candidats, ensure_ascii=False, indent=2))
    fjson.write_text(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
