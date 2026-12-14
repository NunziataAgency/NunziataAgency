#!/usr/bin/env python3
"""Cherche des photos libres de droits pour chaque slide d'un carrousel.

Sources : Unsplash (UNSPLASH_KEY), Pexels (PEXELS_KEY), Pixabay (PIXABAY_KEY), Openverse (Flickr CC + Wikimedia, sans clé),
Wikidata (portrait officiel), Wikimedia Commons, NASA. Dans « recherche » : « @Nom » = personne/marque citée, « nasa: … » = archives NASA.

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


def curl(url, binaire=False, essais=4):
    for essai in range(essais):
        r = subprocess.run(['curl', '-s', '-L', '--max-time', '40', '-w', '\n%{http_code}', url], capture_output=True)
        corps, code = r.stdout.rsplit(b'\n', 1)
        if code == b'200':
            return corps if binaire else corps.decode('utf-8', 'replace')
        if os.environ.get('DEBUG'):
            print(f'  [{code.decode()}] {url[:90]}', file=sys.stderr, flush=True)
        if code == b'429' and essai + 1 < essais:
            time.sleep(8 * (essai + 1))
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
        out.append({'url': ii['url'] if ii.get('width', 0) <= 4000 else ii['thumburl'], 'page': ii.get('descriptionurl', ''),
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


def lic_cc(code, version):
    code = (code or '').lower()
    if code in ('cc0', 'pdm'):
        return 'CC0' if code == 'cc0' else 'Domaine public'
    return f"CC {code.upper()} {version or ''}".strip()


def vignette_commons(url, largeur, cible=1280):
    """Originaux jusqu'à 4000 px (nets) ; au-delà, vignette standard 1280 px (Wikimedia refuse les tailles non standard)."""
    m = re.match(r'(https://upload\.wikimedia\.org/wikipedia/commons)/(\w)/(\w\w)/([^/]+)$', url or '')
    if not m or not largeur or largeur <= 4000 or not re.search(r'\.(jpe?g|png)$', m.group(4), re.I):
        return url
    return f'{m.group(1)}/thumb/{m.group(2)}/{m.group(3)}/{m.group(4)}/{cible}px-{m.group(4)}'


def chercher_openverse(q, n, source=None):
    """Openverse : moteur Creative Commons (Flickr, Wikimedia…), licences commerciales seulement. Sans clé."""
    p = {'q': q[:200], 'license_type': 'commercial', 'page_size': '20', 'mature': 'false'}
    if source:
        p['source'] = source
    txt = curl('https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(p))
    if not txt:
        return []
    out = []
    for r in json.loads(txt).get('results', []):
        lic = (r.get('license') or '').lower()
        if 'nc' in lic or 'nd' in lic or (r.get('width') or 0) < 1000:
            continue
        # tout passe par le proxy d'Openverse (taille d'origine) : Flickr et Wikimedia bloquent souvent les robots
        url = f"https://api.openverse.org/v1/images/{r['id']}/thumb/?full_size=true&compressed=false"
        src = {'flickr': 'Flickr', 'wikimedia': 'Wikimedia'}.get(r.get('provider'), r.get('provider') or '')
        out.append({'url': url, 'page': r.get('foreign_landing_url') or '', 'auteur': propre(r.get('creator') or '') + (f' / {src}' if src else ''),
                    'licence': lic_cc(lic, r.get('license_version'))})
    return out[:n]


def portrait_wikidata(nom):
    """Photo principale (P18) de la personne ou de l'entreprise sur Wikidata = souvent le portrait officiel."""
    txt = curl('https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode(
        {'action': 'wbsearchentities', 'search': nom, 'language': 'fr', 'uselang': 'fr', 'format': 'json', 'limit': '1'}), essais=1)
    hits = json.loads(txt).get('search', []) if txt else []
    if not hits:
        return []
    txt = curl('https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode(
        {'action': 'wbgetclaims', 'entity': hits[0]['id'], 'property': 'P18', 'format': 'json'}), essais=1)
    claims = json.loads(txt).get('claims', {}).get('P18', []) if txt else []
    out = []
    for c in claims[:2]:
        fichier = c.get('mainsnak', {}).get('datavalue', {}).get('value')
        if not fichier:
            continue
        r = chercher_fichier_commons(fichier)
        if r:
            out.append(r)
    return out


