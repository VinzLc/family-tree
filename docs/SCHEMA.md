# Référence du schéma `genealogie.json`

La donnée est un seul JSON, source de vérité unique du site. Ids : personnes
`p_*`, unions `u_*`, sources `s_*`. Après toute édition :
`python3 build.py --check` (validation) puis `python3 build.py` (régénération).

Clés racine : `meta`, `people[]`, `unions[]`, `sources[]`, `surnameHistory{}`,
`historyCards[]`, `researchQuestions[]`, `gallery{}`, `places{}`.

## meta.rendering

Pilote le gabarit de la page.

```jsonc
"meta": { "rendering": {
  "rootUnionId": "u_jeanmarc_sylvie",      // entrée de l'arbre (union des parents du référent)
  "eyebrow": "Arbre généalogique · établi en juin 2026",
  "headline": { "left": "Jastrzębski", "right": "Leclercq" },
  "route": "…HTML libre du sous-titre…",
  "continues": "La famille se poursuit · jusqu'à aujourd'hui",
  "footer": ["ligne 1", "ligne 2"],
  "map": { "title": "…", "subtitle": "…",
           "regions": { "galicie": { "name": "Galicie", "detail": "berceau…" } } },
  "migration": [["gwoznica", "drohobycz"], ["drohobycz", "noyelles"]],  // paires de clés places
  "emigrationRoute": { "title": "…", "period": "v. 1929-1930", "intro": "…",
    "waypoints": [{ "name": "Drohobycz", "detail": "départ", "note": "…",
                    "lat": 49.35, "lon": 23.51 }] }   // étapes numérotées auto
}}
```

## people[]

```jsonc
{
  "id": "p_hubert1696_leclercq",
  "names": { "given": "Hubert", "surname": "Leclercq",
             "marriedSurname": "…",            // affiché « épouse X » dans la fiche
             "variants": ["le Clercq"] },       // graphies alternatives
  "sex": "M",                                   // "M" | "F"
  "living": true,                               // vivante : prénom et nom seulement (contrôlé)
  "relationToReference": "père",               // documentaire (non rendu)
  "parents": { "unionId": "u_noel_therese",     // filiation (dessine le lien)
               "confidence": "documented" },    // teinte la carte si pas de display.confidence
  "events": [ /* voir Événements */ ],
  "notes": "texte libre (fiche personne)",
  "tier": "extended",                           // famille alliée : masquée par défaut, hors carte
  "display": {                                  // optionnel — sinon auto depuis events
    "confidence": "documented",  // documented | probable | inferred | family | unknown
    "role": "PETIT CENSIER · HARNES",           // petite ligne en capitales
    "meta": "…HTML libre…",                     // corps de la carte (auto_meta sinon)
    "src": "Baptême 1696 · sépulture 1751",     // pied de carte (auto_src sinon)
    "tag": "⚜ maire d'Harnes 1791-1798"         // ruban des cartes sib/cousin uniquement
  },
  "portrait": { "file": "img/hubert.jpg", "alt": "…", "source": "s_photo_x" },
  "descendants": {                              // descendance d'un collatéral (fiche seulement)
    "spouse": "Marie Unetelle", "note": "…",
    "children": [{ "name": "Jean", "date": "1750-01-04" }] },
  "treeCousin": {                               // cousin épinglé (exception — voir ARCHITECTURE)
    "besideUnion": "u_pm1743_devillers",        // s'affiche à gauche de cette union
    "label": "cousin germain",                  // étiquette du groupe
    "linkTo": "p_jeanphilippe_leclercq" }       // carte PERSONNE vers laquelle le lien est tracé
}
```

### Événements (`people[].events[]` et `unions[].events[]`)

```jsonc
{ "type": "birth",              // birth | baptism | death | marriage | occupation |
                                 // military | residence | religion | civic
  "date": "1696-08-26",         // "AAAA" | "AAAA-MM" | "AAAA-MM-JJ" (rendu français auto)
  "place": "Harnes, Pas-de-Calais, France",   // matché contre places{}.aliases pour la carte
  "value": "manouvrier",        // pour occupation/military/religion/civic…
  "note": "précision affichée en italique dans la fiche",
  "sources": ["s_bapteme_1696"],
  "confidence": "documented" }
```

Dates : `birth`/`baptism`/`death`/`marriage` alimentent carte + fiche + carte
géo. Un événement `documented` suffit à teinter la carte en « documenté » si
ni `display.confidence` ni `parents.confidence` ne sont posés.

## unions[]

