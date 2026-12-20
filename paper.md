# When two models agree on the wrong quantity

**Vinayak Mahindrakar · Team 134 · 3SVK Season 4 · 20 December 2026**

## Research question

A customer asks for two more litres of apple nectar. With 500 mL bottles the assistant should add four. With 250 mL bottles it should add eight. If the shop only lists “bottle”, the assistant should ask for the size. Can agreement between two adapted language models replace an explicit check against the catalogue?

## Prior work and contribution

The [HackCulture CartEdit release](https://github.com/Vinayak150/CartEdit/releases/tag/v4.0.0) and [source snapshot](https://github.com/Vinayak150/CartEdit/tree/f6602ba06cd1749e269b910ebb256507bd8ff0c5) introduced the multilingual edit language, replay interpreter, synthetic count data, trained adapters and offline examples. The previous 4B model solved 581/600 on its development-exposed main benchmark but just 12/48 required clarifications on a later probe. Those numbers describe the earlier task.

**New for Season 4** are counterfactual pack metadata, an 8,000-example synthetic training resource, a separate 960-row evaluation, new inference runs on both frozen adapters, independent measurement arithmetic, a model-plus-validator policy, and a paired study of coverage, incorrect previews and abstention. The text and catalogue templates were authored for this study. No customer orders were used.

## Methods

### Adaption AutoScientist

The original study used Adaption Visualize to identify a two-turn shortcut and AutoScientist for instruction tuning with LoRA. Here we reuse the [4B and 2B V3 model artifacts and run settings](assets/models.md). The Qwen3.5-4B run used 4,800 examples and the Qwen3.5-2B V3 run used 8,000. Their respective platform preference win rates of 78.06% and 97.76% compare each model to its own base. We evaluate both on identical expanded prompts with a pack-size field using greedy MLX decoding, thinking disabled, batch size eight and a 64-token cap. Neither original adapter trained on this new pack schema. This tests transfer and cannot isolate the effect of model size.

### Experimental design

[The generator](src/challenge134.py) crosses English, Hindi, Marathi and Romanized code-mixing with two quantity dimensions and ten request types. Each of 80 scenarios has two worlds with identical customer text and starting counts. Only the target item's metadata changes. All six item-ID permutations are kept together. The 960 prompts have no exact overlap with the new training resource or the two previous curricula. Distinct words can still share syntax. The six permutations are correlated, as are translations.

The task requires one count edit or clarification. The labelled examples specify integer pack counts independently of the parser. Unknown sizes, incompatible dimensions, fractional packs, absent products and over-removal require clarification. Explicit pack counts do not require size information unless a per-pack amount is specified. The synthetic catalogue omits prices, variable-weight goods and substitutions.

### Decision policies

For a fair preview comparison all policies map malformed, unsupported or invalid single edits to a hold. A hold on a reference question counts as a correct **routing** decision, even if the model emitted invalid JSON. It does not mean the model asked a useful question. Raw strict execution is reported separately. Agreement requires two identical resulting baskets. Unit veto suppresses measured requests. The catalogue parser uses longest item matching, action cues, exact rational amounts, dimensional checks, pack divisibility and replay bounds. Checked 4B additionally requires matching product, operation and sign from the model. The parser was authored with knowledge of this controlled grammar. Its score is a diagnostic control, not a blind comparison of general language understanding.

## Results

Raw strict execution solved 349/960 for 4B and 411/960 for V3. The models produced 566 and 906 valid programs respectively under the inherited scorer. The preview experiment below separately evaluates the routing layer.

| Policy | Correct routes / 960 | Wrong / shown | Shown despite required question / 432 | Both worlds correct / 480 | All 12 correct / 80 |
|---|---:|---:|---:|---:|---:|
| 4B | 533 | 211 / 442 | 130 | 182 | 26 |
| 2B V3 | 454 | 201 / 284 | 61 | 136 | 17 |
| Agreement | 478 | 78 / 161 | 37 | 136 | 17 |
| Unit veto | 616 | 2 / 186 | 0 | 187 | 28 |
| Catalogue | 900 | 0 / 468 | 0 | 444 | 74 |
| Checked 4B | 696 | 0 / 264 | 0 | 286 | 43 |

**Agreement reduced volume but did not improve precision.** Wrong previews made up 48.4% of agreed proposals versus 47.7% for 4B. Agreement gave up 148 correct previews (231 to 83). It suppressed risky actions but also withheld many actionable requests. The standalone catalogue parser correctly served 468 of 528 actionable requests. Checked 4B served only 264. Requiring model approval lost 204 correct previews on this grammar without preventing an additional observed error.

We resampled whole paired scenarios with replacement 5,000 times (seed 134). Against 4B the paired change in routing accuracy was −5.73 percentage points for agreement (95% percentile interval −13.54 to +1.77), +16.98 for Checked 4B (+7.29 to +26.88), and +38.23 for the catalogue parser (+27.40 to +48.23). These intervals describe variation across these synthetic scenarios. They do not account for shared translated templates or training randomness.

## Limits and implications

Sixty actionable requests were withheld by the parser, including explicit count and decimal cases. Zero observed wrong previews does not establish zero risk. Narrow vocabulary, identical product-order permutations and known templates favor explicit parsing. A separate test should use unseen speakers, novel pack labels and multi-turn changes, then score whether clarification actually resolves the request. Until then, show a reversible preview and require human confirmation. There is no checkout integration.

## Reproduction and references

From src, run the commands in the [review guide](README.md). [Row-level decisions](assets/decisions.csv) map by one-based line to the [benchmark](src/data/pack.jsonl). [Detailed report](assets/report.json) includes language and scenario-type slices.

* [Ribeiro et al., ACL 2020, CheckList](https://aclanthology.org/2020.acl-main.442/) motivated contrast and invariance tests. See also the [open-source toolkit](https://github.com/marcotcr/checklist).
* [Geifman and El-Yaniv, NeurIPS 2017](https://proceedings.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html) motivates reporting risk alongside coverage.
* [FitzGerald et al., ACL 2023, MASSIVE](https://aclanthology.org/2023.acl-long.235/) provides multilingual intent and slot-filling context. No MASSIVE rows were imported.
* [Dror et al., ACL 2018](https://aclanthology.org/P18-1128/) informs the choice of paired statistical comparisons.

## Failure analysis and a separate engineering revision

### How agreement fails

On [line 27](src/data/pack.jsonl#L27), the request is “Increase syrup by 900ml”. The basket starts with eight 300 mL packs. Both models add 900 packs and reach **908**. The correct quantity is **11**. On the next line the same item is sold in 400 mL packs. No integer solution exists. The two models now disagree, so agreement withholds the preview. The [offline comparison](assets/compare.html) opens on this pair. Download and open it locally to inspect all 480 pairs.

### Dependence on language

| Correct routes out of 240 | English | Hindi | Marathi | Code-mixed |
|---|---:|---:|---:|---:|
| 4B | 141 | 133 | 118 | 141 |
| 2B V3 | 133 | 93 | 129 | 99 |
| Agreement | 135 | 101 | 134 | 108 |
| Catalogue | 192 | 240 | 240 | 228 |
| Checked 4B | 132 | 179 | 203 | 182 |

English exposed 48 parser misses in count constructions. Romanized mixed requests accounted for the other 12. Perfect slices reflect a tiny authored grammar. They do not establish comparable human-level performance across languages.

### Trying to break the checker

After the initial experiment, we wrote [32 targeted boundary cases](src/boundary.py). The initial catalogue rule handled only three of eight actionable paraphrases. It withheld 23 of the 24 designated safety cases. It interpreted “add １ L of cider?” as an instruction because punctuation stripping erased the question. Our conservative reference requires explicit confirmation for interrogatives. This is a policy choice. See the [initial decisions](assets/boundary.csv).

The [revised preview](src/guarded_preview.py) checks for questions before punctuation normalization, adds count phrasing and unit variants, rejects ambiguous catalogue wording and validates its input. On replay it handled seven of eight paraphrases and withheld all 24 designated unsafe requests. The remaining mixed-language negation was held. It also passed the 960 original rows after revision. These are **development regression tests** using examples seen during revision. They are excluded from the primary results. [Revised decisions](assets/after-revision.csv).

## Does the answer actually depend on pack size?

The [paired diagnostic](assets/sensitivity.json) separates cases where the correct answer must change from controls where it must stay fixed. Each cell counts **both worlds correct**. Every pair differs in exactly one pack field, which the diagnostic asserts before scoring.

| Policy | Different valid counts / 48 | One hold / 240 | Same valid count / 96 | Both hold / 96 |
|---|---:|---:|---:|---:|
| 4B | 0 | 0 | 91 | 91 |
| 2B V3 | 0 | 19 | 21 | 96 |
| Agreement | 0 | 19 | 21 | 96 |
| Unit veto | 0 | 0 | 91 | 96 |
| Catalogue | 48 | 228 | 72 | 96 |
| Checked 4B | 0 | 122 | 68 | 96 |

**Every one of the 182 pair successes for 4B came from unchanged-answer controls.** A high count on the controls can conceal a complete failure to respond correctly when metadata matters. For the 48 pairs requiring two different valid counts, 4B changed its output basket or hold decision only four times and 2B V3 never changed it. The 48 pairs represent just eight scenarios in six orders. This is evidence of a specific failure, not an estimate for all possible conversions.

The model-gated policy loses a benefit of the deterministic parser. A gate can suppress an unsafe edit, but it also blocks a valid conversion if the model cannot identify the product and action. Among the policies above, the standalone parser is the appropriate default for the supported grammar. Unsupported requests require clarification.

### How stable are the intervals?

The 80-scenario analysis still mixes translated variants of common patterns. A more conservative sensitivity analysis resamples the **ten request types**, keeping both dimensions, languages, orders and paired worlds together (5,000 draws, seed 141). The checked 4B interval versus 4B widens to −3.33 to +41.35 points and spans zero. The standalone catalogue interval is +10.94 to +64.69, and agreement is −26.98 to +11.04. Ten handpicked types are too few for population claims. These descriptive intervals show why a large row count alone is insufficient.
