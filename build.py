#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py — génère index.html à partir de genealogie.json.

Usage :  python3 build.py
La donnée vit dans genealogie.json ; la mise en page vit dans builder/ (Python)
et assets/ (CSS/JS inlinés au build). Pour étoffer l'arbre : éditer le JSON
puis relancer ce script.
"""
import sys

from builder import main

if __name__ == "__main__":
    sys.exit(main())
