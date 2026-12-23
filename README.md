# Arbre généalogique Jastrzębski · Leclercq

Site d'une page, style parchemin, **piloté par les données** — en ligne :
**https://vinzlc.github.io/family-tree/**

## Fichiers

| Fichier / dossier | Rôle |
|---|---|
| `genealogie.json` | **La donnée** — personnes, unions, sources, lieux, récits. Seul fichier à éditer pour enrichir l'arbre. |
| `build.py` | Point d'entrée : `python3 build.py` régénère la page, `--check` valide la donnée. |
| `builder/` | Le générateur (Python stdlib, zéro dépendance) — un module par responsabilité. |
| `assets/` | CSS et JS éditables (inlinés dans la page au build). |
| `index.html` | **Page d'accueil**, écrite à la main : elle mène à la V1, à la V2 et à l'arbre d'Anaïs. |
| `v1.html` | **Généré** — ne pas éditer à la main (écrasé au prochain build). |
| `v2/` | La V2, « l'enquête » : générateur, données et documentation à part (`v2/README.md`). |
| `img/` | Images dérivées affichées (portraits recadrés, photos redimensionnées). |
| `sources/` | Scans d'origine (actes, photos…) — jamais affichés bruts, référencés à la racine. |
| `docs/` | Documentation : `ARCHITECTURE.md`, `SCHEMA.md`, `ROADMAP-V2.md`. |
| `tools/` | Outillage local (venv Pillow + `crop.py` pour les recadrages). |

## Workflow

```bash
# 1. éditer la donnée
$EDITOR genealogie.json
# 2. valider (références croisées, fichiers, règles vie privée)
python3 build.py --check
# 3. régénérer la page
python3 build.py
# 4. ouvrir v1.html (double-clic), ou rendu headless :
#    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
#      --headless=new --screenshot=render.png --window-size=1320,6200 \
#      file://$PWD/v1.html
```

Le build est **déterministe** : même JSON ⇒ même `v1.html` octet pour octet
(pratique pour vérifier qu'un refactoring ne change rien).

## Enrichir l'arbre

Le schéma complet, avec exemples et recettes (ajouter une personne, un
frère/une sœur collatéral, une branche alliée, un cousin épinglé, une source
avec transcription…), est dans **[docs/SCHEMA.md](docs/SCHEMA.md)**. Les
mécanismes internes (BFS des générations, liens de filiation SVG, lignées
colorées, carte Leaflet, validateur) sont dans
**[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)**. Les idées pour la suite :
**[docs/ROADMAP-V2.md](docs/ROADMAP-V2.md)**.

L'essentiel en trois lignes :

1. L'arbre remonte depuis `meta.rendering.rootUnionId` (l'union des parents du
   référent) ; chaque carte est stylée par sa **confiance** — `documented`
   (acte) · `probable` (index) · `inferred` (déduit) · `family` (mémoire
   familiale) · `unknown` (à retrouver).
2. Cliquer une carte ouvre la **fiche personne** (repères de vie, famille,
   notes, sources cliquables) ; les scans s'ouvrent dans une **lightbox** avec
   transcription (modernisée / texte d'époque) et téléchargement.
3. La **carte interactive** (Leaflet + OSM France, sépia) agrège les événements
   par lieu (`places{}.aliases`), trace la migration et la route d'émigration
   de 1929 avec distances.

> Dépendances en ligne : Google Fonts et Leaflet/tuiles OSM France (chargées en
> différé). Le reste fonctionne hors ligne.

## Vie privée & publication

Le dépôt est public : seuls les scans **référencés** par `genealogie.json`
sont versionnés (allowlist), et jamais un document privé d'une personne
vivante — `python3 build.py --check` refuse les fichiers `PRIVE*`. La
procédure complète de publication est dans `.claude/skills/publish/SKILL.md`.
