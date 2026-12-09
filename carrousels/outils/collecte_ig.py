#!/usr/bin/env python3
"""Collecte des posts Instagram d'un compte de référence (par défaut @thenextbigshit_).

Deux sources, combinables :
  1. API officielle Instagram « Business Discovery » (liste complète des posts + stats).
     Nécessite un jeton Meta : soit injecté par l'environnement (secret réseau sur
     graph.facebook.com), soit dans la variable IG_TOKEN. Jamais dans le code ni le chat.
  2. Page d'intégration publique de chaque post (/p/<code>/embed/captioned/) :
     légende, likes, commentaires et toutes les slides d'un carrousel. Sans jeton.

Usage :
  python3 collecte_ig.py api      [--compte thenextbigshit_]   # liste via l'API
  python3 collecte_ig.py codes    CODE1 CODE2 ... | --fichier liens.txt
  python3 collecte_ig.py slides   [--max N]                    # complète via les pages d'intégration
  python3 collecte_ig.py export                                 # écrit posts.csv
Base : carrousels/base-nbs/posts.jsonl (une ligne par post, fusionnée à chaque passage).
Images des slides : dossier IMAGES (par défaut /mnt/project-files/carrousels/base-nbs/slides).
"""
import argparse, csv, json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta

ICI = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get('BASE') or os.path.normpath(os.path.join(ICI, '..', 'base-nbs'))
JSONL = os.path.join(BASE, 'posts.jsonl')
IMAGES = os.environ.get('IMAGES', '/mnt/project-files/carrousels/base-nbs/slides')
GRAPH = 'https://graph.facebook.com/v21.0'
UA = 'Mozilla/5.0'  # un UA de navigateur complet reçoit une page sans les données JSON
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
PARIS = timezone(timedelta(hours=1))  # approximation hiver ; l'heure UTC est aussi stockée

# ---------- base ----------
def charger():
    d = {}
    if os.path.exists(JSONL):
        for l in open(JSONL, encoding='utf-8'):
            if l.strip():
                p = json.loads(l); d[p['code']] = p
    return d

def sauver(d):
    os.makedirs(BASE, exist_ok=True)
    tri = sorted(d.values(), key=lambda p: p.get('date_utc') or '', reverse=True)
    with open(JSONL + '.tmp', 'w', encoding='utf-8') as f:
        for p in tri: f.write(json.dumps(p, ensure_ascii=False) + '\n')
    os.replace(JSONL + '.tmp', JSONL)

def fusion(d, code, **champs):
    p = d.setdefault(code, {'code': code, 'url': f'https://www.instagram.com/p/{code}/'})
    for k, v in champs.items():
        if v is not None: p[k] = v
    if 'date_utc' not in p:
        t = date_du_code(code)
        if t: p['date_utc'] = t.isoformat(); p['date_paris'] = t.astimezone(PARIS).strftime('%Y-%m-%d %H:%M')
    return p

# ---------- utilitaires ----------
def date_du_code(code):
    """L'identifiant média contient l'horodatage (ms depuis l'epoch) dans ses bits de poids fort."""
    try:
        n = 0
        for c in code[:11]: n = n * 64 + ALPHA.index(c)
        return datetime.fromtimestamp(((n >> 23) + 1314220021721) / 1000, tz=timezone.utc)  # époque Instagram : 24/08/2011
    except Exception:
        return None

def http(url, headers=None, essais=3):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=40) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < essais - 1:
                time.sleep(30 * (i + 1)); continue
            raise
    return b''

def code_depuis_lien(s):
    m = re.search(r'instagram\.com/(?:[^/]+/)?(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)', s)
    return m.group(1) if m else (s.strip() if re.fullmatch(r'[A-Za-z0-9_-]{8,}', s.strip()) else None)

def cdn(url):
    # Les hôtes régionaux (scontent-xxx-1) sont servis aussi par l'hôte générique.
    return re.sub(r'https://scontent[-\w]*\.cdninstagram\.com', 'https://scontent.cdninstagram.com', url)

# ---------- source 1 : API officielle ----------
def graph(chemin, **params):
    tok = os.environ.get('IG_TOKEN')
    h = {}
    if tok: h['Authorization'] = 'Bearer ' + tok
    url = f'{GRAPH}/{chemin}?' + urllib.parse.urlencode(params)
    return json.loads(http(url, h))

