---
name: qa-render
description: >
  Boucle de QA visuelle du site après un build : rendu headless Chrome de
  index.html, points de contrôle par section (arbre, liens de filiation,
  galerie, carte Leaflet, panneaux, fiche personne), pièges connus
  (screenshot depuis le haut uniquement, overlays fixed à 0,0, tuiles réseau).
  À utiliser après toute modification de builder/, assets/ ou genealogie.json,
  ou quand l'utilisateur demande de « vérifier le rendu », « faire une capture »,
  « contrôler la page ».
---

# QA de rendu headless

Pas de serveur de dev : le site est un `index.html` autoporteur. Chrome est
installé ; Pillow vit dans `tools/venv` pour découper les grandes captures.

## Recette de base

```bash
python3 build.py --check && python3 build.py
S=<scratchpad>   # les render*.png sont gitignorés mais préférer le scratchpad
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$C" --headless=new --screenshot=$S/top.png    --window-size=1320,2000 --hide-scrollbars file://$PWD/index.html
"$C" --headless=new --screenshot=$S/full.png   --window-size=1320,6200 --hide-scrollbars --virtual-time-budget=9000 file://$PWD/index.html
"$C" --headless=new --screenshot=$S/mobile.png --window-size=390,3000  --hide-scrollbars file://$PWD/index.html
```

Puis Read les PNG. Une page complète ≈ 6200 px de haut (2026-07) — ajuster si
le site s'allonge. Pour lire un détail, découper avec Pillow :

```bash
tools/venv/bin/python3 -c "from PIL import Image; im=Image.open('$S/full.png'); \
im.crop((0, 3400, 1320, 4650)).save('$S/map.png')"
```

## Pièges (vécus)

- `--screenshot` capture **depuis le haut, ignore le scroll** : le bas de page
  n'existe que si `--window-size` est assez haut.
- Les overlays `position:fixed` (lightbox 3000, fiche 2500, carte plein écran
  2000) se rendent à 0,0 — inutiles en headless sans interaction.
- Les tuiles OSM et Google Fonts demandent le réseau ; `--virtual-time-budget`
  laisse le temps aux tuiles d'arriver. Une carte grise = tuiles pas encore
  chargées, pas forcément un bug — re-capturer avec un budget plus grand avant
  de conclure.
- Leaflet est chargé en `defer` et `map-init.js` démarre sur DOMContentLoaded :
  si la carte n'apparaît pas du tout (ni fond, ni contrôles ±), c'est une vraie
  régression de ce mécanisme.

## Points de contrôle

1. **Haut** : masthead, légende des confiances, légende des lignées, arbre
   avec liens de filiation dessinés (SVG non vide), étiquettes de génération
   dans la gouttière gauche en face de leur rangée.
2. **Arbre** : hauteur unique des cartes d'une même rangée (pas de carte qui
   « pousse ») ; piles de frères/sœurs du bon côté ; cousin épinglé relié par
   le CÔTÉ de la carte parent.
3. **Milieu** : galerie 5 photos (lazy → présentes dans une capture pleine
   hauteur), carte initialisée avec contrôles et secteurs.
4. **Bas** : encart route d'émigration, panneau graphie, encarts historiques,
   panneau sources (catégories repliées), footer scellé ❦.
5. **Mobile (390px)** : pas de scroll horizontal de page (le scroll de l'arbre
   est interne), cartes lisibles, panneaux en une colonne.
6. Console : `"$C" --headless=new --dump-dom file://$PWD/index.html >/dev/null`
   en cas de doute JS (les erreurs sortent sur stderr).
