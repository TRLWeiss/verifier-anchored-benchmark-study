# 受验证器锚定的跨任务人工智能辅助算法实证研究

*Verifier-Anchored AI-Assisted Algorithm Discovery Across Public Benchmarks*

罗雨果（Yuguo Luo）　　沈阳（Yang Shen，清华大学）

[github.com/TRLWeiss/verifier-anchored-benchmark-study](https://github.com/TRLWeiss/verifier-anchored-benchmark-study)　[固定版本 c3073b7](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/tree/c3073b7709de263ca06e883cd4a9a9c3cddacd41)

**摘要**　当 AI 辅助生成的算法超过公开记录时，哪些改进可以由第三方复算？我们选取四个平台的案例，分别核对预测、点集、拼装坐标和隐藏测试评分。OpenML 的 16 项选定任务按公开主指标排序均居首位。机械臂二分类的准确率从 89.33% 提高到 93.25%，打乱关节顺序后降至 80.27%。MinMax Arena 的三个点集刷新站内纪录，Shape Packing 的 217 份布局改善了已知上界。ALPS-Bench 测试榜有两条公开记录，本文方案的综合得分为 0.744，基线为 0.624。不同任务允许复核的内容不同，名次本身无法说明改进幅度或原因。

**Abstract**　We examine what independent readers can verify about AI-assisted algorithms across four selected benchmarks. Our runs ranked first without ties on 16 OpenML tasks by their published metrics. On a simulated arm, accuracy rose from 89.33% to 93.25% and fell to 80.27% after reordering the inputs. Exact checks confirmed three site records on MinMax Arena, and geometric checks validated 217 improved bounds on Shape Packing. The ALPS-Bench test board listed two entries, scoring 0.744 and 0.624. The cases illustrate how access to predictions, coordinates or aggregate scores changes the scope of replication.

## 1　研究设计与案例选择

我们先查阅已有分数，再选择任务、设计候选和调整参数。本文收录已提交且超过原有记录的案例，因此不能用入选比例估算 AI 的普遍成功率。各平台沿用自己的数据划分、可行性约束和计分规则。我们把生成程序与核验步骤分开保存，逐项比较同一规则下的新旧结果。

![图 1](figures/fig1_shape94.png)

*图 1　[94 个 L 形拼块](https://targed.github.io/shape-packing/problem?id=94_L_in_L)的两种布局。两图比例相同，右图虚线标出原容器边界。拼块大小不变，容器线性尺度 s 缩小 9.47%。原解的来源与坐标见[提交前记录](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/prior_94_L_in_L.json)。*

资料范围　2026 年 12 月 27 日整理，12 月 28 日复查。各项按任务、实例或榜单分别统计。蓝色下划线可直接打开平台记录、方法或复核数据。

## 2　机械臂运动学与 OpenML 的 16 项比较

[DELVE 的 kin8nm](https://www.cs.utoronto.ca/~delve/data/kin/desc.html) 模拟八连杆机械臂。OpenML 任务 3672 将末端到目标的距离转为二分类标签。我们按关节顺序建立 [Denavit–Hartenberg 变换](https://doi.org/10.1115/1.4011045)，用各训练折的角度和标签拟合 8 个连杆长度、8 个偏移、7 个扭转角、2 个目标坐标和 1 个阈值。每折从 18 个随机初值出发，按训练损失选择起点，再用 L-BFGS-B 优化。

与[原最佳运行 520653](https://www.openml.org/r/520653)逐条对照，模型纠正 535 条，新增错误 214 条，净多判对 321 条，十折均有提高。保持模型结构不变，分别置换训练标签、打乱关节顺序后重新拟合，准确率降至 51.40% 和 80.27%。这说明模型对关节顺序敏感。两次扰动无法排除根据公开结果选择模型的影响。

![图 2](figures/fig2_kin8nm.png)

*图 2　左图为十个测试折各自净增加的正确预测数。右图比较原始模型、原最佳运行及两项对照。两项对照均保留真实测试标签。[复算程序](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/openml/method/arm_controls.py)*

**表 1　按任务指定指标比较的公开运行，任务号与运行号均可点击**

| 任务号 | 数据集 | 运行号 | 指标 | 原最佳 | 本次 | 原账号数 | 名次 / 记录 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| [3672](https://www.openml.org/t/3672) | kin8nm | [10596291](https://www.openml.org/r/10596291) | 准确率 | 89.33% | 93.25% | 8 | 1 / 560 |
| [4377](https://www.openml.org/t/4377) | kin8nm | [10596293](https://www.openml.org/r/10596293) | 准确率 | 88.95% | 93.04% | 2 | 1 / 235 |
| [3711](https://www.openml.org/t/3711) | elevators | [10596292](https://www.openml.org/r/10596292) | 准确率 | 90.46% | 90.76% | 10 | 1 / 979 |
| [3708](https://www.openml.org/t/3708) | house_8L | [10596294](https://www.openml.org/r/10596294) | 准确率 | 89.25% | 89.40% | 8 | 1 / 383 |
| [3588](https://www.openml.org/t/3588) | pol | [10596295](https://www.openml.org/r/10596295) | 准确率 | 98.89% | 98.97% | 9 | 1 / 419 |
| [3843](https://www.openml.org/t/3843) | optdigits | [10596296](https://www.openml.org/r/10596296) | 准确率 | 99.72% | 99.73% | 8 | 1 / 558 |
| [3858](https://www.openml.org/t/3858) | mfeat-zernike | [10596297](https://www.openml.org/r/10596297) | 准确率 | 99.60% | 99.65% | 8 | 1 / 580 |
| [361111](https://www.openml.org/t/361111) | eye_movements | [10596298](https://www.openml.org/r/10596298) | 准确率 | 55.56% | 65.65% | 1 | 1 / 2 |
| [361110](https://www.openml.org/t/361110) | electricity | [10596299](https://www.openml.org/r/10596299) | 准确率 | 73.23% | 89.22% | 1 | 1 / 2 |
| [361114](https://www.openml.org/t/361114) | rl | [10596300](https://www.openml.org/r/10596300) | 准确率 | 60.02% | 80.56% | 1 | 1 / 2 |
| [2313](https://www.openml.org/t/2313) | puma8NH | [10596301](https://www.openml.org/r/10596301) | MAE | 2.8499 | 2.5039 | 1 | 1 / 3 |
| [2288](https://www.openml.org/t/2288) | cpu_act | [10596302](https://www.openml.org/r/10596302) | MAE | 3.6288 | 1.6213 | 1 | 1 / 3 |
| [2292](https://www.openml.org/t/2292) | pol | [10596303](https://www.openml.org/r/10596303) | MAE | 9.0729 | 1.6942 | 1 | 1 / 3 |
| [2311](https://www.openml.org/t/2311) | stock | [10596304](https://www.openml.org/r/10596304) | MAE | 0.4751 | 0.4563 | 2 | 1 / 6 |
| [4872](https://www.openml.org/t/4872) | no2 | [10596305](https://www.openml.org/r/10596305) | MAE | 0.3998 | 0.3754 | 1 | 1 / 3 |
| [4999](https://www.openml.org/t/4999) | visualizing_soil | [10596306](https://www.openml.org/r/10596306) | MAE | 2.3286 | 0.0099 | 1 | 1 / 3 |

排名由作者按 [OpenML 服务器评分](https://docs.openml.org/concepts/runs/)计算，准确率越高越好，平均绝对误差（MAE）越低越好。每项均无并列。分母包含本次提交，原账号数只统计此前的上传者。[3,725 条原有分数](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/openml/prior_scores.tsv)及[复查表](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/openml/scores_20261228.tsv)可供核对。

任务 4377 在相同的 8,192 个样本上重复十次十折，第一轮与 3672 的划分相同。任务 3843 和 3858 均只比原最佳多判对 1 条。任务 4999 预测测线编号，空间位置已提供较强提示。

## 3　高维点集的改进有多大

在单位超立方体中放置 n 个点，取一个角在原点的长方体。若长方体内的点占全部点的比例接近其体积，点集在这个尺度上就较均匀。[MinMax Arena 的 P59](https://minmaxarena.com/en/problems/l2-star-discrepancy) 对所有这样的长方体求误差平方的积分，再取平方根，得到 L₂ 星偏差。偏差越小，点集在这一指标下越均匀。

### 3.1　从随机分层点集到九位小数坐标

给定维度 d 和点集 P，记第 i 个点的第 k 个坐标为 xᵢₖ。我们采用[平台公布的 Warnock 闭式公式](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d8-n32-v1)计算平方偏差。下式中 i、j 遍历所有点，k 遍历全部维度。

$$D^2 = 3^{-d} - \frac{2^{1-d}}{n} \sum_i \prod_k (1-x_{ik}^2) + \frac{1}{n^2} \sum_{i,j} \prod_k [1-\max(x_{ik},x_{jk})].$$

固定其余维度和当前轴上的点序后，每个坐标的目标项都是二次函数。程序利用这一性质更新坐标，以插入和交换改变点序，用模拟退火探索其他排列。最后把结果投到步长为 10⁻⁹ 的格点上，用整数运算微调。三组搜索都从随机分层点集开始，原纪录只用于计分比较。

![图 3](figures/fig3_points.png)

*图 3　三份提交点集的前两维投影。横轴、纵轴分别为第一、第二个坐标。图中可见近邻投影，站内分数按全部维度计算。数据取自[提交点集](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/tree/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/minmax/answers)。*

### 3.2　精确计分与站内纪录

**表 2　P59 三个实例的 L₂ 星偏差，按网站规则向上取至小数点后十二位**

| 实例 | 原保持者 | 原纪录 | 本次 | 相对降幅 | 复核 |
| --- | --- | ---: | ---: | ---: | ---: |
| [4 维 32 点](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d4-n32-v1) | Joost de Winter | 0.014743512559 | 0.014741895220 | 0.0110% | [方法与种子](https://minmaxarena.com/en/problems/l2-star-discrepancy/threads/thr-2bb109df-bcec-4e3a-83cb-f1432601934c) |
| [8 维 24 点](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d8-n24-v1) | joegun | 0.007152057847 | 0.007151730991 | 0.0046% | [方法与种子](https://minmaxarena.com/en/problems/l2-star-discrepancy/threads/thr-bb65f395-73e0-4771-b06d-ca1a96c58a1c) |
| [8 维 32 点](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d8-n32-v1) | Joost de Winter | 0.006276865033 | 0.006274819852 | 0.0326% | [方法与种子](https://minmaxarena.com/en/problems/l2-star-discrepancy/threads/thr-5817be7a-98c4-41b7-b624-4eec28943128) |

八维 32 点的相对降幅最大，约为 0.0326%。若仅保留四位小数，新旧成绩都显示为 0.0063。我们将两组坐标转换成分数，在同一分母下比较平方偏差的整数分子。三个实例的分子都比原纪录小，并与[服务器回执](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/minmax/receipts.json)逐位一致。

从种子重跑搜索还检验了解的来源。在原计算环境中，三个实例均复现了提交坐标。浮点优化轨迹可能随处理器和编译器变化。只要保留九位小数的点集，读者就能用[有理数程序](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/minmax/verify.py)独立比较两个解，无需重跑搜索。

记录范围　[玩家 466](https://minmaxarena.com/en/players/466)的题页署名为 guo，归档时个人页标题显示 Anonymous#466。三项均为站内纪录，结果未给出全局最优性证明。

## 4　拼块布局的改进幅度与原解来源

Shape Packing 要求拼块互不重叠且不越界。所选扩展题均无外部文献参照值。我们以提交前站内最小容器尺度 s 为基线，计算新布局使 s 降低的百分比。

### 4.1　从完整铺盖中取出 94 个拼块

图 1 的容器由 20 × 20 方格去掉一角的 10 × 10 方格而成，余下 300 格。每块占 3 格。[整格求解器](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/method/tiles.py)优先覆盖可选方案最少的空格，用回溯法铺满 100 块，再按位置保留 94 块。为避开舍入误差，导出时将容器尺度与中心坐标乘以 1 + 2 × 10⁻¹¹，拼块大小不变。

面积下界为 √94，约为 9.69536。新尺度 10.0000000002 比原纪录低 9.47%，仍比下界高 3.14%。[三角形构造程序](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/method/triangle_pack.py)结合矩形切分与斜边交错排列，适用于长方形、L 形和正方形容器。

### 4.2　按原布局的来源比较

![图 4](figures/fig4_reductions.png)

*图 4　每点代表一题，纵向错开以免遮挡。橙线为中位数，括号内为各来源题数。[逐题数据](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/records.tsv)*

217 题的尺度降幅中位数为 10.00%。原解来自 grid.py 的 167 题为 11.72%，原解标注多智能体搜索的 8 题为 2.89%。组间题型和拼块数不同，不能把差异完全归因于原求解器。

**表 3　原解注明使用多智能体搜索的 8 道题**

| 题目 | 原尺度 | 新尺度 | 尺度降幅 | 输入文件 |
| --- | ---: | ---: | ---: | ---: |
| [94_L_in_L](https://targed.github.io/shape-packing/problem?id=94_L_in_L) | 11.045640 | 10.000000 | 9.47% | [坐标](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/inputs/94_L_in_L.json) |
| [90_L_in_L](https://targed.github.io/shape-packing/problem?id=90_L_in_L) | 10.789706 | 10.000000 | 7.32% | [坐标](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/inputs/90_L_in_L.json) |
| [81_TAN_in_DOMINO](https://targed.github.io/shape-packing/problem?id=81_TAN_in_DOMINO) | 4.879492 | 4.596194 | 5.81% | [坐标](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/inputs/81_TAN_in_DOMINO.json) |
| [97_TAN_in_L](https://targed.github.io/shape-packing/problem?id=97_TAN_in_L) | 4.320024 | 4.121320 | 4.60% | [坐标](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/inputs/97_TAN_in_L.json) |
| [84_TAN_in_L](https://targed.github.io/shape-packing/problem?id=84_TAN_in_L) | 3.935849 | 3.889087 | 1.19% | [坐标](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/inputs/84_TAN_in_L.json) |
| [96_TAN_in_DOMINO](https://targed.github.io/shape-packing/problem?id=96_TAN_in_DOMINO) | 4.991679 | 4.949747 | 0.84% | [坐标](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/inputs/96_TAN_in_DOMINO.json) |
| [95_TAN_in_DOMINO](https://targed.github.io/shape-packing/problem?id=95_TAN_in_DOMINO) | 4.978188 | 4.949747 | 0.57% | [坐标](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/inputs/95_TAN_in_DOMINO.json) |
| [60_TAN_in_L](https://targed.github.io/shape-packing/problem?id=60_TAN_in_L) | 3.419223 | 3.414214 | 0.15% | [坐标](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/inputs/60_TAN_in_L.json) |

符号　L 为 L 形，TAN 为等腰直角三角形，DOMINO 为长宽比 2 比 1 的长方形。原解的来源标注为 omp、deepseek-v4.1-flash 和 packer_rs。降幅按未舍入值计算。

核验　全部 217 份坐标均可由题号重建，并通过[上游验证器](https://github.com/targed/shape-packing/blob/847b447baa63a442d9d24d5b909d70f9d343f47d/scripts/verify_exact.py)的 60 位十进制和有理数检查。共有 7 个解距[面积下界](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/shape_packing/area.tsv)不足 1%。

## 5　设施布局中的路线筛选与隐藏测试

ALPS-Bench 给出场地边界、出入口和设施尺寸。[布局程序](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/alps_bench/engine.py)按功能分组放置矩形并预留通道。每轮先按组合、邻近和朝向评分筛选，再检查几何约束和车辆通行。若首轮失败，后两轮增加候选数。程序开发时参考了公开样例，未在该数据集上训练或微调模型。

在 100 个公开验证布局中，我们事后比较首次排在前面的方案与最终提交规则选出的方案。80 个布局未变，沿用原评分。重新评分的 20 个布局中，17 个提高，3 个持平。平均综合得分从 0.65055 提至 0.72470。路线检查和失败后追加采样同时发生，无法分离两者各自的贡献。

![图 5](figures/fig5_alps.png)

*图 5　左图为 [Codabench 测试榜](https://www.codabench.org/competitions/18592/#/results-tab)的综合得分（AGG）、约束满足度（CS）与路线效率（RE）。右图为[公开验证集](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/alps_bench/validation_pairs.tsv)上得分提高的 17 例，其余 83 例得分持平。两组图来自不同的数据划分。*

提交前，官方校验程序确认 100 个测试布局的编号齐全，共 1,748 个矩形。隐藏测试由平台计分。[公开接口](https://www.codabench.org/api/leaderboards/20763/?format=json)显示，本次提交 1169501 的 AGG 为 0.744，CANDO 的 1046763 为 0.624。两者相差 0.120，本文方案在两条公开记录中排名第一。公开材料可核对榜单，无法重算隐藏参考布局上的逐例得分。

## 6　可复核的结论与局限

同样是排名第一，机械臂模型比原最佳多判对 321 条，两个数字识别任务各多判对 1 条。点集问题的三次改进都小于 0.04%，需要保留高精度计分。即便坐标能够完全复现，纪录的解释仍取决于比较对象。

数据划分也会改变结论。OpenML 任务 361111 在官方划分下准确率为 65.65%，按阅读任务分组留出后为 56.68%。另有四项任务存在训练折与测试折特征完全相同的样本，双方同时剔除后，本次结果仍优于原最佳运行。研究没有设置无 AI 辅助的等资源对照，无法据此估计 AI 单独带来的增益。

### 研究材料与参考来源

本研究使用 AI 辅助选题、算法设计、编程、搜索、核验与写作。详见[参与说明](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/AI_DISCLOSURE.md)、[署名与账号](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/AUTHORS.md)、[重复样本检验](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/openml/controls/repeated-control.json)和[分组留出](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/blob/c3073b7709de263ca06e883cd4a9a9c3cddacd41/code/openml/controls/stress-eye.json)。下载[代码与证据](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/tree/c3073b7709de263ca06e883cd4a9a9c3cddacd41)后，可在根目录运行 python3 -B verify_all.py。

1. Denavit, J., & Hartenberg, R. S. (1955). [A kinematic notation for lower-pair mechanisms based on matrices](https://doi.org/10.1115/1.4011045). Journal of Applied Mechanics, 22(2), 215–221.

2. Vanschoren, J., van Rijn, J. N., Bischl, B., & Torgo, L. (2013). [OpenML: Networked science in machine learning](https://doi.org/10.1145/2641190.2641198). SIGKDD Explorations, 15(2), 49–60.

3. Masouris, A., Jing, Z., Chandler, B. S., & Jamali-Rad, H. (2026). [CANDO: Cooperative Agentic Network for Layout Design Optimization](https://arxiv.org/abs/2610.10044). arXiv:2610.10044. [Scoring code](https://github.com/Shell-OSS/cando/blob/37e456086737d77b2d055d5ea71cb8494454885f/src/cando/evaluation/scorer.py).
