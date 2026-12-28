# Reproduction guide

Run commands at the repository root unless otherwise stated. No submission credentials are required. Preserve file bytes when extracting the archive. Windows users can disable Git line-ending conversion for the clone or download a source archive.

## Offline checks

```sh
python3 -B verify_all.py
python3 -B verify_all.py --all-shapes
```

Python 3.9 or later suffices. The default checks the manifest, compiles Python sources in memory, computes rankings against archived OpenML scores, re-evaluates the three point sets, checks all 217 packing receipts, regenerates the eight layouts with explicit multi-agent comparisons and reconciles the Codabench results. The extended mode regenerates and geometrically checks all 217 layouts. Both geometry engines must return true. Neither command trains models, downloads files or submits results.

## OpenML

[Records](code/openml/records.tsv) link to official tasks, runs and predictions. The 3,725 [earlier results](code/openml/prior_scores.tsv) preserve API precision. Rank is one plus the number of strictly better graded runs for that task, maximizing predictive accuracy or minimizing mean absolute error. Ties are reported separately. Run counts include our entry, and multiple runs can belong to one account. For a fresh public ranking use Python and curl.

```sh
python3 -B code/openml/check_public.py
```

The training replay uses Python 3.11 (tested on 3.11.15, macOS arm64). It requests public files from OpenML, checks prediction SHA-256 values in [the original replay log](code/openml/controls/retraining.tsv), confirms the splits and fits the model with the official SDK. The original log predates the packaging changes to the download code. The estimators are unchanged. Run the first example for the main case or use the full set.

```sh
python3.11 -m venv .venv-om
.venv-om/bin/python -m pip install -r code/openml/method/requirements.txt
.venv-om/bin/python -B code/openml/method/retrain.py 3672
.venv-om/bin/python -B code/openml/method/retrain.py --all
.venv-om/bin/python -B code/openml/method/arm_controls.py
```

The comparison keys are repeat, fold and row identifier. Each class label and probability argmax must match, and maximum absolute numerical deviation must be below 0.000001. Set GUO_OPENML_CACHE to choose an SDK cache outside the repository. The control script checks the official binary data, original splits and comparator run 520653, then repeats the training-label and input-order perturbations with seed 20261227. [Other diagnostics](code/openml/controls/) include the five re-splits, 4377 comparisons, duplicate-row filtering and assignment holdout. These additional summaries are archived analyses.

## MinMax Arena

```sh
python3 -B code/minmax/verify.py
python3 -B code/minmax/reproduce.py
```

The first command evaluates both point sets using fractions. The second rebuilds the C++17 solver with clang++ on Apple Silicon and checks each stage digest and the refined coordinates. Floating-point search paths may change with compiler or CPU. The exact comparison of saved nine-decimal coordinates is portable. The three choices of dimension and point count belong to the same problem.

## Shape Packing

```sh
python3 -B code/shape_packing/method/reproduce.py 94_L_in_L
python3 -B code/shape_packing/method/reproduce.py
```

The first command reconstructs a representative layout. Omitting the instance name processes every archived submission. The code checks regenerated coordinates against [the saved inputs](code/shape_packing/inputs/) and runs [the unmodified upstream verifier](third_party/shape-packing-verifier/verify_exact.py). Its command-line exit code alone is insufficient to confirm both engines. Our wrapper checks both result fields explicitly.

## ALPS-Bench

[Solver and dependency instructions](code/alps_bench/README.md) pin the upstream CANDO revision. Acquire the benchmark from the upstream project under its terms. Validation runs use public references only after writing the predictions. [The archived paired scores](code/alps_bench/validation_pairs.tsv) contrast the first ranked proposal and the final route-screened selection on 100 public validation layouts. They support a post hoc descriptive comparison only. The official Test scores come from [Codabench](https://www.codabench.org/api/leaderboards/20763/?format=json). Hidden references cannot be scored by this repository. No benchmark inputs, layouts from ALPS or submission packets are bundled.
