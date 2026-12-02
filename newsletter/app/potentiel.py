#!/usr/bin/env python3
"""Estime si un Lien en bref « clique », d'après l'historique des clics (newsletter/data/clics_liens.csv).

Usage : python3 newsletter/app/potentiel.py newsletter/brefs/AAAA-MM-JJ.md
Pour chaque bref, cherche les liens passés les plus proches (mots du titre, thème, domaine du lien)
et ajoute sous le bref une ligne « Potentiel : … » avec le taux de clic médian des cas similaires,
comparé à la médiane de tous les Liens en bref. Relancer remplace les anciennes lignes « Potentiel ».
"""
import csv
import re
import statistics
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "clics_liens.csv"

STOP = set("""le la les un une des de du d l et à a au aux en dans sur pour par avec sans plus moins
ce cet cette ces son sa ses leur leurs qui que quoi dont où est sont été être a ont fait faire
vous nous il elle ils elles on se s n ne pas tout tous très aussi comme mais ou donc car
the of to in on for and is are with by from at an as it its""".split())

THEMES = {
    "ia": "ia ai chatgpt openai anthropic claude gemini mistral llm agent agents modèle nvidia gpu",
    "argent": "milliard milliards md$ m$ € $ prix fortune levée valorisation bourse ipo action salaire épargne",
    "conso": "marque produit vend vente ventes boutique client clients conso luxe food restaurant",
    "france": "france français française paris état gouvernement macron sénat assemblée",
    "people": "musk huang altman zuckerberg buffett bezos riner sarkozy trump niel durov",
    "tech": "apple google meta amazon microsoft tesla spacex app startup start-up",
    "fun": "insolite bizarre record étrange fou",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return [w for w in re.findall(r"[a-z0-9$€]+", s) if len(w) > 2 and w not in STOP]


def themes(words):
    th = set()
    for t, kws in THEMES.items():
        if set(norm(kws)) & set(words):
            th.add(t)
    return th


def load():
    rows = []
    with DATA.open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            try:
                taux = float(str(r.get("taux_clic", "")).replace(",", ".").rstrip("%"))
            except ValueError:
                continue
            words = norm(r.get("titre_lien", ""))
            if r.get("date", "") < "2026-08-21":  # avant : base d'abonnés différente, taux non comparables
                continue
            rows.append({"titre": r.get("titre_lien", ""), "section": r.get("section", ""),
                         "domaine": r.get("domaine", ""), "taux": taux, "w": set(words), "th": themes(words)})
    return rows


def score(a_words, a_th, a_dom, r):
    inter = len(a_words & r["w"])
    s = inter / (len(a_words | r["w"]) or 1)
    s += 0.15 * len(a_th & r["th"])
    if a_dom and a_dom == r["domaine"]:
        s += 0.1
    return s


def fr(x):
    return f"{x:.1f}".replace(".", ",")


def verdict(m, base):
    if m >= base * 1.5:
        return "🔥 fort"
    if m >= base * 1.1:
        return "👍 au-dessus de la moyenne"
    if m >= base * 0.8:
        return "😐 dans la moyenne"
    return "🧊 en dessous"


def main(path):
    rows = load()
    brefs = [r for r in rows if "bref" in r["section"].lower()] or rows
    base = statistics.median(r["taux"] for r in brefs)
    text = Path(path).read_text(encoding="utf-8")
    text = re.sub(r"\n📊 Potentiel :[^\n]*", "", text)
    out = []
    for line in text.split("\n"):
        out.append(line)
        m = re.match(r"^\S+ \*\*(.+?)\*\* \[Lien\]\((\S+?)\)", line)
        if not m:
            continue
        words, dom = set(norm(m.group(1))), urlparse(m.group(2)).netloc.replace("www.", "")
        th = themes(words)
        sims = sorted(brefs, key=lambda r: score(words, th, dom, r), reverse=True)[:5]
        sims = [r for r in sims if score(words, th, dom, r) > 0.05]
        if len(sims) < 2:
            out.append(f"📊 Potentiel : pas assez de liens comparables (médiane des brefs : {fr(base)} %).")
            continue
        med = statistics.median(r["taux"] for r in sims)
        ex = " ; ".join(f"« {r['titre'][:50]} » {fr(r['taux'])} %" for r in sims[:3])
        out.append(f"📊 Potentiel : {verdict(med, base)} — liens similaires à {fr(med)} % de clic "
                   f"(médiane des brefs : {fr(base)} %). Ex. : {ex}")
    Path(path).write_text("\n".join(out), encoding="utf-8")
    print(f"Potentiel ajouté (médiane brefs {fr(base)} %, {len(brefs)} liens d'historique)")


if __name__ == "__main__":
    main(sys.argv[1])
