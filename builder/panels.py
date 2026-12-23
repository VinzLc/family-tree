# -*- coding: utf-8 -*-
"""Panneaux du bas de page : sources, graphie du nom, encarts historiques,
pistes de recherche, album (galerie) et lightbox partagée."""
import json
import re
from urllib.parse import quote

from . import assets
from .constants import EVENT_LABELS, PRIORITY, SRC_CATEGORIES, SRC_TYPE_TO_CAT
from .imgsize import dim_attrs
from .util import esc

LIGHTBOX_HTML = (
    '<div class="lb-backdrop" id="lb" aria-hidden="true">\n'
    '<span class="lb-close" id="lbClose" role="button" aria-label="Fermer">×</span>\n'
    '<div class="lb-stage" id="lbStage">\n'
    '<figure class="lb-figure"><img id="lbImg" src="" alt="">'
    '<div class="lb-thumbs" id="lbThumbs" hidden></div>'
    '<figcaption class="lb-cap" id="lbCap"></figcaption>'
    '<a class="lb-dl" id="lbDl" href="" download>⤓ Télécharger</a></figure>\n'
    '<aside class="lb-trans" id="lbTrans" hidden>'
    '<h3>Transcription</h3>'
    '<p class="lb-trans-doc" id="lbTransDoc"></p>'
    '<div class="lb-trans-tabs" id="lbTransTabs" hidden>'
    '<button type="button" id="lbTabMod" class="active">Modernisé</button>'
    '<button type="button" id="lbTabOrig">Texte d\'époque</button></div>'
    '<div class="lb-trans-body" id="lbTransBody"></div>'
    '<p class="lb-trans-note" id="lbTransNote"></p></aside>\n'
    '</div>\n'
    '</div>\n')