def chercher_fichier_commons(fichier):
    p = {'action': 'query', 'format': 'json', 'titles': 'File:' + fichier, 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata',
         'iiurlwidth': '1280', 'iiextmetadatafilter': 'Artist|LicenseShortName'}
    txt = curl(API + '?' + urllib.parse.urlencode(p), essais=1)
    if not txt:
        return None
    for pg in json.loads(txt).get('query', {}).get('pages', {}).values():
        ii = (pg.get('imageinfo') or [{}])[0]
        if not ii.get('thumburl'):
            continue
        md = ii.get('extmetadata', {})
        return {'url': ii['url'] if ii.get('width', 0) <= 4000 else ii['thumburl'], 'page': ii.get('descriptionurl', ''), 'auteur': propre(md.get('Artist', {}).get('value')) + ' / Wikimedia',
                'licence': propre(md.get('LicenseShortName', {}).get('value'))}
    return None


PEXELS_KEY = os.environ.get('PEXELS_KEY', '').strip()


def chercher_pexels(q, n, orientation=None):
    """Pexels (photos HD gratuites, usage commercial OK). Clé gratuite dans PEXELS_KEY."""
    if not PEXELS_KEY:
        return []
    p = {'query': q[:100], 'per_page': '30'}
    if orientation in ('portrait', 'landscape'):
        p['orientation'] = orientation
    r = subprocess.run(['curl', '-s', '--max-time', '40', '-H', 'Authorization: ' + PEXELS_KEY,
                        'https://api.pexels.com/v1/search?' + urllib.parse.urlencode(p)], capture_output=True)
    try:
        photos = json.loads(r.stdout).get('photos', [])
    except Exception:
        return []
    out = []
    for ph in photos:
        if ph.get('width', 0) < 1600:
            continue
        u = ph['src']['original'].split('?')[0] + '?auto=compress&cs=tinysrgb&w=2160'
        out.append({'url': u, 'page': ph.get('url', ''), 'auteur': propre(ph.get('photographer', '')) + ' / Pexels', 'licence': 'Licence Pexels'})
    return out[:n]


def chercher_nasa(q, n):
    """NASA Image Library : domaine public (crédit « NASA »)."""
    txt = curl('https://images-api.nasa.gov/search?' + urllib.parse.urlencode({'q': q[:100], 'media_type': 'image'}))
    if not txt:
        return []
    out = []
    for it in json.loads(txt).get('collection', {}).get('items', [])[:40]:
        d = (it.get('data') or [{}])[0]
        lien = next((l['href'] for l in it.get('links', []) if l.get('rel') == 'preview'), '')
        if not lien:
            continue
        out.append({'url': lien.replace('~thumb', '~large'), 'page': 'https://images.nasa.gov/details/' + d.get('nasa_id', ''),
                    'auteur': 'NASA', 'licence': 'Domaine public'})
    return out[:n]


def sources_pour(q, n, orient):
    """Une requête → liste de photos de toutes les sources pertinentes, mélangées.
    « @Nom » = une personne ou une marque citée : portrait Wikidata + Openverse (Flickr/Wikimedia) + Commons.
    « nasa: … » = archives NASA. Sinon : banques HD (Unsplash, Pexels, Pixabay) puis Openverse en complément."""
    if q.startswith('@'):
        nom = q[1:].strip()
        listes = [chercher_openverse(nom, n), portrait_wikidata(nom)]
        if sum(len(l) for l in listes) < n // 2:
            listes.append(chercher(nom, n))
    elif q.lower().startswith('nasa:'):
        listes = [chercher_nasa(q[5:].strip(), n)]
    else:
        o = 'portrait' if orient == 'vertical' else 'landscape'
        listes = [chercher_unsplash(q, n, o), chercher_pexels(q, n, o)]
        if not UNSPLASH_KEY and not PEXELS_KEY:
            listes.append(chercher_pixabay(q, n, orient))
        if sum(len(l) for l in listes) < n // 2:
            listes += [chercher_openverse(q, n), chercher(q, n)]
    res, vus = [], set()
    for rang in range(n):
        for l in listes:
            if rang < len(l) and l[rang]['url'] not in vus:
                vus.add(l[rang]['url']); res.append(l[rang])
    return res[:n]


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
        par_q = [sources_pour(q, n, orient) for q in reqs]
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
                time.sleep(PAUSE if 'wikimedia' in c['url'] else 0.5)
                if not b:
                    continue
                try:
                    im = Image.open(BytesIO(b)).convert('RGB')
                except Exception:
                    continue
                im.thumbnail((2160, 2160))
                im.save(cf, quality=86)
            shutil.copyfile(cf, dest / nom)
            liste.append({'f': nom, 'credit': credit, 'licence': c['licence'], 'page': c['page'], 'q': c['q']})
        deja = {x['f'] for x in liste}
        manif[uid] = (liste + [o for o in manif.get(uid, []) if o.get('f') not in deja])[:30]  # on garde les anciennes propositions à la suite
        manif_f.write_text(json.dumps(manif, ensure_ascii=False, indent=1))
        print(f'{uid} : {len(liste)} photos ({" | ".join(reqs)})', flush=True)


if __name__ == '__main__':
    main()
