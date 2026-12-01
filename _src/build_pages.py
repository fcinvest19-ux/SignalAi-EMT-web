#!/usr/bin/env python3
"""Génère les pages chiffrées du site depuis leur gabarit et leur fichier de constantes (S358.1).

Pourquoi : un chiffre public ne doit exister qu'à un seul endroit, avec sa définition et sa source.
Le gabarit _src/<page>.html porte des marqueurs {{cle}} ; la valeur affichée vient de
_src/chiffres-<page>.json (champ « affichage »). La page publiée à la racine est le résultat.

Usage :
  python3 _src/build_pages.py           # régénère les pages
  python3 _src/build_pages.py --check   # échoue si une page publiée diverge de son gabarit + JSON
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
PAGES = ["cabinets-retournement", "cabinets-performance"]
MARQUEUR = re.compile(r"\{\{([a-z0-9_]+)\}\}")


def rendre(page: str) -> str:
    gabarit = (SRC / f"{page}.html").read_text(encoding="utf-8")
    chiffres = json.loads((SRC / f"chiffres-{page}.json").read_text(encoding="utf-8"))["chiffres"]
    inconnues = sorted({c for c in MARQUEUR.findall(gabarit) if c not in chiffres})
    if inconnues:
        sys.exit(f"{page} : clés absentes du JSON : {', '.join(inconnues)}")
    inutilisees = sorted(set(chiffres) - set(MARQUEUR.findall(gabarit)))
    if inutilisees:
        print(f"{page} : clés du JSON non utilisées : {', '.join(inutilisees)}", file=sys.stderr)
    return MARQUEUR.sub(lambda m: chiffres[m.group(1)]["affichage"], gabarit)


def main() -> None:
    verifier = "--check" in sys.argv
    ecarts = []
    for page in PAGES:
        html = rendre(page)
        cible = ROOT / f"{page}.html"
        if verifier:
            if cible.read_text(encoding="utf-8") != html:
                ecarts.append(page)
        else:
            cible.write_text(html, encoding="utf-8")
            print(f"{cible.name} régénérée")
    if ecarts:
        sys.exit(f"Pages divergentes de leur gabarit + JSON : {', '.join(ecarts)} — lancer python3 _src/build_pages.py")
    if verifier:
        print("OK : pages conformes au fichier de constantes")


if __name__ == "__main__":
    main()
