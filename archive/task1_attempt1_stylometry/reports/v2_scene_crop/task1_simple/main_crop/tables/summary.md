# Task 1 (simple) — summary numbers (v2_scene_crop / main_crop, run 20261221T125814Z)

_Computed on `train` (369 scenes per class). Interpretation sentences are yours to write._

## 1. Lexical richness
- TTR per paragraph: Human 0.677 · AI plain 0.723 (+7%) · AI styled 0.710 (+5%)
- TTR in 5,000-word samples: Human 0.322 · AI plain 0.371 · AI styled 0.374
- Hapax legomena in 5,000-word samples: Human 1139 · AI plain 1303 · AI styled 1337
- **My conclusion:** …

## 2. Syntactic complexity
- Adjectives per noun: Human 0.448 · AI plain 0.429 (-4%) · AI styled 0.432 (-4%)
- Adjectives per 100 words: Human 8.1 · AI plain 10.7 (+32%) · AI styled 10.9 (+35%)
- Parse-tree depth: Human 6.53 · AI plain 7.66 (+17%) · AI styled 8.34 (+28%)
- Sentence length (words): Human 31.2 · AI plain 27.1 (-13%) · AI styled 30.7 (-2%)
- **Does the AI over-describe?** …
- **Is AI syntax shallower or deeper?** …

## 3. Punctuation
- Semicolons per 100 words: Human 0.65 · AI plain 0.01 (-98%) · AI styled 0.01 (-98%)
- Em-dashes per 100 words: Human 0.27 · AI plain 0.00 (-98%) · AI styled 0.02 (-93%)
- Exclamation marks per 100 words: Human 0.04 · AI plain 0.00 (-100%) · AI styled 0.00 (-100%)
- **My conclusion:** …

## 4. Readability
- Flesch-Kincaid grade: Human 12.0 · AI plain 13.0 (+9%) · AI styled 14.5 (+21%)
- **My conclusion:** …

## Bonus: tiny model on val
- 3 classes (guess = 33%): 73.0%
- Human vs AI (guess = 50%): 93.5%

## Caveats
- One generator model and one prompt template. - 5,000-word samples overlap (same pool). - spaCy small is trained on modern text, so Victorian syntax is parsed less accurately (equally for all classes). - Readability formulas measure surface difficulty only.