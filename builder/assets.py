# -*- coding: utf-8 -*-
"""Chargement des assets front (assets/) et assemblage des blocs <style>/<script>.

Les fichiers CSS/JS vivent dans assets/ pour être éditables avec la coloration
syntaxique ; ils sont inlinés au build pour que index.html reste autoporteur.
Les deux scripts « à données » (lightbox, fiche personne) sont des gabarits :
__FADOCS__ / __FAPEOPLE__ y sont remplacés par le JSON généré.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")


def _read(name):
    with open(os.path.join(ASSETS_DIR, name), encoding="utf-8") as f:
        return f.read()


def head_html():
    """<head> complet : gabarit + feuille de style inlinée."""
    return _read("head.html") + "<style>\n" + _read("styles.css") + "</style>\n</head>\n"


def tree_js():
    return "<script>\n" + _read("tree.js") + "</script>"


def map_init_js():
    return "<script>\n" + _read("map-init.js") + "</script>"


def lightbox_js(docs_json):
    return "<script>\n" + _read("lightbox.js").replace("__FADOCS__", docs_json) + "</script>"


def person_modal_js(people_json):
    return "<script>\n" + _read("person-modal.js").replace("__FAPEOPLE__", people_json) + "</script>"
