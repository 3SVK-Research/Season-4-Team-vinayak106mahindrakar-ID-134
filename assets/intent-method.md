# What does the model have to learn?

For “add 2 L of iced tea” with 125 mL bottles, returning `ADD B` is sufficient when B identifies iced tea. The executor computes 2000 ÷ 125 = 16 and checks the resulting cart. One customer sentence can be served with different package sizes without asking the language model for a second answer.

## Two training interventions

1. **Arithmetic 2B** retains the original JSON interface. The training generator pairs a request with different pack metadata. It varies units, absolute and relative requests, quantities, count overrides, missing items, dimensions and subtraction bounds. This is the direct comparison to Pack 2B.
2. **Intent 2B** sees only three product names and a sentence. The ten possible outputs are ASK or one operation (ADD, SET or SUB) and one item (A, B or C). It cannot observe stock or pack size. Its training target is the requested action before checking feasibility. The same prediction is reused for every byte-identical semantic input.

Both use independent LoRA runs on the same Qwen3.5-2B base. The two interventions differ in data, training targets and inputs. Differences cannot be attributed to a single factor. Neither service preference win rate is a measure of execution accuracy.

## Routing and controls

The calculator requires one maximal product mention and verifies the model’s product ID. It rejects unsupported modifiers, inconsistent count qualifiers, wrong dimensions, fractional packs and out-of-bounds edits. Quantities are rational numbers. Pack sizes are whole g or mL. The hybrid first accepts recognized commands from the existing revised grammar if product and magnitude agree with the calculator. Grammar bounds failures are final. The model handles remaining grounded cases. An unsupported or uncertain request produces no write. Preview confirmation remains mandatory.

The same resolver is evaluated with zero-shot and four-shot base Qwen, with the tuned adapter and with a small additive token classifier. The latter fits Laplace-smoothed word likelihoods to affirmative training contexts after masking quantity and item. A threefold likelihood margin is required. The zero-shot base often emits just an operation. A missing ID is rejected, so this baseline mixes language understanding and format compliance. The four-shot control supplies a format example per class.

The design draws on [Dong & Lapata, ACL 2018](https://aclanthology.org/P18-1068/) for separating semantic decisions and [Gao et al., ICML 2023](https://proceedings.mlr.press/v202/gao23f.html) for delegating arithmetic to an interpreter. CartEdit never runs model-generated code. The interpreter accepts a fixed command vocabulary. The risk and coverage analysis follows the question posed by [Geifman & El-Yaniv, NeurIPS 2017](https://proceedings.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html). We make no statistical safety guarantee.

## Evaluation boundaries

Pack and transfer are public to the development process. The previous revised grammar already solved both. Field is an additional synthetic wording challenge, frozen at commit 0fcdfdd before scoring, with 72 authored templates, six item and dimension combinations per template and two pack worlds. Its 864 rows include 328 actionable requests. The author knew the templates while writing the resolver. This is a controlled stress test, not a blind customer study. A wording family may occur many times. Treat rows as correlated. Comparisons use the exact saved model outputs, matched by prompt. An invalid direct response fails strict scoring and counts as a hold for preview delivery. A rejected semantic program produces an explicit clarification by policy.

No external corpus was added. [MASSIVE](https://www.amazon.science/code-and-datasets/massive) provides multilingual intent and slot examples but lacks these product-specific package counterfactuals. We use the contrastive test design described in [CheckList](https://github.com/marcotcr/checklist). Customer data, voice transcription errors, prices, multiple simultaneous edits and automatic purchase execution are outside scope.

## Post-audit safeguards

After inspecting lexical errors on Field we added a **confirmed** variant. It withholds repeated modifiers, rejects conflicting direction words and requires an explicit direction consistent with the proposed fallback action. The recognized grammar still has priority after these conflict checks. Field scores for this variant are development results. The executable [preview](../src/preview_intent.py) uses the confirmed variant, with lexical inference by default and optional Intent 2B inference. It normalizes a short list of number phrases immediately before units. This preprocessing is separate from the core model comparisons.

The [written-fraction probe](../src/speech_probe.py) was added after freezing the preview at 4807a1a. It uses four language settings, four fractional quantities, two dimensions, five request types and two package sizes. The lexical preview served 96 of 96 exact actions and withheld all 224 controls. The earlier grammar held all 320. The probe deliberately exercises supported wording. No audio, independent human raters or speech recognition were involved. See the [row log](spoken.csv).

## Live local preview

From src, run either command with standard Python. For neural fallback, append the path to a merged model with `--model`. The program loads weights only if the fallback is needed.

```sh
python3 preview_intent.py "add one and a half litres of iced tea"
python3 preview_intent.py "iced tea डेढ़ लीटर और डालो"
```

The default basket holds four 125 mL bottles of iced tea. Both commands propose adding twelve bottles with no changes to the other items. The caller owns confirmation and storage. Nothing is written to the basket.

## Re-run inference

Work in a separate scratch checkout. The predictions are archived, so move only the files matching `results/*-programs.jsonl` outside the scratch copy first. Use the [pinned base and MLX setup](models.md) and run from src. The model loader needs an Apple Silicon environment. CPU-only verification reads the archived predictions without these dependencies.

```sh
python merge_hosted.py checkpoints/base2 ../assets/intent checkpoints/intent
python merge_hosted.py checkpoints/base2 ../assets/arithmetic checkpoints/arithmetic
python intent_predict.py checkpoints/base2 base
python intent_predict.py checkpoints/base2 few
python intent_predict.py checkpoints/pack-merged direct
python intent_predict.py checkpoints/intent intent
for split in pack transfer field
do
  python intent_predict.py checkpoints/arithmetic arithmetic-$split
done
python intent_study.py
python route_view.py
```

Training replication is optional and may consume credits. From src, use `python replicate.py intent verify --state ~/cartedit-replica` or substitute `arithmetic`. For a new paid run with the official SDK, supply ADAPTION_API_KEY privately and optionally ADAPTION_VOUCHER. Replace verify with upload, then train after processing, then status and download. The archived predictions use greedy generation, batch 12, no thinking, 12 tokens for semantic labels and 64 tokens for direct JSON. Batch size was eight for the earlier Pack 2B predictions on pack and transfer. Hardware, kernels and provider settings can affect regenerated outputs.

### Which path delivered each preview?

The final **cascade** tries the guarded grammar, then the confirmed lexical classifier, then confirmed Intent 2B when the lexical direction remains unresolved. A model cannot override a failed physical check. The cascade was chosen after examining complementary mistakes. Its Field result is exploratory and should be replicated on independent data. The [row log](routes.csv) records predictions for comparison even when an earlier route sufficed. The live implementation loads the neural model on demand.

On the original set all 528 accepted actions came from the grammar. On transfer it supplied all 256. On Field the lexical step supplied 136 correct edits and the model added 23. Of the remaining 169 actionable holds, 160 had unrecognized wording and nine lacked a confirmed direction. An additional [test](../src/cascade_test.py) checks all 24 designated safety examples with eleven possible fallback inputs each, including absent and conflicting suggestions.

One neural recovery is “I want 1.2 litres less of kefir”. The lightweight classifier mistook it for an increment. The direction check blocks that action. Intent 2B returned SUB C. With 150 mL bottles this removes eight of the nineteen bottles. After merging, reproduce the live route with

```sh
python preview_intent.py "I want 1.2 litres less of kefir" --labels '{"A":"vanilla kefir","B":"mango kefir","C":"kefir"}' --packs '{"A":"350ml","B":"250ml","C":"150ml"}' --cart '{"A":22,"B":29,"C":19}' --model checkpoints/intent
```
