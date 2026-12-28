# Shape Packing 的 217 份几何构造

[题目目录](https://targed.github.io/shape-packing/)中的扩展实例采用站内既有尺度作参照。程序读取题号确定拼块数和形状，先构造布局，再与存档坐标对照。原先的布局不参与构造。

- [逐题成绩与公开接口](records.tsv)、[提交坐标](inputs/)、[回执摘录](receipts.json)、[面积下界](area.tsv)
- [L 形整格覆盖](method/tiles.py)用位掩码和回溯构造 53 个实例。[三角形构造](method/triangle_pack.py)处理长方形、L 形和正方形容器，分别对应 59、56 和 49 个实例。
- [原有布局](prior_94_L_in_L.json)仅用于图示比较，原来源字段标注为 omp、deepseek-v4.1-flash 与 packer_rs。其余原纪录的来源见逐题表。

在仓库根目录执行以下命令可重建[代表题](https://targed.github.io/shape-packing/problem?id=94_L_in_L)。去掉题号即可处理全部 217 题。

```sh
python3 -B code/shape_packing/method/reproduce.py 94_L_in_L
```

核验要求上游 60 位十进制检查和有理数检查均通过。面积下界只能给出容器尺度的必要条件，不能证明构造达到最优。统计中的 217 条是获站内新纪录标记的实例数。
