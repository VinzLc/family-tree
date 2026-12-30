# CLAUDE.md, V2

Complète le `CLAUDE.md` de la racine pour tout ce qui est sous `v2/`. Répondre et écrire en français.

## Principe

`../genealogie.json` (V1, **lu, jamais modifié**) + `donnees/*.json` → `python3 v2/build.py` → `index.html`, `recherche/carnet.md`, `recherche/demandes.md` (tous trois générés).

Bibliothèque standard seulement, sortie déterministe : ne jamais itérer un `set` en émettant. Vérifier avec deux `PYTHONHASHSEED` différents.

## Une autre personne de départ

`donnees/site.json` décrit la page : personne de départ, titre, familles et couleurs, cadres de la carte, vues. `python3 v2/build.py --site NOM` construit `v2/NOM/index.html` depuis `v2/NOM/donnees/` (`site.json`, `complements.json`), sans données V1. Une famille peut emprunter la couleur d'une autre (troisième valeur). Après un changement du moteur, vérifier les deux pages.

`anais/` : l'ascendance d'Anaïs Ferron, publiée le 23 décembre 2026 à la demande de Vincent. Mêmes règles de preuve et de vie privée. Ne jamais y montrer une image des Archives de la Somme : leurs conditions l'interdisent, on cite et on transcrit seulement.

## Règles de preuve

