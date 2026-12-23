# -*- coding: utf-8 -*-
"""Validation de genealogie.json : `python3 build.py --check`.

Vérifie l'intégrité référentielle (ids croisés), l'existence des fichiers
référencés, et les règles du projet :
  - un fichier de `sources[]` doit vivre à la RACINE de sources/ (pas un sous-dossier) ;
  - jamais de document privé (nom commençant par PRIVE) référencé ;
  - toute personne doit être atteignable (partenaire, enfant d'union ou treeCousin) ;
  - personne vivante (`living: true`) : prénom et nom seulement. Ni événement, ni
    état civil complet, ni date dans ses textes ; son mariage n'a que l'année.

Sortie : liste "ERREUR"/"avert." ; code retour 1 s'il y a au moins une erreur.
"""
import os
import re

from .assets import ROOT
from .constants import MONTHS

# date précise au jour : 1696-08-26, 26 août 1696, 26/08/1696, 26.08.96
FULL_DATE = re.compile(
    r"\b\d{4}-\d{2}-\d{2}\b"
    r"|\b\d{1,2}(?:er|ᵉʳ)?\s+(?:%s)\s+\d{2,4}\b"
    r"|\b\d{1,2}[./]\d{1,2}[./]\d{2,4}\b" % "|".join(m for m in MONTHS if m), re.I)
RECENT_YEAR = r"\b(?:19[2-9]\d|20\d\d)\b"


def _texts(o):
    """Tous les textes d'un objet JSON, sans balises, dans l'ordre du fichier."""
    if isinstance(o, str):
        yield re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", o))
    elif isinstance(o, dict):
        for v in o.values():
            yield from _texts(v)
    elif isinstance(o, list):
        for v in o:
            yield from _texts(v)


def check_living(data, people, unions, err):
    """Personne vivante : prénom et nom seulement (dépôt et site publics)."""
    living = [p for p in people.values() if p.get("living")]
    for p in living:
        pid = p["id"]
        for e in p.get("events", []):
            err("people/%s : personne vivante, événement « %s » interdit%s"
                % (pid, e.get("type"), " (date %s)" % e["date"] if e.get("date") else ""))
        if any(p["names"].get("variants") or []):
            err("people/%s : personne vivante, état civil complet interdit (names.variants)" % pid)
        for key in ("notes", "display", "portrait", "descendants"):
            for t in _texts(p.get(key)):
                m = FULL_DATE.search(t) or re.search(RECENT_YEAR, t)
                if m:
                    err("people/%s : personne vivante, date « %s » dans %s" % (pid, m.group(), key))

    for uid, u in unions.items():
        if not any(people.get(x, {}).get("living") for x in u.get("partners", [])):
            continue
        for e in u.get("events", []):
            if len(str(e.get("date") or "")) > 4:
                err("unions/%s : conjoint vivant, date « %s » trop précise (année seule admise)"
                    % (uid, e["date"]))
            for key in ("place", "note", "sources"):
                if e.get(key):
                    err("unions/%s : conjoint vivant, « %s » interdit sur l'événement %s"
                        % (uid, key, e.get("type")))
        for key in ("notes", "display"):
            for t in _texts(u.get(key)):
                m = FULL_DATE.search(t)
                if m:
                    err("unions/%s : conjoint vivant, date « %s » dans %s" % (uid, m.group(), key))

    # ailleurs (notes d'un parent, sources…) : « Prénom (1956) », « Prénom Nom, né le … 1956 »
    texts = list(_texts(data))
    for p in living:
        given, surname = p["names"].get("given") or "", p["names"].get("surname") or ""
        if not given:
            continue
        born = re.compile(
            r"(?<![\w-])%s(?:\s+%s)?\s*(?:\([^()]{0,40}?%s|[^.;()]{0,20}\bnée?\s[^.;()]{0,30}?%s)"
            % (re.escape(given), re.escape(surname), RECENT_YEAR, RECENT_YEAR))
        for t in texts:
            m = born.search(t)
            if m:
                err("people/%s : personne vivante, naissance citée dans un texte « %s »"
                    % (p["id"], m.group()))


