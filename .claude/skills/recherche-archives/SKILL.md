---
name: recherche-archives
description: Runbook de recherche d'ancêtres pour les arbres V2 (Vincent et Anaïs). À utiliser quand l'utilisateur demande de « pousser les recherches », « trouver d'autres ancêtres », « lire les registres », « remonter une branche » « recouper avec d'autres arbres » ou « trouver des cousins ». Dit quelles archives et quels sites sont lisibles, comment les lire vite, quand un lien mérite le niveau « probable à plus de 90 % », et comment saisir, contrôler et noter ce qui n'a pas été trouvé.
---

# Rechercher des ancêtres

Règles de preuve et de vie privée : `v2/CLAUDE.md`. Elles priment sur tout ce qui suit.

## 1. Partir des impasses

`python3 v2/build.py --controle` liste les liens à prouver, classés par nombre d'ancêtres derrière. Pour Anaïs, ajouter `--site anais`. Lire aussi `journal` et `contradictions` dans `donnees/complements.json` : ce qui a déjà été cherché sans succès y est.

La branche Leclercq passe avant les autres.

Commencer par **le lien fragile le plus proche de nous**, pas par la branche la plus longue : tout ce qui est au-dessus tombe avec lui. Au 30 décembre 2026, 41 ancêtres tiennent à Eugénie Lesire et 26 à Clémentine Leclercq, sans acte.

## 2. Chercher dans cet ordre

1. **Sites personnels de descendants.** Ce sont les plus riches : ils transcrivent des actes entiers. Un site disparu est souvent dans l'Internet Archive. Pour un site Heredis (`fiches/ficheN.htm`), `v2/outils/fiches_archive.py` remonte les ascendants tout seul.
2. **Index de contrats** (collection Béthencourt, 1691-1738) : un numéro de contrat par nom et par village. Trois noms rares sous le même numéro valent presque une preuve.
3. **Forums et Geneanet**, seulement par les extraits d'un moteur de recherche. Poser une question précise (un couple, un lieu, une date) et demander la source citée.
4. **Registres numérisés**, si le site l'autorise. Somme : `v2/outils/loupe-somme.js` dans le navigateur intégré.

Lire `robots.txt` avant tout, **dans une commande à part** : l'enchaîner avec la recherche a déjà conduit à interroger un site qui l'interdisait. Une vérification anti-robot ne se contourne pas : on passe à une autre source. Une seule requête à la fois sur l'Internet Archive.

## 3. Lire un registre sans tout lire

- Situer les années avec quelques vignettes, puis noter les **lacunes** : un mariage introuvable tombe souvent dans un trou du registre.
- Parcourir les marges (`mg`), n'agrandir que les actes utiles.
- Les tables annuelles, quand il y en a, sont après le dernier acte de l'année.
- Deux exemplaires existent souvent pour une paroisse : prendre le plus net.
- Chercher aussi les frères et sœurs. Leurs actes nomment les parents et les oncles.
- **Suivre le numéro de maison** quand le registre le donne (Galicie). C'est lui qui a relié les Bezyk, les Dżulak et les Solomczak sur quatre générations. Une maison peut changer de numéro : Mokrzany en porte deux à partir de 1858.
- **Lire les décès jusqu'au bout.** L'âge et la maison confirment un baptême, et la mort d'une première femme explique deux noms de mère différents.
- Un dossier n'est pas toujours dans l'ordre : à Mokrzany, les naissances de 1816 à 1837 sont après les décès. Regarder une image sur dix avant de conclure à une lacune.
- Lviv : `v2/outils/loupe-lviv.js` dans le navigateur intégré, quatre pages par écran.
- « Pas trouvé » se vérifie : chercher d'abord un nom qu'on sait présent. Un site qui refuse l'accès n'est pas un « pas trouvé ».

## 4. Décider du niveau

| Ce qu'on a | Niveau |
|---|---|
| L'acte, lu soi-même, nomme le lien | `acte` |
| Au moins deux sources, dont un contrat, un index ou un acte transcrit, et aucune contradiction ouverte sur le lien | `probable` (plus de 90 %) |
| Une déduction plus fragile | `indice` |
| Un ou plusieurs arbres, sans document | `arbre` |

Avant d'écrire `probable`, essayer de démolir le lien : âge de la mère, dates de décès, homonymes du village, arbres qui se recopient. Exemple : Jean Bauduin reste `arbre`, car un Jean fils d'Adrienne Dupont vit encore en 1703 alors que le nôtre est mort en 1694.

Une origine compte une fois : deux arbres recopiés l'un sur l'autre valent une seule source. Une date qui ne colle pas ne suffit pas à écarter un lien, un âge au décès est souvent faux de quelques années.

Sous 90 %, le lien ne se pose pas : il va dans `journal` (`a-suivre`).

## Chercher des cousins (vers le bas)

1. L'onglet Cousins montre les branches ouvertes, des plus proches aux plus anciennes.
2. Partir des frères et sœurs d'un ancêtre : recensements, « fils aîné » d'une fiche matricule, héritiers au pluriel d'une succession.
3. Descendre un site Heredis archivé avec `v2/outils/fiches_archive.py … --descendre`.
4. Confirmer les morts depuis 1970 dans le fichier des décès (matchID). Il confirme les dates, jamais les parents.
5. S'arrêter à la dernière personne morte. Les vivants : prénom et nom, donnés par la famille seulement.
6. Un homonyme du même village ne se rattache pas sans ses parents : le noter dans `sources/recherche/`, pas dans l'arbre.
7. À Noyelles, une autre famille Leclercq, venue de Quelmes, est présente dès 1915. Un Leclercq né là après 1905 n'est pas forcément des nôtres.
8. Sur Geneanet, demander au moteur de recherche le nom de l'arbre et le couple (« oneveu Corroyez Leclercq Harnes ») : l'extrait donne souvent la liste des frères et sœurs.

## Ce que seule une personne peut faire

Geneteka (le site peut donner de fausses lignes aux programmes), szukajwarchiwach, FamilySearch, Genealo, une lettre à une mairie. Le préparer en tâche courte, avec le lien exact et le texte prêt : `sources/recherche/a-faire-par-vincent-2026-12-30.md` sert de modèle. En France, la marge d'un acte de naissance porte le mariage depuis 1897 et le décès depuis 1945, et l'acte est ouvert après 75 ans.

## 5. Saisir

- Un script qui charge `complements.json`, ajoute, puis réécrit **au même format** (une entrée par ligne). Vérifier d'abord que réécrire sans rien changer redonne le même fichier.
- Chaque filiation dit en une phrase ce qui la soutient, et ce qui manque.
- Dates divergentes : garder les deux dans `note` ou `contradictions`.
- Ce qui n'a pas été trouvé va dans `journal`, avec ce qui a été lu exactement.
- Un acte repéré mais non lisible en ligne devient une `demande`, avec sa cote au folio près.

## 6. Contrôler

Les deux arbres (`--controle`), le déterminisme (deux `PYTHONHASHSEED`), la V1 (`python3 build.py --check`), puis un regard sur les pages (skill `qa-render`). Publier seulement sur demande (skill `publish`).
