# Which edits did the larger model actually recover?

[Protocol](bridge-plan.md) · [Training and weights](models.md) · [Development decisions](bridge.csv) · [External counts](external-summary.json) · [Transaction checks](retail.csv)

## Six known misses

We used the failures to design new synthetic training patterns. These are development results. Adaption AutoScientist trained Qwen3.5-4B on 10,000 pairs, half sampled from Intent and half new. Its preference score rose from 71.16 to 72.09 across two iterations, below the target of 90. That score measures a different outcome from cart accuracy.

Across 1,159 actionable development requests, the first encoding gave the correct operation and item on 1,019 with Intent 2B and 1,148 with Bridge 4B. This comparison changes both model size and data. Neither model computes the final quantity here.

The earlier interpreter keeps priority. A new single-item count interpretation must match a unique item and pass cart replay. The model checks it under all six assignments of catalogue letters. At least four must agree and no competing action is allowed. The six missed requests passed all 36 checks with 4B. Only one request passed the voting rule with 2B. The count grammar alone also recovered all six. The larger model provides corroboration, so we cannot attribute the recovery to training alone.

On 60 free-form and 200 Taskmaster-1 cases the guarded result rose from 254 to 260 correct. All 47 eligible previews were correct and all 213 required holds were retained. The raw 4B prediction departed from ASK on 39 of those holds. Never execute the raw prediction.

## New English requests

We fixed the decision policy before testing. Raw scores count an exact operation and item or ASK on the first encoding. Preview scores additionally require the correct signed quantity. An unnecessary hold counts as a miss.

| Source | Raw 2B | Raw 4B | Correct previews / eligible | Required holds honored | Wrong previews |
|---|---:|---:|---:|---:|---:|
| [Amazon coffee](https://github.com/amazon-science/food-ordering-semantic-parsing-dataset) | 93/101 | 101/101 | 0/0 | 101/101 | 0 |
| [Taskmaster-2](https://github.com/google-research-datasets/Taskmaster/tree/master/TM-2-2020) fixed menus | 102/120 | 112/120 | 0/3 | 117/117 | 0 |
| Taskmaster-2 exploratory menu | 72/100 | 91/100 | 4/10 | 90/90 | 0 |

The raw 4B model recognized 7 of 13 actionable requests versus 2 with 2B. Both guarded systems produced the same four correct previews through the prior interpreter. Nine valid requests still went unanswered. An always-hold policy would score 308/321 versus 312/321 here. The scarcity of actionable examples makes these estimates uncertain.

The coffee requests all specified unsupported details under our three-item policy. After the fixed menus yielded only three eligible requests we derived a 635-item catalogue from the first half of Taskmaster-2 and shortlisted three items per request from the second half using text alone. Predictions were committed before assigning Taskmaster-2 references from the utterances without displaying predictions. Labels were assigned by an AI assistant without independent human review. These are human-authored benchmark requests, including role-play. They were new to this experiment. Public base-model exposure cannot be ruled out.

## Transaction replay

[Daqing Chen, UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail), CC BY 4.0, supplied real product descriptions and quantities. We constructed baskets and templated requests. The deterministic path served 498/500 sales and 499/500 cancellations correctly, held the other three and held all 2,000 invalid controls. This measures transaction handling only. It gives no evidence about neural language accuracy on live traffic.

## Reproduction

Run from src. The offline checks use preserved predictions. For source checks put the two [Taskmaster-1 files](decision-lab.md) in an external folder as woz.json and self.json. Add [food-ordering.json](https://raw.githubusercontent.com/google-research-datasets/Taskmaster/master/TM-2-2020/data/food-ordering.json), [amazon-coffee.json](https://raw.githubusercontent.com/amazon-science/food-ordering-semantic-parsing-dataset/main/data/coffee/dev.json) and [retail.zip](https://archive.ics.uci.edu/static/public/352/online+retail.zip). Taskmaster data are by Bill Byrne, Karthik Krishnamoorthi, Saravanan Ganesh, Amit Dubey, Kyu-Young Kim and Andy Cedilnik, Google LLC, CC BY 4.0. We derived hashes, decisions and annotations. The Amazon reader was corrected to handle newline-delimited JSON after the protocol freeze.

```sh
python verify_bridge.py
python bridge_external.py
folder=/path/to/sources
python bridge_eval.py "$folder"
python retail_protocol.py "$folder/retail.zip"  # openpyxl 3.1.5
python bridge_external.py "$folder"
```

For fresh inference work in a disposable checkout. Move the four saved prediction files per tag (audit, cafe, food2, menu) out of results. Repeat the following for bridge4 and intent2 with their respective merged model directories. Keep the bridge4 food2 output for the menu exclusion check.

```sh
python bridge_eval.py "$folder" "$model_dir" "$tag"
python cafe_protocol.py "$folder" "$model_dir" "$tag"
python food2.py "$folder" "$model_dir" "$tag"
python menu_probe.py "$folder" "$model_dir" "$tag"
```
