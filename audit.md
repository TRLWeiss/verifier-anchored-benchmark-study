# 研究手稿核查记录

核查日为 2026 年 12 月 28 日（UTC+8）。[手稿](manuscript/MANUSCRIPT.md)引用[固定代码及证据版本 c3073b7](https://github.com/TRLWeiss/verifier-anchored-benchmark-study/tree/c3073b7709de263ca06e883cd4a9a9c3cddacd41)。我们从公开地址下载该版本的完整压缩包，在新目录运行 `python3 -B verify_all.py --all-shapes`。295 个文件的摘要与清单相符，四组离线核验全部通过。当前目录另含成稿、绘图程序和后续复查材料，见[本版校验清单](SHA256SUMS)。

## 1. 可以复核的结果

| 对象 | 本次实际核查 | 结论的范围 |
|---|---|---|
| [OpenML](code/openml/scores_20261228.tsv) | 读取每项任务服务器返回的指定指标，按准确率降序或平均绝对误差升序比较。16 项均排名第一，无并列。另用[此前的 3,725 条评分](code/openml/prior_scores.tsv)离线确认。 | 排名由作者按公开评分计算。分母为已评分的运行数。同一人可上传多次，任务之间也会复用数据。 |
| [MinMax Arena P59](code/minmax/records.tsv) | 三个公开题页均与存档相符。用有理数重算新旧点集，平方偏差的整数分子与[回执](code/minmax/receipts.json)一致。再次编译 C++17 程序并按种子搜索，三个点集均复现。 | 同一问题下的三个站内实例纪录。精确比较能确定两份解的优劣，不能证明全局最优。 |
| [Shape Packing](code/shape_packing/records.tsv) | 逐题比对公开记录、提交文件和[回执](code/shape_packing/receipts.json)，217 题均相符。由题号重新生成所有坐标，分别检查上游验证器的 60 位十进制和有理数判定，217 题均通过。 | 统计单位为单题。拼块数量和原解来源不同，不能把组间差异归因于某一种搜索策略。 |
| [ALPS-Bench 测试榜](https://www.codabench.org/api/leaderboards/20763/?format=json) | 核对[公开榜单快照](code/alps_bench/receipts/alps-public-leaderboard-20763.json)和在线接口。提交 1169501 的 AGG 为 0.744，提交 1046763 为 0.624。两条公开记录中前者排名第一。 | 平台负责隐藏测试集计分。本仓库可复核榜单与差值，无法独立重算隐藏参考布局的逐例成绩。 |

四个平台的记录分别计数。案例是在查阅公开结果后选取的，无法估计对随机新任务的成功率。没有控制计算资源的无 AI 对照，无法确定 AI 单独产生的效果。账号对应关系及 AI 参与范围见[署名说明](AUTHORS.md)与[工具使用说明](AI_DISCLOSURE.md)。

## 2. 复算细节

### 预测与扰动对照

在 macOS arm64 上使用 Python 3.11.15 和[固定依赖](code/openml/method/requirements.txt)。[重新训练程序](code/openml/method/retrain.py)首先校验公开预测文件的 SHA-256，逐折核对训练与测试行号，禁止上传，再按官方划分拟合。按重复轮次、折号、行号匹配后，[本次复训的 244,642 条预测](code/openml/controls/replay_20261228.tsv)中，真值及分类标签差异数为 0，最大数值绝对偏差为 0。该数字包含重复交叉验证产生的多次测试预测。

- [任务 3672](https://www.openml.org/t/3672)与[原最佳运行 520653](https://www.openml.org/r/520653)逐行比较，纠正 535 条、新增错误 214 条。十折各净增加 16、32、25、24、31、49、50、26、45、23 条正确预测，合计 321 条。与[预先保存的模型摘要](code/openml/controls/design.json)比对，代码 SHA-256 一致。
- [对照程序](code/openml/method/arm_controls.py)重做两项扰动，打乱训练标签后准确率为 51.4038%，重排关节后为 80.2734%。26 个参数的解析梯度与中心差分的最大绝对偏差约为 3.56 × 10⁻¹⁰。其他[分组留出](code/openml/controls/stress-eye.json)和[重复行剔除](code/openml/controls/repeated-control.json)结果来自先前分析的存档。
- [任务 3711](https://www.openml.org/t/3711) 的多层感知机在矩阵乘法时触发了除零、溢出和无效值警告。[专项复查](code/openml/method/audit_3711.py)重新训练并逐次捕获警告。共观察 1,454,949 次矩阵乘法，对触发警告的 1,274,175 次用 `numpy.einsum` 关闭路径优化后复算。输入与两种输出均为有限数，最大绝对差约 4.26 × 10⁻¹⁴。训练始终使用原始矩阵乘法的输出，16,599 条预测仍与公开文件一致。[诊断输出](code/openml/controls/audit_3711.txt)记录了本机观察值。警告的底层原因尚未确定。

### 几何与布局

- [217 题逐题计算表](code/shape_packing/area.tsv)中的尺度降幅中位数为 10.00%。原解来自 grid.py 的 167 题为 11.72%，原解明确标注多智能体搜索的 8 题为 2.89%。另有 18 题为网格或重复铺法、24 题未注明方法。7 份布局距相应面积下界不足 1%。
- ALPS-Bench 的测试提交包经官方格式校验，含 100 个布局、1,748 个矩形。校验只检查格式与完整性。测试包及受限的基准输入未随仓库分发。
- [公开验证集的 100 对存档分数](code/alps_bench/validation_pairs.tsv)复算得到平均 AGG 从 0.65055 增至 0.72470，17 例提高、83 例相同。80 例直接沿用同一布局的分数。比较属于事后分析，未把路线筛选与增加采样次数的影响分开。本次复核使用已保存的配对分数。

## 3. 引文、链接与文档

1. 机械臂任务的原始背景见 [DELVE 数据说明](https://www.cs.utoronto.ca/~delve/data/kin/desc.html)。Denavit 与 Hartenberg 的矩阵表示论文通过 [Crossref 记录](https://api.crossref.org/works/10.1115/1.4011045)核对作者、题名、期卷及页码。论文为运动学表示提供依据，分数来自 OpenML。
2. OpenML 论文的作者、卷期和页码与 [Crossref](https://api.crossref.org/works/10.1145/2641190.2641198)相符。书目年份采用 [SIGKDD 第 15 卷第 2 期](https://www.kdd.org/explorations/view/december-2013-volume-15-issue-2)标注的 2013 年 12 月，Crossref 另列 2014 年 6 月的发布日期。[平台文档](https://docs.openml.org/concepts/runs/)说明服务器计分流程。
3. CANDO 的作者、题名和预印本号与 [arXiv 原页](https://arxiv.org/abs/2610.10044)相符。计分实现见[固定版本的公开代码](https://github.com/Shell-OSS/cando/blob/37e456086737d77b2d055d5ea71cb8494454885f/src/cando/evaluation/scorer.py)。测试榜分数另由 Codabench 提供。
4. Word 和 PDF 都有 5 页，逐页渲染一致。两者有相同的 86 个不同链接目标。固定版本内的 26 个文件或目录经 Git 对象树核对，58 个网络地址返回 HTTP 200。另两个 DOI 均跳转到相应出版商页面，页面对自动访问返回 HTTP 403，元数据核对如上。

[复现指南](REPRODUCIBILITY.md)区分离线核验、在线取数、重新训练、从种子搜索及文档生成。公开榜单可能在核查日期后发生变化。

## 4. 英文说明核对

2026 年 12 月 28 日补充了[英文研究说明](manuscript/ENGLISH.md)。英文题名、作者顺序和统计口径与原手稿相同。英文说明沿用原始核查日期，所有排名均指当次记录。新说明没有改变实验代码、数据、中文手稿、Word 或 PDF。

- 机械臂任务的两组正确预测数分别为 7,318 和 7,639，分母同为 8,192。差值与逐例统计的 535 减 214 相同。两项数字识别结果分别按各自的测试样本总数核对。
- 对照逐项记录核对 16 个 OpenML 任务、三个点集、217 个布局及 ALPS-Bench 的两条公开测试成绩。英文说明将测试榜与 100 对公开验证分数分开。
- 英文说明沿用原手稿的外部来源。文中链接分别指向公开任务、提交记录、原图、复现程序和评分依据。英文说明采用原图，并在图下解释两种布局及虚线边界。

The [English research summary](manuscript/ENGLISH.md) uses the same evidence snapshot and author order as the Chinese manuscript. The manuscript, experimental code and benchmark data are unchanged. The [reproduction guide](REPRODUCIBILITY.md) explains which checks require network access.
