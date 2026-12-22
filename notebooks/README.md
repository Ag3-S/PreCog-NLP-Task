# Notebook map

> One notebook = one output folder = one log = one manifest. Nothing is written outside those.
> `<DS>` = `v2_scene_crop` (real run) or `v2_scene_crop_dry` (dry run). Update the **Status** column whenever it changes.

## Run order (current pipeline)

| # | Notebook | What it does | Reads | Writes | Log | Status |
|---|---|---|---|---|---|---|
| 02 | `02_build_dataset_v2.ipynb` | Builds the main dataset: human paragraphs, scene briefs, AI paragraphs (5-paragraph crop), no-names ablation | `data/raw/` | `data/processed/<DS>/main_crop/`, `ablation_no_names/`, `config.json`, `manifest.json`; `data/interim/<DS>/`; `data/cache/<DS>/gemini_calls.jsonl`; `reports/<DS>/audit/` | `logs/02_dataset_v2.log` | done |
| 03 | `03_build_dataset_v2_single.ipynb` | Single-paragraph AI variant, same humans and briefs | 02's `human_sample.csv`, `config.json` | `data/processed/<DS>/main_single/`, `comparison_crop_vs_single/`, `config_single.json`, `manifest_single.json`; `data/cache/<DS>/gemini_calls_single.jsonl` | `logs/03_dataset_v2_single.log` | done / in progress |
| 04a | `04a_feature_extraction.ipynb` | Computes the stylometric feature table (cached) | `main_crop/`, `main_single/` | `data/processed/<DS>/features/`; `data/interim/<DS>/features_cache.csv` | `logs/04a_features.log` | to run |
| 04b | `04b_fingerprint_analysis.ipynb` | Task 1 statistics, figures, verdicts | 04a's `features/` | `reports/<DS>/task1_fingerprint/`; `features/selected_features.json` | `logs/04b_fingerprint.log` | to run |

Run 02 -> 03 -> 04a -> 04b. Never run two notebooks that call the Gemini API at the same time (rate limit).

## Older work (kept, not part of the pipeline)

| Item | Where | Why kept |
|---|---|---|
| `01_pilot_build_dataset.ipynb` | `notebooks/` | The pilot dataset; its problems (names, quotes, fragment shortcut) motivated v2 |
| Task 1 first attempt (old 04 and 05, with outputs) | `archive/task1_attempt1_stylometry/` | Replaced by 04a/04b; kept as a record of the first attempt |

All archived experiments are listed in `archive/INDEX.md`. Restore one with `python utils/archive_attempt.py --restore`.

## Conventions

- **Numbering:** `NN_name.ipynb`, with a letter (`04a`, `04b`) when one step is split in two. A new attempt at the same step gets a new number or letter; the old one is archived, never overwritten.
- **Outputs** always live in `<kind>/<DS>/<notebook-specific folder>/` (kinds: `data/processed`, `data/interim`, `data/cache`, `reports`). Two notebooks must never write into the same folder or share a cache file name.
- **Never edit by hand:** anything in `data/processed/`, `data/cache/`, `logs/`.
- **Before a rebuild or re-run of a step that others depend on:** commit first.
- **Commit messages:** `feat(scope): ...` new notebook or feature, `fix(scope): ...`, `data: ...`, `docs: ...`, `chore: ...` (housekeeping, archive), `refactor: ...`.
- **Tags:** `dataset-vX.Y` when a dataset is final, `archive-<name>` when an experiment is shelved.
