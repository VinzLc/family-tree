# -*- coding: utf-8 -*-
"""Cartes de personnes : carte de couple, carte frère/sœur, groupes de collatéraux."""
from .constants import CONF_CLASS
from .util import esc, fr_date, short_place


class CardsMixin:
    # ----- auto-generation fallbacks (used when a person has no display.*) ---
    def auto_meta(self, p):
        lines, ev = [], {e["type"]: e for e in p.get("events", [])}
        sex_e = "e" if p.get("sex") == "F" else ""
        b = ev.get("birth") or ev.get("baptism")
        if b and b.get("date"):
            prep = "en" if len(str(b["date"])) == 4 else "le"
            verb = "né%s" if b.get("type", "birth") == "birth" else "baptisé%s"
            lines.append((verb + " %s <span class=\"yr\">%s</span>")
                         % (sex_e, prep, fr_date(b["date"])))
        place = (b or {}).get("place")
        if place:
            lines.append(esc(short_place(place)))
        occ = ev.get("occupation")
        if occ and occ.get("value"):
            lines.append("<em>%s</em>" % esc(occ["value"]))
        d = ev.get("death")
        if d and d.get("date"):
            lines.append("† <span class=\"yr\">%s</span>" % fr_date(d["date"]))
        return "<br>".join(lines)

    def auto_role(self, p):
        u = self.unions.get((p.get("parents") or {}).get("unionId") or "")
        if u and u.get("children"):
            child = self.people.get(u["children"][0])
            if child:
                g = child["names"].get("given") or child["names"]["surname"]
                return ("Fille de " if p.get("sex") == "F" else "Fils de ") + esc(g)
        return ""

    def auto_src(self, p):
        seen, labels = set(), []
        for e in p.get("events", []):
            for sid in e.get("sources", []):
                lbl = self.sources.get(sid, {}).get("shortLabel")
                if lbl and lbl not in seen:
                    seen.add(lbl)
                    labels.append(esc(lbl))
        return " · ".join(labels[:3])

    def card_class(self, p):
        disp = p.get("display") or {}
        conf = disp.get("confidence")
        if not conf:
            conf = (p.get("parents") or {}).get("confidence") or "unknown"
            if conf == "unknown":
                for e in p.get("events", []):
                    if e.get("confidence") == "documented":
                        conf = "documented"
                        break
        return CONF_CLASS.get(conf, "unk")

    # ----- card + union rendering -------------------------------------------
    def person_card(self, pid, focal=False):
        p = self.people[pid]
        disp = p.get("display") or {}
        cls = "person focal" if focal else "person %s" % self.card_class(p)
        out = ['<div class="%s" data-pid="%s" tabindex="0">' % (cls, esc(pid))]
        # corps (haut) : portrait + nom + repères + rôle ; la source est épinglée en bas
        # pour que toutes les cartes partagent une hauteur unique sans « trou » disgracieux.
        out.append('<div class="p-body">')
        port = p.get("portrait")
        if port:
            out.append('<img class="cameo" src="%s" alt="%s">'
                       % (port["file"], esc(port.get("alt", ""))))
        given = p["names"].get("given") or "N."
        out.append('<p class="nm">%s %s</p>' % (esc(given), esc(p["names"]["surname"])))
        meta = disp.get("meta", self.auto_meta(p))
        if meta:
            out.append('<div class="meta">%s</div>' % meta)
        role = disp.get("role", self.auto_role(p))
        if role:
            out.append('<span class="role">%s</span>' % role)
        out.append('</div>')  # p-body
        src = disp.get("src", self.auto_src(p))
        if src:
            out.append('<span class="src">%s</span>' % src)
        out.append('</div>')
        return "".join(out)

    def collateral_sibs_for(self, pid):
        """Frères/sœurs d'UNE personne : les autres enfants de son union parentale qui ne
        se sont pas eux-mêmes mariés dans l'arbre. Rendus À CÔTÉ de la personne (même
        génération), du côté extérieur de son couple."""
        pu = (self.people.get(pid, {}).get("parents") or {}).get("unionId")
        if not pu or pu not in self.unions:
            return []
        return [c for c in self.unions[pu].get("children", [])
                if c != pid and c not in self.partner_ids and c in self.people]

    def sib_group_html(self, sibs, side, label=None):
        n_m = sum(1 for c in sibs if self.people[c].get("sex") == "M")
        n_f = len(sibs) - n_m
        if label:
            lbl = esc(label)
        elif n_m and n_f:
            lbl = "frères &amp; sœurs"
        elif n_f:
            lbl = "sœur" if n_f == 1 else "sœurs"
        else:
            lbl = "frère" if n_m == 1 else "frères"
        out = ['<div class="sib-group %s"><span class="sib-lbl">%s</span>' % (side, lbl)]
        for c in sibs:
            out.append(self.sibling_card(c))
        out.append('</div>')
        return "".join(out)

    def union_stack(self, uid):
        u = self.unions[uid]
        disp = u.get("display") or {}
        focal = disp.get("focal", False)
        partners = u["partners"]
        stack_cls = "stack ext" if u.get("tier") == "extended" else "stack"
        out = ['<div class="%s"><div class="union-row">' % stack_cls]
        # cousins « épinglés » par exception (treeCousin.besideUnion) → tout à gauche,
        # reliés par JS à la carte de leur parent collatéral (linkTo), pas à une union
        cousins = [p["id"] for p in self.data["people"]
                   if (p.get("treeCousin") or {}).get("besideUnion") == uid]
        if cousins:
            lbl = (self.people[cousins[0]].get("treeCousin") or {}).get("label", "cousin")
            out.append(self.sib_group_html(cousins, "left", label=lbl))
        # frères/sœurs du 1ᵉʳ partenaire → à sa gauche (côté extérieur)
        left_sibs = self.collateral_sibs_for(partners[0])
        if left_sibs:
            out.append(self.sib_group_html(left_sibs, "left"))
        out.append('<div class="union-core" data-uid="%s">' % esc(uid))
        if focal and len(partners) == 2:
            out.append('<div class="focal-band">')
            out.append(self.person_card(partners[0], focal=True))
            out.append('<div class="union-glyph" style="font-size:21px;">&#10086;</div>')
            out.append(self.person_card(partners[1], focal=True))
            out.append('</div>')
            mt = disp.get("marriageTag")
            if mt:
                out.append('<p class="marriage-tag">⚭ %s</p>' % mt)
        elif len(partners) == 2:
            out.append('<div class="couple">')
            out.append(self.person_card(partners[0]))
            out.append('<div class="union-glyph">⚭</div>')
            out.append(self.person_card(partners[1]))
            out.append('</div>')
            mt = disp.get("marriageTag")
            if mt:
                out.append('<p class="marriage-tag">⚭ %s</p>' % mt)
        else:
            out.append(self.person_card(partners[0]))
        out.append('</div>')  # union-core
        # frères/sœurs du 2ᵉ partenaire → à sa droite (côté extérieur)
        if len(partners) == 2:
            right_sibs = self.collateral_sibs_for(partners[1])
            if right_sibs:
                out.append(self.sib_group_html(right_sibs, "right"))
        out.append('</div></div>')  # union-row, stack
        return "".join(out)

    def sibling_card(self, pid):
        p = self.people[pid]
        disp = p.get("display") or {}
        ev = {e["type"]: e for e in p.get("events", [])}
        by = str(ev["birth"]["date"])[:4] if ev.get("birth") and ev["birth"].get("date") else ""
        dy = str(ev["death"]["date"])[:4] if ev.get("death") and ev["death"].get("date") else ""
        given = p["names"].get("given") or "N."
        out = ['<div class="person sib %s" data-pid="%s" tabindex="0">'
               % (self.card_class(p), esc(pid))]
        out.append('<p class="nm">%s %s</p>' % (esc(given), esc(p["names"]["surname"])))
        line = ""
        if by or dy:
            line = '<span class="yr">%s–%s</span>' % (by, dy)
        blob = (disp.get("role", "") or "") + " " + (p.get("notes", "") or "")
        if "Mort pour la France" in blob:
            line += '<span class="sib-tag">✝ Mort pour la France</span>'
        if disp.get("tag"):
            line += '<span class="sib-tag">%s</span>' % esc(disp["tag"])
        if line:
            out.append('<div class="meta">%s</div>' % line)
        out.append('</div>')
        return "".join(out)
