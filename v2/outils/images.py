#!/usr/bin/env python3
"""Fabrique les images de la V2 : recadrages (v2/img/actes) et vignettes (v2/img/vignettes).

    tools/venv/bin/python v2/outils/images.py            # ne refait que ce qui manque
    tools/venv/bin/python v2/outils/images.py --tout     # refait tout

Les scans d'origine ne sont jamais modifiés. Aucun fichier PRIVE* n'est accepté.
"""
import io, json, re, sys, unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

RACINE = Path(__file__).resolve().parents[2]
V2 = RACINE / "v2"
Image.MAX_IMAGE_PIXELS = None


def nom_vignette(fichier):
    """Nom de vignette stable et sans accent (même règle que build.py)."""
    s = unicodedata.normalize("NFKD", unicodedata.normalize("NFC", fichier))
    s = s.encode("ascii", "ignore").decode().lower()
    s = re.sub(r"^(sources|v2/img/actes|img/actes|img)/", "", s)
    return re.sub(r"[^a-z0-9]+", "-", s.rsplit(".", 1)[0]).strip("-") + ".jpg"


def image_de_pdf(chemin):
    """Plus grande image JPEG contenue dans un PDF de visionneuse d'archives."""
    b, mieux = chemin.read_bytes(), b""
    motif = rb"/Subtype\s*/Image.{0,400}?/Filter\s*/DCTDecode.{0,80}?/Length (\d+).{0,20}?stream\r?\n"
    for m in re.finditer(motif, b, re.S):
        d = b[m.end():m.end() + int(m.group(1))]
        if len(d) > len(mieux):
            mieux = d
    if not mieux:
        raise SystemExit(f"Pas d'image JPEG dans {chemin}")
    return Image.open(io.BytesIO(mieux))


def ouvrir(rel):
    if "PRIVE" in rel.upper():
        raise SystemExit(f"Refus : {rel} est un document privé.")
    p = RACINE / rel
    im = image_de_pdf(p) if p.suffix.lower() == ".pdf" else ImageOps.exif_transpose(Image.open(p))
    return im.convert("RGB")


def main():
    tout = "--tout" in sys.argv
    conf = json.loads((V2 / "donnees/images.json").read_text("utf-8"))
    v1 = json.loads((RACINE / "genealogie.json").read_text("utf-8"))
    comp = json.loads((V2 / "donnees/complements.json").read_text("utf-8"))
    exclus = set(comp.get("sourcesExclues", []))
    n = 0
    for d in conf["derives"]:
        out = V2 / "img/actes" / d["sortie"]
        if out.exists() and not tout:
            continue
        im = ouvrir(d["src"])
        dr = ImageDraw.Draw(im)
        for m in d.get("masques", []):
            dr.rectangle(m, fill=im.getpixel((max(m[0] - 8, 0), max(m[1] - 8, 0))))
        if d.get("cadre"):
            im = im.crop(d["cadre"])
        im.thumbnail((2000, 2400), Image.LANCZOS)
        im.save(out, quality=80, optimize=True, progressive=True)
        n += 1
    fichiers = ["v2/img/actes/" + d["sortie"] for d in conf["derives"]] + conf["albums"]
    for s in v1["sources"] + comp.get("sources", []):
        if s["id"] in exclus:
            continue
        s.update(comp.get("sourcesPatch", {}).get(s["id"], {}))
        for f in [s.get("file")] + [a["file"] for a in s.get("annexes") or []]:
            if f and not f.startswith("http") and not f.lower().endswith((".pdf", ".docx")):
                fichiers.append(f)
    for f in sorted(set(fichiers)):
        out = V2 / "img/vignettes" / nom_vignette(f)
        if out.exists() and not tout:
            continue
        im = ouvrir(f)
        im.thumbnail((520, 720), Image.LANCZOS)
        im.save(out, quality=72, optimize=True, progressive=True)
        n += 1
    print(f"{n} image(s) écrite(s), {len(set(fichiers))} vignettes suivies.")


if __name__ == "__main__":
    main()
