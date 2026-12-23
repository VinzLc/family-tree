# Pistes pour la V2

Backlog d'idées, classées par valeur/effort. La V1 est en ligne
(https://vinzlc.github.io/family-tree/) ; le générateur est maintenant
modulaire (`builder/` + `assets/`) et validé (`--check`), ce qui rend ces
chantiers abordables un par un.

## Contenu & recherche (le cœur du projet)

- [ ] **Épuiser `researchQuestions[]`** (16 pistes ouvertes) — chaque acte
      retrouvé remonte la confiance d'une carte de `probable` à `documented`.
- [ ] **Transcriptions systématiques** : viser une transcription (modernisée +
      texte d'époque) pour chaque acte manuscrit référencé.
- [ ] **Frise chronologique familiale** : vue alternative « temps » (naissances,
      mariages, décès, guerres, migrations) croisant les deux lignées avec les
      événements historiques déjà racontés dans `historyCards`.
- [ ] **Pages « lieu »** : Harnes, Noyelles, Drohobycz — regrouper actes,
      cartes anciennes (plan du marais 1792…) et récits par lieu.

## Fonctionnalités site

- [ ] **Recherche/filtre de personnes** : un champ qui filtre les cartes et
      centre l'arbre sur la personne (les données sont déjà côté client dans
      `FAPEOPLE`).
- [ ] **Permaliens** : `#p_<id>` ouvre la fiche personne directement (partage
      d'une personne précise avec la famille).
- [ ] **Export GEDCOM** : `python3 build.py --gedcom` pour l'interopérabilité
      (Geneanet, Filae, logiciels de généalogie). Le schéma JSON s'y prête bien.
- [ ] **Mode impression** : feuille `@media print` dédiée (l'arbre en
      plusieurs pages A4 paysage, panneaux en portrait) pour offrir une version
      papier.
- [ ] **Navigation clavier dans l'arbre** (flèches entre cartes) et rôles ARIA
      plus complets sur les cartes (`role="button"`, `aria-haspopup`).

## Technique

- [ ] **Auto-hébergement des polices** (Google Fonts → woff2 locaux) : dernier
      point de dépendance réseau bloquant le rendu ; gain net hors ligne.
- [ ] **Miniatures responsives** : générer des variantes `srcset` des photos de
      galerie au build (Pillow via `tools/venv`) — la page charge ~1,5 Mo
      d'images aujourd'hui.
- [ ] **CI GitHub Actions** : `python3 build.py --check` + build + comparaison
      du hash sur chaque push ; échec si la donnée est cassée ou si
      `index.html` committé n'est pas à jour.
- [ ] **Tests du générateur** : quelques tests unitaires ciblés (fr_date,
      imgsize, check.py, ordre déterministe de FATREE) — le golden hash
      couvre déjà le rendu global.
- [ ] **Découpage du JSON** (si `genealogie.json` devient ingérable, >500 Ko) :
      un fichier par famille (`data/leclercq.json`, `data/jastrzebski.json`…)
      fusionnés au build. Pas urgent.

## Garde-fous à ne pas perdre

- Build reproductible octet par octet (aucune itération de `set` vers le HTML).
- `--check` sans erreur avant tout commit de donnée.
- Allowlist de publication : seuls les scans référencés sont versionnés ;
  jamais de document privé de personne vivante (voir skill `publish`).
- Hauteur unique des cartes ; z-index au-dessus de Leaflet ; sources/ ≠ img/.
