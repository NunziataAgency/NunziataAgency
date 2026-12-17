#!/usr/bin/env python3
"""Publie un carrousel figé sur LinkedIn (profil perso), Instagram et Facebook.

Usage :
  python3 publier.py verifier
      Vérifie les jetons et affiche les comptes reliés (sans rien publier).
  python3 publier.py publier DOSSIER [--reseaux linkedin_perso,instagram,facebook] [--essai]
      DOSSIER contient 01.jpg, 02.jpg… et post.json :
        {"reseaux": [...], "legendes": {"meta": "... (Instagram)", "facebook": "...", "linkedin": "...", "titre_linkedin": "..."}}
      Écrit DOSSIER/resultats.json : {reseau: {"ok": bool, "url": ..., "erreur": ...}}
      --essai : prépare tout sans rien envoyer.

Variables d'environnement (à mettre dans les réglages, jamais dans le chat) :
  META_PAGE_TOKEN   jeton de la page Facebook (longue durée)
  META_PAGE_ID      id de la page Facebook Order & Chaos
  IG_USER_ID        id du compte Instagram pro relié à la page
  BUFFER_API_KEY    clé API Buffer : LinkedIn passe par Buffer quand LINKEDIN_TOKEN est absent
  BUFFER_LINKEDIN_PERSO  optionnel, id du canal Buffer (sinon : le profil LinkedIn perso du compte)
  LINKEDIN_TOKEN    optionnel, jeton LinkedIn direct (60 jours, openid profile w_member_social)
  LINKEDIN_AUTHOR   optionnel, urn:li:person:XXXX (sinon lu via /v2/userinfo)
  META_GRAPH_VERSION, LINKEDIN_VERSION  optionnels
"""
import io
import json
import os
import re
import sys
import time
from pathlib import Path

import requests
from PIL import Image

GRAPH = 'https://graph.facebook.com/' + os.environ.get('META_GRAPH_VERSION', 'v23.0')
LI = 'https://api.linkedin.com'
LI_VERSION = os.environ.get('LINKEDIN_VERSION', '202511')
TIMEOUT = 60


class Erreur(Exception):
    pass


def env(nom):
    v = os.environ.get(nom, '').strip().rstrip('.')  # tolère un point collé par erreur
    if not v:
        raise Erreur(f'variable {nom} absente des réglages')
    return v


def verifier_reponse(r, quoi):
    if r.status_code >= 400:
        try:
            j = r.json()
            err = j.get('error')
            msg = (err.get('message') if isinstance(err, dict) else None) or j.get('message') or err or r.text
        except ValueError:
            msg = r.text
        raise Erreur(f'{quoi} : HTTP {r.status_code} {str(msg)[:300]}')
    return r


# ---------------- Meta ----------------

def meta_get(chemin, **params):
    params['access_token'] = env('META_PAGE_TOKEN')
    r = requests.get(f'{GRAPH}/{chemin}', params=params, timeout=TIMEOUT)
    return verifier_reponse(r, f'Meta GET {chemin}').json()


def meta_post(chemin, data=None, files=None):
    data = dict(data or {})
    data['access_token'] = env('META_PAGE_TOKEN')
    r = requests.post(f'{GRAPH}/{chemin}', data=data, files=files, timeout=TIMEOUT * 2)
    return verifier_reponse(r, f'Meta POST {chemin}').json()


def photos_page_non_publiees(images):
    """Envoie les slides sur la page en photos non publiées. Sert au post Facebook
    et donne des adresses publiques pour Instagram."""
    page = env('META_PAGE_ID')
    ids = []
    for p in images:
        with open(p, 'rb') as f:
            j = meta_post(f'{page}/photos', {'published': 'false'}, {'source': (p.name, f, 'image/jpeg')})
        ids.append(j['id'])
    return ids


def url_photo(photo_id):
    j = meta_get(photo_id, fields='images')
    imgs = sorted(j.get('images') or [], key=lambda x: x.get('width', 0), reverse=True)
    if not imgs:
        raise Erreur(f'pas d’adresse pour la photo {photo_id}')
    return imgs[0]['source']


