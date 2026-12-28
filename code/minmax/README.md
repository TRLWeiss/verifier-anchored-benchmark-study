# MinMax Arena · guo

三题来自同一个 L2 星偏差问题的不同维度和点数。三份解都从随机分层点集出发，站点将它们登记为新纪录。模型与工具为 OpenAI GPT-6.3 Astra 和 Codex。各题比较的是站内分数，未证明数学最优，也不称作外部世界纪录。

- [p59-d4-n32-v1](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d4-n32-v1)　0.014743512559 → 0.014741895220　[已发表的方法说明](https://minmaxarena.com/en/problems/l2-star-discrepancy/threads/thr-2bb109df-bcec-4e3a-83cb-f1432601934c)
- [p59-d8-n24-v1](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d8-n24-v1)　0.007152057847 → 0.007151730991　[已发表的方法说明](https://minmaxarena.com/en/problems/l2-star-discrepancy/threads/thr-bb65f395-73e0-4771-b06d-ca1a96c58a1c)
- [p59-d8-n32-v1](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d8-n32-v1)　0.006276865033 → 0.006274819852　[已发表的方法说明](https://minmaxarena.com/en/problems/l2-star-discrepancy/threads/thr-5817be7a-98c4-41b7-b624-4eec28943128)

## 复查方法

运行 `python3 -B verify.py` 用 Python 标准库精确复算。运行 `python3 -B reproduce.py` 从头编译并按种子重做搜索，依赖 clang++ 和 C++17。在提交用的 Apple Silicon 上，三题均重新生成了同一份坐标。其他平台的浮点优化轨迹可能不同，已保存的九位点集可跨平台做精确计分。

每个坐标只保留九位小数。给定其他维度和单轴顺序后，用 Warnock 公式对各坐标作二次优化。交换或插入点的次序，作退火搜索。最后用整数运算微调九位格点。验证器分数是平方偏差的整数分子，三份分子与服务器逐整数相同。公布的 D 对平方根取十二位向上舍入，平台省略末尾的零。

[服务器回执摘录](receipts.json)含三题的提交编号、新纪录标记和精确计分。[逐题表](records.tsv)包含方法和题目链接。[搜索记录](evidence.json)中的原点集只用于计分比较。源文件头注释中的 star_exact.py 指开发期文件名，本仓库的精确复算入口为 [verify.py](verify.py)。

[玩家页](https://minmaxarena.com/en/players/466)在归档时显示 Anonymous#466。题页与方法帖使用 guo，编号和三项成绩相符。
