#!/usr/bin/env python3
"""Prépare donnees/alentours.json : les saisons depuis 1600 et les gens connus nés dans les communes de l'arbre.

    python3 v2/outils/alentours.py DOSSIER             # seasons.json et seasons.bin dans DOSSIER
    python3 v2/outils/alentours.py DOSSIER --voisins   # interroge aussi Wikipédia et Wikidata

Saisons : tables du projet Storigin (https://github.com/etienne0101/storigin, public/climate, licence Apache 2.0),
tirées de Luterbacher et al. 2004 et de Xoplaki et al. 2005, publiées par la NOAA. Cases de deux degrés,
écart en dixièmes de degré avec la moyenne du XXᵉ siècle.
Seuls des noms de communes partent vers Wikipédia. Jamais un nom de la famille.
"""
import array, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

V2 = Path(__file__).resolve().parent.parent
SORTIE = V2 / "donnees" / "alentours.json"
DE, UA = 1600, {"User-Agent": "genealogy-atlas/1.0", "Accept": "application/json"}


def lieux():
    for d in (V2 / "donnees", V2 / "anais" / "donnees"):
        yield from json.loads((d / "complements.json").read_text("utf-8"))["lieux"].items()


def saisons(dossier):
    m = json.loads((dossier / "seasons.json").read_text())
    b = array.array("b")
    b.frombytes((dossier / "seasons.bin").read_bytes())
    n, rang = len(m["land"]), {c: i for i, c in enumerate(m["land"])}

    def case(l):
        """La case du lieu, sinon la terre la plus proche."""
        y, x = (m["north"] - l["lat"]) / m["step"], (l["lon"] - m["west"]) / m["step"]
        c = [(((r + .5 - y) ** 2 + (k + .5 - x) ** 2), r * m["cols"] + k) for r in range(int(y) - 1, int(y) + 2) for k in range(int(x) - 1, int(x) + 2)]
        propre = int(y) * m["cols"] + int(x)
        return propre if propre in rang else min(z for z in c if z[1] in rang)[1]
    cases = sorted({case(l) for _, l in lieux()})
    return {"de": DE, "a": m["to"], "lieux": {k: case(l) for k, l in lieux()},
            "ecarts": {str(c): [round(b[((y - m["from"]) * 4 + s) * n + rang[c]] / m["scale"] * 10) for y in range(DE, m["to"] + 1) for s in range(4)] for c in cases}}


# Catégories « Naissance à … » de Wikipédia en français. Les villages de l'arbre n'en ont pas, sauf Noyelles.
VILLES = {"noyelles": "Noyelles-sous-Lens", "lens": "Lens (Pas-de-Calais)", "henin": "Hénin-Beaumont", "courrieres": "Courrières", "lievin": "Liévin",
          "avion": "Avion (Pas-de-Calais)", "drohobycz": "Drohobytch", "saintpol": "Saint-Pol-sur-Ternoise", "abbeville": "Abbeville",
          "albert": "Albert (Somme)", "craon": "Craon (Mayenne)", "chateaugontier": "Château-Gontier"}


def api(site, **k):
    u = f"https://{site}/w/api.php?" + urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, "maxlag": 5, **k})
    for _ in range(6):
        time.sleep(1.5)
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
            if "error" not in r:
                return r
            print("attente :", r["error"].get("code"), flush=True)
        except urllib.error.HTTPError as e:
            print("attente :", e.code, flush=True)
        time.sleep(15)
    sys.exit(site + " ne répond pas.")


def voisins():
    """Cinq personnes au plus par ville : mortes, et présentes dans le plus de Wikipédias."""
    o = {}
    for k, ville in VILLES.items():
        titres = [x["title"] for x in api("fr.wikipedia.org", list="categorymembers", cmtitle="Catégorie:Naissance à " + ville, cmtype="page", cmlimit=500)["query"]["categorymembers"]]
        gens = []
        for i in range(0, len(titres), 50):
            r = api("www.wikidata.org", action="wbgetentities", sites="frwiki", titles="|".join(titres[i:i + 50]), props="claims|sitelinks|descriptions", languages="fr")
            for q, x in r["entities"].items():
                an = lambda p: next((int(c["mainsnak"]["datavalue"]["value"]["time"][1:5]) for c in x.get("claims", {}).get(p, []) if c["mainsnak"].get("datavalue")), None)
                if an("P569") and an("P570"):
                    gens.append((-len(x["sitelinks"]), q, {"q": q, "nom": re.sub(r" \(.*\)$", "", x["sitelinks"]["frwiki"]["title"]), "quoi": re.sub(r"\s*\([^)]*\d{4}[^)]*\)", "", x["descriptions"].get("fr", {}).get("value", "")), "ne": an("P569"), "mort": an("P570")}))
        if gens:
            o[k] = [g for _, _, g in sorted(gens, key=lambda g: g[:2])[:5]]
        print(ville, len(titres), "pages,", len(gens), "personnes mortes", flush=True)
    return o


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    a = json.loads(SORTIE.read_text("utf-8")) if SORTIE.exists() else {"voisins": {}}
    a["saisons"] = saisons(Path(sys.argv[1]))
    if "--voisins" in sys.argv:
        a["voisins"] = voisins()
    lignes = [f'  "{k}": ' + json.dumps(a[k], ensure_ascii=False, separators=(",", ":")) for k in ("voisins", "saisons")]
    SORTIE.write_text("{\n" + ",\n".join(lignes) + "\n}\n", "utf-8")
    print(len(a["saisons"]["ecarts"]), "cases,", len(a["voisins"]), "communes avec des gens connus,", SORTIE.stat().st_size // 1024, "Ko")
