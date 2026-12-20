# When two models agree on the wrong quantity

**Vinayak Mahindrakar · Team 134 · 3SVK Season 4 · 20 December 2026**

## Abstract

Two language models can agree that adding 900 mL means adding 900 bottles. We test whether agreement reliably protects against wrong quantities by changing only the pack metadata behind a request. Across 960 synthetic cases, 78 of 161 agreed previews were wrong. A new Adaption-trained 2B adapter improved strict execution from 411 to 566 cases against the previous 2B adapter, but solved only five of 48 paired changes requiring different valid counts. Exact arithmetic with explicit abstention served 468 of 528 actionable requests without an observed wrong preview on the authored grammar. Separate boundary tests reveal how brittle that grammar remains. A follow-up operation classifier with a fixed calculator reached 927/960 and resolved 236 of 256 actionable transfer requests. On unfamiliar wording the first cascade withheld 169 of 328 valid edits. A subsequent parser revision recovered them on replay. An exact question planner reduced simulated follow-ups by 23.5% against a fixed order.

A follow-up asks whether the system can separate the number of products from the number of people. The updated interpreter recovered nine known misses. On a final disjoint block it correctly served four of eight eligible requests and held all 611 unsupported ones. The final evidence is limited by the small number of positives.

## Research question

A customer asks for two more litres of apple nectar. With 500 mL bottles the assistant should add four. With 250 mL bottles it should add eight. If the shop only lists “bottle”, the assistant should ask for the size. Can agreement between two adapted language models replace an explicit check against the catalogue?

## Prior work and contribution

