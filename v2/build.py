#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Générateur de la V2 : ../genealogie.json + donnees/*.json -> index.html (autonome).

    python3 v2/build.py              # construit la page, le carnet et les demandes
    python3 v2/build.py --controle   # contrôle seulement, n'écrit rien
    python3 v2/build.py --site NOM   # une autre personne de départ : v2/NOM/donnees/, sans données V1

Bibliothèque standard uniquement. Sortie déterministe : on n'itère jamais un set.
La V1 est lue, jamais modifiée.
"""
import copy, json, re, sys, unicodedata
from pathlib import Path
from urllib.parse import quote

V2 = Path(__file__).resolve().parent
RACINE = V2.parent
sys.path.insert(0, str(RACINE))
from builder.imgsize import image_size  # noqa: E402  (outil V1, lecture seule)

RANG = {"acte": 0, "base": 1, "probable": 2, "indice": 3, "arbre": 4, "famille": 5, "vide": 6, "vivant": -1}
TYPE_NIVEAU = {"parish-record": "acte", "civil-record": "acte", "military-record": "acte",
               "passport": "acte", "census": "acte", "land-record": "acte", "assembly-record": "acte",
               "press": "acte", "index-database": "base", "compiled-tree": "arbre",
               "family-tree": "famille", "compiled-document": "famille"}
TYPES_EV = {"birth": "Naissance", "baptism": "Baptême", "marriage": "Mariage", "death": "Décès",
            "occupation": "Métier", "residence": "Domicile", "military": "Armée",
            "civic": "Vie publique", "religion": "Religion", "propriete": "Terre"}
ORDRE_EV = {"birth": 0, "baptism": 1, "religion": 2, "marriage": 5, "death": 9}
MOIS = ["", "janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]


def de(t):
    """« de » ou « d' » devant un nom."""
    return ("d'" if t[:1] in "AEIOUYÉÈÊ" else "de ") + t


RECENT = "1920"  # au-delà, une naissance peut être celle d'une personne vivante


def dates_completes(t):
    """Toutes les dates jour-mois-année d'un texte : (AAAA-MM-JJ, forme écrite), dans l'ordre."""
    t, r = t.replace("\u00a0", " "), []
    for m in re.finditer(r"(?<!\d)(\d{4})-(\d\d)-(\d\d)(?!\d)", t):
        r.append((m[0], m[0]))
    for m in re.finditer(r"(?<![\d.,])(\d{1,2})[/.](\d{1,2})[/.](\d{4})(?!\d)", t):
        r.append((f"{m[3]}-{int(m[2]):02}-{int(m[1]):02}", m[0]))
    noms = {sans_accent(x): k for k, x in enumerate(MOIS) if x}
    for m in re.finditer(r"(?<!\d)(\d{1,2})(?:er|ᵉʳ)? ([^\W\d_]{3,9}) (\d{4})(?!\d)", t):
        k = noms.get(sans_accent(m[2]))
        if k:
            r.append((f"{m[3]}-{k:02}-{int(m[1]):02}", m[0]))
    return r


def sans_accent(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))


def lire(p):
    return json.loads(p.read_text(encoding="utf-8"))


def nom_vignette(fichier):
    """Même règle que outils/images.py."""
    s = unicodedata.normalize("NFKD", unicodedata.normalize("NFC", fichier))
    s = s.encode("ascii", "ignore").decode().lower()
    s = re.sub(r"^(sources|v2/img/actes|img/actes|img)/", "", s)
    return re.sub(r"[^a-z0-9]+", "-", s.rsplit(".", 1)[0]).strip("-") + ".jpg"


# Familles de métiers, d'après les mots mêmes des documents. Une personne peut en compter plusieurs.
METIERS = [("La terre", r"cultivat|laboureur|censier|fermi|\bmenager\b|manouvrier|journali|jardinier|charrue|valet de ferme"),
           ("Le lin, le fil et la toile", r"\blin\b|tisser|fileuse|coutur|tailleur d.habits|barracannier|saint freres"),
           ("La mine", r"mineur|mines|houill|herscheur"),
           ("Le fer, le bois et la pierre", r"marechal|menuisier|charpentier|macon|ajusteur|chaudronnier|sabotier|limes|mecanicien"),
           ("Le commerce et les moulins", r"marchand|epici|commercant|boucher|colporteur|voiturier|meunier|cabareti|brasseur"),
           ("Le service des autres", r"domestique|gouvernante|concierge|sage-femme|garde|gardien|sergent|echevin|clerc|commis|douane|cantonnier|chemin de fer|appariteur|arpenteur"),
           ("Ouvriers, sans plus de détail", r"^ouvrie|, (puis )?ouvrie|; ouvrie|ouvrier de fabrique")]


def annee(d):
    m = re.match(r"(\d{4})", d or "")
    return int(m.group(1)) if m else None


