# Architecture du générateur

> Pipeline : `genealogie.json` → `python3 build.py` → `index.html` (autoporteur).
> **Ne jamais éditer `index.html` à la main** — il est entièrement régénéré.
> `python3 build.py --check` valide la donnée sans régénérer (voir « Validateur »).

## Vue d'ensemble

```
genealogie.json         la donnée (source de vérité unique — voir docs/SCHEMA.md)
build.py                point d'entrée : python3 build.py [--check]
builder/                le générateur (Python stdlib uniquement, zéro dépendance)
  __init__.py           main() : charge le JSON, rend, écrit index.html
  constants.py          libellés FR, CONF_CLASS, AIEUL_TERMS, catégories de sources
  util.py               esc(), fr_date(), short_place(), haversine_km()
  assets.py             lit assets/ et inline CSS/JS dans la page
  imgsize.py            dimensions width/height des JPEG/PNG (anti-CLS), stdlib
  check.py              validateur --check (intégrité + règles projet)
  cards.py              CardsMixin — cartes personnes, couples, frères/sœurs, cousins
  treeview.py           TreeViewMixin — générations (BFS), lignées, liens FATREE
  panels.py             PanelsMixin — sources, graphie, encarts, galerie, lightbox
  modal.py              ModalMixin — fiche personne (JSON FAPEOPLE + popup)
  geomap.py             GeoMapMixin — carte Leaflet (JSON FAMAP)
  page.py               class Tree(mixins) — __init__ + render() (assemblage)
assets/                 front éditable avec coloration syntaxique, inliné au build
  head.html             <head> : meta, Open Graph, favicon, fonts, Leaflet (defer)
  styles.css            toute la feuille de style
  tree.js               tracé des liens de filiation + étiquettes + boutons alliés
  map-init.js           initialisation Leaflet (boot sur DOMContentLoaded)
  lightbox.js           gabarit — __FADOCS__ remplacé par le JSON des documents
  person-modal.js       gabarit — __FAPEOPLE__ remplacé par le JSON des personnes
```

La classe `Tree` (dans `page.py`) porte l'état partagé : `people` / `unions` /
`sources` (dicts par id), `R` (= `meta.rendering`) et `partner_ids` (tout id
partenaire d'une union = un ancêtre avec carte de couple ; un enfant d'union
absent de ce set = un collatéral). Les mixins ne font que du rendu ; ils
n'écrivent jamais dans la donnée.

**Déterminisme** : le build est reproductible octet par octet (même entrée ⇒
même `index.html`, quel que soit `PYTHONHASHSEED`). Ne jamais itérer un `set`
pour émettre du HTML/JSON — trier ou passer par une liste ordonnée. Ce
déterminisme sert de test : après un refactoring, comparer les hash avant/après.

## L'arbre : mise en page & connecteurs

Toutes les générations vivent dans UN canvas à défilement horizontal
(`#treeScroll` → `#tree`) dans `#treeWrap` ; chaque génération est une
`.gen-row[data-gen]` centrée ; chaque couple est un `.union-core[data-uid]`,
chaque carte porte `data-pid`. `tree_html()` (treeview.py) parcourt les
ancêtres en **BFS** depuis `meta.rendering.rootUnionId`, une génération par
rangée, du plus ancien (haut) au plus récent (bas).

- **Étiquettes de génération** : dans l'overlay `#genLabels` HORS du scroll
  (gouttière gauche fixe, jamais rognée). `assets/tree.js` (`placeLabels()`)
  centre chaque `.gen-side[data-gen]` verticalement sur sa rangée. Le bouton
  alliés par génération (`.gen-ext-btn`) vit dans ce même overlay et bascule
  `.show-ext` sur sa rangée via `data-gen`. Libellés étendus par `AIEUL_TERMS`
  (Trisaïeuls … Duodécaïeuls) + n° de génération.
- **Liens de filiation** : dessinés par `assets/tree.js` dans le
  `<svg id="treeLinks">` positionné derrière les cartes. `tree_html()` émet
  `FATREE.links = [[idEnfant, idUnionParente, classeLignée]]` et le script
  trace un coude depuis le **haut-centre de la carte de l'enfant** vers le
  bas-centre du couple parent — ancrer sur la personne (pas le couple) est ce
  qui rend lisible « qui descend de qui ». Un seul palier par fratrie ; les
  piles de collatéraux partagent une épine latérale. Recalculé à resize /
  toggle alliés / fonts-ready.
- **Lignées** : `branches()` étiquette chaque union ancestrale `s0`/`s1`
  (les deux branches issues des grands-parents, ex. Jastrzębski vs Leclercq).
  Les liens sont colorés par la branche du **parent** (`.branch-s0` gall,
  `.branch-s1` oxblood, tronc = hair) ; `.branch-legend` est la clé de couleurs.
- Les rangées sont simplement centrées (pas alignées sur les descendants) :
  une épine profonde peut « pencher » là où l'arbre s'élargit — c'est attendu,
  les traits colorés portent la descente.

## Conventions de domaine (à respecter)

