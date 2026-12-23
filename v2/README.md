# Family tree V2

Un éventail de onze générations où chaque lien dit d'où il vient : lu sur un acte, relevé dans une base, repris d'un arbre en ligne, ou raconté par la famille. La V2 part des données de la V1 (`../genealogie.json`) sans jamais les modifier.

## Voir la page

Ouvrir `v2/index.html` dans un navigateur suffit. Il faut internet pour les polices et le fond de carte ; le reste fonctionne hors ligne.

## Construire

```bash
python3 v2/build.py --controle
```

Contrôle seulement : liens cassés, dates impossibles, données de personnes vivantes. N'écrit rien.

```bash
python3 v2/build.py
```

Reconstruit `index.html`, `recherche/carnet.md` et `recherche/demandes.md`. Ces trois fichiers sont générés : ne pas les modifier à la main.

```bash
tools/venv/bin/python v2/outils/images.py
```

À lancer après l'ajout d'un scan : recadre les actes et fabrique les vignettes.

## Les six vues

| Vue | Ce qu'on y fait |
|---|---|
| Éventail | Cliquer un ancêtre ouvre sa fiche. « Preuves » hachure ce qui n'est pas prouvé. La règle du bas montre qui vivait quelle année. |
| Actes | Tous les documents, avec transcription et zoom. |
| Frise | Les moments de la famille, chacun avec son document, et les faits d'époque. |
| Lieux | La carte, filtrée par année. |
| Récit | Huit chapitres. Chaque phrase soulignée mène à une personne ou à un document. |
| Enquête | Ce qui est prouvé, les prochains actes à lire, le carnet, les contradictions. |

`⌘K` cherche une personne, un acte, un lieu ou un chapitre.

## Ajouter une découverte

1. Déposer le scan dans `sources/`, avec un nom clair (contenu, date, cote).
2. Dans `donnees/complements.json` : décrire l'acte (`sources`), corriger ou ajouter les faits (`peoplePatch`), et noter le lien prouvé (`filiations`).
3. Écrire une ligne dans `journal`, même quand la recherche n'a rien donné.
4. Lancer les vignettes, le contrôle, puis la construction.

Le détail des champs est dans [CLAUDE.md](CLAUDE.md).

## Vie privée

Les personnes vivantes n'ont que leur nom : ni date, ni lieu, ni document. Le contrôle refuse la page si une de leurs dates y apparaît.