def mon_compte_ig():
    if os.environ.get('IG_USER_ID'): return os.environ['IG_USER_ID']
    pages = graph('me/accounts', fields='name,instagram_business_account{id,username}')
    for pg in pages.get('data', []):
        iba = pg.get('instagram_business_account')
        if iba:
            print(f"Compte Instagram pro trouvé : @{iba.get('username')} (page {pg['name']})"); return iba['id']
    sys.exit("Aucun compte Instagram professionnel relié à une page Facebook n'est visible avec ce jeton.")

def cmd_api(a):
    d = charger(); moi = mon_compte_ig(); apres = None; total = 0
    champs_media = 'id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count'
    while True:
        media = f'media.limit(50)' + (f'.after({apres})' if apres else '') + '{' + champs_media + '}'
        r = graph(moi, fields=f'business_discovery.username({a.compte}){{username,followers_count,media_count,{media}}}')
        bd = r['business_discovery']
        if total == 0: print(f"@{bd['username']} : {bd.get('followers_count')} abonnés, {bd.get('media_count')} posts")
        for m in bd['media']['data']:
            code = code_depuis_lien(m.get('permalink', ''))
            if not code: continue
            t = datetime.fromisoformat(m['timestamp'].replace('+0000', '+00:00'))
            fusion(d, code, media_id=m['id'], type=m.get('media_type'), produit=m.get('media_product_type'),
                   legende=m.get('caption'), likes=m.get('like_count'), commentaires=m.get('comments_count'),
                   date_utc=t.isoformat(), date_paris=t.astimezone(PARIS).strftime('%Y-%m-%d %H:%M'),
                   source_api=datetime.now(timezone.utc).isoformat(timespec='seconds'))
            total += 1
        sauver(d); print(f'  {total} posts…', flush=True)
        apres = bd['media'].get('paging', {}).get('cursors', {}).get('after')
        if not apres or not bd['media'].get('paging', {}).get('next'): break
        time.sleep(2)
    print(f'Terminé : {total} posts listés via l\'API. Base : {JSONL}')

# ---------- source 2 : pages d'intégration publiques ----------
def lire_embed(code):
    s = http(f'https://www.instagram.com/p/{code}/embed/captioned/').decode('utf-8', 'replace')
    m = re.search(r'"contextJSON":"((?:[^"\\]|\\.)*)"', s)
    if not m: return lire_embed_html(s)
    ctx = json.loads(json.loads('"' + m.group(1) + '"'))
    sm = (ctx.get('gql_data') or {}).get('shortcode_media')
    if not sm: return None
    cap = sm.get('edge_media_to_caption', {}).get('edges') or []
    enfants = [e['node'] for e in (sm.get('edge_sidecar_to_children') or {}).get('edges', [])] or [sm]
    def taille(n):  # version ~1080 px de large si dispo (plus léger que l'original)
        rs = sorted(n.get('display_resources') or [], key=lambda r: r.get('config_width', 0))
        ok = [r for r in rs if r.get('config_width', 0) >= 1080]
        return (ok[0] if ok else (rs[-1] if rs else {})).get('src') or n.get('display_url')
    slides = [{'id': n.get('id'), 'video': n.get('is_video', False), 'url': taille(n),
               'alt': n.get('accessibility_caption')} for n in enfants]
    typ = {'GraphSidecar': 'CAROUSEL_ALBUM', 'GraphVideo': 'VIDEO', 'GraphImage': 'IMAGE'}.get(sm['__typename'], sm['__typename'])
    return dict(type_embed=typ, legende=cap[0]['node']['text'] if cap else None,
                likes_embed=(sm.get('edge_liked_by') or {}).get('count'),
                commentaires_embed=(sm.get('edge_media_to_comment') or {}).get('count'),
                nb_slides=len(slides), slides=slides, compte=(sm.get('owner') or {}).get('username'),
                format=f"{sm['dimensions']['width']}x{sm['dimensions']['height']}" if sm.get('dimensions') else None,
                source_embed=datetime.now(timezone.utc).isoformat(timespec='seconds'))