def publier_facebook(photo_ids, texte):
    page = env('META_PAGE_ID')
    data = {'message': texte}
    for i, pid in enumerate(photo_ids):
        data[f'attached_media[{i}]'] = json.dumps({'media_fbid': pid})
    j = meta_post(f'{page}/feed', data)
    post = j['id']
    return f'https://www.facebook.com/{post}'


def attendre_conteneur(cid, essais=30):
    for _ in range(essais):
        j = meta_get(cid, fields='status_code,status')
        code = j.get('status_code')
        if code == 'FINISHED':
            return
        if code in ('ERROR', 'EXPIRED'):
            raise Erreur(f'Instagram refuse le média : {j.get("status")}')
        time.sleep(4)
    raise Erreur('Instagram : média pas prêt après 2 minutes')


def publier_instagram(urls, legende):
    ig = env('IG_USER_ID')
    if not 2 <= len(urls) <= 10:
        raise Erreur(f'Instagram : il faut entre 2 et 10 slides ({len(urls)})')
    enfants = []
    for u in urls:
        j = meta_post(f'{ig}/media', {'image_url': u, 'is_carousel_item': 'true'})
        enfants.append(j['id'])
    for c in enfants:
        attendre_conteneur(c)
    j = meta_post(f'{ig}/media', {'media_type': 'CAROUSEL', 'children': ','.join(enfants), 'caption': legende})
    carrousel = j['id']
    attendre_conteneur(carrousel)
    j = meta_post(f'{ig}/media_publish', {'creation_id': carrousel})
    media = j['id']
    try:
        return meta_get(media, fields='permalink').get('permalink')
    except Erreur:
        return None


# ---------------- LinkedIn ----------------

def li_headers(json_body=True):
    h = {
        'Authorization': 'Bearer ' + env('LINKEDIN_TOKEN'),
        'LinkedIn-Version': LI_VERSION,
        'X-Restli-Protocol-Version': '2.0.0',
    }
    if json_body:
        h['Content-Type'] = 'application/json'
    return h


def li_auteur():
    a = os.environ.get('LINKEDIN_AUTHOR', '').strip()
    if a:
        return a
    r = requests.get(f'{LI}/v2/userinfo', headers={'Authorization': 'Bearer ' + env('LINKEDIN_TOKEN')}, timeout=TIMEOUT)
    sub = verifier_reponse(r, 'LinkedIn userinfo').json().get('sub')
    if not sub:
        raise Erreur('LinkedIn : identifiant du profil introuvable')
    return f'urn:li:person:{sub}'


def petit_texte(s):
    """LinkedIn lit le texte des posts en « little text » : ces caractères doivent être échappés."""
    return re.sub(r'([\\|{}@\[\]()<>#*_~])', r'\\\1', s)


def faire_pdf(images):
    pages = [Image.open(p).convert('RGB') for p in images]
    buf = io.BytesIO()
    pages[0].save(buf, format='PDF', save_all=True, append_images=pages[1:], resolution=150)
    return buf.getvalue()


def publier_linkedin(images, texte, titre):
    auteur = li_auteur()
    r = requests.post(f'{LI}/rest/documents?action=initializeUpload', headers=li_headers(),
                      json={'initializeUploadRequest': {'owner': auteur}}, timeout=TIMEOUT)
    v = verifier_reponse(r, 'LinkedIn initialisation document').json()['value']
    up = requests.put(v['uploadUrl'], data=faire_pdf(images),
                      headers={'Authorization': 'Bearer ' + env('LINKEDIN_TOKEN')}, timeout=TIMEOUT * 3)
    verifier_reponse(up, 'LinkedIn envoi du PDF')
    corps = {
        'author': auteur,
        'commentary': petit_texte(texte),
        'visibility': 'PUBLIC',
        'distribution': {'feedDistribution': 'MAIN_FEED', 'targetEntities': [], 'thirdPartyDistributionChannels': []},
        'content': {'media': {'title': (titre or 'Carrousel')[:100], 'id': v['document']}},
        'lifecycleState': 'PUBLISHED',
        'isReshareDisabledByAuthor': False,
    }
    for _ in range(6):  # le document peut mettre quelques secondes à être traité
        r = requests.post(f'{LI}/rest/posts', headers=li_headers(), json=corps, timeout=TIMEOUT)
        if r.status_code < 400:
            urn = r.headers.get('x-restli-id', '')
            return f'https://www.linkedin.com/feed/update/{urn}' if urn else None
        if r.status_code in (400, 422) and 'document' in r.text.lower():
            time.sleep(10)
            continue
        verifier_reponse(r, 'LinkedIn création du post')
    verifier_reponse(r, 'LinkedIn création du post')