- **On ne crée jamais un fait sans source.** Une hypothèse va dans `contradictions`, `journal` ou un bloc `doute` du récit, pas dans `peoplePatch`.
- Niveaux : `acte` (document lu) > `base` (index d'archives ou base officielle) > `probable` (confiance de plus de 90 %, voir plus bas) > `indice` (déduction qui croise plusieurs sources ; dire lesquelles dans `preuve`) > `arbre` (arbre en ligne) > `famille` (mémoire, ne jamais la monter en `acte`) > `vide`.
- Un ancêtre est **prouvé** si `filiations[enfant].niveau == "acte"` : un document lu nomme le lien. Un acte qui cite seulement la personne ne prouve pas ses parents.
- Un lien est **`probable`** s'il a au moins deux sources, dont un contrat, un index ou un acte transcrit par un autre chercheur, et aucune contradiction ouverte sur ce lien. Des arbres seuls, même nombreux, restent `arbre`. Règle demandée par Vincent le 23 décembre 2026. Un `probable` n'est pas « prouvé » et ne compte pas dans une chaîne complète. Le contrôle refuse un `probable` à moins de deux sources.
- Une **chaîne complète** n'a que des liens `acte` jusqu'à Vincent. Dans un texte, ne pas confondre les deux nombres (`gens` et `complets`).
- Deux sources se contredisent : garder les deux dans `contradictions`, dire laquelle est retenue (`tranche` commence par « Retenu ») ou quel acte trancherait.
- Lecture douteuse d'un manuscrit : `[?]` dans la transcription.
- Une recherche sans résultat s'écrit aussi dans `journal` (`pas-trouve`), pour ne pas la refaire.
- Une alerte du contrôle ne se fait pas taire en changeant une date : on l'explique dans `alertesExpliquees` (« Expliqué : … » si un acte la résout).

## Périmètre

Contrairement à la V1, la V2 couvre aussi le côté maternel (Molnar, Zadłużny, Delporte, Delcroix), ajouté le 23 décembre 2026 à la demande de Vincent. Nicole Delporte est traitée comme vivante tant qu'on n'a pas confirmation du contraire.

## Sources en ligne

- Lire `robots.txt` avant d'interroger un site. Geneachtimi, MemorialGenWeb et Open Archives refusent les robots d'IA ; Geneanet, GenNPdC, Geneawiki et szukajwarchiwach affichent une vérification anti-robot : ne pas la contourner. Même chose pour la base des mineurs des Archives nationales du monde du travail (recherche-anmt.culture.gouv.fr). Un moteur de recherche en montre des extraits, à noter comme tels.
- Geneteka : **à faire lire par Vincent**. Le site peut donner de fausses lignes aux programmes (constat du 30 décembre 2026 ; nos lignes concordent avec les actes que nous avons). Paroisse de Niebylec avant 1864, de Gwoźnica Górna après. **Une veuve y est indexée sous le nom de son premier mari.**
- Registres de Mokrzany : https://archium.tsdial.archives.gov.ua/files/141195/ (naissances 1785-1837, mariages 1785-1874, décès 1785-1844) et `/files/141196/` (décès 1845-1888, puis ceux de Winniki 1894-1907). Baptêmes et décès lus en entier le 30 décembre 2026 : le rang des vues utiles est dans `sources/recherche/recherche-6-strategies-2026-12-30.md`. Outil : `outils/loupe-lviv.js`.
- Archives nationales hongroises (https://adatbazisokonline.mnl.gov.hu) : recherche permise, images interdites aux robots. Sárisáp y est, mais les registres civils lus par ordinateur ne couvrent que le comitat de Pest.
- Refusés aux robots, en plus de la liste ci-dessus : bibliothèque de Haute-Autriche (`/viewer/search/`), hungaricana, Matricula, FamilySearch.
- Fiches de Philippe Cayez (Harnes, Noyelles, Givenchy ; actes transcrits, cotes de contrats) : site disparu, lisible dans l'Internet Archive avec `outils/fiches_archive.py` (ascendants, ou descendants avec `--descendre`). Ascendance Beghin (Noyelles) : http://maxime.beghin.free.fr/a5.htm.
- WikiTree : la page web affiche une vérification, mais l'interface publique (`api.wikitree.com/api.php`) est ouverte. Leur documentation demande un paramètre `appId` ; sans lui, la limite est atteinte aussitôt.
- genealogiepasdecalais.fr refuse `curl` : passer par le navigateur.
- Genealo (https://www.genealo.net/Index-Mariages-PdC) : index des mariages, Noyelles 1737-1936, Harnes 1793-1913, Montigny 1737-1907, Lens et Hénin jusqu'en 1937. La recherche demande un compte, que Vincent doit créer lui-même. `robots.txt` : dix secondes entre deux pages.
- Mariages de Harnes 1900-1913, lisibles sans compte, sans les parents : http://reneservais.wifeo.com/mariages-de-harnes-1900-1913.php (en `http` seulement).
- Filae interdit tout outil automatique dans ses conditions de vente ; GénéaFrance et schneiderch.com le refusent dans `robots.txt`. Ne pas les ouvrir : au mieux, l'extrait d'un moteur de recherche.
- Somme : `outils/loupe-somme.js`. Lacunes connues : Hautvillers 1727-1732, Cambron 1717-1736.
- Collection Béthencourt : l'index donne des numéros de contrat par nom et par village ; croiser les listes révèle les noms d'un même contrat.

## Vie privée (dépôt public)

- Personne vivante : prénom et nom seulement. `fuites()` dans `build.py` refuse la page si une fiche de vivant contient autre chose, ou si une date complète depuis 1920 n'appartient ni à un défunt, ni à un document, ni au carnet. Une date légitime se justifie dans `datesPubliques`, avec sa raison. Le contrôle ne voit pas une année seule ni un lieu : relire les textes.
- Aucun fichier `PRIVE*`, aucun acte récent. `sourcesExclues` retire de la V2 les sources V1 concernées.
- Recensements du XXᵉ siècle : recadrer sur le ménage de la famille. L'arbre d'André a une note masquée (date de naissance d'une personne peut-être vivante) : utiliser `img/actes/`, pas le scan d'origine.
- Aucune recherche en ligne sur une personne vivante. Une descendance s'arrête donc à la dernière personne morte ; pour la suite, demander à la famille. Aucun courrier envoyé sans accord explicite.
- Avant de publier : voir le skill `publish`. La V2 affiche des fichiers de `../sources/` et `../img/`, ils doivent être suivis par git.

## Données (`donnees/`)

`complements.json`, la couche posée sur la V1 :

| Clé | Rôle |
|---|---|
| `sources`, `sourcesPatch`, `sourcesExclues` | Ajoute, corrige ou retire des documents. `annexes[]` : vues supplémentaires. |
| `people`, `unions` | Nouvelles personnes et unions, même schéma que la V1 (`../docs/SCHEMA.md`). Elles portent l'étiquette « Nouveau ». |
| `unionsPatch` | `childrenAjout`, `evenements` (ajoutés), `remplace: true` (écarte les événements V1). |
| `peopleExclus`, `unionsExclues` | Retire de la V2 des personnes ou des unions V1 reconnues fausses. L'expliquer dans `contradictions`. |
| `peoplePatch` | `noms`, `notes`, `evenements` (ajoutés), `remplace` (types d'événements V1 écartés), `confirme` (source en plus sur un événement). |
| `filiations` | Par enfant : `niveau`, `preuve` (une phrase), `sources`, `nouveau`, et `suite` (ce qui manque encore, affiché dans l'Enquête quand aucune `demande` ne vise ce lien). |
| `descendance` | Par personne sans enfant connu : `etat` (`sans`, `cherche`, `piste`, `recent`) et `texte`, montrés dans l'onglet Cousins. Sans entrée : mort avant 15 ans → sans descendance ; né après 1900 → suite trop récente ; sinon → à chercher. |
| `contradictions`, `alertesExpliquees`, `journal`, `demandes` | L'enquête. `demandes[].prouve` = l'enfant dont l'acte prouverait les parents. |
| `lieux` | Coordonnées et alias. Tout lieu cité doit y être rattachable. |

`contexte.json` : `faits` d'époque (chacun avec son URL, vérifiée), `frise`, `recit`. Balises du récit : `[[p:id|texte]]` personne, `[[s:id|texte]]` source, `[[c:id|texte]]` fait d'époque.

`alentours.json` (commun aux deux pages, produit par `outils/alentours.py`) : saisons depuis 1600 par case de deux degrés, et gens connus nés dans les mêmes villes. À relancer quand un lieu est ajouté, sinon il n'a pas de saison. `lieux[].histoire` et `histoireUrl` : sous quel pays était le lieu.

`images.json` : recadrages (`cadre` = gauche, haut, droite, bas en pixels du scan) et masques, produits par `tools/venv/bin/python v2/outils/images.py` (`--tout` pour tout refaire).

## Application (`app/`)

`gabarit.html` + `style.css` + `app.js`, fondus dans `index.html`. Pas de dépendance hors Leaflet et Google Fonts.

- Adresse : `#/vue/argument;p=personne;s=source`. Tout ce qui s'ouvre passe par `aller()`, pour que le bouton Retour le referme.
- Couleurs des branches, une par arrière-grand-parent de Vincent : lin (Leclercq), brique (Lesire), seigle (Jastrzębski), sapin (Bezyk), prune (Molnar), azur (Zadłużny), mûre (Delporte), olive (Delcroix). Dans cet ordre, deux voisines restent distinctes pour un daltonien : le revérifier avant d'en changer. Elles désignent une famille, jamais un niveau de preuve. Le texte reste à l'encre.
- Onglet **Cousins** (`#/cousins/UNION`) : descendance d'un couple, de gauche à droite. La lignée directe reste sur la première ligne, les frères et sœurs dessous. `site.json` → `cousins` donne le couple ouvert par défaut. Au-delà de 40 descendants, les branches collatérales sont repliées. `cousinage()` calcule la parenté affichée sur la fiche.
- Onglet **Frise** : trois vues, `#/frise` (les moments), `#/frise/vies` (une ligne par ancêtre, une année choisie ne montre que les vivants de l'année), `#/frise/chiffres` (âges, métiers, distances, mois, climat). Chaque chiffre dit sur combien de personnes il repose. Les âges ne comptent que les vies dont les deux dates sont complètes ; pas de médiane sous cinq adultes. Les graphiques restent à l'encre, la couleur désigne une famille.
- Onglet **Lieux** : fond d'aujourd'hui, carte de l'état-major (vers 1850) ou de Cassini (vers 1760), servies par l'IGN. Elles ne couvrent que la France.
- Une saison n'apparaît sur une fiche que si elle s'écarte d'au moins un degré de la moyenne du XXᵉ siècle. Elle est reconstituée, jamais dite « mesurée ».
- Le projet Storigin (https://github.com/etienne0101/storigin, licence Apache 2.0) a servi de référence le 24 décembre 2026. Ses guides `prompts/guides/` valent une relecture avant d'ajouter une vue. Garder son crédit et celui de la NOAA au bas des chiffres.
- Un niveau de preuve se lit à la forme du signe et au texte, jamais à la couleur seule.
- Part d'un ancêtre dans l'éventail : proportionnelle à (nombre d'ancêtres terminaux)^0,64. Un parent inconnu garde une case « ? ».

## Vérifier

```bash
python3 v2/build.py --controle
```

Puis regarder les sept vues et les trois pages de la frise, une fiche, un acte et la recherche, en 1440 px et en 375 px. La V1 doit rester intacte : `python3 build.py --check` et `git diff --stat` sans fichier touché hors de `v2/`.
