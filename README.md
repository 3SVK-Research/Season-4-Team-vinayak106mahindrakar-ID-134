# CartEdit · When two models agree on the wrong quantity

**3SVK Season 4 · Team 134 · vinayak106mahindrakar · Vinayak Mahindrakar (Vinayak150)**

[Research paper](paper.md) · [Adaption evidence](assets/models.md) · [Results](assets/report.json) · [Decisions](assets/decisions.csv)

In a basket with six bottles of apple nectar, “add 2 litres” means ten bottles at 500 mL or fourteen at 250 mL. The first two rows of [the benchmark](src/data/pack.jsonl) show this exact comparison. All experiments use simulated orders.

## Reproduce locally

Use Python 3.10+ from the repository root. Scoring the saved model outputs requires no SDK, inference credits or GPU.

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
python3 explorer134.py
node test_explorer.cjs
```

All participant-created examples in this study are synthetic. Development used AI assistance for implementation, test generation and writing. Claims in the paper are tied to executable checks and archived predictions.

Run `python3 sensitivity.py` from src for the paired-world diagnostics and ten-type cluster sensitivity analysis.
\n## Follow-up protocol\n\nBefore checkpoint evaluation we selected one random order per scenario with seed 134 (160 rows, all 80 scenarios). This low-compute comparison preserves both worlds per pair. All controls will be rescored on exactly those prompts. If resources permit, run all six orders as a separate analysis. The primary outcome is strict execution against the previous 2B V3 model. For the new run the only training input is data/packtrain.csv. Run \`python3 followup.py prepare\` to reconstruct the matched subset.\n