def lire_embed_html(s):
    """Posts photo simples : pas de JSON, on lit le HTML (image, légende, likes)."""
    import html as H
    img = re.search(r'class="EmbeddedMediaImage"[^>]*src="([^"]+)"', s) or re.search(r'src="([^"]+)"[^>]*class="EmbeddedMediaImage"', s)
    if not img: return None
    cap = re.search(r'class="Caption">(.*?)<div class="CaptionComments"', s, re.S)
    leg = None
    if cap:
        t = re.sub(r'<a class="CaptionUsername".*?</a>', '', cap.group(1), flags=re.S)
        t = re.sub(r'<br\s*/?>', '\n', t); leg = H.unescape(re.sub(r'<[^>]+>', '', t)).strip()
    lk = re.search(r'likeCountClick"[^>]*>([\d,.\s]+) likes?', s)
    alt = re.search(r'class="EmbeddedMediaImage"[^>]*alt="([^"]*)"', s)
    return dict(type_embed='IMAGE', legende=leg,
                likes_embed=int(re.sub(r'\D', '', lk.group(1))) if lk else None, commentaires_embed=None,
                nb_slides=1, slides=[{'url': H.unescape(img.group(1)), 'video': False, 'alt': H.unescape(alt.group(1)) if alt else None}],
                compte=None, format=None, source_embed=datetime.now(timezone.utc).isoformat(timespec='seconds'))

def telecharger_slides(code, slides):
    dossier = os.path.join(IMAGES, code); os.makedirs(dossier, exist_ok=True); fichiers = []
    for i, sl in enumerate(slides, 1):
        f = os.path.join(dossier, f'{i:02d}.jpg')
        if not os.path.exists(f) and sl.get('url'):
            try:
                open(f, 'wb').write(http(cdn(sl['url']))); time.sleep(0.4)
            except Exception as e:
                print(f'    image {i} non récupérée : {e}'); continue
        fichiers.append(f)
    return fichiers

def completer(d, codes, images=True):
    for n, code in enumerate(codes, 1):
        try:
            e = lire_embed(code)
        except Exception as ex:
            print(f'[{n}/{len(codes)}] {code} : erreur {ex}'); time.sleep(5); continue
        if not e:
            print(f'[{n}/{len(codes)}] {code} : page d\'intégration vide'); fusion(d, code, embed_vide=True); continue
        p = fusion(d, code, **{k: v for k, v in e.items()}); p.pop('embed_vide', None)
        if images == 'tout' or (images and (p.get('type') or e['type_embed']) == 'CAROUSEL_ALBUM'):
            p['images'] = telecharger_slides(code, e['slides'])
        print(f"[{n}/{len(codes)}] {code} {p.get('date_paris','')} {e['type_embed']} {e['nb_slides']} slides, {e['likes_embed']} likes", flush=True)
        if n % 10 == 0: sauver(d)
        time.sleep(2.5)
    sauver(d)

def cmd_codes(a):
    src = list(a.codes)
    if a.fichier: src += open(a.fichier, encoding='utf-8').read().split()
    codes = list(dict.fromkeys(c for c in map(code_depuis_lien, src) if c))
    d = charger(); completer(d, codes, images='tout' if a.toutes_images else True)

def cmd_slides(a):
    d = charger()
    codes = [c for c, p in sorted(d.items(), key=lambda kv: kv[1].get('date_utc') or '', reverse=True)
             if 'source_embed' not in p and not p.get('embed_vide')
             and (a.tous or p.get('type') in (None, 'CAROUSEL_ALBUM'))]
    if a.max: codes = codes[:a.max]
    print(f'{len(codes)} posts à compléter'); completer(d, codes)

def cmd_export(a):
    d = charger(); f = os.path.join(BASE, 'posts.csv')
    cols = ['date_paris', 'code', 'url', 'type', 'produit', 'nb_slides', 'likes', 'commentaires', 'accroche', 'legende']
    with open(f, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, cols, extrasaction='ignore'); w.writeheader()
        for p in sorted(d.values(), key=lambda p: p.get('date_utc') or '', reverse=True):
            leg = p.get('legende') or ''
            w.writerow({**p, 'type': p.get('type') or p.get('type_embed'),
                        'likes': p.get('likes', p.get('likes_embed')),
                        'commentaires': p.get('commentaires', p.get('commentaires_embed')),
                        'accroche': leg.strip().split('\n')[0][:200]})
    print(f'{len(d)} posts exportés dans {f}')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    x = sp.add_parser('api'); x.add_argument('--compte', default='thenextbigshit_'); x.set_defaults(f=cmd_api)
    x = sp.add_parser('codes'); x.add_argument('codes', nargs='*'); x.add_argument('--fichier'); x.add_argument('--toutes-images', action='store_true'); x.set_defaults(f=cmd_codes)
    x = sp.add_parser('slides'); x.add_argument('--max', type=int); x.add_argument('--tous', action='store_true'); x.set_defaults(f=cmd_slides)
    x = sp.add_parser('export'); x.set_defaults(f=cmd_export)
    a = ap.parse_args(); a.f(a)
