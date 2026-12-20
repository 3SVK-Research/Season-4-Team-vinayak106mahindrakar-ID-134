# When the customer says two pizzas for three people

## What should be counted?

The same number can refer to the product, a serving, a guest or a package size. In empty-order mode CartEdit binds the whole product name to one menu entry, parses both sides of that span, and checks the resulting command against an empty cart. A number after “for” can describe the party. It does not multiply the quantity. A side of fries counts as one restaurant portion under the demo menu. A side of hot dogs gives no count under the same menu. Merchants must supply their serving conventions. An action is offered only as a reversible preview.

The original nine misses informed the grammar and synthetic training. We preserved the old references, including the distinction between a serving and an unknown number of individual units. The earlier 321 examples now give **13/13 correct previews and 308/308 correct holds**, up from 4/13 previews. This is a development result. The parser achieves it without the new neural weights.

## How well does it transfer?

We committed predictions before assigning dialogue references and kept the [protocol](portions-plan.md) and all failures. The table reports the first evaluation on each block. Subsequent replay is kept separate.

| Stage and source | Eligible | Correct preview | Unnecessary hold | Required hold honored | Wrong preview |
|---|---:|---:|---:|---:|---:|
| First grammar, Taskmaster-2 | 20 | 12 | 8 | 140 | 0 |
| First grammar, Amazon PIZZA test | 15 | 4 | 11 | 1,342 | 0 |
| Span alignment, Taskmaster-2 | 14 | 9 | 5 | 146 | 0 |
| Span alignment, Amazon PIZZA dev | 1 | 1 | 0 | 347 | 0 |
| Final intake, last Taskmaster-2 block | 8 | 4 | 4 | 100 | 0 |
| Final intake, Amazon burger, sub and burrito | 0 | 0 | 0 | 511 | 0 |

**The final independent estimate on actionable requests is 4/8.** The small sample makes it unstable. Four direct orders went unanswered, including an add request, a filler word, a definite article and a polite past tense. The 511 additional requests check rejection of unsupported menus only. An always-hold system would get 611/619 on the final block. CartEdit gets 615/619. Zero observed wrong previews does not imply zero risk. The inputs are public benchmark requests, not live customers. Base-model pretraining overlap is unknown. Spoken turns came from a previously indexed file and may share dialogues and speakers across blocks.

The first grammar reads the count and then looks up the item. This loses multiword items such as a dish containing “and.” The second version locates the entire menu item first. On the same second block this changed 4/15 correct previews to 10/15 with six gains and no losses across both tasks. Only one actionable pizza was present. The final version adds bounded polite forms and clause handling. It recovers the earlier five dialogue misses on replay, with no gain over span alignment on the last block. We leave that last block untouched.

[First scores](portions-summary.json) · [Paired replication](alignment-summary.json) · [Last block](service-summary.json) · [Source hashes and decisions](../src/results/service.jsonl)

## Can model agreement authorize a preview?

We trained two Qwen3.5 adapters in Adaption AutoScientist on identical pairs with matching requested and selected rank, epochs and learning rate. The final block uses a fixed item assignment. A wrong addition means an incorrect ADD output before any guard. The preference metric is specific to each hosted evaluation.

| Decision source | Platform preference | Exact valid actions | Wrong additions | Correct holds |
|---|---:|---:|---:|---:|
| Portions 4B | 81.64% | 6/8 | 15 | 596/611 |
| Portions 2B | 96.14% | 8/8 | 4 | 607/611 |
| Released interpreter | n/a | 4/8 | 0 | 611/611 |

Both models proposed the same wrong action twice on the last 108 spoken turns. In a separate six-permutation test, both models returned the **same wrong action in all twelve readings** for one earlier spoken case. Permutation stability cannot substitute for a menu and quantity check. The 2B model is the recommended optional advisory model after seeing this comparison. Its overall advantage needs replication. Neither set of weights can issue a preview on its own in Decision Lab.

[Model settings](models.md) · [Final model counts](final-models.json) · [Earlier six-way audit](portion-models.json) · [Paired counts](paired-counts.json) · [1,260 row comparisons](order-comparison.csv)

## Method and limitations

An [IEEE study of joint intent and slot prediction](https://ieeexplore.ieee.org/abstract/document/10096195) motivated comparing item-only targets with joint item and count targets. [PICARD](https://aclanthology.org/2021.emnlp-main.779/) motivates checking admissible structures. Here constraints are applied to complete interpretations outside decoding. [CheckList](https://aclanthology.org/2020.acl-main.442/) inspired 3,024 generated positives and 10,584 negative checks, including menu permutations, changed party sizes and negation. These are metamorphic tests, not independent observations.

Dialogue labels were assigned by an AI assistant reading source text and matched menu names without the stored predictions. There was no independent human rater. We accepted explicit single orders and self-contained quantity phrases, holding context-dependent fragments, questions and unsupported modifiers. This policy is stricter than everyday conversation. The shortlist is induced from the first half of the source and selected by lexical match. A real merchant catalogue will behave differently. Exact normalized text exclusions do not remove paraphrases. The PIZZA product list includes only three sizes and at most one listed topping. We compare against structured EXR annotations. Generic pizza ordering is a separate channel from the three-item speech menu.

## Sources and reproduction

Use the [earlier files and pinned dependencies](bridge-results.md) in an external directory. [Taskmaster-2](https://github.com/google-research-datasets/Taskmaster/tree/master/TM-2-2020) is by Google LLC and the Taskmaster authors, CC BY 4.0. Add Amazon Science [PIZZA_test.json](https://raw.githubusercontent.com/amazon-science/pizza-semantic-parsing-dataset/main/data/PIZZA_test.json) and [PIZZA_dev.json](https://raw.githubusercontent.com/amazon-science/pizza-semantic-parsing-dataset/main/data/PIZZA_dev.json) under the [PIZZA research licence](https://github.com/amazon-science/pizza-semantic-parsing-dataset), CC BY-NC 4.0. Add Amazon Science FoodOrdering [burger.json](https://raw.githubusercontent.com/amazon-science/food-ordering-semantic-parsing-dataset/main/data/burger/dev.json), [sub.json](https://raw.githubusercontent.com/amazon-science/food-ordering-semantic-parsing-dataset/main/data/sub/dev.json) and [burrito.json](https://raw.githubusercontent.com/amazon-science/food-ordering-semantic-parsing-dataset/main/data/burrito/dev.json). These are the respective dev files renamed locally. Only derived hashes, annotations and decisions are retained. No benchmark text was uploaded for training.

From src, run the following in a disposable checkout. The optional folder verifies and reconstructs the evidence from the source files. Omit it for offline scoring.

```sh
python test_service.py
python portions_score.py "$folder"
python alignment_score.py "$folder"
python service_score.py "$folder"
python portion_models.py
```

The three probe scripts originally generated predictions. Run them only in a scratch copy with corresponding prediction logs moved aside. The paired model comparison requires the merged directories in [model instructions](models.md). Move the corresponding paired JSONL files aside before rerunning inference.