class PanelsMixin:
    @staticmethod
    def is_image_file(f):
        return bool(f) and f.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp"))

    @staticmethod
    def source_sort_key(s):
        """Clé de tri chronologique d'une source : eventDate si présent, sinon
        première année plausible trouvée dans les métadonnées ; les pièces sans
        date repérable sont renvoyées en fin de catégorie."""
        d = s.get("eventDate")
        if d:
            parts = str(d).split("-")
            y = parts[0].zfill(4)
            m = (parts[1] if len(parts) > 1 else "00").zfill(2)
            day = (parts[2] if len(parts) > 2 else "00").zfill(2)
            return (0, "%s-%s-%s" % (y, m, day))
        text = " ".join(str(s.get(k, "")) for k in
                        ("coverage", "citation", "title", "shortLabel", "note"))
        mm = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", text)
        if mm:
            return (0, "%s-00-00" % mm.group(1))
        return (1, "9999-99-99")

    def source_concerns_index(self):
        """Index inversé : id de source -> « qui est concerné et pourquoi »,
        déduit des événements (personnes et unions) qui citent la source.
        Un champ manuel `concerns` sur la source prend le pas sur l'auto."""
        if getattr(self, "_concerns_idx", None) is not None:
            return self._concerns_idx
        idx = {}

        def add(sid, name, what):
            idx.setdefault(sid, {}).setdefault(name, [])
            if what and what not in idx[sid][name]:
                idx[sid][name].append(what)

        for p in self.data["people"]:
            nm = ((p["names"].get("given") or "") + " " + p["names"]["surname"]).strip()
            for e in p.get("events", []):
                lab = EVENT_LABELS.get(e.get("type"), e.get("type") or "").lower()
                for sid in e.get("sources", []):
                    add(sid, nm, lab)
        for u in self.data["unions"]:
            if not u["partners"]:
                continue
            names = " × ".join(self.full_name(x) for x in u["partners"])
            for e in u.get("events", []):
                if e.get("type") == "marriage":
                    for sid in e.get("sources", []):
                        add(sid, names, "mariage")
        self._concerns_idx = {
            sid: [(nm, whats) for nm, whats in people.items()]
            for sid, people in idx.items()
        }
        return self._concerns_idx

    def source_concerns_text(self, s):
        manual = s.get("concerns")
        if manual:
            return manual
        parts = self.source_concerns_index().get(s["id"])
        if not parts:
            return ""
        MAXP = 4
        chunks = ["%s (%s)" % (nm, ", ".join(whats)) for nm, whats in parts[:MAXP]]
        more = len(parts) - MAXP
        if more > 0:
            chunks.append("et %d autre%s" % (more, "s" if more > 1 else ""))
        return "Concerne %s." % " · ".join(chunks)

    def source_li(self, s):
        detail = "; ".join(x for x in (s.get("repository"), s.get("citation"),
                                       s.get("coverage")) if x)
        f = s.get("file")
        href = f if (f and f.startswith("http")) else (quote(f) if f else "")
        if f and self.is_image_file(f):
            # scan d'origine -> ouverture en popup (lightbox) + téléchargement
            name = ('<a class="doc-name doc-img" href="%s" data-cap="%s">%s</a>'
                    % (esc(href), esc(s["title"]), esc(s["title"])))
        elif f:
            # lien externe (URL Geneteka) ou PDF -> nouvel onglet
            name = ('<a class="doc-name" href="%s" target="_blank" rel="noopener">%s</a>'
                    % (esc(href), esc(s["title"])))
        else:
            name = '<span class="doc-name">%s</span>' % esc(s["title"])
        flag = ('<span class="doc-transflag">✎ transcription</span>'
                if s.get("transcription") else "")
        nviews = 1 + len([a for a in (s.get("annexes") or [])
                          if self.is_image_file(a.get("file"))]) if f and self.is_image_file(f) else 0
        views = ('<span class="doc-transflag">🖽 %d vues</span>' % nviews) if nviews > 1 else ""
        who = self.source_concerns_text(s)
        who_html = ('<span class="doc-concerns">%s</span>' % esc(who)) if who else ""
        return '<li>%s%s%s — %s.%s</li>' % (name, flag, views, esc(detail), who_html)

    def sources_panel(self):
        groups = {}
        for s in self.data["sources"]:
            cat = SRC_TYPE_TO_CAT.get(s.get("type"), "other")
            groups.setdefault(cat, []).append(s)
        blocks = []
        for key, label in SRC_CATEGORIES:
            items = groups.get(key)
            if not items:
                continue
            items = sorted(items, key=self.source_sort_key)
            lis = "\n".join(self.source_li(s) for s in items)
            trans = sum(1 for s in items if s.get("transcription"))
            meta = ('<span class="src-cat-meta">%d ✎</span>' % trans) if trans else ""
            blocks.append(
                '<details class="src-cat">\n'
                '<summary><span class="src-cat-name">%s</span>%s'
                '<span class="src-cat-count">%d</span></summary>\n'
                '<ul>\n%s\n</ul>\n</details>' % (esc(label), meta, len(items), lis))
        total = len(self.data["sources"])
        return ('<div class="panel">\n<h2>Sources utilisées</h2>\n'
                '<p class="src-intro">%d documents classés par type — '
                'cliquez une catégorie pour la déployer.</p>\n%s\n</div>'
                % (total, "\n".join(blocks)))

    def surname_panel(self):
        """Panneau « histoire d'une graphie » : frise des attestations du nom
        (le Clercq → Leclercq) + signature autographe de 1789 en illustration."""
        sh = self.data.get("surnameHistory")
        if not sh:
            return ""
        rows = []
        for a in sh.get("attestations", []):
            cls = "joined" if a.get("joined") else "sep"
            tag = "soudé" if a.get("joined") else "2 mots"
            rows.append(
                '<tr><td class="nh-yr">%s</td>'
                '<td><span class="nh-form %s">« %s »</span>'
                '<span class="nh-tag %s">%s</span><br>'
                '<span class="nh-doc">%s</span></td></tr>'
                % (esc(a["year"]), cls, esc(a["form"]), cls, tag, esc(a["doc"])))
        sig = sh.get("signature")
        fig = ""
        if sig:
            full = sig.get("full", sig["file"])
            href = quote(full) if not full.startswith("http") else full
            fig = ('<figure class="nh-sig">'
                   '<a class="doc-img" href="%s" data-cap="%s">'
                   '<img src="%s" alt="%s" loading="lazy" decoding="async"%s></a>'
                   '<figcaption>%s</figcaption></figure>'
                   % (esc(href), esc(sig.get("caption", "")), esc(quote(sig["file"])),
                      esc(sig.get("alt", "")), dim_attrs(sig["file"]),
                      esc(sig.get("caption", ""))))
        paras = "\n".join('<p class="nh-p">%s</p>' % p for p in sh.get("paragraphs", []))
        return ('<div class="panel name-hist">\n<h2>%s</h2>\n'
                '<p class="nh-intro">%s</p>\n'
                '<div class="nh-flex">\n<table class="nh-table">%s</table>\n%s\n</div>\n'
                '%s\n</div>'
                % (esc(sh["title"]), esc(sh.get("intro", "")), "".join(rows), fig, paras))

    def history_cards(self):
        """Encarts historiques (`historyCards`) : récits contextuels — frise de
        dates + paragraphes + éventuelle figure (détail dans img/ ouvrant le
        scan complet en lightbox). Même ossature visuelle que surname_panel."""
        out = []
        for c in self.data.get("historyCards", []):
            rows = []
            for r in c.get("timeline", []):
                cls = "hn-tx strong" if r.get("strong") else "hn-tx"
                rows.append(
                    '<tr><td class="nh-yr">%s</td><td class="%s">%s</td></tr>'
                    % (esc(r["date"]), cls, esc(r["text"])))
            figs = c.get("figures") or ([c["figure"]] if c.get("figure") else [])
            parts = []
            for f in figs:
                full = f.get("full", f["file"])
                href = full if full.startswith("http") else quote(full)
                parts.append('<figure class="nh-sig">'
                             '<a class="doc-img" href="%s" data-cap="%s">'
                             '<img src="%s" alt="%s" loading="lazy" decoding="async"%s></a>'
                             '<figcaption>%s</figcaption></figure>'
                             % (esc(href), esc(f.get("caption", "")), esc(quote(f["file"])),
                                esc(f.get("alt", "")), dim_attrs(f["file"]),
                                esc(f.get("caption", ""))))
            # plusieurs figures -> colonne unique à côté de la frise
            fig = ('<div class="nh-figs">%s</div>' % "".join(parts)
                   if len(parts) > 1 else "".join(parts))
            paras = "\n".join('<p class="nh-p">%s</p>' % esc(p)
                              for p in c.get("paragraphs", []))
            out.append(
                '<div class="panel hist">\n<h2>%s</h2>\n'
                '<p class="nh-intro">%s</p>\n'
                '<div class="nh-flex">\n<table class="nh-table">%s</table>\n%s\n</div>\n'
                '%s\n</div>'
                % (esc(c["title"]), esc(c.get("intro", "")), "".join(rows), fig, paras))
        return "\n".join(out)

    def research_panel(self):
        qs = sorted(self.data.get("researchQuestions", []),
                    key=lambda q: PRIORITY.get(q.get("priority"), 9))
        lis = ['<li><b>%s</b> %s</li>' % (esc(q["question"]), esc(q.get("rationale", "")))
               for q in qs]
        return ("<div class=\"panel q\">\n<h2>À retrouver — prochaines pistes</h2>\n<ul>\n%s\n</ul>\n</div>"
                % "\n".join(lis))

    def gallery_html(self):
        g = self.data.get("gallery")
        if not g:
            return ""
        figs = []
        for it in g["items"]:
            figs.append(
                '<figure>\n<img src="%s" alt="%s" data-full="%s" data-cap="%s"'
                ' loading="lazy" decoding="async"%s>\n'
                '<figcaption>%s\n<span class="cap-note">%s</span></figcaption>\n</figure>'
                % (it["file"], esc(it.get("alt", "")), it.get("full", it["file"]),
                   it.get("caption", ""), dim_attrs(it["file"]),
                   it.get("caption", ""), it.get("note", "")))
        return ('<div class="gallery">\n<h2 class="gallery-title">%s</h2>\n'
                '<p class="gallery-sub">%s</p>\n<div class="gallery-grid">\n%s\n</div>\n</div>'
                % (esc(g["title"]), esc(g.get("subtitle", "")), "\n".join(figs)))

    def lightbox_html(self):
        has_img_src = any(self.is_image_file(s.get("file")) for s in self.data["sources"])
        if not self.data.get("gallery") and not has_img_src:
            return ""
        # Table des documents, indexée par l'URL du scan principal (= href des liens de source).
        # Contient la transcription et la liste des vues (image principale + annexes).
        docs = {}
        for s in self.data["sources"]:
            f = s.get("file")
            if not (f and self.is_image_file(f)):
                continue
            annexes = [a for a in (s.get("annexes") or [])
                       if self.is_image_file(a.get("file"))]
            if not s.get("transcription") and not annexes:
                continue
            imgs = [{"u": quote(f), "c": s.get("title", "")}]
            for a in annexes:
                imgs.append({"u": quote(a["file"]), "c": a.get("caption", "")})
            docs[quote(f)] = {"t": s.get("transcription", ""), "d": s.get("title", ""),
                              "o": s.get("transcriptionOriginal", ""),
                              "n": s.get("transcriptionNote", ""), "imgs": imgs}
        return LIGHTBOX_HTML + assets.lightbox_js(json.dumps(docs, ensure_ascii=False))
