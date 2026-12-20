# CartEdit · Ask only what changes the order

**3SVK Season 4 · Team 134 · vinayak106mahindrakar · Vinayak Mahindrakar (Vinayak150)**

[Research paper](paper.md) · [Adaption evidence](assets/models.md) · [Results](assets/report.json) · [Decisions](assets/decisions.csv)

## Review the demo without downloading the models

**[Get the 349 KB Decision Lab ZIP](assets/CartEdit-Demo.zip)** from this repository. Select **Download raw file** on GitHub and extract the whole archive. The demo runs locally with Python 3.10+ and no additional packages or API key. The optional neural audits require the full model setup.

| Try this in the single-item panel | What the included demo does |
| --- | --- |
| Choose **Missing temperature** for “Can I get two lattes?” | Asks whether the customer means hot, iced or another item |
| Select **Latte (Iced)**, enter **2** and press Enter | Shows **2 × Latte (Iced)** and preserves the original request |
| Choose **Accent difference** | Resolves “two jalapeno burgers” to **2 × Jalapeño Burger** |
| Choose **Two matching products** | Holds when two menu labels normalize to the same name |

Open a terminal in the extracted `CartEdit-Demo` folder, or in `src` if you cloned the repository. Run `python3 studio.py` on macOS or Linux, or `py -3 -X utf8 studio.py` on Windows. Open the printed address in a browser on that same computer. Press Ctrl+C to stop. Nothing is sent to a restaurant. To verify the archive against the repository, run `python3 package_demo.py` from `src`.

## Can a model tell when the menu changed?

Choose **Missing temperature** and then **Rotate menu for model** in Decision Lab with the optional [Variants 4B checkpoint](assets/models.md). The model sees three orders of the same shortlist. Its answers are mapped back to products. The full menu controls the match, and unsupported model guesses stay hidden.

We trained two more Adaption AutoScientist adapters on 10,000 synthetic examples each. Variants 4B solved **360/360 controlled menu tests**, yet all three of its wrong DoorDash proposals survived menu rotation. This is why the demo keeps model advice separate. [Read the failure analysis](assets/variant-plan.md) · [Compare four models](assets/variant-results.csv)

## Which latte did they mean?

**93 → 209 correct base matches on 286 DoorDash development lines.** CartEdit recovered 116 holds, left 77 unresolved and made zero wrong base matches in that replay. The frozen test on 83 new restatements improved from 12 to 27 correct, with 56 holds and zero wrong matches. These are base products and quantities from transcripts. Full order options remain unresolved.

Try **Missing temperature** in Decision Lab. Choose a latte, supply the total count, then try two products with the same normalized name. The panel asks for a distinguishing detail and cannot edit the cart. In a separate stress test, forcing 1,521 restaurant searches into ordering mode produced three unintended matches. The input defaults to unknown.

