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
