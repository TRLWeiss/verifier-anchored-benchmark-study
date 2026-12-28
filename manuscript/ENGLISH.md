# Verifier-Anchored AI-Assisted Algorithm Discovery Across Public Benchmarks

**Yuguo Luo** and **Yang Shen** (Tsinghua University)

English research summary · Records checked on 28 December 2026

[Chinese manuscript with English abstract](受验证器锚定的跨任务AI辅助算法实证研究.pdf) · [Reproduction guide](../REPRODUCIBILITY.md) · [Code used in the paper](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/tree/c3073b7709de263ca06e883cd4a9a9c3cddacd41)

## How much better is a first-place result?

On two digit recognition tasks, our models improved on the previous best public runs by **one correct prediction each**. On a simulated robotic arm task, the gain was **321 correct predictions**. All three ranked first by the published scores. What would a reader need to verify each claim?

We studied this question across four public platforms. AI tools helped us select tasks, develop algorithms, write code and check results. We kept the candidate solutions separate from the procedures that evaluated them. Depending on the platform, a reader can compare predictions one by one, score a set of coordinates, verify a geometric construction or inspect an official leaderboard.

## A closer look at the 321 predictions

[OpenML task 3672](https://www.openml.org/t/3672) uses the joint angles of a [simulated eight-link arm](https://www.cs.utoronto.ca/~delve/data/kin/desc.html) to predict a binary label derived from the distance between the tip and a target. We fitted a 26-parameter kinematic model using only the training data in each fold. The model preserves the order in which the joints connect. The [implementation](../code/openml/method/learned_arm.py) uses the [Denavit–Hartenberg convention](https://doi.org/10.1115/1.4011045).

| Public run | Correct predictions out of 8,192 | Accuracy |
|---|---:|---:|
| [Previous best, 520653](https://www.openml.org/r/520653) | 7,318 | 89.33% |
| [Our run, 10596291](https://www.openml.org/r/10596291) | 7,639 | 93.25% |

The new model corrected **535** errors and introduced **214** new ones. The difference, **535 − 214 = 321**, is the net gain. The number of correct predictions increased in all ten test folds. Readers can use the [paired comparison](../code/openml/controls/report.json) or [rerun the calculation](../code/openml/method/arm_controls.py).

We then refitted the same model after changing one input to the training procedure at a time. Accuracy fell to 80.27% after shuffling the joint order and to 51.40% after permuting the training labels. Both checks used the original test labels. These results show how sensitive this model is to the structure of the task.

## What can readers verify on each platform?

| Platform | Observed result | Evidence available to readers |
|---|---|---|
| [OpenML](../code/openml/scores_20261228.tsv) | Our runs ranked first without ties on 16 selected tasks. We calculated ranks from the server scores for each task’s primary metric. | Compare [3,725 earlier scores](../code/openml/prior_scores.tsv) with our runs. [Retraining](../code/openml/controls/replay_20261228.tsv) reproduced all 244,642 prediction rows, counting repeated cross-validation folds. |
| [MinMax Arena](https://minmaxarena.com/en/problems/l2-star-discrepancy) | We set three site records for instances of one point distribution problem. The largest relative reduction in L₂ star discrepancy was 0.0326%. | [Score the saved point sets](../code/minmax/verify.py) using exact rational arithmetic. At four decimal places, the old and new scores for [32 points in eight dimensions](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d8-n32-v1) both round to 0.0063. |
| [Shape Packing](../code/shape_packing/records.tsv) | We improved the recorded container size for 217 individual instances. The median reduction in linear scale was 10.00%. | [Reconstruct the layouts](../code/shape_packing/method/reproduce.py) from instance names. Both the high-precision decimal and rational checks passed for every layout. This establishes feasibility, leaving optimality open. |
| [ALPS-Bench](https://www.codabench.org/competitions/18592/#/results-tab) | Our submission scored 0.744 and [CANDO](https://arxiv.org/abs/2610.10044) scored 0.624 on the aggregate metric. These were the two published test entries. | The [official leaderboard](https://www.codabench.org/api/leaderboards/20763/?format=json) supports the score comparison. Hidden references prevent independent scoring of individual test layouts. The [100 paired validation scores](../code/alps_bench/validation_pairs.tsv) come from a separate split. |

### An example that can be checked visually

![The same 94 L-shaped tiles in the previous layout on the left and our new layout on the right. The dashed line shows the original boundary.](figures/fig1_shape94.png)

In the [94-tile problem](https://targed.github.io/shape-packing/problem?id=94_L_in_L), the left panel shows the [previous public layout](../code/shape_packing/prior_94_L_in_L.json). On the right, we tiled a grid with 100 pieces and kept 94. The tiles have the same dimensions in both panels. The container’s linear scale fell by **9.47%**. The dashed line marks the earlier boundary. The [submitted coordinates](../code/shape_packing/inputs/94_L_in_L.json) let readers check every tile for overlap and containment.

## How to interpret the rankings

We inspected existing scores before choosing tasks and tuning candidates. The study describes selected improvements. It cannot estimate how often the approach would succeed on a randomly chosen task or isolate the causal effect of AI assistance.

Competition varied substantially. Seven OpenML tasks had 235 to 979 scored runs, while nine had only two to six. One account can contribute multiple runs. Tasks 3672 and 4377 share the same 8,192 examples. The two one-prediction gains came from [task 3843](https://www.openml.org/t/3843) and [task 3858](https://www.openml.org/t/3858). We report task ranks, individual optimization records and leaderboard entries separately.

## Reproduce the checks

Download the [repository](https://github.com/TRLWeiss/verifier-anchored-benchmark-study) and run the following commands from its root with Python 3.9 or later. Both use the standard library and work offline.

```sh
python3 -B verify_all.py
python3 -B verify_all.py --all-shapes
```

The first command checks the files, archived scores and receipts, and reconstructs eight representative layouts. The second reconstructs all 217. The [reproduction guide](../REPRODUCIBILITY.md) explains how to query current scores and repeat training, including the [numerical checks for task 3711](../code/openml/controls/audit_3711.txt).

[Full manuscript in Chinese](MANUSCRIPT.md) · [Verification record in Chinese](../audit.md) · [AI disclosure](../AI_DISCLOSURE.md) · [Authors and submission accounts](../AUTHORS.md)
