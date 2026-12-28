# Grouped placement with route feasibility checks

An automatic, training-free solver for [ALPS-Bench](https://www.codabench.org/competitions/18592/). It takes the site boundary, gates, required classes and dimensions as input. No model weights, network access, API keys or hand-drawn test layouts are needed to generate predictions.

## Method

The solver groups related rectangles, samples positions along site boundaries, and reserves approach lanes. It scores candidate layouts with the public assembly, proximity and orientation evaluators, weighting them by 0.3, 0.6 and 0.1. A geometric penalty breaks close decisions. Each search stage proposes 12, 18 or 24 layouts and checks up to 6, 7 or 8 of them respectively. Candidates are tested with the reference geometry and vehicle-flow checks. A feasible layout ends the search. Otherwise the solver keeps the best evaluated fallback. Seeds depend on the required elements and trial number.

The implementation was developed with AI assistance. The heuristic was explored on public training examples. No model was trained or fine-tuned. Generation uses public constraint checks. It never reads reference layouts to choose among predictions.

## Reproduction

Use Python 3.13.12 and the pinned [CANDO checkout](https://github.com/Shell-OSS/cando/tree/37e456086737d77b2d055d5ea71cb8494454885f). Obtain its data following the [dataset instructions](https://github.com/Shell-OSS/cando/tree/37e456086737d77b2d055d5ea71cb8494454885f/data). Use a fresh output path for each invocation. From the directory containing this file, run the following commands.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
git clone https://github.com/Shell-OSS/cando.git cando
git -C cando checkout --detach 37e456086737d77b2d055d5ea71cb8494454885f
PYTHONHASHSEED=1 .venv/bin/python run.py --repo cando --split val --score --workers 2 --out val-results
```

For a short check, add `--sample 3` and choose a new output path. The command validates upstream file checksums before loading the evaluator. It writes predictions before reading any validation references. The `--score` option is available for validation only. A scorer exception contributes zero and is logged.

The original public validation run on macOS arm64 used all 100 layouts. Its mean AGG was 0.72470, CS was 0.96994 and RE was 0.47936. AGG is averaged after rounding each layout score to three decimal places. The predicted JSONL file had SHA-256 `eff474c22b3f9968ab1884e7687871fd879aec61ef69efcc304da4c5d9b0eea8`. Geometry, floating-point behavior and route search may vary by system. These numbers describe the validation split only.

To generate a test packet for evaluation on the competition server, use the following command under the dataset terms.

```sh
PYTHONHASHSEED=1 .venv/bin/python run.py --repo cando --split test --workers 2 --out test-results
```

This creates a private `submission.zip` containing one `predictions.jsonl`. Use the starting kit from the competition Files tab to check the packet. Uploading is a separate step. The reference scores for the hidden test set require the competition server. Keep generated results and benchmark data outside a public code repository.

## Attribution

The geometry search and selection logic are in `layout.py` and `engine.py`. The evaluator is imported from the upstream project. See Masouris, Jing, Chandler and Jamali-Rad, [CANDO](https://arxiv.org/abs/2610.10044), and the [official repository](https://github.com/Shell-OSS/cando). This source package contains no CANDO source, benchmark inputs, annotations or predictions.

## Score evidence

The [Codabench Test results](https://www.codabench.org/competitions/18592/#/results-tab) list submission 1169501 (guo2026, displayed as guo) at AGG 0.744, ahead of CANDO at 0.624 in a two-entry snapshot. The [fact sheet](receipts/alps-public-leaderboard-20763.json) reports no training or fine-tuning. This repository separately discloses AI-assisted development.

The [validation comparison](validation_pairs.tsv) pairs each first ranked proposal with its final selection in input order. Eighty layouts stayed identical, 20 changed, 17 scores rose and three changed layouts tied. The procedure combined route checks with additional proposals after failure, so the comparison does not isolate a single cause. The hidden-test score is a separate measure.
