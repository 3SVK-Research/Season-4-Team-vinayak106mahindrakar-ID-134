# Which missing fact changes the edit?

![Two readings, four actions](decision.svg)

In a terminal at the repository root run `cd src` then `python3 studio.py`. Open the loopback URL it prints. This demonstration uses the standard library, archived model responses and a temporary browser basket. No credentials are required.

1. Choose **Two readings**. Answer “iced tea” and then “125ml”. The proposed count goes from 4 to 12. Apply it locally and undo. The system never asks about sugar.
2. Choose **Skip a question**. Twelve possible catalogues collapse to one edit because the request names a number of packs.
3. Choose **Fractional packs**. At 300 mL the answer is three more bottles. At 400 mL there is no whole-pack solution. Rounding would change the request.
4. Try **Six votes** and expand the product order audit. Six permutations of the catalogue become one subtraction after restoring product IDs. The proposed change is 15 to 8. Changing the size to 200ml forces a hold even with identical neural predictions.

## Guarantees and boundaries

A possibility consists of one supplied request reading and one size for each of three items. We allow up to four alternatives per axis, at most 256 possibilities. We assume the alternatives are exhaustive and independent. The demo does not discover every interpretation of natural language. Each possibility yields an exact command or HOLD. A single common command allows a reversible preview. Different commands leading to the same count are still distinguished. All holds block the edit. A failed physical check never authorizes rounding.

The [planner](../src/worlds.py) uses memoized search over subsets of remaining possibilities. A pure subset has cost zero. At a depth limit of zero, a mixed subset has infinite cost. Otherwise, partition by each unanswered question and minimize the subset size plus the sum of child costs at one less depth. The first feasible depth gives the minimum worst-case question count. The cost divided by subset size gives the mean under equally likely possibilities within that depth. This follows by induction because each legal tree must choose a first question and independent subtrees. Ties use request, A, B, C order. The UI replans after each answer. It also displays two incompatible outcomes as evidence. Undo accepts only an unchanged simulated post-edit basket. This is local undo, with no transactional concurrency guarantee.

Across [828 authored configurations](planner.csv) and 16,704 possible worlds, asking all uncertain fields cost 66,240 questions. Fixed order with early termination cost 30,888. A greedy question minimizing remaining decision entropy cost 23,708. The planned trees cost 23,628. The difference from greedy is 80 questions, about 0.34%. We count paths under a uniform distribution of enumerated worlds, with no human response time model. In 96 configurations no question was needed, including some all-hold cases.

## Language evidence

The [compositional parser](../src/proof.py) masks one maximal item and one quantity, then interprets whole utterance patterns with explicit direction. “Reduce by” is relative. “Reduce to” is absolute and must not increase stock. Bounds, rational quantity conversion and replay precede any preview. The [Field replay](proof.csv) recovers 169 earlier misses using rules authored after inspecting Field. The same 864/864 result is obtained without neural inference. Treat this as regression evidence.

The [harder synthetic probe](hard.csv) crosses 84 phrases with two product targets, two decimal amounts and four pack settings. With 144 actionable requests, the previous lightweight system served 92. The parser frozen at 470bd74 served 140. Four remaining misses involved Romanized removal phrasing. After inspection we added [a neural fallback](../src/witness.py). It requires six unanimous remapped votes plus a matching lexical direction, permitted particles, unambiguous product and exact feasible quantity. It [recovered four](recovery.csv). All three variants withheld the 1,200 controls. The final result is post-audit. The [60 free-form trials](freeform.csv) came after the directional repair. They include prices, dates, near-match product names and mixed scripts. The parser served 18 of 20 actions and held 40 controls. Both misses remain visible. The prior lightweight policy made one incorrect preview. These are developer-authored examples, not independent customer traffic.

The [permutation audit](votes.csv) uses the existing Adaption Intent 2B checkpoint. We ran 4,496 additional greedy generations locally and reused 976 archived outputs. Across 912 distinct requests and catalogues, 144 changed normalized response under permutation. In three actionable contexts the six remapped predictions agreed on a wrong action. ASK and malformed output are separate outcomes. Only contexts with at least one actionable world have a direction reference. This diagnostic measures representation sensitivity, not six independent samples. The studio looks up exact archived inputs only. Other inputs use the deterministic route unless a caller explicitly runs inference. To reproduce with the [merged checkpoint](intent-method.md), move results/permutations.jsonl aside in a scratch copy and run `python permutation.py checkpoints/intent`. Run `python witness.py checkpoints/intent` for a single live six-way case.

## External speech and writing

We used [Taskmaster-1](https://aclanthology.org/D19-1459/) by Bill Byrne, Karthik Krishnamoorthi, Chinnadhurai Sankar, Arvind Neelakantan, Amit Dubey, Kyu-Young Kim and Andy Cedilnik, Google LLC. [Source and attribution](https://github.com/google-research-datasets/Taskmaster/tree/master/TM-1-2019) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We filtered English coffee dialogues to user turns of at most 50 characters mentioning coffee, espresso or cappuccino. The [derived log](dialogue.csv) contains identifiers, hashes, CartEdit references and predictions. The original text stays outside this repository.

We scored the first 100 matches from each file in source order. The remaining 835 rows have no gold reference and are excluded. The opt-in empty-basket order mode accepts explicit standalone orders with determinate counts. Questions, customizations, fulfillment constraints, missing counts and context-dependent utterances are held. The task-specific references were assigned for this study. One initial reference was corrected after checking the transcript at spoken index 68, which names espresso. We inspected spoken examples while designing the mode. Written examples were inspected after the initial parser freeze. The same author implemented and labeled these tests. These are roleplays and repeated phrases, with no independent adjudication. They measure a narrow English order-intake task, separate from multilingual pack corrections.

| Slice | Correct edits | Unnecessary holds | Correct controls | Wrong previews |
|---|---:|---:|---:|---:|
| Spoken transcripts | 18/19 | 1 | 81/81 | 0 |
| Written dialogues | 5/8 | 3 | 92/92 | 0 |

For source replication, download [spoken](https://raw.githubusercontent.com/google-research-datasets/Taskmaster/master/TM-1-2019/woz-dialogs.json) and [written](https://raw.githubusercontent.com/google-research-datasets/Taskmaster/master/TM-1-2019/self-dialogs.json) files as woz.json and self.json in a directory outside the repo. From src run `python3 external.py /path/to/directory`. The script validates both input hashes. The offline verifier checks the archived log and aggregates. It does not download external data. To test the running studio with Node 18+ run `node test_studio.cjs` from src in a second terminal.

## Research basis

[Shin et al., EMNLP 2021](https://aclanthology.org/2021.emnlp-main.608/) motivated constrained semantic representations. [Rao and Daumé, ACL 2018](https://aclanthology.org/P18-1255/) motivated scoring questions by the information their answers provide. Here the objective is finite worst-case depth with equal question costs. [CheckList](https://github.com/marcotcr/checklist) informed the contrast and invariance tests. The contribution is an evaluated combination applied to pack-aware corrections. No historical priority or real-world zero-error claim is made.