[See the blinded test, real receipts, ranking comparison and failure analysis](assets/turns.md) · [Run locally](#decision-lab)

## Earlier release · Which count should change the cart?

The 2B model found eight valid orders but also proposed four incorrect additions. The updated New order panel recognizes explicit requests while keeping party size and tentative wording separate. **8/8 valid orders recovered, all 100 controls held** on the development replay. The model cannot override a hold.

In the initial test on five DoorDash shards, a separate transcript test matched **93/286 base products and counts**, held 193 and made zero wrong base matches. Only 4 of 14 option-free lines were fully matched. For uncertain requests, the demo now asks a question with ranked choices. [Review what was measured, including the local training experiment](assets/count-roles.md).

## Earlier release · How many pizzas for three people?

Try the **New order** panel in Decision Lab. Change the party size, compare servings with individual items and inspect the exact count, menu span and recipient. Nothing leaves the local machine.

**All nine known unnecessary holds recovered** on the earlier 321 requests. The system retained all 308 required holds. On the final disjoint block it served **4/8** eligible requests and held all 611 unsupported ones. Those four holds motivated the revision above. [Read the study and see every test stage](assets/order-study.md).

**Both models can agree and still be wrong.** We trained 2B and 4B on the same 8,000 pairs. In one spoken case, all twelve model readings agreed on the same incorrect addition. On the final block, raw 2B got 8/8 but suggested four wrong additions. Run `python studio.py --portions checkpoints/p2-merged` from src for advisory votes. [Compare model decisions](assets/order-comparison.csv) · [Rebuild the adapters](assets/models.md)

## Bridge 4B · earlier experiment

Try “Leave just 3 bottles of lime water” in the Bridge panel. It shows the six catalogue permutations behind a preview. Run `python studio.py` from src for saved examples or `python studio.py --bridge checkpoints/bridge-merged` for live local inference with the [merged adapter](assets/models.md).

Adaption training improved operation and item recognition from **1,019 to 1,148 of 1,159** actionable development cases. The new count rules and 4B check recovered all six known misses, reaching **260/260** on the earlier dialogue set. On new English benchmarks, the system previewed **4 of 13** eligible orders, missed nine and held all 308 unsupported requests. No wrong previews were observed. [See the comparison, limitations and transaction replay](assets/bridge-results.md).

## Decision Lab

“Add a litre” can mean two bottles or eight. “Add two bottles” can be clear even if the bottle size is missing. CartEdit compares the possible edits, shows a pair that disagree and finds the shortest worst-case path to a decision. Every preview requires confirmation. Undo checks that the basket still matches.

![Decision tree for two possible readings](assets/decision.svg)

Run the local demo from the repository root. Open the loopback address printed in the terminal. Python 3.10+ is enough.

```sh
cd src
python3 studio.py
```

Try **Two readings**, **Skip a question**, then **Six votes**. The last example shows six real predictions from the Adaption-trained model. The UI uses archived predictions for exact matches. It accepts custom requests through the deterministic interpreter. [Full demo guide and limitations](assets/decision-lab.md) · [Live model instructions](assets/intent-method.md)

| Test | Correct actions | Correct holds | Unnecessary holds | Wrong previews |
|---|---:|---:|---:|---:|
| Field after revision | 328/328 | 536/536 | 0 | 0 |
| Hard before neural recovery | 140/144 | 1,200/1,200 | 4 | 0 |
| Hard after neural recovery | 144/144 | 1,200/1,200 | 0 | 0 |
| Free-form developer trials | 18/20 | 40/40 | 2 | 0 |
| Taskmaster-1 order intake | 23/27 | 173/173 | 4 | 0 |

**What changed?** The interpreter recovered the 169 Field holds after inspection. Field and the final Hard run are development regressions. Taskmaster uses separate English roleplay transcripts and study-specific labels. No real purchases were made. [Field replay](assets/proof.csv) · [Hard cases](assets/hard.csv) · [Neural recovery](assets/recovery.csv) · [Free-form failures](assets/freeform.csv) · [External dialogue](assets/dialogue.csv)

**What still fails?** Reordering catalogue IDs changed 144 of 912 model decisions. Three actionable contexts gave unanimously wrong predictions. The model cannot override an incompatible unit or invent a missing product. Across 16,704 simulated possibilities the planner used 23.5% fewer questions than fixed order and 0.34% fewer than greedy entropy selection. [Model audit](assets/votes.csv) · [Question costs](assets/planner.csv)

## Earlier experiment · Can we resolve 220 unnecessary clarifications?

**Yes, on the controlled transfer probe.** The new Intent 2B adapter identifies the operation and item. An exact calculator determines how many packs to edit. Together they reduce unnecessary holds from 220 to 20. Adding the existing grammar resolves the other 20. The grammar already passed both development sets on its own.

[Download the offline inspector](assets/route-view.html) · [Training and evaluation](assets/intent-method.md) · [All results](assets/intent.json) · [Row log](assets/routes.csv)

| Method | Original correct / 960 | Transfer correct / 256 | Transfer holds | Field edits correct / 328 | Field wrong previews |
|---|---:|---:|---:|---:|---:|
| Pack 2B · direct | 566 | 36 | 220 | 16 | 32 |
| Arithmetic 2B · direct | 604 | 210 | 37 | 216 | 193 |
| Base 2B · four examples + calculator | 681 | 112 | 104 | 99 | 11 |
| Intent 2B + calculator | 927 | 236 | 20 | 140 | 15 |
| Revised grammar | 960 | 256 | 0 | 0 | 0 |
| Grammar + confirmed lexical | 960 | 256 | 0 | 136 | 0 |
| Grammar + confirmed Intent 2B | 960 | 256 | 0 | 133 | 0 |
| CartEdit cascade | 960 | 256 | 0 | 159 | 0 |

The new wording test is the harder comparison. The old grammar withheld every request. The earlier cascade served 159 actionable requests, withheld the other 169 and held all 536 controls. These are synthetic development results. See [what the model actually contributed](paper.md#separating-language-from-arithmetic).

Try the lightweight version from the repository root.

```sh
(cd src && python3 preview_intent.py "add one and a half litres of iced tea")
```

## Original agreement experiment

**New for Season 4** · [Pack 2B adapter](assets/pack2/) · [Matched experiment](assets/new2-pack.json) · [Offline comparison](assets/compare.html)

Pack 2B solved 566/960 synthetic requests versus 411/960 for the prior 2B adapter. Both older models agreed on 161 previews and got 78 of those wrong. Open the comparison to see why.

In a basket with six bottles of apple nectar, “add 2 litres” means ten bottles at 500 mL or fourteen at 250 mL. The first two rows of [the benchmark](src/data/pack.jsonl) show this exact comparison. All purchases are simulated.

![Actionable requests by model](assets/actionable.svg)

On a second, all-actionable transfer probe, Pack 2B solved 36/256 and asked questions on the remaining 220. The revised grammar handled all 256 controlled cases. [Probe results](assets/transfer.csv) · [Limits and interpretation](paper.md#transfer-probe-with-no-ambiguous-requests)

## Reproduce locally

From the repository root, run **`python3 src/check_submission.py`** with Python 3.10+ on macOS or Linux. It rebuilds evidence in a temporary copy, checks local links and the new adapter checksum, then compares regenerated files byte for byte. Allow about 400 MB of temporary space. For individual checks, use the commands below. Scoring the saved model outputs requires no SDK, inference credits or GPU.

```sh
cd src
shasum -a 256 -c ../assets/benchmark.sha256
python3 test_pack.py
python3 verify.py
python3 study.py
```

To regenerate the synthetic data run `python3 season_data.py` and `python3 challenge134.py` before verification. For new inference use the original [merge instructions](src/REPRODUCE.md), the [model links](assets/models.md), and a clean copy with the archived pack prediction files moved aside. Run `python3 evaluate.py MODEL_DIR pack4-pack --split pack --batch 8` and repeat with the 2B V3 model and name pack3-pack. The evaluator resumes existing files.

The [original release](src/README.md) is retained as supporting material under its [original license](src/LICENSE). The Season 4 study is in paper.md and the new scripts season_data.py, challenge134.py, pack_policy.py, test_pack.py and study.py.

## Review the evidence in two minutes

1. Download [compare.html](assets/compare.html) and open the file locally. The first pair shows both models predicting 908 instead of 11. Expand **Raw model outputs** for the exact programs.
2. Choose **Two valid answers** and change the item order. The physical quantity is invariant but the item identifier moves.
3. Choose **Try 400 mL**. A 900 mL request leaves 100 mL unallocated, so the calculator asks for a different size. It is a deterministic calculator. Model outputs above it are recorded.
4. Inspect the [boundary tests](assets/boundary.csv) and the [development revision](assets/after-revision.csv).

Run the extended checks from src. The last command requires Node.js 18+ with no additional packages.

```sh
python3 train_packs.py verify
python3 boundary.py
python3 regress.py
python3 followup.py sample134 new2
python3 followup.py pack new2
python3 transfer134.py score
python3 figures.py
python3 explorer134.py
node test_explorer.cjs
node test_routes.cjs
```

All participant-created examples in this study are synthetic. Development used AI assistance for implementation, test generation and writing. Claims in the paper are tied to executable checks and archived predictions.

Run `python3 sensitivity.py` from src for the paired-world diagnostics and ten-type cluster sensitivity analysis.

## Follow-up protocol

Before checkpoint evaluation we selected one random order per scenario with seed 134 (160 rows, all 80 scenarios). This low-compute comparison preserves both worlds per pair. All controls were rescored on exactly those prompts. All six orders were then evaluated separately. The primary outcome is strict execution against the previous 2B V3 model. For the original Pack 2B run the only training input is data/packtrain.csv. Run `python3 followup.py prepare` to reconstruct the matched subset.

## Try a live correction

From src, these two commands use the post-audit guard on the same text. The first previews three additional bottles. The second holds the basket unchanged. To compare a live model alongside the guard, append `--model checkpoints/pack-merged` after following [the merge guide](assets/models.md). This local tool writes no orders.

```sh
python3 try_order.py "Increase syrup by 900ml" --packs 250ml 300ml 500ml
python3 try_order.py "Increase syrup by 900ml" --packs 250ml 400ml 500ml
```
