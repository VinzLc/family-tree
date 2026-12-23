# -*- coding: utf-8 -*-
"""Dimensions intrinsèques (width/height) des JPEG/PNG locaux, en stdlib.

Utilisé pour émettre width= / height= sur les <img> de la galerie et des
encarts : le navigateur réserve la place avant chargement (zéro décalage de
mise en page), le CSS `height:auto` conservant les proportions.
"""
import os
import struct
from functools import lru_cache

from .assets import ROOT


@lru_cache(maxsize=None)
def image_size(relpath):
    """(largeur, hauteur) d'une image locale du dépôt, ou None (URL, absent, illisible)."""
    if not relpath or relpath.startswith("http"):
        return None
    path = os.path.join(ROOT, relpath)
    try:
        with open(path, "rb") as f:
            head = f.read(26)
            if head.startswith(b"\x89PNG\r\n\x1a\n"):
                w, h = struct.unpack(">II", head[16:24])
                return (w, h)
            if head.startswith(b"\xff\xd8"):
                return _jpeg_size(f)
    except (OSError, struct.error):
        return None
    return None


def _jpeg_size(f):
    """Parcourt les segments JPEG jusqu'au SOFn qui porte les dimensions."""
    f.seek(2)
    while True:
        b = f.read(1)
        if not b:
            return None
        if b != b"\xff":
            continue
        marker = f.read(1)
        while marker == b"\xff":
            marker = f.read(1)
        if not marker:
            return None
        m = marker[0]
        if 0xD0 <= m <= 0xD9:  # RSTn / SOI / EOI : pas de longueur
            continue
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):  # SOFn
            f.read(3)  # longueur (2) + précision (1)
            h, w = struct.unpack(">HH", f.read(4))
            return (w, h)
        (seglen,) = struct.unpack(">H", f.read(2))
        f.seek(seglen - 2, 1)


def dim_attrs(relpath):
    """' width="W" height="H"' prêt à insérer dans une balise <img>, ou ''."""
    sz = image_size(relpath)
    return (' width="%d" height="%d"' % sz) if sz else ""