- **Confiance → style de carte** (`CONF_CLASS`) : `documented`→`doc` (oxblood
  plein), `probable`/`inferred`→`prob` (gall tireté), `family`→`fam` (ocre
  plein — mémoire familiale rapportée par l'utilisateur), `unknown`→`unk`
  (pointillé). Ne **jamais** marquer `documented` un fait de mémoire familiale.
- **Hauteur unique des cartes** : `.person:not(.sib)` = `min-height:216px`,
  focale = `238px`. Cartes en colonne flex : `.p-body` en haut, `.src` épinglée
  en bas (`margin-top:auto`). Les min-heights sont juste au-dessus de la carte
  réelle la plus haute : un contenu qui déborde casse la grille — raccourcir le
  texte ou monter les DEUX min-heights ensemble. Les `.person.sib` sont exemptes.
- **Familles alliées** : `"tier": "extended"` sur la personne ET l'union.
  Masquées par défaut (`.stack.ext{display:none}`), révélées par génération
  (`.gen-ext-btn`) ou globalement (`#showAllBtn`). Exclues de la carte. Toutes
  les filiations alliées sont `probable` (Filae, non vérifié).
- **Collatéraux** : enfant d'union absent de `partner_ids` → petite carte
  « frère/sœur » (`sibling_card()`) À CÔTÉ de son germain, même génération,
  côté extérieur de son partenaire (`union_stack` → `.union-row`). Pour en
  ajouter un : le mettre dans `children` de l'union parentale sans le marier.
- **Cousins épinglés (`treeCousin`)** : LA seule exception à l'arbre ascendant.
  `treeCousin: {besideUnion, label, linkTo}` (niveau personne, pas de
  `parents.unionId` requis) → carte style sib à GAUCHE de l'union
  `besideUnion`, lien tracé vers la carte personne `linkTo` (les liens vers une
  personne entrent par le CÔTÉ de la carte). Ne PAS donner d'union au parent
  collatéral : il entrerait dans `partner_ids`, sortirait de la rangée de
  fratrie et son union ne serait jamais parcourue par le BFS — les deux
  disparaîtraient.
- **Empilement z-index** (tout nouvel overlay doit dépasser Leaflet ~1000) :
  carte plein écran 2000 < fiche personne 2500 < lightbox 3000.
- **`sources/` vs `img/`** : `sources/` = scans bruts fournis (jamais affichés
  bruts) ; `img/` = dérivés affichés (recadrages, redimensionnements). Les
  fichiers référencés par le JSON vivent à la RACINE de `sources/` ; le
  travail en cours est rangé en sous-dossiers (originaux-pdf/, recherche/,
  photos-originales/, archives-projet/…). Renommer à l'arrivée (kebab-case,
  contenu + date + cote).
- **Vie privée** : jamais de document récent/privé (CNI contemporaine…) dans
  `sources[]` ni en `portrait`. Le validateur refuse les fichiers `PRIVE*`.
- Les chemins `file` sont URL-encodés (`quote`) au build (espaces/accents).
  Sources image → lightbox partagée (⌕ + téléchargement) ; URLs et PDF →
  nouvel onglet (↗).

## Interactivité (100 % client, émise par le build)

- **Fiche personne** : `person_detail()` → dict par personne → JSON `FAPEOPLE`
  injecté dans `assets/person-modal.js` (placeholder `__FAPEOPLE__`). Clic ou
  Entrée sur une carte ouvre la popup. Les puces source image appellent
  `window.faShowImage` (exposé par l'IIFE lightbox).
- **Lightbox** : `assets/lightbox.js` (placeholder `__FADOCS__`) — vues
  multiples (annexes), transcription double onglet (modernisé / texte d'époque).
- **Carte** : Leaflet + tuiles OSM-France (filtre sépia). `map_data()` agrège
  les événements par lieu en cherchant chaque `event.place` dans les `aliases`
  du lieu ; segments de migration avec distances haversine ; route d'émigration
  numérotée. `⛶` bascule un popup plein écran. Leaflet est chargé en `defer` :
  `map-init.js` démarre sur `DOMContentLoaded` (qui suit l'exécution des
  scripts différés) — ne pas revenir à un chargement bloquant.

## Performance (décisions V1.5)

- Leaflet/markercluster en `defer` (ne bloque plus le premier rendu).
- Images de galerie et d'encarts : `loading="lazy" decoding="async"` +
  `width`/`height` intrinsèques calculés au build (`imgsize.py`) — zéro
  décalage de mise en page. Les cameos des cartes restent eager (haut de page,
  taille fixée par CSS).
- `head.html` : preconnect fonts/unpkg, dns-prefetch tuiles, favicon SVG
  inline, meta description + Open Graph (URL canonique GitHub Pages).
- Dépendances en ligne au rendu : Google Fonts + Leaflet/tuiles OSM. Tout le
  reste fonctionne hors ligne.

## Validateur (`python3 build.py --check`)

`builder/check.py` vérifie sans régénérer : unicité des ids, références
croisées (parents.unionId, partners, children, sources d'événements,
treeCousin), existence des fichiers (`sources[]`, annexes, portraits, galerie,
figures, signature), règles projet (fichier `sources[]` à la racine de
`sources/`, jamais de `PRIVE*`, tier extended cohérent personne/union,
personnes isolées jamais rendues, lieux de migration connus). Sortie
ERREUR/avert., code retour 1 si erreur. À lancer avant tout commit de donnée.

## QA de rendu

Pas de serveur de dev : ouvrir `index.html`, ou rendu headless (voir le skill
`qa-render`) :

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --screenshot=render.png --window-size=1320,3300 \
  file://$PWD/index.html
```

Chrome `--screenshot` capture depuis le HAUT et ignore le scroll — utiliser un
`--window-size` haut (6200px pour toute la page). Les overlays `position:fixed`
(lightbox, fiche, carte plein écran) se rendent toujours à 0,0.

## Outillage images

Ce Mac n'a ni ImageMagick, ni Pillow système, ni Quartz. Un venv persistant
existe : `tools/venv` (Pillow) + `tools/crop.py`. Ne jamais recréer de venv
jetable dans /tmp.
