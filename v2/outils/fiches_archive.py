"""Lit un site généalogique Heredis conservé par l'Internet Archive : remonte les ascendants d'une fiche, ou descend ses enfants.

    python3 v2/outils/fiches_archive.py DOSSIER SITE PAGE#ID [PAGE#ID…] [--descendre]
    ex. … /tmp/fiches philippe.cayez.pagesperso-orange.fr 1224#24484

Une seule requête à la fois, avec une pause : au-delà, l'Internet Archive refuse les connexions.
Les pages sont gardées dans DOSSIER ; relancer la commande reprend où elle en était.
Une page met environ sept secondes : lancer en arrière-plan au-delà de quelques générations.
"""
import html, http.client, json, pathlib, re, sys, time, urllib.parse

UA = {"User-Agent": "genealogy-reader/1.0"}


def lire(c, chemin):
    """Suit une redirection interne ; rend (connexion, octets ou None)."""
    for essai in range(4):
        try:
            c = c or http.client.HTTPSConnection("web.archive.org", timeout=30)
            for _ in range(3):
                c.request("GET", chemin, headers=UA)
                r = c.getresponse()
                b = r.read()
                if r.status not in (301, 302):
                    break
                chemin = re.sub(r"^https?://web\.archive\.org", "", r.getheader("Location") or "")
            if r.status == 200:
                time.sleep(1.2)
                return c, b
            time.sleep(20 if r.status == 429 else 4)
        except (OSError, http.client.HTTPException):
            c = None
            time.sleep(20)
    return c, None


def net(x):
    x = re.sub(r"(?i)<br[^>]*>|</t[rd]>|</p>", "\n", x)
    x = html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", re.sub(r"[ \t\r\n]*\n[ \t\r\n]*", "\n", x)).strip()


def fiches(octets):
    """Une page contient une vingtaine de personnes, chacune ancrée par <A NAME="fN">."""
    bl = re.split(r'(?i)<A NAME="f(\d+)">', octets.decode("latin1"))
    for i in range(1, len(bl), 2):
        b = bl[i + 1]

        def parent(mot):
            k = re.search(mot + r"\s*:\s*</TD>\s*<TD[^>]*>(.*?)</TR>", b, re.S | re.I)
            k = k and re.search(r'fiche(\d+)\.htm#f(\d+)"', k[1])
            return k and [int(k[1]), int(k[2])]
        nom = re.sub(r"\s+", " ", net(re.split(r"(?i)</DIV>", b)[0]))
        yield int(bl[i]), {"nom": nom, "pere": parent("P[eè]re"), "mere": parent("M[eè]re"),
                             "enfants": [[int(x), int(y)] for z in re.findall(r"Enfants?\s*:\s*</TD>(.*?)</TR>", b, re.S | re.I)
                                         for x, y in re.findall(r"fiche(\d+)\.htm#f(\d+)", z)], "texte": net(b).split("Ces pages ont été créées")[0]}


def main():
    bas = "--descendre" in sys.argv
    if bas:
        sys.argv.remove("--descendre")
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    d, site = pathlib.Path(sys.argv[1]), sys.argv[2]
    d.mkdir(parents=True, exist_ok=True)
    c, index = None, d / "index.txt"
    if not index.exists():
        q = urllib.parse.urlencode({"url": site + "/fiches/*", "fl": "original,timestamp", "collapse": "urlkey", "filter": "statuscode:200", "limit": 30000})
        c, b = lire(c, "/cdx/search/cdx?" + q)
        index.write_bytes(b or sys.exit("L'Internet Archive ne répond pas."))
    pages = {int(m[2]): (m[1], m[3]) for m in re.finditer(r"(\S+/fiches/fiche(\d+)\.htm) (\d+)", index.read_text())}
    P, vues, lus, file = {}, set(), set(), [tuple(map(int, a.split("#"))) + (0, 1) for a in sys.argv[3:]]
    while file:
        n, i, g, sosa = file.pop(0)
        if bas and i in lus:
            continue
        lus.add(i)
        f = d / f"{n}.htm"
        if n not in vues and n in pages:
            if not f.exists():
                u, ts = pages[n]
                c, b = lire(c, f"/web/{ts}id_/{u}")
                if b:
                    f.write_bytes(b)
            if f.exists():
                P.update(fiches(f.read_bytes()))
            vues.add(n)
        p = P.get(i)
        print("  " * g + f"{'' if bas else str(sosa) + ' '}{p['nom'] if p else 'page absente'}  [fiche {n}#{i}]", flush=True)
        if bas:
            file[:0] = [(*e, g + 1, 0) for e in (p or {}).get("enfants", [])]
            continue
        for k, r in (("pere", 0), ("mere", 1)):
            if p and p[k]:
                file.append((*p[k], g + 1, 2 * sosa + r))
    (d / "fiches.json").write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(P), "fiches lues, texte complet dans", d / "fiches.json")


if __name__ == "__main__":
    main()
