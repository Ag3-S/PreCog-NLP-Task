# Archive: task1_attempt1_stylometry

**Date archived:** 2026-12-22

**What this is:** First Task 1 attempt: stylometric fingerprint (notebook 04) and simple version (notebook 05)

**Why it was archived:** Replaced by notebooks 04a_feature_extraction and 04b_fingerprint_analysis. Kept as a record of the first attempt (task requirement: keep all experiments). Archived so its outputs cannot mix with the new notebooks, which write to the same folders (data/processed/<DS>/features, reports/<DS>/task1_fingerprint) and read the same feature cache (data/interim/<DS>/features_cache.csv).

**Status:** not used any more; kept unchanged as a record.

## What is inside (same layout as the project root)

| path | size |
|---|---|
| `data/interim/v2_scene_crop/features_cache.csv` | 1.9 MB |
| `data/processed/v2_scene_crop/features` | 2.7 MB |
| `data/processed/v2_scene_crop/manifest_task1.json` | 9.9 KB |
| `logs/04_task1_fingerprint.log` | 8.3 KB |
| `logs/05_task1_simple.log` | 4.6 KB |
| `notebooks/04_task1_fingerprint.ipynb` | 76.1 KB |
| `notebooks/05_task1_simple.ipynb` | 40.1 KB |
| `reports/v2_scene_crop/task1_fingerprint` | 5.5 MB |
| `reports/v2_scene_crop/task1_simple` | 964.7 KB |

## What I learned / why it was replaced

The 04 notebook was too complex and over complicated, that I was not able to understand it at first. I then used notebook 05 which was very to the point and only implemented what the task asked. after reading both these files, and the paper called "StyloAI Distinguishing AI-Generated Content with.." and mixed ideas from various places to implement the notebooks 04-a and 04-b in the current form. There were many decisions made while implementing everything in the ntoebook, such as keeping the cluster maps so that the decision of not using both avg sentence leng and no. of sentences as features, using some more style features I picked up from the paper, doing a paired analysis even though it was a bit hard for me to understand it initially. Also changed all absolute measures and counts used in the paper to relative counts and measure (like no. of __ per 100 words instead of an abs count). many other decisions are logged in the manifest and logs.

## How to restore

```
python utils/archive_attempt.py --restore
```
(or copy single files back by hand; paths above are relative to the project root).
