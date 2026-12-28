# AI assistance and evidentiary limits

The project used AI assistants, including OpenAI Codex (GPT-6.3 Astra), for benchmark selection, candidate design, implementation, numerical search, submission preparation, checking, drafting and revision. The first author set the project objective and authorized publication under the listed identities. The code and analyses include substantial machine-generated work. The records do not quantify individual human contributions.

## Where the information appears

- **OpenML.** The headers of the [public prediction files](code/openml/records.tsv) document AI assistance and exploratory task selection after inspection of public results. The model code fits on training folds. Public cross-validation does not constitute an unseen test of the whole selection process.
- **MinMax Arena.** The [submitted payloads](code/minmax/drafts/) specify the AI use level and model. [Method posts](code/minmax/records.tsv) document the seeded searches. Saved incumbent coordinates are comparators. The three submitted lineages start from random stratified points.
- **Shape Packing.** Each [record receipt](code/shape_packing/receipts.json) includes an attribution note identifying the model and harness. Prior layouts were used for comparison. The public constructors generate candidate coordinates from instance names.
- **ALPS-Bench.** The [method documentation](code/alps_bench/README.md) describes AI-assisted development. The [public fact sheet](code/alps_bench/receipts/alps-public-leaderboard-20763.json) records that no model was trained or fine-tuned on ALPS-Bench. That field addresses training only. The public submission left the code and paper fields blank.

The study reports selected results, including comparisons to simple baselines. There is no matched human-only arm, randomized study of AI assistance, universal success-rate estimate or proof of global optimality. The code checks and score receipts cannot establish peer review or institutional endorsement.
