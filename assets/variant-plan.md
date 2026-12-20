# AutoScientist comparison plan

Use the same 286 development turns and 83 known restatements with the same frozen resolver. Feed the menu model an ordered shortlist of three products, taking exact variant groups first, then lexical results and finally stable key order for padding. Count missing references as misses. Cycle each menu three ways and map answers back to physical products. Compare the first output to strict unanimity over the three rotations. Keep malformed output separate from ASK. Use all rows, including out-of-shortlist products and customer-text overlap with training, and report those counts.

Also test 72 groups of five authored interventions on six products absent from the training templates. A unique menu entry and an explicit choice between variants should be actionable. A missing variant, an unspecified choice or a tentative request should yield ASK. These test controlled generalization only. Both earlier Portions models and both new adapters see the same prompts. Model scores do not change the resolver. Even unanimous predictions can be wrong.

## Results

The [full comparison](variant-results.csv) includes raw predictions and three-way unanimity, covering 729 inputs per model. No normalized customer text in the probes exactly matched the three synthetic training files. This check does not exclude paraphrases or previous pretraining exposure. These are follow-up tests on known speech and authored interventions.

| AutoScientist model | Correct on 144 actionable probes | Wrong on 216 required holds | Correct / wrong on 369 transcript lines | Correct / wrong among 133 unresolved lines |
| --- | ---: | ---: | ---: | ---: |
| Portions 2B | 97 | 4 | 9 / 0 | 2 / 0 |
| Portions 4B | 140 | 4 | 3 / 0 | 0 / 0 |
| Roles 2B | 90 | 0 | 4 / 0 | 0 / 0 |
| Variants 4B | 144 | 0 | 196 / 3 | 19 / 3 |

These columns require unanimity. Variants 4B also solved all 360 controlled probes on the first menu ordering. Its first-ordering DoorDash score was 225 correct base/count matches, three wrong and 141 holds. Every wrong prediction persisted under rotation. The 19 additional correct unanimous proposals comprise 11 of 77 main holds and eight of 56 restatement holds. Two main and one restatement proposals were wrong. No model is permitted to override the full-menu decision. The optional live audit displays disagreement or a proposal separately.

The 4B trial fell short of its platform preference target and still outperformed the 2B run on the controlled intervention task. Their prompts, training data and model sizes are confounded. The comparison does not isolate parameter count. [Checkpoints and reproduction](models.md).

## Exploratory evidence check

After reviewing the wrong proposals, require a full contiguous canonical product name, only licensed surrounding words, no numeric ambiguity, no competing menu item and three identical model readings. Report the rule alone as well. For a new probe use all previously unscored manifest main correction transcripts on shards 1–5, first per item with consistent singleton alignment, valid final cart reference and unique normalized text, excluding earlier data and non-correction clips. Compare to the final product and count only. Correction clips are not authorized new orders and cannot cause an addition. Report every eligible input even if no match is possible. Tasks and menus can overlap.

The [full-name probe](anchored.json) rejected all three wrong unanimous predictions. Alone it found one correct main line and three correct restatements. In conjunction with unanimous 4B predictions it retained one main line and two restatements. We keep those as prompts for confirmation. The main example ends with an unfinished fragment, which might start a second instruction. None count as served orders. On 30 newly evaluated correction turns, the unanimous model identified four final base/count pairs and the combined check held all 30. This negative transfer result limits any claim that a single rule can handle both corrections and new orders.

Reproduce with `python anchor_eval.py "$folder" checkpoints/variants-merged` after following the model instructions. Use `python variant_report.py` to check the four tables, regenerate the summary and verify all 10,000 synthetic variant examples.