def run_checks(data):
    errors, warnings = [], []
    err = errors.append
    warn = warnings.append

    people = {p["id"]: p for p in data.get("people", [])}
    unions = {u["id"]: u for u in data.get("unions", [])}
    sources = {s["id"]: s for s in data.get("sources", [])}

    # --- unicité des ids ----------------------------------------------------
    for key, idx in (("people", people), ("unions", unions), ("sources", sources)):
        if len(idx) != len(data.get(key, [])):
            err("%s : ids en double (%d objets, %d ids uniques)"
                % (key, len(data.get(key, [])), len(idx)))
    for pid in people:
        if not pid.startswith("p_"):
            warn("people/%s : id sans préfixe p_" % pid)
    for uid in unions:
        if not uid.startswith("u_"):
            warn("unions/%s : id sans préfixe u_" % uid)

    # --- meta.rendering -------------------------------------------------------
    root_uid = data["meta"]["rendering"].get("rootUnionId")
    if root_uid not in unions:
        err("meta.rendering.rootUnionId « %s » ne correspond à aucune union" % root_uid)

    def file_exists(relpath):
        return os.path.exists(os.path.join(ROOT, relpath))

    def check_file(owner, relpath, kind="fichier"):
        if not relpath:
            return
        if relpath.startswith("http"):
            return
        if not file_exists(relpath):
            err("%s : %s introuvable « %s »" % (owner, kind, relpath))

    # --- people ---------------------------------------------------------------
    partner_ids = {pid for u in unions.values() for pid in u.get("partners", [])}
    child_ids = {c for u in unions.values() for c in u.get("children", [])}
    for pid, p in people.items():
        pu = (p.get("parents") or {}).get("unionId")
        if pu and pu not in unions:
            err("people/%s : parents.unionId « %s » inexistant" % (pid, pu))
        for e in p.get("events", []):
            for sid in e.get("sources", []):
                if sid not in sources:
                    err("people/%s : source « %s » inexistante (événement %s)"
                        % (pid, sid, e.get("type")))
        port = p.get("portrait")
        if port:
            check_file("people/%s" % pid, port.get("file"), "portrait")
        tc = p.get("treeCousin")
        if tc:
            if tc.get("besideUnion") not in unions:
                err("people/%s : treeCousin.besideUnion « %s » inexistant" % (pid, tc.get("besideUnion")))
            if tc.get("linkTo") not in people:
                err("people/%s : treeCousin.linkTo « %s » inexistant" % (pid, tc.get("linkTo")))
        if pid not in partner_ids and pid not in child_ids and not tc:
            warn("people/%s : personne isolée (ni partenaire, ni enfant d'union, "
                 "ni treeCousin) — jamais affichée dans l'arbre" % pid)

    # --- unions -----------------------------------------------------------------
    for uid, u in unions.items():
        n = len(u.get("partners", []))
        if not 1 <= n <= 2:
            err("unions/%s : %d partenaire(s) (attendu 1 ou 2)" % (uid, n))
        for pid in u.get("partners", []):
            if pid not in people:
                err("unions/%s : partenaire « %s » inexistant" % (uid, pid))
        for c in u.get("children", []):
            if c not in people:
                err("unions/%s : enfant « %s » inexistant" % (uid, c))
        for e in u.get("events", []):
            for sid in e.get("sources", []):
                if sid not in sources:
                    err("unions/%s : source « %s » inexistante" % (uid, sid))
        # tier extended : attendu sur l'union ET ses partenaires (convention projet)
        if u.get("tier") == "extended":
            for pid in u.get("partners", []):
                if pid in people and people[pid].get("tier") != "extended":
                    warn("unions/%s : union extended mais partenaire %s sans tier extended"
                         % (uid, pid))

    # --- vie privée : personnes vivantes ------------------------------------------
    check_living(data, people, unions, err)

    # --- sources ------------------------------------------------------------------
    for sid, s in sources.items():
        f = s.get("file")
        check_file("sources/%s" % sid, f)
        if f and not f.startswith("http"):
            base = os.path.basename(f)
            if base.upper().startswith("PRIVE"):
                err("sources/%s : document privé référencé « %s » — interdit (vie privée)" % (sid, f))
            if f.startswith("sources/") and "/" in f[len("sources/"):]:
                err("sources/%s : fichier dans un sous-dossier « %s » — les scans référencés "
                    "vivent à la racine de sources/" % (sid, f))
        for a in (s.get("annexes") or []):
            check_file("sources/%s (annexe)" % sid, a.get("file"), "annexe")

    # --- galerie, encarts, graphie ---------------------------------------------------
    for it in (data.get("gallery") or {}).get("items", []):
        check_file("gallery", it.get("file"))
        check_file("gallery", it.get("full"), "version pleine taille")
    for c in data.get("historyCards", []):
        figs = c.get("figures") or ([c["figure"]] if c.get("figure") else [])
        for fg in figs:
            check_file("historyCards « %s »" % c.get("title", "?"), fg.get("file"))
            check_file("historyCards « %s »" % c.get("title", "?"), fg.get("full"), "version pleine taille")
    sig = (data.get("surnameHistory") or {}).get("signature")
    if sig:
        check_file("surnameHistory.signature", sig.get("file"))
        check_file("surnameHistory.signature", sig.get("full"), "version pleine taille")

    # --- lieux / migration --------------------------------------------------------------
    places = data.get("places", {})
    for mk in data["meta"]["rendering"].get("migration", []):
        for k in mk:
            if k not in places:
                err("meta.rendering.migration : lieu « %s » absent de places{}" % k)

    return errors, warnings


def main_check(data):
    errors, warnings = run_checks(data)
    for w in warnings:
        print("avert.  %s" % w)
    for e in errors:
        print("ERREUR  %s" % e)
    print("— %d erreur(s), %d avertissement(s)" % (len(errors), len(warnings)))
    return 1 if errors else 0
