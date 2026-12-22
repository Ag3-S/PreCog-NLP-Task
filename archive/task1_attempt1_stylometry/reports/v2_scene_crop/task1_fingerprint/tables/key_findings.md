# Key findings — Task 1 fingerprint (v2_scene_crop, run 20261221T124405Z)

_Auto-generated from `effects_train.csv`; interpretation is the author's._


## ai_plain vs human — top 8 stylometric features by |δ|

| feature | δ [95% CI] | magnitude | q | train→val δ |
|---|---|---|---|---|
| Stopword share | -0.93 [-0.95, -0.90] | large | 9.5e-60 | -0.94 |
| Mean word length | +0.91 [+0.88, +0.93] | large | 9.5e-59 | +0.93 |
| CCONJ share | -0.87 [-0.90, -0.83] | large | 3.2e-57 | -0.71 |
| Sentence length (SD) | -0.81 [-0.85, -0.77] | large | 3.9e-54 | -0.79 |
| NOUN share | +0.81 [+0.77, +0.85] | large | 9.1e-57 | +0.80 |
| Dependency distance | -0.80 [-0.85, -0.75] | large | 2.1e-52 | -0.80 |
| Hapax ratio | +0.79 [+0.75, +0.84] | large | 2.4e-55 | +0.84 |
| Sentence length CV | -0.79 [-0.84, -0.74] | large | 5.5e-53 | -0.84 |

## ai_styled vs human — top 8 stylometric features by |δ|

| feature | δ [95% CI] | magnitude | q | train→val δ |
|---|---|---|---|---|
| Stopword share | -0.89 [-0.92, -0.86] | large | 1.4e-59 | -0.91 |
| Mean word length | +0.88 [+0.84, +0.90] | large | 9.5e-59 | +0.90 |
| NOUN share | +0.85 [+0.81, +0.88] | large | 9.5e-59 | +0.84 |
| CCONJ share | -0.84 [-0.87, -0.80] | large | 5.8e-56 | -0.71 |
| DET share | +0.83 [+0.80, +0.87] | large | 3.5e-58 | +0.77 |
| Sentence length CV | -0.80 [-0.85, -0.75] | large | 5.8e-52 | -0.86 |
| AUX share | -0.78 [-0.82, -0.73] | large | 6.7e-56 | -0.76 |
| Sentence length (SD) | -0.77 [-0.82, -0.72] | large | 1.3e-49 | -0.76 |

## ai_styled vs ai_plain — top 8 stylometric features by |δ|

| feature | δ [95% CI] | magnitude | q | train→val δ |
|---|---|---|---|---|
| Periods /100w | -0.48 [-0.55, -0.41] | large | 9.2e-30 | -0.45 |
| Sentence length (mean) | +0.48 [+0.42, +0.55] | large | 1.9e-29 | +0.45 |
| Flesch-Kincaid grade | +0.46 [+0.39, +0.53] | medium | 1.2e-26 | +0.39 |
| Gunning fog | +0.44 [+0.38, +0.51] | medium | 5.5e-26 | +0.38 |
| Sentences | -0.36 [-0.42, -0.29] | medium | 2.8e-21 | -0.42 |
| Longest sentence | +0.34 [+0.27, +0.41] | medium | 1.7e-15 | +0.37 |
| VERB share | -0.32 [-0.39, -0.26] | small | 8.8e-15 | -0.34 |
| Parse depth (mean) | +0.32 [+0.24, +0.39] | small | 2.3e-14 | +0.43 |

## Separability

| space                        |    value |
|:-----------------------------|---------:|
| PCA-2 (train)                | 0.130868 |
| LDA-2 (train)                | 0.303097 |
| LDA-2 (val, projected)       | 0.290647 |
| LDA 3-class accuracy (train) | 0.825655 |
| LDA 3-class accuracy (val)   | 0.806667 |