# ---------------- Buffer (LinkedIn) ----------------

BUFFER = 'https://api.buffer.com'
BUFFER_UPLOADS = 'https://uploads.buffer.com/uploads'


def buffer_gql(requete, variables=None):
    r = requests.post(BUFFER, json={'query': requete, 'variables': variables or {}},
                      headers={'Authorization': 'Bearer ' + env('BUFFER_API_KEY')}, timeout=TIMEOUT)
    j = verifier_reponse(r, 'Buffer').json()
    if j.get('errors'):
        raise Erreur('Buffer : ' + '; '.join(e.get('message', '') for e in j['errors'])[:300])
    return j['data']


def buffer_org():
    orgs = buffer_gql('query { account { organizations { id } } }')['account']['organizations']
    if not orgs:
        raise Erreur('Buffer : aucune organisation')
    return orgs[0]['id']


def buffer_canal_linkedin(org, type_canal='profile'):
    fixe = os.environ.get('BUFFER_LINKEDIN_PERSO', '').strip() if type_canal == 'profile' else ''
    if fixe:
        return fixe, None
    canaux = buffer_gql('query($o: OrganizationId!) { channels(input: {organizationId: $o}) '
                        '{ id service type displayName isDisconnected } }', {'o': org})['channels']
    for c in canaux:
        if c['service'] == 'linkedin' and c['type'] == type_canal and not c['isDisconnected']:
            return c['id'], c['displayName']
    raise Erreur(f'Buffer : aucun LinkedIn ({type_canal}) connecté')


def buffer_envoyer_fichier(contenu, nom, org):
    meta = lambda v: __import__('base64').b64encode(v.encode()).decode()
    r = requests.post(BUFFER_UPLOADS, data=contenu, timeout=TIMEOUT * 3, headers={
        'Authorization': 'Bearer ' + env('BUFFER_API_KEY'),
        'Tus-Resumable': '1.0.0',
        'Upload-Length': str(len(contenu)),
        'Upload-Metadata': f'filename {meta(nom)},organizationId {meta(org)}',
        'Content-Type': 'application/offset+octet-stream',
    })
    a = verifier_reponse(r, 'Buffer envoi du fichier').json()
    attente = 5
    while a.get('status') not in ('ready', None):
        if a.get('status') in ('failed', 'error'):
            raise Erreur(f'Buffer : fichier refusé ({a})')
        time.sleep(attente)
        attente = min(attente * 2, 60)
        a = buffer_gql('query($o: OrganizationId!, $i: [AssetId!]) { assets(input: {organizationId: $o, ids: $i}) '
                       '{ id status } }', {'o': org, 'i': [a['id']]})['assets'][0]
    return a['id']


def publier_linkedin_buffer(images, texte, titre):
    org = buffer_org()
    canal, _ = buffer_canal_linkedin(org)
    doc = buffer_envoyer_fichier(faire_pdf(images), 'carrousel.pdf', org)
    d = buffer_gql('mutation($in: CreatePostInput!) { createPost(input: $in) { '
                   '... on PostActionSuccess { post { id } } ... on MutationError { message } } }',
                   {'in': {'channelId': canal, 'text': texte, 'mode': 'shareNow', 'schedulingType': 'automatic',
                           'needsApproval': False,
                           'assets': [{'document': {'id': doc, 'title': (titre or 'Carrousel')[:100]}}]}})['createPost']
    if d.get('message'):
        raise Erreur('Buffer création du post : ' + d['message'][:300])
    return None  # Buffer ne donne pas l'URL LinkedIn tout de suite


