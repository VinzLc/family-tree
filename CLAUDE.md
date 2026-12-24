# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A single-page, vintage-parchment-styled **French** genealogy site for the **Jastrzębski** (Galicia → Drohobycz → Noyelles-sous-Lens) and **Leclercq** (Harnes, ~1640 →) families. Reference person: Vincent Leclercq. Scope is the paternal lines only — the Molnar/Delporte maternal side was deliberately removed; Sylvie remains only as Jean-Marc's spouse leaf. Published (public repo `VinzLc/family-tree`) at https://vinzlc.github.io/family-tree/.

Four pages: `index.html` is the hand-written landing page (choice between the two versions), `v1.html` is this generated site, `v2/index.html` is the V2 (own rules in `v2/CLAUDE.md`, maternal side included), `v2/anais/index.html` is the tree of Anaïs Ferron, built with the V2 engine.

## Build & QA

```bash
python3 build.py --check   # validate genealogie.json (referential integrity, files, privacy rules)
python3 build.py           # regenerate v1.html
```

Python stdlib only — no dependencies, no linter. The build is **deterministic** (same input ⇒ byte-identical `v1.html`, any PYTHONHASHSEED): never iterate a `set` when emitting HTML/JSON; compare before/after hashes to verify refactors. No dev server: open `v1.html`, or render headless (see the `qa-render` skill). Chrome `--screenshot` captures **from the top and ignores scroll** — use a tall `--window-size` (~6200px for the full page); `position:fixed` overlays render at 0,0.

## Architecture (details: docs/ARCHITECTURE.md)

`genealogie.json` → `python3 build.py` → `v1.html` (self-contained). **Never hand-edit `v1.html`** — it is fully generated and overwritten. The landing page `index.html` is the opposite: edited by hand, never generated; its fan is a static drawing taken from the V2.

- `builder/` — the generator package: `page.py` (class `Tree` = mixins + `render()`, holds `people`/`unions`/`sources` dicts and `partner_ids`), `cards.py` (person/sibling/cousin cards), `treeview.py` (BFS generations from `meta.rendering.rootUnionId`, branches `s0`/`s1`, FATREE links), `panels.py` (sources/graphie/historyCards/gallery/lightbox), `modal.py` (FAPEOPLE person modal), `geomap.py` (FAMAP Leaflet map), plus `constants.py`, `util.py`, `assets.py`, `imgsize.py`, `check.py`.
- `assets/` — editable front files **inlined at build**: `head.html`, `styles.css`, `tree.js` (filiation elbows + generation labels + allies toggles), `map-init.js`, and two data templates: `lightbox.js` (`__FADOCS__`) / `person-modal.js` (`__FAPEOPLE__`). Leaflet loads with `defer` and `map-init.js` boots on DOMContentLoaded — keep it that way. Gallery/panel images get `loading="lazy"` + intrinsic `width`/`height` from `imgsize.py`.
- Tree layout: ONE horizontal-scroll canvas (`#treeScroll` → `#tree`), generation labels in a fixed left gutter **outside** the scroll (`#genLabels`), filiation lines drawn by `assets/tree.js` into `<svg id="treeLinks">` from each **child's own card** up to the parent couple, coloured by the parent's lineage (`.branch-s0` gall / `.branch-s1` oxblood). Rows are centred, not descendant-aligned — a leaning spine where the tree widens is expected.

## Data & conventions

Full schema reference with examples and recipes: **docs/SCHEMA.md**. Non-negotiables:

- **Confidence → card style** (`CONF_CLASS`): `documented`→`doc` (oxblood solid), `probable`/`inferred`→`prob` (gall dashed), `family`→`fam` (ochre solid, = family memory / told by user), `unknown`→`unk` (dotted). Do **not** mark a family-told fact as `documented`.
- **Uniform card height**: `.person:not(.sib)` min-height 216px, focal 238px; `.p-body` on top, `.src` pinned to the bottom. Min-heights sit just above the tallest real card — content that overflows breaks the uniform grid; trim the text or bump both min-heights together. `.sib` cards exempt.
- **Allied families** (wives' ascendancy, Filae): `"tier": "extended"` on person AND union; hidden by default, revealed per generation (`.gen-ext-btn`) or globally (`#showAllBtn`); excluded from the map; always `probable`.
- **Collateral siblings**: a union child NOT in `partner_ids` renders as a small "frère/sœur" card **beside its sibling** (outer side of that partner). To add one: put them in the parents' union `children` without giving them their own union.
- **Pinned cousins (`treeCousin`)** — the ONE exception to the ascendant-only tree: `{besideUnion, label, linkTo}` renders a sib-style card left of `besideUnion`, linked to the *person card* `linkTo` (enters by its side). Do NOT give the collateral parent a union — they'd leave the sibling row and their union would never be BFS-walked; both would vanish.
- **`sources/`** = raw scans (never displayed raw); files referenced by the JSON live at the **root** of `sources/`; working material in subfolders (`originaux-pdf/`, `recherche/`, `photos-originales/`, `historique-110e-ri/`, `archives-projet/`); rename downloads on arrival (kebab-case, contents+date+cote). **`img/`** = derived assets shown on-site. Keep separate.
- **Privacy**: no recent/private document (contemporary IDs…) in `sources[]` or as `portrait` — `--check` rejects `PRIVE*` files; the public repo versions only allowlisted scans (see the `publish` skill).
- **z-index above Leaflet (~1000)**: fullscreen map 2000 < person modal 2500 < image lightbox 3000 (was a real bug).
- Source `file` paths are URL-encoded (`quote`) at build; image sources open in the shared lightbox (⌕ + download), URLs/PDFs in a new tab (↗). Generation labels auto-extend via `AIEUL_TERMS`.

## Skills & docs

- `.claude/skills/ingest-documents` — runbook: new scans → genealogie.json → rebuild.
- `.claude/skills/publish` — GitHub Pages publication (allowlist + privacy checks + NFC gotchas).
- `.claude/skills/qa-render` — headless render QA loop and per-section checkpoints.
- `.claude/skills/recherche-archives` — runbook: finding new ancestors for the V2 trees (readable sources, the 90 % rule, data entry).
- `docs/ARCHITECTURE.md` (generator internals) · `docs/SCHEMA.md` (JSON reference + recipes) · `docs/ROADMAP-V2.md` (V2 backlog).

## Image tooling

This Mac has no ImageMagick, no system Pillow, no Quartz. Use the persistent venv `tools/venv` (+ `tools/crop.py`) for crops/resizes; never create throwaway venvs in /tmp. Chrome IS installed → headless `--screenshot` for render QA, then Read the PNG.

Online deps at render time: Google Fonts + Leaflet/OSM tiles. Everything else works offline.
