# -*- coding: utf-8 -*-
"""Petites fonctions pures : échappement, dates françaises, lieux, distances."""
import math

from .constants import MONTHS


def esc(s):
    """Escape plain-text data fields (sources, questions, names)."""
    if s is None:
        return ""
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def fr_date(iso):
    if not iso:
        return None
    parts = str(iso).split("-")
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return "%s %s" % (MONTHS[int(parts[1])], parts[0])
    y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
    day = "1ᵉʳ" if d == 1 else str(d)
    return "%s %s %s" % (day, MONTHS[m], y)


def short_place(s):
    if not s:
        return s
    s = s.split(" (")[0]
    for cut in (", Galicie", ", district", ", Pas-de-Calais", ", France"):
        i = s.find(cut)
        if i > 0:
            s = s[:i]
    return s


def haversine_km(a, b):
    """Great-circle distance in km between (lat, lon) pairs."""
    lat1, lon1 = a
    lat2, lon2 = b
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lon2 - lon1)
    h = (math.sin(dphi / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlmb / 2) ** 2)
    return 2 * 6371.0 * math.asin(math.sqrt(h))