The [HackCulture CartEdit release](https://github.com/Vinayak150/CartEdit/releases/tag/v4.0.0) and [source snapshot](https://github.com/Vinayak150/CartEdit/tree/f6602ba06cd1749e269b910ebb256507bd8ff0c5) introduced the multilingual edit language, replay interpreter, synthetic count data, trained adapters and offline examples. The previous 4B model solved 581/600 on its development-exposed main benchmark but just 12/48 required clarifications on a later probe. Those numbers describe the earlier task.

**New for Season 4** are counterfactual pack metadata, an 8,000-example synthetic training resource, a separate 960-row evaluation, a new Adaption-trained Pack 2B checkpoint, new inference runs on both frozen adapters, independent measurement arithmetic, a model-plus-validator policy, and a paired study of coverage, incorrect previews and abstention. The initial pack study used authored text and catalogue templates. The later restaurant and retail evaluations use separately identified public benchmarks and transaction records.

## Methods

### Adaption AutoScientist

The original study used Adaption Visualize to identify a two-turn shortcut and AutoScientist for instruction tuning with LoRA. Here we reuse the [4B and 2B V3 model artifacts and run settings](assets/models.md). The Qwen3.5-4B run used 4,800 examples and the Qwen3.5-2B V3 run used 8,000. Their respective platform preference win rates of 78.06% and 97.76% compare each model to its own base. We evaluate both on identical expanded prompts with a pack-size field using greedy MLX decoding, thinking disabled, batch size eight and a 64-token cap. Neither original adapter trained on this new pack schema. This tests transfer and cannot isolate the effect of model size.

For the final single-item study we trained Qwen3.5-2B and 4B independently on the same 8,000 synthetic prompt and completion pairs using Adaption AutoScientist. Both used rank 16 LoRA, alpha 32, two epochs and a learning rate of 0.00005. The target joins action, item ID and count. We compare a fixed encoding against all six catalogue permutations on the earlier blocks, with one fixed encoding on the final replication. [Export records and local reconstruction](assets/models.md) are included.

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

## Training a new model on the failure mode

The first experiment exposes a missing capability. We next ask whether demonstrations that change only the pack metadata can teach it. The **Pack 2B** adapter is new for Season 4. We generated 1,600 base training contexts. Each contributes three measurement examples with varying metadata, one explicit pack count and one additional control. The training mix does not include every test operation. For example, a reduction in measured units has no direct training template. All 8,000 training targets passed replay verification. The training and evaluation product lists differ.

We uploaded the raw prompt/completion CSV to **Adaption AutoScientist** and ran Qwen3.5-2B instruction tuning with LoRA rank 16, alpha 32, two epochs and learning rate 0.00005. One iteration reached 91.91% platform preference wins, clearing the 90% target. The [exported adapter](assets/pack2/) and [training record](assets/autoscientist-pack2.json) include checksums. All 192 adapter tensors matched before merging with the pinned public base. The exported internal base identifier was mapped to the public Qwen revision as described in [model evidence](assets/models.md). We used the same inference procedure as above.

### Matched comparison

Before inspecting the new checkpoint's predictions we [fixed the follow-up protocol](src/followup.py) on one item order per scenario, chosen with seed 134. On these [160 rows](assets/new2-sample134.json), Pack 2B solved 95 requests, V3 solved 67 and 4B solved 58. The +17.50 point change versus V3 has a ten-request-type bootstrap interval of +5.00 to +33.75. The selected examples are a subset of the following full run. They do not provide independent replication.

| Raw model | Valid programs / 960 | Correct states / 960 | Correct actionable / 528 | Correct questions / 432 | Both correct / 480 |
|---|---:|---:|---:|---:|---:|
| 4B | 566 | 349 | 231 | 118 | 148 |
| 2B V3 | 906 | 411 | 83 | 328 | 118 |
| **Pack 2B** | **959** | **566** | **217** | **349** | **143** |

The [full run](assets/new2-pack.json) improved strict execution over V3 by **155 requests, or 16.15 percentage points** (type-clustered interval +4.90 to +29.69). Of those additional successes, 134 came from actionable requests and 21 from questions. Preview errors fell from 201/284 to 84/301. Combining Pack 2B with the original catalogue validator produced 186 previews with no observed wrong outcomes, withholding 342 actionable requests. Compare [line-level results](assets/new2-pack.csv) with the [raw predictions](src/results/new2-pack.jsonl).

The gain is uneven. Explicit additions in packs improved from 34 to 95 out of 96, but explicit count totals fell from 25 to 24. Pack 2B solved just **5/48** pairs requiring two different valid pack counts. The 4B control still solved more actionable requests overall. A higher aggregate score therefore does not justify removing the arithmetic check.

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

## Transfer probe with no ambiguous requests

A policy can appear accurate simply by withholding many edits when questions are frequent. To expose this behavior, we [froze a second probe](src/transfer134.py) after inspecting the primary results and the revised parser. All requests have exact whole-pack solutions. The probe crosses four language settings, two physical dimensions, two amounts, two operations and two wording styles. For each of 64 contexts, the same customer request is tested with 500, 250, 125 and 100 g or mL packs. Starting counts, product families and item locations vary by context. The first two target sizes were used for training. The last two were absent from the training generator. The reference counts come from a separate integer lookup table, checked by multiplication.

| Method | Correct / 128 familiar sizes | Correct / 128 new sizes | Wrong edits / 256 | Held / 256 |
|---|---:|---:|---:|---:|
| 4B | 0 | 0 | 11 | 245 |
| 2B V3 | 0 | 0 | 26 | 230 |
| Pack 2B | 19 | 17 | 0 | 220 |
| Catalogue | 104 | 104 | 0 | 48 |
| Revised guard | 128 | 128 | 0 | 0 |

![Correct, wrong and withheld actions on the paired and transfer evaluations](assets/actionable.svg)

With no cases requiring clarification, Pack 2B produced 36 correct edits and 220 explicit questions. Its apparent precision on this probe comes with **14.06% coverage**. The older 4B produced only 43 valid programs here. The chart treats invalid programs as holds and excludes the 432 required questions from the first panel. This explains why wrong edit counts in the chart differ from those in the routing table.

The [transfer decisions](assets/transfer.csv) also show a limit of this test. The author designed the grammar and knew which expressions the revised parser supported. The result tests executable consistency on new products and amounts. It cannot establish robustness to unconstrained speech, unseen dialects, noisy transcripts or real shoppers. No rule was modified after the transfer probe was frozen.

## Limits and implications

Sixty actionable requests were withheld by the parser, including explicit count and decimal cases. Zero observed wrong previews does not establish zero risk. Narrow vocabulary, identical product-order permutations and known templates favor explicit parsing. A separate test should use unseen speakers, novel pack labels and multi-turn changes, then score whether clarification actually resolves the request. Until then, show a reversible preview and require human confirmation. There is no checkout integration.

## Separating language from arithmetic

What happens if we stop asking the model to divide? We ran two additional Adaption AutoScientist experiments. Arithmetic 2B retained the full JSON target with 9,600 diverse direct examples. Intent 2B learned operation and item codes from 8,000 examples. The second system delegates unit checks and arithmetic to a deterministic interpreter, following the motivation of [Gao et al., ICML 2023](https://proceedings.mlr.press/v202/gao23f.html). Both runs start from the pinned Qwen3.5-2B base. No exact customer sentence from either training CSV occurs in any of these three evaluations.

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

The direct retrain reached 604/960 with 208 wrong previews. On transfer it gave 210 correct edits, 9 wrong previews and 37 holds (35 explicit questions and two invalid responses). Resolving more requests is valuable only if the additional edits remain reliable. Intent 2B with the calculator produced 501 correct edits, 20 unnecessary holds and 13 wrong previews on the original test. Six wrong previews violated a required clarification. All 236 previews on transfer were correct. The remaining 20 transfer requests were held.

The revised grammar already solves both known suites. We therefore added **Field**, 72 new written templates across four language settings, each crossed with six product contexts and two package worlds. Of 864 rows, 328 have an actionable reference. The remaining 536 require clarification. The last column counts any incorrect preview across all 864 rows. An always-hold policy gets 536 correct without serving anyone.

On Field the unguarded lexical classifier misread “less” as an increase and misinterpreted an upper bound as an exact quantity. We added an explicit direction check and rejected repeated modifiers. The first cascade accepts the grammar first, then a confirmed lexical edit, then a confirmed model suggestion. On Field the lexical route served 136 cases and Intent 2B added 23. The total was **695/864** with zero observed wrong previews. A total of 160 actionable requests had unsupported wording and nine lacked direction confirmation. The independent [written-fraction probe](assets/spoken.csv) exercises a separate input normalizer.

Field was frozen before scoring, but the author knew the templates and selected safeguards after error analysis. These are exploratory development measurements. Correlated permutations, synthetic labels and template reuse limit generalization. The next evaluation needs separately authored customer requests and an independent multilingual review. No claim of zero real-world risk follows from these tests.

[Methods and inference](assets/intent-method.md) · [Interactive inspector](assets/route-view.html) · [Scored rows](assets/routes.csv) · [Language breakdown](assets/intent.json)

## What changes the order?

A second follow-up addresses two separate sources of unnecessary holds. An unfamiliar expression can have a definite meaning. An uncertain catalogue can still imply a single action. We compiled complete, product-masked phrases into grounded commands, distinguished targets from deltas and verified reversible transitions. That recovered all 169 Field misses without needing neural inference. Field was inspected and is a regression test. Further tests and all study-specific assumptions are in the [Decision Lab supplement](assets/decision-lab.md).

On 1,344 new synthetic cases the initial revision served 140 of 144 feasible requests and withheld every control. The prior lightweight cascade served 92. We then examined all six permutations of product IDs using Intent 2B. Across 912 distinct request and catalogue pairs the model changed its normalized prediction on 144. In three actionable contexts a wrong semantic decision survived every permutation. We therefore required both invariance and an independent direction and quantity check for four remaining Romanized requests. All four were recovered on replay. The [audit](assets/votes.csv) includes failures as well as successes.

In a later [60-request exercise](assets/freeform.csv), the interpreter served 18 of 20 valid edits and withheld all 40 controls. On a separate empty-cart intake task derived from [Taskmaster-1](https://aclanthology.org/D19-1459/), it served 23 of 27 eligible requests across 200 roleplay turns and withheld the remaining 173 controls. These reference decisions were assigned for the study. External dialogue checks English intake only. The small numbers of actionable requests and lack of independent raters limit these estimates.

![A two-question path](assets/decision.svg)

For each supplied reading and catalogue combination, the interpreter returns a command or a hold. We stop when all outcomes agree. Otherwise a depth-limited dynamic program searches for a minimum worst-case question tree, breaking ties by total path length. Across [828 simulations](assets/planner.csv), fixed order with early stopping took 30,888 questions, greedy entropy selection took 23,708, and our planner took 23,628. Most gains over a fixed order were also achieved by the greedy baseline. The result depends on explicit, finite alternatives and does not establish any benefit on live customer traffic.

## Can a larger model safely reduce holds?

We trained a joint 4B adapter on 10,000 synthetic pairs. A deterministic count parser proposes the quantity and a model checks operation and item across six permutations. All six development misses were recovered, also achievable with the count parser alone. On new English ordering benchmarks, raw operation and item or ASK accuracy rose from 267/321 to 304/321. Both guarded systems served only 4/13 eligible requests and held all 308 controls. The principal remaining bottleneck is translating natural requests into a fully grounded quantity and item without dropping qualifiers. A separate replay of real transactions with templated text produced 997 correct previews in 1,000 valid cases. [Protocol, source attribution, ablation and detailed results](assets/bridge-results.md).

## Which number belongs to the product?

The earlier nine misses motivated a three-stage study of single-item intake. We first assigned counts to serving units and recipients separately. Next we matched the whole catalogue entry before parsing both sides of its span. This changed correct previews from four to ten of fifteen on a disjoint replication with no losses. A final bounded extension covered additional request forms. On the last 108 dialogue turns, both versions served four of eight eligible turns, with no wrong previews. The 511 additional menu controls supplied only negative cases. Dialogue labels are assistant-assigned without independent adjudication. [Methods, data provenance, exact denominators and references](assets/order-study.md) accompany the preserved prediction logs.

The 2B model produced eight correct valid actions and four incorrect additions on the final block. The 4B model produced six and fifteen respectively. Two wrong additions were identical across models. In a separate earlier block, one wrong action survived every permutation for both models. This counterexample extends the original agreement result from pack conversion to order intake. The interface therefore treats model votes as diagnostics. [Paired decisions](assets/order-comparison.csv) preserve the row evidence without source transcripts.

## Follow-up on the four remaining holds

Separating polite openings, request verbs and serving articles from party size recovered all four missed orders on replay. Across 1,260 development cases the interpreter served all 55 eligible requests and held all 1,205 controls. Reuse of these examples makes this a regression result.

A separate test on five previously unused DoorDash shards found 93 correct base-item and quantity matches, 193 holds and zero wrong matches among 286 distinct single-item lines. All counts were one. Only four of 14 lines requiring no options were fully matched. This limits the evidence for full orders and multi-unit speech. All 57 SLURP takeaway controls were held. On a second block of 500 UCI products with constructed language, literal catalogue matching yielded 1,996 correct previews, four holds and no errors among previews. All 2,000 matched controls were held. [Protocol, sources, limitations and adapter comparison](assets/count-roles.md).

## Can a menu resolve the remaining uncertainty?

After the first test, we treated the 286 DoorDash lines as development data. A menu-wide candidate index with bounded lexical aliases and a single-reading rule recovered 113 of 193 holds. A later revision recovered three more. Across 209 matches we observed no wrong base identifiers or counts. Seventy-seven cases remained unresolved. Fifteen were routed to a specific variant question. We minimize the size of the largest remaining candidate group, without assuming an answer. Suggestions are excluded from the match count.

Before scoring new utterances we froze the matcher and exclusions. On 83 previously unused DoorDash restatements from overlapping tasks, correct base matches rose from 12 to 27 with zero wrong matches. The 56 holds show that substantial uncertainty remains. On 2,336 independent Chipotle transaction lines, the frozen matcher resolved 2,253. A separate literal lookup after error analysis resolved 2,335. When forced into ordering mode, three of 1,521 MIT restaurant searches were incorrectly matched. This motivates an explicit input context. [Evidence, references, risk calculation and model comparison](assets/turns.md).

## Intervening on the menu while holding the request fixed

Two further Adaption instruction-tuning runs used 10,000 synthetic examples each. Roles 2B varied quantities, recipients and tentative wording. Variants 4B varied catalogue alternatives, including pairs in which the same wording changed from resolvable to ambiguous. The platform preference win rates were 94.84% and 65.89% respectively. The models differ in size and training distribution.

With three cyclic rotations of a three-item shortlist, Variants 4B solved all 144 actionable and 216 abstention probes on synthetic menu interventions. Across 369 known transcript lines it returned 225 correct and three wrong base/count proposals on the first ordering. Requiring unanimity reduced correct proposals to 196 and retained all three errors. Of 133 lines previously held by the resolver, 19 received correct unanimous proposals and three received wrong ones. Two errors confused product-internal numbers with order quantities and one inferred a product from partial wording. A subsequent full-label check rejected all three but kept just three of the 19 correct proposals. On 30 newly evaluated corrections the combined rule abstained throughout. [Experimental design, limitations and counts](assets/variant-plan.md).

## Reproduction and references

From src, run the commands in the [review guide](README.md). [Row-level decisions](assets/decisions.csv) map by one-based line to the [benchmark](src/data/pack.jsonl). [Detailed report](assets/report.json) includes language and scenario-type slices.

* [Ribeiro et al., ACL 2020, CheckList](https://aclanthology.org/2020.acl-main.442/) motivated contrast and invariance tests. See also the [open-source toolkit](https://github.com/marcotcr/checklist).
* [Geifman and El-Yaniv, NeurIPS 2017](https://proceedings.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html) motivates reporting risk alongside coverage.
* [FitzGerald et al., ACL 2023, MASSIVE](https://aclanthology.org/2023.acl-long.235/) provides multilingual intent and slot-filling context. No MASSIVE rows were imported.
* [Dror et al., ACL 2018](https://aclanthology.org/P18-1128/) informs the choice of paired statistical comparisons.
