# -*- coding: utf-8 -*-
"""builder — le générateur de la V1 : genealogie.json -> v1.html.

(index.html est la page d'accueil, écrite à la main : le générateur n'y touche pas.)

Découpage :
  constants.py  libellés français, classes de confiance, catégories de sources
  util.py       esc / fr_date / short_place / haversine_km
  assets.py     chargement + inline des fichiers assets/ (CSS, JS)
  cards.py      cartes de personnes (couples, frères/sœurs, cousins épinglés)
  treeview.py   générations (BFS), lignées, rangées de l'arbre, liens FATREE
  panels.py     sources, graphie, encarts historiques, galerie, lightbox
  modal.py      fiche personne (FAPEOPLE + popup)
  geomap.py     carte Leaflet (FAMAP : lieux, migration, route d'émigration)
  page.py       classe Tree : composition des mixins + render()
"""
import json
import os

from .page import Tree  # noqa: F401  (ré-export public)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "genealogie.json")
OUT_PATH = os.path.join(ROOT, "v1.html")


def main(argv=None):
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)
    if "--check" in argv:
        from .check import main_check
        return main_check(data)
    html = Tree(data).render()
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print("Généré : %s (%d caractères) depuis %s"
          % (os.path.basename(OUT_PATH), len(html), os.path.basename(DATA_PATH)))
