---
name: publish
description: >
  Runbook de publication du site sur GitHub Pages (dépôt public
  VinzLc/family-tree → https://vinzlc.github.io/family-tree/). À utiliser quand
  l'utilisateur demande de « publier », « mettre en ligne », « pousser »,
  « republier » ou « déployer » le site. Encode la règle d'allowlist (seuls les
  scans référencés par genealogie.json sont versionnés) et les garde-fous vie
  privée (jamais de scan brut de personne vivante). Couvre : validation,
  rebuild, sélection des fichiers, commit, push, vérification en ligne.
---

# Publier le site

Le dépôt est **public**. La règle cardinale : on ne versionne dans `sources/`
**que les fichiers référencés par `genealogie.json`** (allowlist), et **jamais
un document privé d'une personne vivante** (CNI, passeport récent, scan brut
`PRIVE-*`, `sources/JeanMarcLeclercq*`, `sources/SylvieMolnar*`). Les portraits
recadrés approuvés (`img/jeanmarc.jpg`, `img/sylvie.jpg`) sont, eux, publiés.

## 1. Valider et régénérer

```bash
python3 build.py --check   # 0 erreur exigé (refuse notamment les PRIVE*)
python3 build.py           # régénère v1.html
python3 v2/build.py        # régénère v2/index.html (refuse les données de vivants)
```

Si `--check` sort des erreurs : corriger la donnée d'abord, ne pas publier.

## 2. Construire la liste des fichiers à versionner

Fichiers de `sources/` réellement référencés (allowlist) :

```bash
python3 - <<'EOF'
import json
d = json.load(open("genealogie.json"))
refs = set()
for s in d["sources"]:
    f = s.get("file", "")
    if f.startswith("sources/"): refs.add(f)
    for a in s.get("annexes") or []:
        if a.get("file", "").startswith("sources/"): refs.add(a["file"])
for blk in ([d.get("surnameHistory", {}).get("signature")] +
            [f for c in d.get("historyCards", []) for f in (c.get("figures") or ([c["figure"]] if c.get("figure") else []))] +
            [it for it in d.get("gallery", {}).get("items", [])]):
    if blk and str(blk.get("full", "")).startswith("sources/"): refs.add(blk["full"])
print("\n".join(sorted(refs)))
EOF
```

À versionner en plus : `index.html` (page d'accueil, écrite à la main), `v1.html`, `v2/`, `genealogie.json`, `build.py`,
`builder/`, `assets/`, `img/`, `docs/`, `.claude/`, `tools/crop.py`,
`README.md`, `CLAUDE.md`, `.gitignore`.
Ne JAMAIS `git add sources/` en bloc ni `git add -A` : ajouter les fichiers de
`sources/` un par un depuis la liste ci-dessus.

## 3. Pièges connus de ce dépôt

- **Accents (NFD/NFC)** : `git config core.precomposeUnicode true` est posé.
  `git add --pathspec-from-file` ne précompose PAS → passer les chemins en
  arguments directs (`git add "sources/Décès ….png"`). Vérifier avec
  `git status --porcelain` (les accents apparaissent entre guillemets, c'est
  normal).
- `.gitignore` exclut déjà `tools/venv/`, `render*.png`, `.DS_Store` — ne pas
  les forcer.
- Les sous-dossiers de travail de `sources/` (`originaux-pdf/`, `recherche/`,
  `photos-originales/`, `archives-projet/`, `historique-110e-ri/`) ne se
  publient pas par défaut : ils contiennent du matériau non trié.

## 4. Commit & push

```bash
git status --porcelain          # relire ce qui part — AUCUN fichier privé
git add <fichiers choisis> && git commit -m "…" && git push
```

Message de commit : français, descriptif du contenu généalogique (voir
l'historique : « Harnes : décès de Louis Valentin… »).

## 5. Vérifier en ligne

GitHub Pages sert `main` / racine. Après ~1 min :

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://vinzlc.github.io/family-tree/
# et vérifier qu'un scan privé N'EST PAS accessible (attendu : 404) :
curl -s -o /dev/null -w "%{http_code}\n" "https://vinzlc.github.io/family-tree/sources/PRIVE-cni-sylvie-molnar.jpeg"
```

Si un fichier privé a été poussé par erreur : le retirer du dépôt ne suffit
pas (historique + caches) — prévenir l'utilisateur immédiatement et proposer
une réécriture d'historique (`git filter-repo`) avant toute autre action.
