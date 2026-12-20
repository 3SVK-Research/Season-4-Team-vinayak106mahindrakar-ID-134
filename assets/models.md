# Adaption evidence
The two adapters were trained in Adaption AutoScientist during the prior HackCulture work. The JSON records in this directory include the best run settings and adapter checksums. The new evaluation uses both frozen adapters with the same expanded prompt.
* [4B adapter](https://huggingface.co/vinayak113/CartEdit-4B-AutoScientist) · [Kaggle mirror](https://www.kaggle.com/models/vinayakmahindrakar/cartedit-4b-autoscientist) · [run record](autoscientist-hosted4.json)
* [2B V3 adapter](https://www.kaggle.com/models/vinayakmahindrakar/cartedit-2b-v3-autoscientist) · [run record](autoscientist-v3.json)
* [Original release](https://github.com/Vinayak150/CartEdit/releases/tag/v4.0.0)

## Pack 2B · New Season 4 checkpoint

The [local adapter](pack2/) is a standalone PEFT LoRA trained for the new catalogue task with Qwen3.5-2B and Adaption AutoScientist. It is independent of the two prior adapters. [Run summary and SHA-256](autoscientist-pack2.json) · [Training script](../src/train_packs.py) · [Training pairs](../src/data/packtrain.csv).

The service processed all 8,000 raw input rows and selected the first instruction-tuning iteration, with a 91.91% win rate against its preference baseline. Requested settings were rank 16, alpha 32, two epochs and cosine scheduling with peak learning rate 0.00005. Check the run summary for the returned configuration. The service comparison does not measure exact order execution.

The exported adapter weights are unchanged. As for V3, the export named togethercomputer/Qwen3.5-2B. The configuration here resolves to the public Qwen/Qwen3.5-2B at revision 15852e8c16360a2fea060d615a32b45270f8a8fc. The public base file is verified against the pinned checksum, and all 192 LoRA tensors must match the adapter before merging. We have no byte comparison to the provider's internal base. Text only. The adapter is intended for synthetic single-turn evaluation with the pack header from season_data.py. It has no authority to place orders.

### Offline scoring

Existing predictions can be rescored with the Python standard library. For fresh inference on Apple Silicon use the merge and MLX environments described in [REPRODUCE.md](../src/REPRODUCE.md). Move the archived new2 prediction files aside in a scratch copy first. The evaluator resumes existing output files. From src with the pinned public base at checkpoints/base2, run

```sh
(cd ../assets/pack2 && shasum -a 256 -c SHA256SUMS)
python merge_hosted.py checkpoints/base2 ../assets/pack2 checkpoints/pack-merged
python evaluate.py checkpoints/pack-merged new2-sample134 --split sample134 --batch 8
python evaluate.py checkpoints/pack-merged new2-pack --split pack --batch 8
```

Training is optional and consumes provider resources. For replication install adaption==0.21.0 in a separate environment. Set ADAPTION_API_KEY outside the repository. The original run supplied a voucher through the SDK. If applicable set ADAPTION_VOUCHER. Run train_packs.py with upload, then train after preprocessing completes, then status and download. The download may be a Zstandard tar archive even when its filename ends in .tgz.

## Two further Season 4 interventions

Both independent Qwen3.5-2B instruction LoRAs used Adaption AutoScientist with the same requested settings as Pack 2B. Both completed in one iteration. The service reported preference win rates of 93.23% and 90.45% respectively. Exact cart execution is measured separately.

* [Intent 2B](intent/) uses [8,000 operation and product targets](../src/data/intent.csv). [Run and hash](autoscientist-intent.json).
* [Arithmetic 2B](arithmetic/) uses [9,600 direct JSON targets](../src/data/arithmetic.csv). [Run and hash](autoscientist-arithmetic.json).

Each adapter contains the exported safetensors and a configuration targeting the same public Qwen revision as Pack 2B. All 192 adapter tensors in each run matched before merging. No base weights, user credentials or private customer orders are included. These research adapters can return incorrect actions and miss ambiguities. Use only for reversible previews. See [training and inference instructions](intent-method.md), [scored decisions](routes.csv) and [aggregate evidence](intent.json).

## Bridge 4B

[Training pairs](../src/data/bridge.csv) · [Adaption run record](autoscientist-bridge.json) · [Weights and license](bridge/) · [Evaluation plan](bridge-plan.md)

Bridge is a text-only Qwen3.5-4B LoRA trained with Adaption AutoScientist on 10,000 synthetic rows. We requested two instruction-tuning iterations, a 0.90 target, rank 16, alpha 32, two epochs, peak rate 0.00005, cosine schedule, warmup ratio 0.03, gradient clipping at 1 and no input loss. The second iteration selected rank 64, alpha 128, four epochs, rate 0.0002 and dropout 0.05. The service comparison moved from 0.7116 to 0.7209, short of target. See the record for the complete returned settings. This run used no voucher. No external dialogue or customer data was uploaded.

The public base is [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B/tree/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a). As in the earlier 4B experiment, the adapter configuration substitutes the pinned public base for the exporter’s togethercomputer reference. The provider's internal base has not been directly compared. Both public base shards were checked by SHA-256. All 256 LoRA tensors matched before merging. To stay below Git file limits the original 339,776,632 adapter bytes are stored as eight sequential segments. Reassembly has been verified byte for byte. The restored model can run locally on Apple Silicon with the earlier MLX and merge dependencies.

From src, choose empty output directories and run

```sh
python unpack_bridge.py checkpoints/bridge-adapter
python merge_hosted.py checkpoints/base4 checkpoints/bridge-adapter checkpoints/bridge-merged
python run_bridge.py checkpoints/bridge-merged "Leave just 3 bottles of lime water" --labels '{"A":"water","B":"lime water","C":"cola"}' --cart '{"A":8,"B":8,"C":8}'
```

For optional paid replication, use adaption==0.21.0 with credentials outside the checkout. Run `python replicate.py bridge verify --state ~/cartedit-replica` then use upload, train after ingestion, status, download. Leave ADAPTION_VOUCHER unset for the same request. No SDK is required for scoring. The interpreter only previews. Unknown inputs, ASR errors, complex products and unmodeled context can cause mistakes. Decision Lab retains the 2B demonstration and adds a separate Bridge panel.

## Portions · matched Adaption training

The [training generator](../src/train_portions.py) makes 8,000 synthetic examples from a separate vocabulary without ingesting any external test file. The target is either ADD with the item ID and an integer quantity or ASK. The 4B and 2B runs request the same rank 16 LoRA, alpha 32, two epochs, learning rate 0.00005, cosine schedule and one AutoScientist iteration. The SDK is adaption 0.21.0. Both runs use the same raw prompt/completion dataset. Since model families and optimization can differ in practice, consult the exported settings. There is no randomized seed replication. Model output is diagnostic. The demo never uses it to override a hold.

* [4B run](autoscientist-portions.json) · [4B adapter](portions/) · [Qwen3.5-4B base](https://huggingface.co/Qwen/Qwen3.5-4B/tree/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a)
* [2B run](autoscientist-portions2.json) · [2B adapter](portions2/) · [Qwen3.5-2B base](https://huggingface.co/Qwen/Qwen3.5-2B/tree/15852e8c16360a2fea060d615a32b45270f8a8fc)

The adapter files are split into sequential segments. The configuration substitutes pinned public Qwen revisions for the exporter references as described above. The original provider base cannot be independently compared. Get both pinned bases in the respective checkpoints/base directories from the earlier instructions. Choose new directories for the adapters and merges. From src run

```sh
python unpack_portions.py portions checkpoints/p4
python unpack_portions.py portions2 checkpoints/p2
python merge_hosted.py checkpoints/base4 checkpoints/p4 checkpoints/p4-merged
python merge_hosted.py checkpoints/base2 checkpoints/p2 checkpoints/p2-merged
python studio.py --portions checkpoints/p2-merged --bridge checkpoints/bridge-merged
```

The demo supports both optional flags independently. Omit them for deterministic offline use. For fresh predictions use a disposable checkout and move the saved paired and last predictions aside first. Supply the external source folder from the [study](order-study.md).

```sh
python portion_models.py "$folder" checkpoints/bridge-merged bridge
python portion_models.py "$folder" checkpoints/p4-merged portions
python portion_models.py "$folder" checkpoints/p2-merged portions2
python final_models.py "$folder" checkpoints/p4-merged portions
python final_models.py "$folder" checkpoints/p2-merged portions2
python portion_models.py
python final_models.py
```

To repeat training, use the optional charged workflow in replicate.py with task portions or portions2 and an external state directory. Leave ADAPTION_VOUCHER unset. To reuse the identical service dataset, upload once and copy the resulting dataset ID into the same file under the second task's state directory. Do not launch both jobs concurrently on one dataset. No key or hosted training is needed for archived evaluation.

## Two new AutoScientist runs on order wording and menu variants

Both runs used a raw synthetic upload of 10,000 rows, instruction tuning and one iteration with a target win rate of 0.90. Requested LoRA rank 16, alpha 32, two epochs, learning rate 0.00005 and cosine decay. Roles 2B scored 94.84% on the platform preference comparison. Variants 4B scored 65.89%, below target. The inputs differ, so the win rates cannot determine which system is better at restaurant ordering. No customer recordings or benchmark transcripts went to Adaption. These runs are separate from the Adaptive Data processing job.

* [Roles 2B run](autoscientist-roles.json) · [weights](roles/) · [synthetic examples](../src/data/roles.csv)
* [Variants 4B run](autoscientist-variants.json) · [weights](variants/) · [synthetic examples](../src/data/variants.csv)
* [Evaluation plan](variant-plan.md) · [Detailed counts](variant-results.csv)

Use the same pinned 2B and 4B bases and dependencies as the earlier Portions comparison. From src, with the external directory described in [the transcript study](count-roles.md), run the following in a scratch checkout.

```sh
python unpack_portions.py roles checkpoints/roles
python unpack_portions.py variants checkpoints/variants
python merge_hosted.py checkpoints/base2 checkpoints/roles checkpoints/roles-merged
python merge_hosted.py checkpoints/base4 checkpoints/variants checkpoints/variants-merged
python variant_eval.py "$folder" checkpoints/p2-merged portions2
python variant_eval.py "$folder" checkpoints/p4-merged portions
python variant_eval.py "$folder" checkpoints/roles-merged roles
python variant_eval.py "$folder" checkpoints/variants-merged variants
python variant_report.py
python studio.py --variants checkpoints/variants-merged
```

The model audit is optional and never grants permission to edit. The unmodified adapter tensors are split for repository storage. Check each NOTICE for configuration changes. Only the local evaluation requires the base downloads. Optional retraining via replicate.py supports roles and variants and may consume credits. The offline verify action does not upload data.
