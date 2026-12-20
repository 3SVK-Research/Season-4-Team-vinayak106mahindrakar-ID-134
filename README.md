# CartEdit · When two models agree on the wrong quantity

**3SVK Season 4 · Team 134 · vinayak106mahindrakar · Vinayak Mahindrakar (Vinayak150)**

[Research paper](paper.md) · [Adaption evidence](assets/models.md) · [Results](assets/report.json) · [Decisions](assets/decisions.csv)

**New for Season 4** · [Pack 2B adapter](assets/pack2/) · [Matched experiment](assets/new2-pack.json) · [Offline comparison](assets/compare.html)

The new model solved 566/960 synthetic requests versus 411/960 for the prior 2B adapter. Both older models agreed on 161 previews and got 78 of those wrong. Open the comparison to see why.

In a basket with six bottles of apple nectar, “add 2 litres” means ten bottles at 500 mL or fourteen at 250 mL. The first two rows of [the benchmark](src/data/pack.jsonl) show this exact comparison. All experiments use simulated orders.

![Actionable requests by model](assets/actionable.svg)

On a second, all-actionable transfer probe, the new model solved 36/256 and asked questions on the remaining 220. The revised grammar handled all 256 controlled cases. [Probe results](assets/transfer.csv) · [Limits and interpretation](paper.md#transfer-probe-with-no-ambiguous-requests)

## Reproduce locally

From the repository root, run **`python3 src/check_submission.py`** with Python 3.10+ on macOS or Linux. It rebuilds evidence in a temporary copy, checks local links and the new adapter checksum, then compares regenerated files byte for byte. Allow about 150 MB of temporary space. For individual checks, use the commands below. Scoring the saved model outputs requires no SDK, inference credits or GPU.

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
```

All participant-created examples in this study are synthetic. Development used AI assistance for implementation, test generation and writing. Claims in the paper are tied to executable checks and archived predictions.

Run `python3 sensitivity.py` from src for the paired-world diagnostics and ten-type cluster sensitivity analysis.
\n## Follow-up protocol\n\nBefore checkpoint evaluation we selected one random order per scenario with seed 134 (160 rows, all 80 scenarios). This low-compute comparison preserves both worlds per pair. All controls were rescored on exactly those prompts. All six orders were then evaluated separately. The primary outcome is strict execution against the previous 2B V3 model. For the new run the only training input is data/packtrain.csv. Run \`python3 followup.py prepare\` to reconstruct the matched subset.\n
## Try a live correction

From src, these two commands use the post-audit guard on the same text. The first previews three additional bottles. The second holds the basket unchanged. To compare a live model alongside the guard, append `--model checkpoints/pack-merged` after following [the merge guide](assets/models.md). This local tool writes no orders.

```sh
python3 try_order.py "Increase syrup by 900ml" --packs 250ml 300ml 500ml
python3 try_order.py "Increase syrup by 900ml" --packs 250ml 400ml 500ml
```
