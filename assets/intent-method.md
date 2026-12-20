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
