# When is a number an order quantity?

On the original 108 spoken requests the raw Adaption Portions 2B model correctly identified all eight valid orders. It also proposed three additions based on the number of people and one on tentative wording. The previous interpreter served four valid orders and held the rest. We added explicit request forms for add and get, polite openings, past-tense requests and definite articles after serving units. The new interpreter served **8/8** and held all 100 controls, including those four model mistakes. Across the entire [replay](roles-replay.json) it served 55 valid requests and held 1,205 controls. These cases informed the changes and are development data. The optional model cannot override a hold.

## New sources

[Protocol](roles-plan.md) · [Input checksums](roles-sources.sha256) · [Counts and exclusions](natural-summary.json)

* **DoorDash.** Shard zero was inspected for schema and excluded. Of 206 tasks across the other five shards we retained 286 distinct single-line transcripts. We excluded 61 clips without a single linked line, 90 linked to corrections, 53 repeated or empty, three with unusable reference indices and one repeated line. The separate spoken-order matcher identified 93 correct base products and quantities, held 193 and made no incorrect base matches. All quantities were one. Only 14 target products had no selectable options and no recorded selections. Four of those were fully matched. These are transcript results with annotated segmentation, not complete cart or speech recognition scores.
* **Clarification.** Of 193 holds, a lexical shortlist placed the target first 133 times and in the first three 164 times. A weighted overlap score using words and character trigrams gave [167 and 183](ranking.json) respectively. This exploratory follow-up used the same held set. Suggestions are displayed as questions. Ten shortlists still missed the item. The demo requires a new explicit request.
* **SLURP.** All 57 unique takeaway test requests required a hold under the fixed menu and policy. All were held. This checks rejection only. Labels were assigned by the assistant after locking predictions, without a second rater.
* **UCI Online Retail II.** We supplied four request forms and four controls per real multi-unit merchandise line from before December 2010. The [first 500 products](role-retail.json) yielded 1,724 correct previews in 2,000 attempts. On the [next 500 products](role-replica.json) matching punctuation only within a literal registered product improved 1,700 to 1,996 correct previews, with four holds and zero wrong previews. All 2,000 controls on each block were held. The second block tests different products on the same templates. Language was constructed. This literal variant is a separate retail evaluator.

All new sources are public. We cannot exclude prior exposure during base-model pretraining. Zero observed wrong previews does not establish production safety.

## Provenance and reproduction

DoorDash, Inc. (2026). [DoorDash-Audio-Benchmarks](https://huggingface.co/datasets/doordash/doordash-audio-benchmarks). Use is governed by the [DoorDash dataset licence 1.0](https://huggingface.co/datasets/doordash/doordash-audio-benchmarks/blob/main/LICENSE), including the prohibition on biometric identification and the disclaimer in section 6. No clips, transcripts or per-record DoorDash outputs are distributed. Use the six test parquet files at revision 390df8065efcb2ab74d798d235cf5c42a5ad08b3, named 0.parquet through 5.parquet in an external dash140 directory. Put [Bastianelli et al., SLURP test text](https://raw.githubusercontent.com/pswietojanski/slurp/master/dataset/slurp/test.jsonl) there as slurp.jsonl, CC BY 4.0. Put [Daqing Chen, UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online%2Bretail%2Bii), CC BY 4.0, beside that directory as retail140.zip. We derived scores, exclusion counts, and hashed SLURP and retail examples.

Use the same external folder as the [prior study](order-study.md). From src with pyarrow 26.0.1 and openpyxl 3.1.5, run in a scratch checkout

```sh
python roles_audit.py "$folder"
python test_roles.py
python natural_orders.py "$folder"
python rank_study.py "$folder"
python role_retail.py "$folder/retail140.zip"
git diff --exit-code
```

## Does further training help?

We sent 10,000 synthetic examples to Adaption for data processing. The following experiment ran locally on the [merged Portions 2B model](models.md). We skipped the 3,000 replay examples and split the remaining 3,500 paired examples into 3,400 training and 100 validation pairs. MLX-LM 0.32.2 ran 400 updates with batch size two, rank eight and four layers. Validation loss sampled ten batches. We compare raw predictions with the same three-item prompt for each input.

| Set | [Original correct / wrong additions](portions2-diagnostic.json) | [Local continuation correct / wrong additions](local-roles-diagnostic.json) |
| --- | --- | --- |
| Last 108 | 8 / 4 | 8 / 11 |
| Other 511 controls | 0 / 0 | 0 / 0 |
| SLURP 57 | 0 / 1 | 0 / 1 |
| DoorDash 286 | 15 / 0 | 50 / 4 |

On DoorDash both models produced one invalid response and the lexical shortlist omitted 29 targets. Greater coverage came with additional false positives. We rejected the continuation for serving and retained the weights for inspection. These are follow-up diagnostics on known inputs. Neither model can authorize a preview.

From src with the merged model and external folder above, reproduce the scores with the included adapter, then optionally retrain in a fresh directory.

```sh
python role_models.py "$folder" checkpoints/p2-merged portions2
python role_models.py "$folder" checkpoints/p2-merged local-roles ../assets/local-roles
python local_roles.py checkpoints/roles-data
mlx_lm.lora --train --model checkpoints/p2-merged --data checkpoints/roles-data --adapter-path checkpoints/roles-out -c roles.yaml
```