```jsonc
{
  "id": "u_hubert1696_bauduin",
  "partners": ["p_hubert1696_leclercq", "p_mariecatherine_bauduin"],  // 1 ou 2
  "children": ["p_pm1743_leclercq", "p_pierreignace_leclercq"],
  "childrenConfidence": "documented",           // documentaire
  "events": [{ "type": "marriage", "date": "1725-11-27", "place": "Harnes…",
               "sources": ["s_mariage_1725"] }],
  "notes": "…",
  "tier": "extended",                            // avec tier sur les 2 partenaires aussi
  "display": { "focal": true,                    // style « pivot » (cartes élargies)
               "marriageTag": "<b>27 nov. 1725</b> · Harnes" }
}
```

Règles : un enfant qui figure dans `partners` d'une autre union = ancêtre
(carte de couple) ; sinon = collatéral (carte « frère/sœur » à côté de son
germain). Le BFS remonte via `partners[].parents.unionId`.

## sources[]

```jsonc
{
  "id": "s_bapteme_1696",
  "type": "parish-record",   // census | civil-record | parish-record | military-record |
                              // passport | identity-document | land-record | assembly-record |
                              // press | index-database | family-tree | compiled-tree |
                              // compiled-document  (→ catégories repliables du panneau)
  "title": "Acte de baptême de Hubert Leclercq (1696)",
  "shortLabel": "Baptême 1696",                 // pied de carte + puces de la fiche
  "file": "sources/bapteme-1696….jpg",          // RACINE de sources/, ou URL http(s)
                                                 // image → lightbox ; PDF/URL → onglet
  "repository": "AD62", "citation": "5 MIR …", "coverage": "Harnes 1690-1710",
  "eventDate": "1696-08-26",                    // clé de tri chronologique de la catégorie
  "recordDate": "…", "place": "…", "language": "fr", "issuer": "…", "validity": "…",
  "note": "…",
  "concerns": "Concerne Hubert Leclercq (baptême).",  // sinon auto-déduit des événements
  "annexes": [{ "file": "sources/…pt2.jpg", "caption": "2ᵉ vue" }],  // vues supplémentaires
  "transcription": "texte modernisé",
  "transcriptionOriginal": "texte d'époque",    // active l'onglet « Texte d'époque »
  "transcriptionNote": "note de lecture"
}
```

**Vie privée : jamais de document récent de personne vivante** (`--check`
refuse les fichiers `PRIVE*`). Une source peut rester citée sans `file` : elle
s'affiche alors sans lien. **Personne vivante (`living: true`) : prénom et nom
seulement** — `--check` refuse tout événement, tout `variants` et toute date sur
sa fiche ; sur son mariage, seule l'année est admise (ni lieu, ni note, ni source). Le dépôt public ne versionne que les scans
référencés (allowlist — voir le skill `publish`).

## places{} et carte

```jsonc
"places": { "harnes": {
  "name": "Harnes", "detail": "berceau Leclercq", "region": "bassin",  // clé de meta.rendering.map.regions
  "lat": 50.44, "lon": 2.90,
  "aliases": ["harnes"]        // sous-chaînes cherchées (insensible casse) dans event.place
}}
```

Un lieu sans événement agrégé n'apparaît pas. Les personnes/unions
`tier: extended` sont exclues de la carte.

## Panneaux narratifs

- `surnameHistory{}` : `title`, `intro`, `attestations[]{year, form, joined, doc}`,
  `paragraphs[]`, `signature{file, full, alt, caption}` (file = détail `img/`,
  full = scan `sources/` ouvert en lightbox).
- `historyCards[]` : `title`, `intro`, `timeline[]{date, text, strong}`,
  `paragraphs[]`, `figures[]{file, full, alt, caption}` (ou `figure{…}` au
  singulier ; plusieurs figures s'empilent en colonne à côté de la frise).
- `researchQuestions[]` : `question`, `rationale`, `priority` (high|medium|low — ordre du panneau).
- `gallery{}` : `title`, `subtitle`, `items[]{file, full, alt, caption, note}`
  (file = vignette `img/`, full = version lightbox).

## Recettes rapides

- **Ajouter une personne ancêtre** : créer `people[]` + la relier comme
  partenaire d'une union existante ou nouvelle ; renseigner `parents.unionId`
  si sa propre ascendance est connue.
- **Ajouter un frère/une sœur** : l'ajouter dans `children` de l'union
  parentale, sans lui créer d'union.
- **Ajouter une branche alliée** : personnes + unions avec `"tier":"extended"`
  des deux côtés, épouse déjà présente reliée via `parents.unionId` ;
  confiance `probable`.
- **Épingler un cousin** : `treeCousin{besideUnion,label,linkTo}` — ne PAS
  créer d'union pour son parent collatéral (voir ARCHITECTURE, il disparaîtrait).
- Après édition : `python3 build.py --check && python3 build.py`.
