# -*- coding: utf-8 -*-
"""Assemblage du document : la classe Tree compose les mixins de rendu et
produit la page complète (masthead → légendes → arbre → album → carte →
panneaux → footer → fiche personne → lightbox)."""

from . import assets
from .cards import CardsMixin
from .geomap import GeoMapMixin
from .modal import ModalMixin
from .panels import PanelsMixin
from .treeview import TreeViewMixin
from .util import esc


class Tree(CardsMixin, TreeViewMixin, PanelsMixin, ModalMixin, GeoMapMixin):
    def __init__(self, data):
        self.data = data
        self.people = {p["id"]: p for p in data["people"]}
        self.unions = {u["id"]: u for u in data["unions"]}
        self.sources = {s["id"]: s for s in data["sources"]}
        self.R = data["meta"]["rendering"]
        # tout id qui est partenaire d'une union = un ancêtre (a sa propre carte de couple) ;
        # les enfants qui n'y figurent pas sont des collatéraux (frères/sœurs à afficher).
        self.partner_ids = {pid for u in data["unions"] for pid in u["partners"]}

    # ----- whole document ---------------------------------------------------
    def render(self):
        R = self.R
        h = R.get("headline", {})
        foot = R.get("footer", [])
        body = []
        body.append('<body>')
        body.append('<div class="sheet">')
        body.append("""
  <header class="masthead">
    <p class="eyebrow">%s</p>
    <h1><span class="em">%s</span> <span class="amp">&amp;</span> <span class="em">%s</span></h1>
    <p class="route">%s</p>
    <div class="rule"></div>
  </header>""" % (esc(R.get("eyebrow", "")), esc(h.get("left", "")),
                  esc(h.get("right", "")), R.get("route", "")))
        body.append("""
  <div class="legend">
    <span><i class="chip doc"></i> Documenté — acte officiel</span>
    <span><i class="chip prob"></i> Probable — index Geneteka</span>
    <span><i class="chip fam"></i> Mémoire familiale</span>
    <span><i class="chip unk"></i> À retrouver</span>
  </div>""")
        n_ext = sum(1 for p in self.data["people"] if p.get("tier") == "extended")
        tree_markup = self.tree_html()  # peuple aussi self._branch_name
        bn = getattr(self, "_branch_name", {})
        if len(bn) == 2:
            body.append(
                '<div class="branch-legend">'
                '<span class="s0">lignée <b>%s</b></span>'
                '<span class="s1">lignée <b>%s</b></span>'
                '</div>' % (esc(bn.get("s0", "")), esc(bn.get("s1", ""))))
        body.append(tree_markup)
        if n_ext:
            # bouton global EN BAS de l'arbre (chaque génération a en plus son propre petit bouton)
            body.append(
                '<div class="tree-toggle"><button class="toggle-btn" id="showAllBtn" aria-expanded="false">'
                '<span class="tg-ic">⊕</span> Afficher toutes les familles alliées '
                '(Lesire, Léonard, Dufour…)</button></div>')
        body.append(assets.tree_js())
        body.append(self.gallery_html())
        body.append(self.map_html())
        sp = self.surname_panel()
        if sp:
            body.append('<div style="margin-top:52px;">%s</div>' % sp)
        hc = self.history_cards()
        if hc:
            body.append('<div style="margin-top:52px;">%s</div>' % hc)
        body.append('<div style="margin-top:52px;">%s</div>' % self.sources_panel())
        body.append("""
  <footer>
    <span class="seal">&#10086;</span>
    %s
  </footer>""" % "<br>\n    ".join(esc(line) for line in foot))
        body.append('</div>')  # .sheet
        body.append(self.person_modal_html())
        body.append(self.lightbox_html())
        body.append('</body>')
        body.append('</html>')
        return assets.head_html() + "\n".join(body) + "\n"