def linkedin_par_buffer():
    return not os.environ.get('LINKEDIN_TOKEN', '').strip()


# ---------------- commandes ----------------

def verifier():
    ok = True
    try:
        page = meta_get(env('META_PAGE_ID'), fields='name,instagram_business_account')
        print(f"Facebook : page « {page.get('name')} » ✓")
        ig_page = (page.get('instagram_business_account') or {}).get('id')
        ig = env('IG_USER_ID')
        j = meta_get(ig, fields='username')
        print(f"Instagram : @{j.get('username')} ✓" + ('' if ig_page in (None, ig) else f' (attention : la page est reliée à {ig_page})'))
        lim = meta_get(f'{ig}/content_publishing_limit', fields='quota_usage,config')
        print(f'Instagram : quota utilisé {lim}')
    except Erreur as e:
        ok = False
        print('Meta ✗', e)
    try:
        if linkedin_par_buffer():
            _, nom = buffer_canal_linkedin(buffer_org())
            print(f'LinkedIn (via Buffer) : {nom} ✓')
        else:
            print('LinkedIn : auteur', li_auteur(), '✓')
    except Erreur as e:
        ok = False
        print('LinkedIn ✗', e)
    return 0 if ok else 1


def publier(dossier, reseaux=None, essai=False):
    d = Path(dossier)
    post = json.loads((d / 'post.json').read_text(encoding='utf-8'))
    images = sorted(p for p in d.iterdir() if re.fullmatch(r'\d{2}\.jpg', p.name))
    if not images:
        raise Erreur('aucune slide (01.jpg, 02.jpg…) dans le dossier')
    reseaux = reseaux or post.get('reseaux') or []
    leg = post.get('legendes') or {}
    res_path = d / 'resultats.json'
    resultats = json.loads(res_path.read_text(encoding='utf-8')) if res_path.exists() else {}

    def noter(r, ok, url=None, erreur=None):
        resultats[r] = {'ok': ok, 'url': url, 'erreur': erreur, 'quand': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        res_path.write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding='utf-8')
        print(r, '✓' if ok else '✗', url or erreur or '')

    a_faire = [r for r in reseaux if not (resultats.get(r) or {}).get('ok')]  # jamais deux fois le même post
    if essai:
        print('Essai :', len(images), 'slides →', a_faire)
        if 'linkedin_perso' in a_faire:
            (d / 'linkedin.pdf').write_bytes(faire_pdf(images))
            print('PDF LinkedIn écrit dans', d / 'linkedin.pdf')
        return 0

    photo_ids = None
    if 'facebook' in a_faire or 'instagram' in a_faire:
        try:
            photo_ids = photos_page_non_publiees(images)
        except Erreur as e:
            for r in ('facebook', 'instagram'):
                if r in a_faire:
                    noter(r, False, erreur=str(e))
    for r in a_faire:
        if r in ('facebook', 'instagram') and photo_ids is None:
            continue  # l'envoi des photos a échoué, déjà noté
        try:
            if r == 'facebook':
                noter(r, True, publier_facebook(photo_ids, leg.get('facebook') or leg.get('meta', '')))
            elif r == 'instagram':
                noter(r, True, publier_instagram([url_photo(p) for p in photo_ids], leg.get('meta', '')))
            elif r == 'linkedin_perso':
                f = publier_linkedin_buffer if linkedin_par_buffer() else publier_linkedin
                noter(r, True, f(images, leg.get('linkedin', ''), leg.get('titre_linkedin', '')))
            else:
                noter(r, False, erreur='réseau inconnu')
        except (Erreur, requests.RequestException) as e:
            noter(r, False, erreur=str(e))
    return 0 if all((resultats.get(r) or {}).get('ok') for r in reseaux) else 1


def main(argv):
    if len(argv) >= 2 and argv[1] == 'verifier':
        return verifier()
    if len(argv) >= 3 and argv[1] == 'publier':
        reseaux = None
        if '--reseaux' in argv:
            reseaux = argv[argv.index('--reseaux') + 1].split(',')
        try:
            return publier(argv[2], reseaux, essai='--essai' in argv)
        except Erreur as e:
            print('✗', e)
            return 1
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