def jour(d):
    """Date complète -> nombre de jours approché, sinon None."""
    m = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", d or "")
    return int(m[1]) * 365.25 + (int(m[2]) - 1) * 30.44 + int(m[3]) if m else None


def date_fr(d, q=None):
    if not d:
        return ""
    if "/" in d:
        a, b = d.split("/")
        s = f"entre {a[:4]} et {b[:4]}"
    else:
        p = d.split("-")
        if len(p) == 3:
            s = f"{'1ᵉʳ' if p[2] == '01' else int(p[2])} {MOIS[int(p[1])]} {p[0]}"
        elif len(p) == 2:
            s = f"{MOIS[int(p[1])]} {p[0]}"
        else:
            s = p[0]
    return f"{q} {s}" if q and "/" not in d else s


def propre(t):
    """Texte V1 (parfois en HTML) -> texte simple."""
    t = re.sub(r"<[^>]+>", " ", t or "")
    for a, b in (("&amp;", "&"), ("&nbsp;", " "), ("&lt;", "<"), ("&gt;", ">")):
        t = t.replace(a, b)
    return re.sub(r"[ \t]+", " ", t).strip()


class Arbre:
    def __init__(self, autre=None):
        self.autre = autre
        d = (V2 / autre if autre else V2) / "donnees"
        self.site = lire(d / "site.json")
        self.racine = self.site["racine"]
        self.v1 = {"sources": [], "people": [], "unions": [], "gallery": {"items": []}} if autre else lire(RACINE / "genealogie.json")
        self.comp = lire(d / "complements.json")
        self.ctx = {"faits": [], "frise": [], "recit": []} if autre else lire(d / "contexte.json")
        self.images = {"albums": [], "derives": []} if autre else lire(d / "images.json")
        self.alentours = lire(V2 / "donnees" / "alentours.json")
        self.erreurs, self.alertes = [], []
        self._sources()
        self._personnes()
        self._unions()
        self._branches()
        self._filiations()

    # ---------------------------------------------------------------- fusion
    def _sources(self):
        self.S, exclus = {}, self.comp["sourcesExclues"]
        for s in self.v1["sources"]:
            if s["id"] not in exclus:
                s = copy.deepcopy(s)
                s.update(self.comp["sourcesPatch"].get(s["id"], {}))
                self.S[s["id"]] = s
        for s in self.comp["sources"]:
            self.S[s["id"]] = dict(s, nouveau=not self.autre)
        for i, s in self.S.items():
            s["niveau"] = s.get("niveau") or ("base" if i.startswith("s_td_") else TYPE_NIVEAU.get(s["type"], "arbre"))
        self.exclus = exclus

    def _personnes(self):
        self.P = {}
        exclus = self.comp.get("peopleExclus", [])
        for p in self.v1["people"] + self.comp["people"]:
            if p["id"] not in exclus:
                self.P[p["id"]] = copy.deepcopy(p)
        self.nouvelles = {p["id"] for p in self.comp["people"] if not self.autre or p.get("nouveau")}
        for i, patch in self.comp["peoplePatch"].items():
            p = self.P[i]
            if "noms" in patch:
                p["names"] = patch["noms"]
            if "notes" in patch:
                p["notes"] = patch["notes"]
            retire = patch.get("remplace", [])
            p["events"] = [e for e in p["events"] if e["type"] not in retire] + patch.get("evenements", [])
            for c in patch.get("confirme", []):
                for e in p["events"]:
                    if e["type"] == c["type"]:
                        e["sources"] = [c["source"]] + [s for s in e.get("sources", []) if s != c["source"]]
                        if c.get("note"):
                            e["note"] = " ".join(x for x in [c["note"], e.get("note")] if x)
        for p in self.P.values():
            if p.get("living"):
                p["events"], p["notes"], p["portrait"] = [], "", None
            for e in p["events"]:
                e["niveau"], e["deduit"] = self.niveau(e)

    def niveau(self, e):
        if e.get("niveau"):
            return e["niveau"], False
        srcs = [s for s in e.get("sources", []) if s in self.S]
        if not srcs:
            return ("vide" if e.get("confidence") in ("unknown", None) else "famille"), False
        n = min((self.S[s]["niveau"] for s in srcs), key=RANG.get)
        return n, n == "acte" and e.get("confidence") in ("probable", "inferred")

    def _unions(self):
        self.U = {}
        for u in self.v1["unions"] + self.comp["unions"]:
            if u["id"] in self.comp.get("unionsExclues", []):
                continue
            u, patch = copy.deepcopy(u), self.comp["unionsPatch"].get(u["id"], {})
            u["children"] = u["children"] + patch.get("childrenAjout", [])
            u["events"] = ([] if patch.get("remplace") else u["events"]) + patch.get("evenements", [])
            if any(self.P[p].get("living") for p in u["partners"]):
                u["events"] = []
            for e in u["events"]:
                e["niveau"], e["deduit"] = self.niveau(e)
            self.U[u["id"]] = u
        self.parents_de = {c: u["id"] for u in self.U.values() for c in u["children"]}
        self.unions_de = {}
        for u in self.U.values():
            for p in u["partners"]:
                self.unions_de.setdefault(p, []).append(u["id"])

    def parents(self, i):
        """(père, mère) ; l'un ou l'autre peut manquer."""
        u = self.U.get(self.parents_de.get(i))
        pere = mere = None
        for p in (u["partners"] if u else []):
            if self.P[p]["sex"] == "M":
                pere = p
            else:
                mere = p
        return pere, mere

    def _branches(self):
        self.sosa, self.gen, file = {self.racine: 1}, {self.racine: 0}, [self.racine]
        self.br = {self.racine: "racine"}
        for i in file:
            for k, a in enumerate(self.parents(i)):
                if a and a not in self.sosa:
                    self.sosa[a], self.gen[a] = 2 * self.sosa[i] + k, self.gen[i] + 1
                    self.br[a] = self.site["branches"].get(a, self.br[i])
                    file.append(a)
        for _ in range(12):
            for i in self.P:
                if i in self.br:
                    continue
                pere, mere = self.parents(i)
                autres = [q for u in self.unions_de.get(i, []) for q in self.U[u]["partners"] if q != i]
                for q in [pere, mere] + autres:
                    if q in self.br:
                        self.br[i] = self.br[q]
                        break
        for i in self.P:
            self.br.setdefault(i, self.site["familles"][0][0])
        self.ancetres = [i for i in sorted(self.sosa, key=self.sosa.get) if i != self.racine]

    def _filiations(self):
        self.F = {}
        for i in self.P:
            if i not in self.parents_de:
                continue
            if i in self.comp["filiations"]:
                self.F[i] = dict(self.comp["filiations"][i])
                continue
            u, p = self.U[self.parents_de[i]], self.P[i]
            c = (p.get("parents") or {}).get("confidence")
            if c == "documented":
                srcs = []
                for e in p["events"]:
                    srcs += [s for s in e.get("sources", []) if self.S.get(s, {}).get("niveau") == "acte" and s not in srcs]
                self.F[i] = {"niveau": "acte" if srcs else "arbre", "preuve": propre(u.get("notes")), "sources": srcs[:3]}
            elif c == "family":
                self.F[i] = {"niveau": "famille", "preuve": "Transmis par la famille.", "sources": ["s_arbre_andre"]}
            else:
                self.F[i] = {"niveau": "arbre", "preuve": "Repris d'un arbre en ligne ; aucun acte lu pour l'instant.", "sources": ["s_arbre_filae"]}

    # ----------------------------------------------------------- calculs
    def chaine(self, i):
        """Maillons de la personne de départ jusqu'à i (enfant par enfant)."""
        c, s = [], self.sosa.get(i)
        inv = {v: k for k, v in self.sosa.items()}
        while s and s > 1:
            s //= 2
            c.append(inv[s])
        return c[::-1]

    def derriere(self, i):
        """Nombre d'ancêtres connus au-dessus de i."""
        return sum(1 + self.derriere(a) for a in self.parents(i) if a)

    def ev(self, i, *types):
        return next((e for t in types for e in self.P[i]["events"] if e["type"] == t and e.get("date")), None)

    def mariage(self, u):
        for e in self.U[u]["events"]:
            if e.get("date"):
                return e
        for p in self.U[u]["partners"]:
            e = self.ev(p, "marriage")
            if e:
                return e
        return None

    def vie(self, i):
        """Bornes de vie pour la règle des années : [début, fin, début estimé ?, fin estimée ?]."""
        if self.P[i].get("living"):
            return None
        n, d = self.ev(i, "birth", "baptism"), self.ev(i, "death")
        a, b = annee(n and n["date"]), annee(d and d["date"])
        ea, eb = bool(n and len(n["date"]) == 4 and n["niveau"] != "acte"), bool(d and d.get("q"))
        enfants = [annee(self.ev(c, "birth", "baptism")["date"]) for u in self.unions_de.get(i, [])
                   for c in self.U[u]["children"] if self.ev(c, "birth", "baptism")]
        mar = [annee(self.mariage(u)["date"]) for u in self.unions_de.get(i, []) if self.mariage(u)]
        if a is None:
            base = [x - 28 for x in enfants] + [x - 25 for x in mar]
            if not base:
                return None
            a, ea = min(base), True
        if b is None:
            faits = [annee(e["date"]) for e in self.P[i]["events"] if e.get("date")] + enfants
            b, eb = max([a + 65] + faits), True
        elif "/" in d["date"]:
            b, eb = int(d["date"].split("/")[1][:4]), True
        return [a, b, ea, eb]

    def lieu(self, texte):
        for k, l in self.comp["lieux"].items():
            if any((texte or "").startswith(a) for a in l["alias"]):
                return k
        return None

    def prochaines(self):
        """Maillons non prouvés dont toute la chaîne en dessous est prouvée, les plus rentables d'abord."""
        r = []
        for i in self.ancetres:
            f = self.F.get(i)
            if f and RANG[f["niveau"]] > 0 and all(RANG[self.F[c]["niveau"]] <= 0 for c in self.chaine(i)):
                r.append({"p": i, "n": self.derriere(i), **({"s": f["suite"]} if f.get("suite") else {})})
        return sorted(r, key=lambda x: (-x["n"], x["p"]))

    # ----------------------------------------------------------- contrôle
    def controle(self):
        E, A = self.erreurs, self.alertes

        def alerte(i, regle, texte, autres=()):
            A.append({"id": f"{i}:{regle}", "personnes": [i, *autres], "texte": texte,
                      "note": self.comp["alertesExpliquees"].get(f"{i}:{regle}", "")})

        nom = self.nom
        for i, p in self.P.items():
            for e in p["events"]:
                for s in e.get("sources", []):
                    if s not in self.S and s not in self.exclus:
                        E.append(f"{i} : source inconnue {s}")
                if e["type"] not in TYPES_EV:
                    E.append(f"{i} : type d'événement inconnu {e['type']}")
            n, d = self.ev(i, "birth", "baptism"), self.ev(i, "death")
            an, ad = annee(n and n["date"]), annee(d and d["date"])
            if not p.get("living") and not d and an and an > 2026 - 100:
                E.append(f"{i} : né(e) en {an}, sans décès connu et non marqué(e) vivant(e)")
            if an and ad and "/" not in d["date"]:
                if ad < an:
                    alerte(i, "vie", f"{nom(i)} meurt ({ad}) avant de naître ({an}).")
                if ad - an > 100:
                    alerte(i, "age", f"{nom(i)} aurait vécu {ad - an} ans.")
                for e in p["events"]:
                    if e is not d and not e.get("posthume") and e.get("date") and annee(e["date"]) > ad:
                        alerte(i, "posterieur", f"{nom(i)} : un fait de {annee(e['date'])} suit son décès ({ad}).")
        for u in self.U.values():
            m = self.mariage(u["id"])
            nes = []
            for c in u["children"]:
                n = self.ev(c, "birth", "baptism")
                if not n:
                    continue
                an = annee(n["date"])
                nes.append((n["date"], c))
                if m and "/" not in m["date"] and ((jour(n["date"]) and jour(m["date"]) and jour(n["date"]) < jour(m["date"])) or an < annee(m["date"])):
                    alerte(c, "avant_mariage", f"{nom(c)} naît ({date_fr(n['date'])}) avant le mariage de ses parents ({date_fr(m['date'])}).", u["partners"])
                for q in u["partners"]:
                    nq, dq = self.ev(q, "birth", "baptism"), self.ev(q, "death")
                    if nq:
                        age = an - annee(nq["date"])
                        if age < 16 or age > (50 if self.P[q]["sex"] == "F" else 70):
                            alerte(c, "age_parent_" + self.P[q]["sex"], f"{nom(q)} aurait {age} ans à la naissance {de(nom(c))}.", [q])
                    if dq and "/" not in dq["date"] and not dq.get("q") and annee(dq["date"]) + (0 if self.P[q]["sex"] == "F" else 1) < an:
                        alerte(c, "apres_deces", f"{nom(c)} naît en {an}, après le décès de {nom(q)} ({annee(dq['date'])}).", [q])
            nes.sort()
            for (d1, a), (d2, b) in zip(nes, nes[1:]):
                j1, j2 = jour(d1), jour(d2)
                if (j1 and j2 and 2 < j2 - j1 < 270) or (not (j1 and j2) and annee(d1) == annee(d2)):
                    alerte(b, "fratrie", f"{nom(a)} et {nom(b)}, frère et sœur, naissent à moins de neuf mois d'intervalle ({date_fr(d1)}, {date_fr(d2)}).", [a])
        vus = {}
        for i, p in self.P.items():
            n = self.ev(i, "birth", "baptism")
            cle = (p["names"].get("given"), p["names"].get("surname"), n and n["date"])
            if n and cle in vus:
                alerte(i, "doublon", f"{nom(i)} et {nom(vus[cle])} ont le même nom et la même naissance.", [vus[cle]])
            vus[cle] = i
        # Références croisées des textes
        for t in [b.get("t", "") for c in self.ctx["recit"] for b in c["blocs"]]:
            for genre, ref in re.findall(r"\[\[([psc]):([a-z0-9_]+)\|", t, re.I):
                base = {"p": self.P, "s": self.S, "c": {f["id"]: 1 for f in self.ctx["faits"]}}[genre]
                if ref not in base:
                    E.append(f"récit : référence inconnue {genre}:{ref}")
        for x in self.ctx["frise"] + self.comp["journal"] + self.comp["contradictions"]:
            for q in x.get("personnes", []):
                if q not in self.P:
                    E.append(f"{x['titre']} : personne inconnue {q}")
            for s in x.get("sources", []) + ([x["source"]] if x.get("source") else []):
                if s not in self.S:
                    E.append(f"{x['titre']} : source inconnue {s}")
        for i, f in self.F.items():
            for s in f.get("sources", []):
                if s not in self.S:
                    E.append(f"filiation {i} : source inconnue {s}")
            if f["niveau"] == "acte" and not any(self.S[s]["niveau"] == "acte" for s in f.get("sources", []) if s in self.S):
                E.append(f"filiation {i} : dite « lue sur l'acte » sans acte")
            if f["niveau"] == "probable" and len({s for s in f.get("sources", []) if s in self.S}) < 2:
                E.append(f"filiation {i} : dite « probable à plus de 90 % » avec moins de deux sources")
        for i, x in self.comp.get("descendance", {}).items():
            if i not in self.P:
                E.append(f"descendance : personne inconnue {i}")
                continue
            if x["etat"] not in ("sans", "piste", "cherche", "recent"):
                E.append(f"descendance {i} : état inconnu {x['etat']}")
            if self.P[i].get("living"):
                E.append(f"descendance {i} : personne vivante, rien à chercher ni à dire")
            if any(self.U[u]["children"] for u in self.unions_de.get(i, [])):
                E.append(f"descendance {i} : des enfants sont connus, retirer cette ligne")
            for s in x.get("sources", []):
                if s not in self.S:
                    E.append(f"descendance {i} : source inconnue {s}")
        for s in self.S.values():
            for f in [s.get("file")] + [a["file"] for a in s.get("annexes") or []]:
                if f and "PRIVE" in f.upper():
                    E.append(f"{s['id']} : fichier privé {f}")
                if f and not f.startswith("http") and not (RACINE / unicodedata.normalize("NFC", f)).exists() and not (RACINE / unicodedata.normalize("NFD", f)).exists():
                    E.append(f"{s['id']} : fichier absent {f}")
                if f and self.est_image(f) and not (V2 / "img/vignettes" / nom_vignette(f)).exists():
                    E.append(f"{s['id']} : vignette absente, lancer outils/images.py ({f})")

    def fuites(self, textes):
        """Une personne vivante n'a que son nom. Ne dépend pas des dates de la V1, qui ne les contient plus.

        1. Aucun événement, portrait, note ni variante sur une fiche de personne vivante.
        2. Toute date complète depuis RECENT doit appartenir à un défunt, à un document ou au carnet :
           une date sans propriétaire est peut-être celle d'un vivant.
        """
        for i, p in self.P.items():
            if p.get("living"):
                sortie = self.personne(i)
                trop = [k for k in ("na", "de", "ev", "vie", "notes", "ph", "va") if sortie.get(k)]
                if trop:
                    self.erreurs.append(f"FUITE : {i} est vivant·e et la page contiendrait {', '.join(trop)}")
        connues = {j["date"] for j in self.comp["journal"]} | set(self.comp.get("datesPubliques", {}))
        for p in self.P.values():
            if not p.get("living"):
                connues |= {e.get("date") for e in p["events"]}
        for u in self.U.values():
            if any(not self.P[x].get("living") for x in u["partners"]):
                connues |= {e.get("date") for e in u.get("events", [])}
        for x in self.S.values():
            connues |= {x.get("recordDate"), x.get("eventDate")}
        for nom_f, t in textes:
            for d, forme in dates_completes(t):
                if d[:4] >= RECENT and d not in connues:
                    self.erreurs.append(f"FUITE possible dans {nom_f} : « {forme} » n'appartient à aucun défunt ni document. "
                                        "Retirer la date, ou la justifier dans datesPubliques.")
            if "PRIVE" in t or any(x + '"' in t for x in self.exclus):
                self.erreurs.append(f"FUITE : document exclu cité dans {nom_f}")

    # ----------------------------------------------------------- sortie
    def nom(self, i):
        n = self.P[i]["names"]
        return " ".join(x for x in [n.get("given"), n.get("surname")] if x)

    @staticmethod
    def est_image(f):
        return bool(f) and f.lower().rsplit(".", 1)[-1] in ("jpg", "jpeg", "png")

    def image(self, f, legende=None):
        chemin = f[3:] if f.startswith("v2/") else "../" + f
        vig = "img/vignettes/" + nom_vignette(f)
        w, h = image_size("v2/" + vig) or (400, 300)
        r = {"src": quote(chemin), "v": vig, "w": w, "h": h}
        if legende:
            r["l"] = legende
        return r

    def saison(self, e):
        """Saison d'une naissance datée au mois près : [0 hiver … 3 automne, écart en dixièmes de degré avec le XXᵉ siècle]."""
        s = self.alentours["saisons"]
        m = re.match(r"(\d{4})-(\d\d)", (e or {}).get("date") or "")
        case = m and "/" not in e["date"] and not e.get("q") and s["lieux"].get(self.lieu(e.get("place")))
        if not case:
            return None
        a, q = int(m[1]) + (m[2] == "12"), int(m[2]) % 12 // 3
        return [q, s["ecarts"][str(case)][(a - s["de"]) * 4 + q]] if s["de"] <= a <= s["a"] else None

    def climat(self):
        """Hivers et étés là où sont nés le plus d'ancêtres."""
        n = {}
        for i in self.ancetres:
            k = self.lieu((self.ev(i, "birth", "baptism") or {}).get("place"))
            if k:
                n[k] = n.get(k, 0) + 1
        k, s = max(sorted(n), key=n.get), self.alentours["saisons"]
        e, d = s["ecarts"][str(s["lieux"][k])], 1640
        return {"g": k, "de": d, "h": e[(d - s["de"]) * 4::4], "e": e[(d - s["de"]) * 4 + 2::4]}

    def metiers(self, p):
        t = [sans_accent(propre(e.get("value"))).lower() for e in p["events"] if e["type"] == "occupation"]
        return [k for k, (_, r) in enumerate(METIERS) if any(re.search(r, x) for x in t)]

    def evenement(self, e, conjoint=None):
        r = {"t": TYPES_EV[e["type"]], "k": e["type"], "d": date_fr(e.get("date"), e.get("q")), "a": annee(e.get("date")),
             "v": propre(e.get("value")), "l": e.get("place") or "", "o": propre(e.get("note")),
             "s": [s for s in e.get("sources", []) if s in self.S], "n": e["niveau"]}
        if e["deduit"]:
            r["x"] = 1
        if conjoint:
            r["avec"] = conjoint
        lieu = self.lieu(e.get("place"))
        if lieu:
            r["g"] = lieu
        return {k: v for k, v in r.items() if v not in ("", None, [])}

    def personne(self, i):
        p, n = self.P[i], self.P[i]["names"]
        evs = [(e, None) for e in p["events"] if e["type"] != "marriage"]
        for u in self.unions_de.get(i, []):
            m = self.mariage(u)
            if m:
                autre = next((q for q in self.U[u]["partners"] if q != i), None)
                evs.append((dict(m, value="", type="marriage"), autre))
        if not self.unions_de.get(i):
            evs += [(e, None) for e in p["events"] if e["type"] == "marriage"]
        evs.sort(key=lambda x: (annee(x[0].get("date")) or (1 if x[0]["type"] in ("birth", "religion") else 9998 if x[0]["type"] != "death" else 9999),
                                ORDRE_EV.get(x[0]["type"], 4), x[0].get("date") or ""))
        nais, dec = self.ev(i, "birth", "baptism"), self.ev(i, "death")
        r = {"id": i, "pr": n.get("given") or "", "no": n.get("surname") or "", "nv": i in self.nouvelles, "va": [] if p.get("living") else n.get("variants") or [], "sx": p["sex"],
             "b": self.br[i], "so": self.sosa.get(i), "ge": self.gen.get(i), "viv": bool(p.get("living")),
             "na": self._court(nais), "de": self._court(dec),
             "ev": [self.evenement(e, c) for e, c in evs], "notes": propre(p.get("notes")),
             "u": self.unions_de.get(i, []), "pu": self.parents_de.get(i), "vie": self.vie(i)}
        if not p.get("living"):
            r["sa"], r["mt"] = self.saison(nais), self.metiers(p)
            if all(e and re.fullmatch(r"\d{4}-\d\d-\d\d", e["date"]) and not e.get("q") for e in (nais, dec)):
                r["ag"] = int(dec["date"][:4]) - int(nais["date"][:4]) - (dec["date"][5:] < nais["date"][5:])
        if p.get("portrait") and not p.get("living"):
            r["ph"] = "../" + (p["portrait"]["file"] if isinstance(p["portrait"], dict) else p["portrait"])
        if i in self.F:
            r["f"] = self.F[i]
        return {k: v for k, v in r.items() if v not in ("", None, [], False) or k == "ag"}  # mort avant un an : l'âge 0 compte

    @staticmethod
    def _court(e):
        if not e:
            return ""
        d = e["date"]
        if "/" in d:
            return "vers " + d[:4]
        q = e.get("q") or ("vers" if len(d) == 4 and e["niveau"] != "acte" else "")
        return (q + " " + d[:4]).strip()

    def source(self, s):
        r = {"id": s["id"], "ty": s["type"], "n": s["niveau"], "ti": s["title"], "co": s.get("shortLabel") or s["title"],
             "de": s.get("repository"), "ci": s.get("citation"), "no": propre(s.get("note")),
             "tr": s.get("transcription"), "to": s.get("transcriptionOriginal"), "tn": s.get("transcriptionNote"),
             "nv": s.get("nouveau"), "url": s.get("url")}
        ims = []
        if self.est_image(s.get("file")):
            ims.append(self.image(s["file"]))
        ims += [self.image(a["file"], a.get("caption")) for a in s.get("annexes") or [] if self.est_image(a["file"])]
        r["im"] = ims
        if (s.get("file") or "").startswith("http"):
            r["url"] = s["file"]
        d = s.get("eventDate")
        a = annee(d) or next((int(x) for x in re.findall(r"\b(1[6-9]\d\d|20[0-2]\d)\b", " ".join(filter(None, [s.get("shortLabel"), s["title"], s.get("citation")])))), None)
        r["a"] = a
        r["d"] = date_fr(d) if d else (str(a) if a else "")
        return {k: v for k, v in r.items() if v not in ("", None, [], False)}

    def donnees(self):
        proch = self.prochaines()
        dem = []
        for d in self.comp["demandes"]:
            d = dict(d)
            if d.get("prouve"):
                d["n"] = self.derriere(d["prouve"])
            dem.append(d)
        gens = []
        for g in range(1, max(self.gen.values()) + 1):
            l = [i for i in self.ancetres if self.gen[i] == g]
            niv = [("vivant" if self.P[i].get("living") else self._niveau_ancetre(i)) for i in l]
            gens.append({"g": g, "total": 2 ** g, "vivant": niv.count("vivant"), "acte": niv.count("acte"), "probable": niv.count("probable"),
                         "autre": len(l) - niv.count("acte") - niv.count("vivant") - niv.count("probable")})
        albums = {it.get("full") or it["file"]: it for it in self.v1["gallery"]["items"]}
        photos = []
        for f in self.images["albums"]:
            it = albums[f]
            photos.append(dict(self.image(f), ti=propre(it["caption"]), no=propre(it["note"])))
        lieux = {k: {x: l[x] for x in ("nom", "pays", "lat", "lon", "histoire", "histoireUrl") if x in l} for k, l in self.comp["lieux"].items()}
        for k, l in lieux.items():
            if k in self.alentours["voisins"]:
                l["vo"] = self.alentours["voisins"][k]
        site = {k: v for k, v in self.site.items() if k not in ("racine", "branches", "marque", "description")}
        return {"racine": self.racine, "site": site, "P": {i: self.personne(i) for i in self.P},
                "U": {i: {"p": u["partners"], "e": u["children"], "m": date_fr((self.mariage(i) or {}).get("date")),
                          "ma": annee((self.mariage(i) or {}).get("date"))} for i, u in self.U.items()},
                "S": {i: self.source(s) for i, s in self.S.items()}, "L": lieux, "photos": photos,
                "faits": self.ctx["faits"], "frise": [dict(x, a=annee(x["date"]), d=date_fr(x["date"])) for x in self.ctx["frise"]],
                "recit": self.ctx["recit"], "journal": [dict(j, d=date_fr(j["date"])) for j in self.comp["journal"]],
                "demandes": dem, "contradictions": self.comp["contradictions"], "alertes": self.alertes,
                "desc": {i: {"e": x["etat"], "t": x["texte"], **({"s": x["sources"]} if x.get("sources") else {})}
                         for i, x in self.comp.get("descendance", {}).items()},
                "prochaines": proch, "gens": gens, "complets": self.complets(), "climat": self.climat(), "metiers": [m[0] for m in METIERS]}

    def complets(self):
        """Ancêtres décédés reliés à la personne de départ par des actes, sans aucun maillon manquant."""
        return sum(all(self.F[c]["niveau"] in ("acte", "vivant") for c in self.chaine(i))
                   for i in self.ancetres if not self.P[i].get("living"))

    def _niveau_ancetre(self, i):
        """Un ancêtre est prouvé si le lien qui y mène depuis son enfant l'est."""
        enfant = self.chaine(i)[-1]
        return self.F[enfant]["niveau"] if self.F[enfant]["niveau"] != "vivant" else "acte"

    def page(self):
        d = self.donnees()
        js = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        js = re.sub(r" ([:;?!»])", "\u00a0\\1", js).replace("« ", "«\u00a0")  # espaces insécables du français
        app = V2 / "app"
        t = (app / "gabarit.html").read_text("utf-8")
        for v in re.findall(r'data-vue="(\w+)"', t):
            if v not in self.site["vues"]:
                t = re.sub(rf'    <a [^>]*data-vue="{v}">[^<]*</a>\n', "", t)
        # Une famille peut emprunter la couleur d'une autre : [identifiant, nom, couleur].
        teintes = "".join(f"\n.b-{f[0]}{{--c:var(--{f[2]});--cc:var(--{f[2]}-c)}}" for f in self.site["familles"] if len(f) > 2)
        marque = " <span>et</span> ".join(self.site["marque"])
        for cle, val in (("__TITRE__", self.site["titre"]), ("__DESCRIPTION__", self.site["description"]), ("__MARQUE__", marque),
                         ("/*STYLE*/", (app / "style.css").read_text("utf-8") + teintes), ("/*SCRIPT*/", (app / "app.js").read_text("utf-8")), ("__DONNEES__", js)):
            assert t.count(cle) == 1, cle
            t = t.replace(cle, val)
        return t

    def carnet(self):
        noms = {"trouve": "Trouvé", "corrige": "Corrigé", "pas-trouve": "Pas trouvé", "bloque": "Bloqué", "a-suivre": "À suivre"}
        l = ["# Carnet de recherche", "", "Fichier généré par `python3 v2/build.py` depuis `donnees/complements.json` : ne pas modifier ici.", ""]
        dates = sorted({j["date"] for j in self.comp["journal"]}, reverse=True)
        for d in dates:
            l += [f"## {date_fr(d)}", ""]
            for j in self.comp["journal"]:
                if j["date"] == d:
                    refs = [self.S[s].get("shortLabel") or self.S[s]["title"] for s in j.get("sources", [])] + [f"[{x['titre']}]({x['url']})" for x in j.get("liens", [])]
                    l += [f"### {noms[j['statut']]} · {j['titre']}", "", j["texte"], ""] + ([f"Sources : {' ; '.join(refs)}.", ""] if refs else [])
        l += ["## Contradictions ouvertes", ""] + [f"- **{c['titre']}** {c['texte']} *{c['tranche']}*" for c in self.comp["contradictions"]] + [""]
        return "\n".join(l)

    def demandes(self):
        l = ["# Actes à demander", "", "Fichier généré par `python3 v2/build.py`. Rien n'est envoyé automatiquement : ces textes sont des brouillons.", "",
             "Les archives du Pas-de-Calais sont hors ligne depuis le 21 octobre 2026. Elles peuvent fournir une copie d'un acte désigné par sa nature, son lieu et sa date ([La Revue française de Généalogie](https://www.rfgenealogie.com/node/66954)). Adresse : 5 rue du 19 mars 1962, 62000 Dainville.", ""]
        for k, d in enumerate(self.comp["demandes"], 1):
            n = self.derriere(d["prouve"]) if d.get("prouve") else 0
            l += [f"## {k}. {d['acte']}", "", f"- Lieu : {d['lieu']}", f"- Date : {d['date']}", f"- Où : {d.get('archives', 'Archives départementales du Pas-de-Calais')}" + (f" ([registre]({d['url']}))" if d.get("url") else ""), f"- Pourquoi : {d['pourquoi']}"]
            if n:
                l.append(f"- Ancêtres qui en dépendent : {n}")
            l.append("")
        d = self.comp["demandes"][0]
        l += ["## Brouillon de message (acte n° 1)", "", "> Objet : demande de copie d'un acte de mariage, Noyelles-sous-Lens, 1919", ">", "> Bonjour,", ">",
              "> Je recherche mes arrière-grands-parents et les registres numérisés sont actuellement indisponibles. Pourriez-vous m'adresser une copie de l'acte suivant ?", ">",
              "> - Nature : mariage", "> - Lieu : Noyelles-sous-Lens", "> - Date : 18 octobre 1919 ou, à défaut, 18 septembre 1919", "> - Époux : Jules LECLERCQ, né le 16 août 1895 à Noyelles-sous-Lens", "> - Épouse : Eugénie LESIRE, née le 4 mars 1897 à Noyelles-sous-Lens", ">",
              "> Si la reproduction est payante, merci de m'indiquer le tarif avant de la réaliser.", ">", "> Avec mes remerciements,", "> [votre nom]", ""]
        return "\n".join(l)


