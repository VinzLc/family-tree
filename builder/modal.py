# -*- coding: utf-8 -*-
"""Fiche personne (popup) : détail par personne -> JSON FAPEOPLE + rendu client."""
import json
from urllib.parse import quote

from . import assets
from .constants import CONF_LABEL, EVENT_LABELS
from .util import esc, fr_date, short_place

MODAL_HTML = (
    '<div class="pcard-backdrop" id="pcard" aria-hidden="true">\n'
    '<div class="pcard" id="pcardBox" role="dialog" aria-modal="true">\n'
    '<button class="pcard-close" id="pcardClose" aria-label="Fermer">×</button>\n'
    '<div class="pcard-head">'
    '<div><span class="pcard-conf" id="pcConf"></span>'
    '<h3 class="pcard-name" id="pcName"></h3>'
    '<p class="pcard-role" id="pcRole"></p></div></div>\n'
    '<div id="pcBody"></div>\n</div>\n</div>\n')


class ModalMixin:
    def full_name(self, pid):
        p = self.people.get(pid)
        if not p:
            return "?"
        return ((p["names"].get("given") or "N.") + " " + p["names"]["surname"]).strip()

    def person_detail(self, pid):
        p = self.people[pid]
        disp = p.get("display") or {}
        nm = self.full_name(pid)
        married = p["names"].get("marriedSurname")
        sub = ""
        if married and married != p["names"]["surname"]:
            sub = "épouse %s" % esc(married)
        var = [v for v in p["names"].get("variants", []) if v]
        if var:
            sub = (sub + " · " if sub else "") + "aussi : " + esc(" / ".join(var))
        # life events -> structured {l, v, n}
        evs, srcids = [], []
        for e in p.get("events", []):
            t = e.get("type")
            lab = EVENT_LABELS.get(t, (t or "").capitalize())
            if t in ("birth", "baptism", "death"):
                bits = []
                if e.get("date"):
                    bits.append('<span class="yr">%s</span>' % esc(fr_date(e["date"])))
                if e.get("place"):
                    bits.append(esc(short_place(e["place"])))
                v = " · ".join(bits)
            else:
                v = esc(e.get("value", "")) or (esc(short_place(e.get("place", ""))) if e.get("place") else "")
            evs.append({"l": lab, "v": v, "n": esc(e.get("note", ""))})
            srcids += e.get("sources", [])
        # family : parents + unions(spouse, marriage, children)
        parents = ""
        puid = (p.get("parents") or {}).get("unionId")
        if puid and puid in self.unions:
            parents = " &amp; ".join(esc(self.full_name(x)) for x in self.unions[puid]["partners"])
        fam = []
        for u in self.data["unions"]:
            if pid in u["partners"]:
                spouse = [self.full_name(x) for x in u["partners"] if x != pid]
                mev = next((e for e in u.get("events", []) if e.get("type") == "marriage"), None)
                line = ""
                if spouse:
                    line = "× <b>%s</b>" % esc(spouse[0])
                if mev:
                    md = fr_date(mev.get("date")) if mev.get("date") else ""
                    mp = short_place(mev.get("place")) if mev.get("place") else ""
                    tail = " · ".join(x for x in (md, mp) if x)
                    if tail:
                        line += (" — " if line else "Mariage ") + esc(tail)
                kids = [self.full_name(x) for x in u.get("children", [])]
                if kids:
                    line += '<span class="kids"><br>enfant(s) : %s</span>' % esc(", ".join(kids))
                if line:
                    fam.append(line)
        # sources (uniques, dans l'ordre d'apparition)
        srcs, seen = [], set()
        for sid in srcids:
            s = self.sources.get(sid)
            if not s or sid in seen:
                continue
            seen.add(sid)
            f = s.get("file")
            href = f if (f and f.startswith("http")) else (quote(f) if f else "")
            srcs.append({"label": esc(s.get("shortLabel") or s["title"]),
                         "href": href, "img": bool(f and self.is_image_file(f))})
        # descendance d'un collatéral (branche non prolongée dans l'arbre ascendant)
        desc = ""
        dd = p.get("descendants")
        if dd:
            rows = []
            for c in dd.get("children", []):
                yr = fr_date(c["date"]) if c.get("date") else ""
                rows.append('<div class="pd-desc-row"><span class="pd-desc-n">%s</span>'
                            '<span class="pd-desc-d">%s</span></div>'
                            % (esc(c["name"]), esc(yr)))
            head = ('<p class="pd-desc-sp">× <b>%s</b></p>' % esc(dd["spouse"])) if dd.get("spouse") else ""
            foot = ('<p class="pd-desc-note">%s</p>' % esc(dd["note"])) if dd.get("note") else ""
            desc = head + "".join(rows) + foot
        port = p.get("portrait")
        return {
            "name": esc(nm), "sub": sub, "desc": desc,
            "conf": CONF_LABEL.get(disp.get("confidence") or "", ""),
            "cls": self.card_class(p),
            "role": disp.get("role", self.auto_role(p)) or "",
            "portrait": (quote(port["file"]) if port else ""),
            "given": esc(p["names"].get("given") or p["names"].get("surname") or ""),
            "photoAlt": esc((port or {}).get("alt", "")),
            "events": evs, "parents": parents, "unions": fam,
            "notes": esc(p.get("notes", "")), "sources": srcs,
        }

    def person_modal_html(self):
        data = {pid: self.person_detail(pid) for pid in self.people}
        return MODAL_HTML + assets.person_modal_js(json.dumps(data, ensure_ascii=False))
