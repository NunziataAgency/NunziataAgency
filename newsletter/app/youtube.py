#!/usr/bin/env python3
"""Récupère les dernières vidéos des chaînes YouTube suivies (flux RSS publics).

Usage :
  python3 newsletter/app/youtube.py <JJ/MM début> <fichier brut de sortie>
      → écrit les vidéos publiées depuis la date (non déjà proposées) au format brut de la veille,
        puis les ajoute à newsletter/youtube_vues.txt pour ne pas les reproposer.
  python3 newsletter/app/youtube.py --resolve @handle
      → affiche le channel_id d'une chaîne.

Chaînes : newsletter/youtube_chaines.md. Les transcriptions ne sont pas accessibles depuis le serveur :
on utilise le titre et la description de la vidéo (souvent avec les chapitres).
"""
import datetime as dt
import html
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAINES = ROOT / "youtube_chaines.md"
VUES = ROOT / "youtube_vues.txt"
NS = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/",
      "yt": "http://www.youtube.com/xml/schemas/2015"}


def fetch(url):
    return subprocess.run(["curl", "-s", "-L", "-H", "Accept-Language: fr", url],
                          capture_output=True, text=True, timeout=60).stdout


def resolve(handle):
    page = fetch("https://www.youtube.com/" + handle.lstrip("/"))
    ids = re.findall(r'browseId":"(UC[A-Za-z0-9_-]{22})', page)
    return max(set(ids), key=ids.count) if ids else None


def chaines():
    out = []
    for line in CHAINES.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^- (.+?) \| (UC[A-Za-z0-9_-]{22}) \| (\w+) \| (\w+)", line)
        if m:
            out.append(m.groups())
    return out


def clean(text, n=600):
    text = re.sub(r"https?://\S+", "", html.unescape(text or ""))
    text = re.sub(r"[#@]\w+", "", text)
    text = re.sub(r"\s+", " ", text).replace("|", "/").strip()
    return (text[:n].rsplit(" ", 1)[0] + "…") if len(text) > n else text


def main(debut, sortie):
    j, m = map(int, debut.split("/"))
    today = dt.date.today()
    since = dt.date(today.year if m <= today.month else today.year - 1, m, j)
    vues = set(VUES.read_text().split()) if VUES.exists() else set()
    lignes, nouveaux = [], []
    for nom, cid, langue, statut in chaines():
        xml = fetch(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}")
        try:
            root = ET.fromstring(xml)
        except ET.ParseError:
            print(f"⚠️ {nom} : flux illisible")
            continue
        n = 0
        for e in root.findall("a:entry", NS):
            vid = e.findtext("yt:videoId", namespaces=NS)
            pub = dt.date.fromisoformat(e.findtext("a:published", namespaces=NS)[:10])
            lien = e.find("a:link", NS)
            if pub < since or vid in vues or (lien is not None and "/shorts/" in lien.get("href", "")):
                continue
            titre = clean(e.findtext("a:title", namespaces=NS), 140)
            desc = clean(e.findtext("m:group/m:description", namespaces=NS))
            vues_yt = e.find("m:group/m:community/m:statistics", NS)
            nb = vues_yt.get("views") if vues_yt is not None else "?"
            fait = f"Vidéo {nom} ({langue}, {nb} vues). {desc or 'Pas de description.'}"
            lignes.append(f"R | {pub:%d/%m} | 🎬 {nom} : {titre} | {fait} | https://youtu.be/{vid} | YouTube {nom}")
            nouveaux.append(vid)
            n += 1
        print(f"{nom} : {n} nouvelle(s) vidéo(s)")
    Path(sortie).write_text(f"Période : depuis le {debut} (YouTube) — chaînes : {len(chaines())}\n\n"
                            + "\n".join(lignes) + "\n", encoding="utf-8")
    with VUES.open("a") as f:
        f.write("".join(v + "\n" for v in nouveaux))
    print(f"{len(lignes)} vidéos → {sortie}")


if __name__ == "__main__":
    if sys.argv[1] == "--resolve":
        print(resolve(sys.argv[2]))
    else:
        main(sys.argv[1], sys.argv[2])
