# Key findings — Task 1 (v2_scene_crop, run 20261222T160428Z)

_Auto-generated from `effects_train.csv` (selected features). Interpretation is the author's._


## ai_plain vs human: top 8 features by |δ|

| feature | δ [95% CI] | size | q | val δ |
|---|---|---|---|---|
| Syntax variety (POS entropy) | -0.95 [-0.97, -0.93] | large | 6.7e-60 | -0.95 |
| Stop-word rate | -0.92 [-0.94, -0.90] | large | 6.9e-60 | -0.94 |
| Avg word length | +0.91 [+0.88, +0.93] | large | 7.8e-59 | +0.93 |
| CCONJ share | -0.87 [-0.90, -0.83] | large | 3.0e-57 | -0.71 |
| Sentence length SD | -0.81 [-0.85, -0.77] | large | 4.0e-54 | -0.79 |
| NOUN share | +0.81 [+0.76, +0.84] | large | 8.1e-57 | +0.80 |
| Dependency distance | -0.80 [-0.84, -0.75] | large | 2.2e-52 | -0.80 |
| Stop words | -0.78 [-0.82, -0.75] | large | 3.0e-59 | -0.72 |

## ai_styled vs human: top 8 features by |δ|

| feature | δ [95% CI] | size | q | val δ |
|---|---|---|---|---|
| Syntax variety (POS entropy) | -0.96 [-0.97, -0.94] | large | 6.7e-60 | -0.95 |
| Stop-word rate | -0.88 [-0.91, -0.86] | large | 2.0e-59 | -0.91 |
| Avg word length | +0.88 [+0.85, +0.90] | large | 7.8e-59 | +0.90 |
| NOUN share | +0.85 [+0.81, +0.87] | large | 7.9e-59 | +0.84 |
| CCONJ share | -0.84 [-0.88, -0.80] | large | 5.3e-56 | -0.71 |
| DET share | +0.83 [+0.80, +0.86] | large | 3.1e-58 | +0.77 |
| AUX share | -0.78 [-0.81, -0.74] | large | 6.5e-56 | -0.76 |
| Sentence length SD | -0.77 [-0.82, -0.72] | large | 1.4e-49 | -0.76 |

## ai_styled vs ai_plain: top 8 features by |δ|

| feature | δ [95% CI] | size | q | val δ |
|---|---|---|---|---|
| Periods /100w | -0.48 [-0.56, -0.42] | large | 9.2e-30 | -0.45 |
| Avg sentence length | +0.48 [+0.41, +0.55] | large | 1.9e-29 | +0.45 |
| Gunning fog | +0.44 [+0.38, +0.50] | medium | 5.6e-26 | +0.38 |
| Sentences | -0.36 [-0.41, -0.29] | medium | 2.9e-21 | -0.42 |
| Longest sentence | +0.34 [+0.26, +0.41] | medium | 1.7e-15 | +0.37 |
| VERB share | -0.32 [-0.38, -0.26] | small | 8.6e-15 | -0.34 |
| Parse depth (mean) | +0.32 [+0.24, +0.39] | small | 2.3e-14 | +0.43 |
| Flesch reading ease | -0.30 [-0.38, -0.24] | small | 8.1e-15 | -0.23 |

## Separability

                           measure  value
         silhouette, PCA-2 (train)  0.126
         silhouette, LDA-2 (train)  0.319
silhouette, LDA-2 (val, projected)  0.290
      LDA 3-class accuracy (train)  0.829
        LDA 3-class accuracy (val)  0.790