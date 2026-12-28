# Verifier-Anchored AI-Assisted Algorithm Discovery Across Public Benchmarks

**Yuguo Luo** and **Yang Shen** (Tsinghua University)

[English research summary](manuscript/ENGLISH.md) · [中文手稿](manuscript/MANUSCRIPT.md) · [PDF with English abstract](manuscript/受验证器锚定的跨任务AI辅助算法实证研究.pdf) · [Reproduce the results](REPRODUCIBILITY.md)

How much better is a first-place result? On two digit recognition tasks, our models each classified one more example correctly than the previous best public run. On a [simulated robotic arm task](https://www.openml.org/t/3672), the gain was 321 out of 8,192 examples. Accuracy rose from **89.33% to 93.25%**.

We examine which improvements readers can verify across **OpenML, MinMax Arena, Shape Packing and ALPS-Bench**. The repository includes algorithms, links to public predictions, exact point sets, packing coordinates and scoring records. The [English summary](manuscript/ENGLISH.md) explains how the ranks were calculated, which results can be reproduced and where hidden test data limit verification. We checked the records on 28 December 2026.

# 受验证器锚定的跨任务人工智能辅助算法实证研究

**罗雨果（Yuguo Luo）　沈阳（Yang Shen，清华大学）**

[研究手稿 PDF](manuscript/受验证器锚定的跨任务AI辅助算法实证研究.pdf) · [可编辑 Word 稿](manuscript/受验证器锚定的跨任务AI辅助算法实证研究.docx) · [在线阅读全文](manuscript/MANUSCRIPT.md) · [核查记录](audit.md)

当程序给出更好的分数时，第三方能否从公开记录、预测或提交坐标重建这项改进？我们把候选方案的生成与核验分开，在四个平台上逐一检验。手稿引用的[固定代码版本](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/tree/c3073b7709de263ca06e883cd4a9a9c3cddacd41)保留了实验程序、原始回执和复核用数据。

## 主要结果

| 平台与公开记录 | 比较结果 | 复核材料 |
|---|---|---|
| [OpenML 3672](https://www.openml.org/t/3672) · [运行 10596291](https://www.openml.org/r/10596291) | 选定的 16 项任务按指定指标排序均无并列地排第一。机械臂二分类准确率由 89.33% 提至 93.25%，8,192 条样本中净多判对 321 条。 | [16 项评分](code/openml/scores_20261228.tsv) · [3,725 条原有记录](code/openml/prior_scores.tsv) · [负对照](code/openml/method/arm_controls.py) |
| [MinMax Arena P59](https://minmaxarena.com/en/problems/l2-star-discrepancy) | 三个点集实例刷新站内纪录。八维 32 点的 L₂ 星偏差由 0.006276865033 降至 0.006274819852。 | [点集与随机种子](code/minmax/) · [服务器回执](code/minmax/receipts.json) |
| [Shape Packing 94_L_in_L](https://targed.github.io/shape-packing/problem?id=94_L_in_L) | 217 道单题获新纪录标记。其中 167 道原解为 grid.py 基线，8 道原解注明使用了多智能体搜索。94 个 L 形拼块所需容器的线性尺度缩小 9.47%。 | [逐题表](code/shape_packing/records.tsv) · [全部坐标](code/shape_packing/inputs/) · [回执](code/shape_packing/receipts.json) |
| [ALPS-Bench 测试榜](https://www.codabench.org/competitions/18592/#/results-tab) · [计分接口](https://www.codabench.org/api/leaderboards/20763/?format=json) | 编号 1169501 的 AGG 为 0.744，CANDO 为 0.624，公开测试榜共两条记录。 | [求解程序](code/alps_bench/) · [榜单存档](code/alps_bench/receipts/) · [验证集配对分数](code/alps_bench/validation_pairs.tsv) |

以上为 2026 年 12 月 27 日（UTC+8）整理的公开记录。OpenML 在 12 月 28 日按平台返回的分数重新排序。7 项任务有 235–979 条已评分运行，另外 9 项只有 2–6 条，均含本次提交。3672 和 4377 复用同一组样本。各平台的统计单位不同，不能相加计算比赛数。案例经过筛选，不能用来估计任意任务的成功率。

## 独立复核

在仓库根目录运行以下命令。快速检查只使用 Python 3.9 以上版本的标准库，无需账号或网络。

```sh
python3 -B verify_all.py
python3 -B verify_all.py --all-shapes
```

第一条命令复算存档排名、比较 MinMax 精确分数和服务端整数、核对 217 份拼装回执并重新生成 8 份代表解，同时检查 ALPS 的公开数据。第二条把几何重算扩大到全部 217 题。OpenML 重新训练和 MinMax 从随机初值重搜有单独入口。

[复现指南](REPRODUCIBILITY.md) · [署名与账号](AUTHORS.md) · [AI 参与](AI_DISCLOSURE.md) · [第三方材料](THIRD_PARTY_NOTICES.md)