def main():
    autre = sys.argv[sys.argv.index("--site") + 1] if "--site" in sys.argv else None
    a = Arbre(autre)
    a.controle()
    page = a.page()
    textes = [("index.html", page)] + ([] if autre else [("carnet.md", a.carnet()), ("demandes.md", a.demandes())])
    a.fuites(textes)
    for e in a.erreurs:
        print("ERREUR ", e)
    if "--controle" in sys.argv:
        for x in a.alertes:
            print("alerte ", x["texte"], ("→ " + x["note"]) if x["note"] else "")
        for x in a.prochaines():
            print("à prouver ", a.nom(x["p"]), "·", x["n"], "ancêtres derrière")
    anc = [i for i in a.ancetres if not a.P[i].get("living")]
    print(f"{len(a.P)} personnes, {len(a.ancetres)} ancêtres, {len(a.S)} sources ; {len(a.erreurs)} erreur(s), {len(a.alertes)} alerte(s) ; "
          f"{sum(a._niveau_ancetre(i) == 'acte' for i in anc)}/{len(anc)} ancêtres décédés prouvés par un acte, dont {a.complets()} par une chaîne complète ; {sum(a._niveau_ancetre(i) == 'probable' for i in anc)} probables à plus de 90 %.")
    if a.erreurs:
        sys.exit(1)
    if "--controle" not in sys.argv:
        (V2 / (autre or "") / "index.html").write_text(page, encoding="utf-8")
        for nom, t in textes[1:]:
            (V2 / "recherche" / nom).write_text(t, encoding="utf-8")
        print(f"index.html : {len(page.encode()) // 1024} Ko")


if __name__ == "__main__":
    main()
