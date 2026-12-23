# -*- coding: utf-8 -*-
"""Constantes partagées : libellés français, classes de confiance, catégories."""

MONTHS = [None, "janvier", "février", "mars", "avril", "mai", "juin",
          "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
CONF_CLASS = {"documented": "doc", "probable": "prob", "inferred": "prob",
              "unknown": "unk", "family": "fam"}
PRIORITY = {"high": 0, "medium": 1, "low": 2}
# Termes d'ascendance au-delà des arrière-grands-parents (génération n)
AIEUL_TERMS = {4: "Trisaïeuls", 5: "Quadrisaïeuls", 6: "Quintaïeuls", 7: "Sextaïeuls",
               8: "Septaïeuls", 9: "Octaïeuls", 10: "Nonaïeuls", 11: "Décaïeuls",
               12: "Undécaïeuls", 13: "Duodécaïeuls"}
EVENT_LABELS = {"birth": "Naissance", "baptism": "Baptême", "death": "Décès",
                "occupation": "Profession", "military": "Service militaire",
                "residence": "Résidence", "marriage": "Mariage", "religion": "Religion",
                "civic": "Vie communale"}
CONF_LABEL = {"documented": "Documenté · acte", "probable": "Probable · index/arbre",
              "inferred": "Déduit", "family": "Mémoire familiale", "unknown": "À retrouver"}

# regroupement des sources par famille de documents (catégories repliables)
SRC_CATEGORIES = [
    ("census", "Recensements"),
    ("civil-record", "Actes d'état civil"),
    ("parish-record", "Registres paroissiaux"),
    ("military-record", "Registres militaires"),
    ("migration", "Émigration & identité"),
    ("land-record", "Cadastre & biens"),
    ("doleances", "Cahiers de doléances — 1789"),
    ("press-index", "Presse & bases en ligne"),
    ("compiled", "Arbres & compilations"),
    ("other", "Autres documents"),
]
SRC_TYPE_TO_CAT = {
    "census": "census",
    "civil-record": "civil-record",
    "parish-record": "parish-record",
    "military-record": "military-record",
    "passport": "migration", "identity-document": "migration",
    "land-record": "land-record",
    "assembly-record": "doleances",
    "press": "press-index", "index-database": "press-index",
    "family-tree": "compiled", "compiled-tree": "compiled",
    "compiled-document": "compiled",
}
