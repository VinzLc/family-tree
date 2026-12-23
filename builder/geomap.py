# -*- coding: utf-8 -*-
"""Carte Leaflet : agrégation des événements par lieu, migration, route d'émigration."""
import json

from . import assets
from .util import esc, haversine_km


class GeoMapMixin:
    def map_data(self):
        places = self.data.get("places", {})
        if not places:
            return {"places": [], "migration": []}
        agg = {k: [] for k in places}

        def match(text):
            if not text:
                return None
            t = text.lower()
            for k, pl in places.items():
                for a in pl.get("aliases", []):
                    if a.lower() in t:
                        return k
            return None

        LABELS = {"birth": "naissance", "baptism": "baptême",
                  "death": "décès", "residence": "résidence"}

        def line(name, label, y):
            tail = ' <span class="yr">%s</span>' % y if y else ""
            return "%s — %s%s" % (esc(name), label, tail)

        for p in self.data["people"]:
            if p.get("tier") == "extended":
                continue  # familles alliées : hors carte (arbre trop dense)
            nm = (p["names"].get("given") or "N.") + " " + p["names"]["surname"]
            for ev in p.get("events", []):
                if ev.get("type") == "marriage":
                    continue
                lab = LABELS.get(ev.get("type"))
                if not lab:
                    continue
                k = match(ev.get("place"))
                if not k:
                    continue
                y = str(ev["date"])[:4] if ev.get("date") else ""
                agg[k].append((int(y) if y else 9999, line(nm, lab, y)))
        for u in self.data["unions"]:
            if u.get("tier") == "extended":
                continue
            for ev in u.get("events", []):
                if ev.get("type") != "marriage":
                    continue
                k = match(ev.get("place"))
                if not k:
                    continue
                names = " × ".join(
                    (self.people[pid]["names"].get("given") or self.people[pid]["names"]["surname"])
                    for pid in u["partners"])
                y = str(ev["date"])[:4] if ev.get("date") else ""
                agg[k].append((int(y) if y else 9999, line(names, "mariage", y)))

        out = []
        for k, pl in places.items():
            evs = sorted(agg[k], key=lambda x: x[0])
            if not evs:
                continue
            out.append({"key": k, "name": pl["name"], "detail": pl.get("detail", ""),
                        "region": pl.get("region", ""),
                        "lat": pl["lat"], "lon": pl["lon"], "events": [e[1] for e in evs]})
        keys = {p["key"] for p in out}
        migration = []
        for s in self.R.get("migration", []):
            if s[0] in keys and s[1] in keys:
                a, b = places[s[0]], places[s[1]]
                km = int(round(haversine_km((a["lat"], a["lon"]), (b["lat"], b["lon"])) / 5.0) * 5)
                label = "≈ %s km" % "{:,}".format(km).replace(",", " ")
                migration.append({"from": s[0], "to": s[1], "label": label})
        # régions présentes (dans l'ordre de déclaration), pour les puces et les bulles de cluster
        used = {p["region"] for p in out if p.get("region")}
        regdefs = (self.R.get("map", {}) or {}).get("regions", {}) or {}
        regions = [{"key": rk, "name": rdef.get("name", rk), "detail": rdef.get("detail", "")}
                   for rk, rdef in regdefs.items() if rk in used]
        # route d'émigration (reconstitution historique) : étapes ordonnées + distances
        route = None
        er = self.R.get("emigrationRoute")
        if er and er.get("waypoints"):
            wps = er["waypoints"]
            for i, w in enumerate(wps):
                w = dict(w)
                w["step"] = i + 1
                wps[i] = w
            segs = []
            for a, b in zip(wps, wps[1:]):
                km = int(round(haversine_km((a["lat"], a["lon"]), (b["lat"], b["lon"])) / 5.0) * 5)
                segs.append({"from": [a["lat"], a["lon"]], "to": [b["lat"], b["lon"]],
                             "label": "≈ %s km" % "{:,}".format(km).replace(",", " ")})
            total_km = 0
            for a, b in zip(wps, wps[1:]):
                total_km += haversine_km((a["lat"], a["lon"]), (b["lat"], b["lon"]))
            route = {"title": er.get("title", "Route d'émigration"),
                     "period": er.get("period", ""), "intro": er.get("intro", ""),
                     "waypoints": wps, "segments": segs,
                     "total": "≈ %s km" % "{:,}".format(int(round(total_km / 10.0) * 10)).replace(",", " ")}
        return {"places": out, "migration": migration, "regions": regions, "route": route}

    def map_html(self):
        data = self.map_data()
        if not data["places"]:
            return ""
        m = self.R.get("map", {})
        chips = ['<div class="faregions" id="faRegions"><span class="fr-lead">Secteurs :</span>']
        for r in data.get("regions", []):
            chips.append('<button class="fareg-chip" data-reg="%s">%s</button>'
                         % (esc(r["key"]), esc(r["name"])))
        chips.append('<button class="fareg-chip" data-reg="_all">Vue d’ensemble</button>')
        route = data.get("route")
        if route:
            chips.append('<button class="fareg-chip fareg-route" id="faRouteBtn" '
                         'aria-pressed="true">✕ Route d’émigration 1929</button>')
        chips.append('</div>')
        chip_html = "".join(chips) if data.get("regions") else ""
        # encart narratif : la route type des mineurs polonais
        route_html = ""
        if route:
            steps = []
            for w in route["waypoints"]:
                steps.append(
                    '<li><span class="rt-step">%d</span><div><span class="rt-name">%s</span>'
                    '<span class="rt-detail">%s</span><p class="rt-note">%s</p></div></li>'
                    % (w["step"], esc(w["name"]), esc(w.get("detail", "")), esc(w.get("note", ""))))
            route_html = (
                '<div class="route-panel">\n'
                '<h3 class="route-title">' + esc(route["title"])
                + (' <span class="route-period">' + esc(route["period"]) + '</span>' if route.get("period") else "")
                + '</h3>\n'
                + ('<p class="route-intro">' + esc(route["intro"]) + '</p>\n' if route.get("intro") else "")
                + '<ol class="route-steps">\n' + "\n".join(steps) + '\n</ol>\n'
                + '<p class="route-total">Trajet total : <b>' + esc(route.get("total", "")) + '</b> '
                + '— reconstitution historique, non documentée pour cette famille.</p>\n</div>\n')
        return ('<div class="famap-section">\n<h2 class="map-title">' + esc(m.get("title", "Carte"))
                + '</h2>\n<p class="map-sub">' + esc(m.get("subtitle", "")) + '</p>\n'
                + chip_html + '\n'
                + '<div id="famap"></div>\n'
                + '<p class="map-fs-hint">⛶ plein écran · clic sur un secteur = zoom · survol d\'un lieu ou d\'une étape = détails</p>\n'
                + route_html
                + '</div>\n'
                + '<div class="mapfull-backdrop" id="mapfull">'
                + '<button class="mapfull-close" id="mapfullClose" aria-label="Fermer">×</button>'
                + '<div id="mapfull-holder"></div></div>\n'
                + '<script>var FAMAP=' + json.dumps(data, ensure_ascii=False) + ';</script>\n'
                + assets.map_init_js())
