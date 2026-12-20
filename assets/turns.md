# Which latte did they mean?

A customer says “two lattes”. Hot and iced are separate products. A confident language model can pick one even though the request does not specify which one. CartEdit asks for temperature, shows the possible products and requires a fresh count after the user picks a suggestion. Try **Missing temperature** in Decision Lab, then compare **Accent difference** and **Two matching products** with the same menu.

## Results and boundaries

[Protocol](turns-plan.md) · [Frozen results](turns.json) · [Engineering replay](guard.json) · [Retrieval experiment](question-study.json)

| Source | Original | Frozen matcher | Follow-up | Follow-up holds |
| --- | ---: | ---: | ---: | ---: |
| DoorDash main, 286 development lines | 93 | 206 | 209 | 77 |
| DoorDash restatements, 83 new utterances at freeze | 12 | 27 | 27 | 56 |
| Chipotle, 2,336 point-of-sale rows | — | 2,253 | 2,335 | 1 |

All three rows count correct base identifiers and quantities. We observed zero incorrect matches in these rows. A matched line says nothing about missing toppings, option groups, or complete carts. DoorDash uses supplied transcripts and segmentation. These are benchmark tasks and we cannot exclude prior exposure by a pretrained model. The 286 main lines all had quantity one. **116 of the original 193 holds** now match. Of the other 77, a three-choice list includes the reference 69 times. In 15 cases a question about the missing variant includes the reference among the alternatives. These remain holds. No simulated user choice contributes to accuracy.

We froze the first matcher and protocol in `4493dca`. Out of 170 restatement clips in five shards we excluded 12 index or alignment problems, 20 corrections, 17 subsequent readings of the same line and 38 empty or previously seen inputs. We gained 15 correct matches without losing any of the prior 12. The words are new, but tasks and menus can overlap. This is a small test. As an illustration only, under independent identical Bernoulli trials the one-sided 95% upper error limit with zero errors in 27 accepted trials would be 1 − 0.05^(1/27), about 10.5%. The actual clips are clustered. We make no deployment guarantee.

The independent receipt test used 917 later orders and only 87 distinct quantity/name pairs. The first policy handled 135 of 141 multi-unit lines. Hyphen normalization collapsed different registered products. After examining errors we used exact literal identity for structured POS fields. That recovered 82 lines, leaving one unseen product on hold. This follow-up is a lookup test. It does not establish language understanding.

**Routing failure.** The first test on 1,521 MIT restaurant searches found three false base matches when search queries were forced into the order matcher. Some requests can express either search or purchase intent. The new endpoint defaults to a hold and requires a single-order context from the caller. It cannot verify whether that context is truthful. Deliberately selecting the wrong mode still exposes the three errors. Suggestions never update a cart.

## Decision rule

The resolver indexes menu labels and a finite set of spelling, word order, plural and culinary aliases. It enumerates product/count readings, checks for conflicting variants, and accepts a unique supported reading. An alias can be inappropriate at a different restaurant. For example, a local recipe may differ from a common name. The lexicon was developed on the main examples and should be reviewed against each real menu. Explicit quantities and product numbers can collide. In that case the system holds. A bare label implies one portion only in this dedicated mode.

For candidates C and question q, partition C by the answers. We minimize the largest answer group over the available size, spice and temperature questions, considering only axes for which each candidate supplies a single value. The worst-case number of choices left is max over answers a of |C(q,a)|. When no eligible split exists, we ask for the exact product and total count. A suggestion is never a positive match.

The design separates incorrect proposals from abstention, motivated by [Bates et al. on risk control](https://arxiv.org/abs/2101.02703). We did not calibrate a distribution-free guarantee. Adding a menu collision, changing a temperature, permuting the catalogue, or negating the request tests whether the result changes for the right reason. See [invariance tests](../src/test_turn_guard.py).

## Should we use an embedding model for questions?

We compared the lexical and variant shortlist, cosine similarity of mean-pooled MiniLM embeddings, and [reciprocal rank fusion](https://research.google/pubs/reciprocal-rank-fusion-outperforms-condorcet-and-individual-rank-learning-methods/) on the known holds. We sum 1/(60 + rank) over each top-three list. Ties preserve lexical insertion order.

| Reference in first / first three | Lexical | MiniLM | Fusion |
| --- | ---: | ---: | ---: |
| Main holds (77) | 56 / 69 | 54 / 68 | 55 / 70 |
| Restatement holds (56) | 47 / 52 | 46 / 50 | 45 / 53 |

Fusion improved the three-item list by one on each block and reduced first-choice accuracy. We retained the lexical version for the demo. These are offline retrieval scores on all holds, including cases where a safety veto would suppress suggestions.

## Reproduction

Follow the [external data instructions](count-roles.md). Add [The Upshot, Chipotle orders.tsv](https://github.com/TheUpshot/chipotle/blob/master/orders.tsv) and [MIT restauranttest.bio](https://groups.csail.mit.edu/sls/downloads/restaurant/restauranttest.bio) to the external folder. The earlier DoorDash attribution, licence and restrictions apply here as well. We distribute only aggregate measurements. For the optional retrieval study put tokenizer.json and onnx/model.onnx from [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) directly in the semantic141 subdirectory. Use onnxruntime 1.32.0 and tokenizers 0.23.3. Run from src in a clean checkout.

```sh
python test_turn_guard.py
python turns_study.py "$folder"
python guard_study.py "$folder"
python question_study.py "$folder"
git diff --exit-code
```

The local order experiment needs no model download. The earlier Adaption Portions comparison remains available in the New order panel. The new resolver and ranking experiments run locally. No new hosted training result is claimed.
