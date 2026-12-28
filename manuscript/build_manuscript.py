"""Write matching Markdown, editable DOCX and (with --pdf) LibreOffice PDF."""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import tempfile

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

MS = Path(__file__).resolve().parent
REPO = 'https://github.com/TRLWeiss/verifier-anchored-benchmark-study'
SHA = 'c3073b7709de263ca06e883cd4a9a9c3cddacd41'
PIN = REPO + '/tree/' + SHA
FILE = REPO + '/blob/' + SHA + '/'
STEM = '受验证器锚定的跨任务AI辅助算法实证研究'
TITLE = '受验证器锚定的跨任务人工智能辅助算法实证研究'
SUBTITLE = 'Verifier-Anchored AI-Assisted Algorithm Discovery Across Public Benchmarks'
INK, NAVY, BLUE, NOTE = '202D3D', '132F49', '075E7E', '42596C'
DOC = Document()
MD = []
SEC = DOC.sections[0]
SEC.page_width, SEC.page_height = Cm(21), Cm(29.7)
SEC.top_margin, SEC.bottom_margin = Cm(1.95), Cm(1.9)
SEC.left_margin = SEC.right_margin = Cm(2.05)
SEC.header_distance = SEC.footer_distance = Cm(.94)
DOC.core_properties.title = TITLE
DOC.core_properties.author = '罗雨果 (Yuguo Luo), 沈阳 (Yang Shen)'
DOC.core_properties.subject = SUBTITLE
DOC.core_properties.keywords = 'OpenML, MinMax Arena, Shape Packing, ALPS-Bench'
DOC.core_properties.comments = ''
DOC.core_properties.last_modified_by = ''
DOC.core_properties.created = DOC.core_properties.modified = datetime.now(timezone.utc)
normal = DOC.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(10.5)
normal._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Songti SC')
normal.paragraph_format.space_after = Pt(0)


def rows(path):
    with (MS.parent / 'code' / path).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def elem(name, **fields):
    node = OxmlElement('w:' + name)
    for k, value in fields.items():
        node.set(qn('w:' + k), str(value))
    return node


def typography(run, size, color=INK, bold=False, sans=False, italic=False):
    latin = 'Arial' if sans else 'Times New Roman'
    cn = 'PingFang SC' if (sans or bold) else 'Songti SC'
    run.font.name = latin
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    run.italic = italic
    run.bold = bold
    rf = run._element.get_or_add_rPr().rFonts
    for key, val in [('ascii', latin), ('hAnsi', latin), ('eastAsia', cn), ('cs', latin)]:
        rf.set(qn('w:' + key), val)
    return run


def inline(p, text, size=10.5, color=INK, bold=False, sans=False, italic=False):
    pattern = r'(\[[^\]]+\]\(https://[^)]+\)|\*\*[^*]+\*\*)'
    for part in re.split(pattern, str(text)):
        if not part:
            continue
        link = re.fullmatch(r'\[(.+?)\]\((https://[^)]+)\)', part)
        if link:
            label, url = link.groups()
            h = elem('hyperlink')
            h.set(qn('r:id'), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
            run = typography(p.add_run(label), size, BLUE, bold, sans, italic)
            run.underline = True
            h.append(run._r)
            p._p.append(h)
        else:
            strong = part.startswith('**') and part.endswith('**')
            typography(p.add_run(part[2:-2] if strong else part), size, color, bold or strong, sans, italic)


def layout(p, height, after=0, before=0, align=Align.LEFT, keep=False):
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = Pt(height)
    pf.space_after, pf.space_before = Pt(after), Pt(before)
    pf.keep_with_next = keep
    pf.widow_control = True
    return p


def running_matter():
    ph = layout(SEC.header.paragraphs[0], 12)
    ph.style = DOC.styles['Normal']
    ph.paragraph_format.tab_stops.add_tab_stop(Cm(16.88), WD_TAB_ALIGNMENT.RIGHT)
    inline(ph, '研究手稿     AI 辅助算法与独立验证', 8.2, BLUE, True, True)
    inline(ph, '\t2026 年 12 月 28 日', 8.2, NOTE, False, True)
    border = elem('pBdr')
    border.append(elem('bottom', val='single', sz=6, space=4, color='A6BCCB'))
    ph._p.get_or_add_pPr().append(border)
    pf = layout(SEC.footer.paragraphs[0], 12)
    pf.style = DOC.styles['Normal']
    pf.paragraph_format.tab_stops.add_tab_stop(Cm(16.88), WD_TAB_ALIGNMENT.RIGHT)
    inline(pf, f'[代码版本  {SHA[:7]}]({PIN})     [复现指南]({FILE}REPRODUCIBILITY.md)', 8, NOTE, False, True)
    inline(pf, '\t', 8, NOTE)
    for label in ['PAGE', 'NUMPAGES']:
        if label == 'NUMPAGES':
            inline(pf, '  /  ', 8, NOTE)
        field = elem('fldSimple', instr=label)
        field.append(typography(pf.add_run('1'), 8, NOTE, False, True)._r)
        pf._p.append(field)


def paragraph(text, size=10.7, height=17.4, after=6, before=0, color=INK, bold=False,
              sans=False, italic=False, keep=False, align=Align.JUSTIFY, md=None, style=None):
    p = layout(DOC.add_paragraph(style=style), height, after, before, align, keep)
    inline(p, text, size, color, bold, sans, italic)
    MD.extend([md if md is not None else text, ''])
    return p


def heading(text, new=False):
    p = paragraph(text, 14.3, 24, 6, 0 if new else 7, NAVY, True, True, keep=True,
                  align=Align.LEFT, md='## ' + text, style='Heading 1')
    p.paragraph_format.page_break_before = new


def sub(text):
    paragraph(text, 11.4, 18.8, 4, 6, BLUE, True, True, keep=True, align=Align.LEFT,
              md='### ' + text, style='Heading 2')


def note(text):
    paragraph(text, 9.1, 13.6, 5, 4, NOTE, align=Align.LEFT)


def plot(file, caption, width=16.6):
    path = MS / 'figures' / (file + '.png')
    p = DOC.add_paragraph()
    p.alignment = Align.CENTER
    pf = p.paragraph_format
    pf.keep_with_next = True
    pf.line_spacing = 1
    pf.space_before, pf.space_after = Pt(4), Pt(1)
    shape = p.add_run().add_picture(str(path), width=Cm(width))
    shape._inline.docPr.set('descr', caption)
    MD.extend([f'![{caption.split("　")[0]}](figures/{path.name})', ''])
    paragraph(caption, 9.1, 13.6, 6, 1, NOTE, align=Align.LEFT, md='*' + caption + '*')


def table(title, labels, data, widths, left=(), fs=8.7, line=14.5):
    paragraph(title, 10.2, 16, 4, 5, NAVY, True, True, keep=True, align=Align.LEFT, md='**' + title + '**')
    assert abs(sum(widths) - 16.9) < .025
    t = DOC.add_table(rows=0, cols=len(labels))
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    margin = elem('tblCellMar')
    for k, n in [('left', 45), ('right', 45), ('top', 10), ('bottom', 10)]:
        margin.append(elem(k, w=n, type='dxa'))
    t._tbl.tblPr.append(margin)
    for c, w in zip(t.columns, widths):
        c.width = Cm(w)
    for i, values in enumerate([labels] + data):
        row = t.add_row()
        row._tr.get_or_add_trPr().append(elem('cantSplit'))
        if not i:
            row._tr.get_or_add_trPr().append(elem('tblHeader'))
        for j, (cell, txt, w) in enumerate(zip(row.cells, values, widths)):
            cell.width = Cm(w)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tc = cell._tc.get_or_add_tcPr()
            if i == 0 or not i % 2:
                tc.append(elem('shd', fill='E5EEF3' if not i else 'F4F7F9'))
            borders = elem('tcBorders')
            if i == 0:
                borders.append(elem('top', val='single', sz=10, color=BLUE))
            if i in [0, len(data)]:
                borders.append(elem('bottom', val='single', sz=6 if not i else 10, color='829DAD'))
            tc.append(borders)
            p = layout(cell.paragraphs[0], line, align=Align.LEFT if j in left else Align.RIGHT)
            inline(p, txt, fs, NAVY if not i else INK, i == 0, i == 0)
        MD.append('| ' + ' | '.join(str(v) for v in values) + ' |')
        if i == 0:
            MD.append('| ' + ' | '.join('---' if j in left else '---:' for j in range(len(labels))) + ' |')
    MD.append('')


def opening():
    paragraph(TITLE, 18.0, 30, 3, 1, NAVY, True, True, align=Align.LEFT, md='# ' + TITLE)
    paragraph(SUBTITLE, 11.6, 15, 9, 0, NOTE, italic=True, align=Align.LEFT, md='*' + SUBTITLE + '*')
    paragraph('罗雨果（Yuguo Luo）　　沈阳（Yang Shen，清华大学）', 11.2, 18, 3, 0, NAVY,
              True, True, align=Align.LEFT)
    paragraph(f'[github.com/TRLWeiss/verifier-anchored-benchmark-study]({REPO})　[固定版本 {SHA[:7]}]({PIN})',
              9.0, 14, 11, 0, NOTE, sans=True, align=Align.LEFT)
    paragraph('**摘要**　当 AI 辅助生成的算法超过公开记录时，哪些改进可以由第三方复算？我们选取四个平台的案例，分别核对预测、点集、拼装坐标和隐藏测试评分。OpenML 的 16 项选定任务按公开主指标排序均居首位。机械臂二分类的准确率从 89.33% 提高到 93.25%，打乱关节顺序后降至 80.27%。MinMax Arena 的三个点集刷新站内纪录，Shape Packing 的 217 份布局改善了已知上界。ALPS-Bench 测试榜有两条公开记录，本文方案的综合得分为 0.744，基线为 0.624。不同任务允许复核的内容不同，名次本身无法说明改进幅度或原因。')
    paragraph('**Abstract**　We examine what independent readers can verify about AI-assisted algorithms across four selected benchmarks. Our runs ranked first without ties on 16 OpenML tasks by their published metrics. On a simulated arm, accuracy rose from 89.33% to 93.25% and fell to 80.27% after reordering the inputs. Exact checks confirmed three site records on MinMax Arena, and geometric checks validated 217 improved bounds on Shape Packing. The ALPS-Bench test board listed two entries, scoring 0.744 and 0.624. The cases illustrate how access to predictions, coordinates or aggregate scores changes the scope of replication.', 10.5, 13.7, 5, 1)
    heading('1　研究设计与案例选择')
    paragraph('我们先查阅已有分数，再选择任务、设计候选和调整参数。本文收录已提交且超过原有记录的案例，因此不能用入选比例估算 AI 的普遍成功率。各平台沿用自己的数据划分、可行性约束和计分规则。我们把生成程序与核验步骤分开保存，逐项比较同一规则下的新旧结果。')
    plot('fig1_shape94', '图 1　[94 个 L 形拼块](https://targed.github.io/shape-packing/problem?id=94_L_in_L)的两种布局。两图比例相同，右图虚线标出原容器边界。拼块大小不变，容器线性尺度 s 缩小 9.47%。原解的来源与坐标见[提交前记录](' + FILE + 'code/shape_packing/prior_94_L_in_L.json)。', 15.45)
    note('资料范围　2026 年 12 月 27 日整理，12 月 28 日复查。各项按任务、实例或榜单分别统计。蓝色下划线可直接打开平台记录、方法或复核数据。')


def learning():
    heading('2　机械臂运动学与 OpenML 的 16 项比较', True)
    paragraph('[DELVE 的 kin8nm](https://www.cs.utoronto.ca/~delve/data/kin/desc.html) 模拟八连杆机械臂。OpenML 任务 3672 将末端到目标的距离转为二分类标签。我们按关节顺序建立 [Denavit–Hartenberg 变换](https://doi.org/10.1115/1.4011045)，用各训练折的角度和标签拟合 8 个连杆长度、8 个偏移、7 个扭转角、2 个目标坐标和 1 个阈值。每折从 18 个随机初值出发，按训练损失选择起点，再用 L-BFGS-B 优化。')
    paragraph('与[原最佳运行 520653](https://www.openml.org/r/520653)逐条对照，模型纠正 535 条，新增错误 214 条，净多判对 321 条，十折均有提高。保持模型结构不变，分别置换训练标签、打乱关节顺序后重新拟合，准确率降至 51.40% 和 80.27%。这说明模型对关节顺序敏感。两次扰动无法排除根据公开结果选择模型的影响。')
    plot('fig2_kin8nm', '图 2　左图为十个测试折各自净增加的正确预测数。右图比较原始模型、原最佳运行及两项对照。两项对照均保留真实测试标签。[复算程序](' + FILE + 'code/openml/method/arm_controls.py)', 15.8)
    table_rows = []
    for r in rows('openml/records.tsv'):
        classification = r['metric'] == 'predictive_accuracy'
        def score(key):
            val = float(r[key])
            return f'{val:.2%}' if classification else f'{val:.4f}'
        tid, rid = r['task'], r['run']
        table_rows.append([f'[{tid}](https://www.openml.org/t/{tid})', r['name'], f'[{rid}](https://www.openml.org/r/{rid})',
                           '准确率' if classification else 'MAE', score('prior'), score('public'),
                           r['prior_accounts'], '1 / ' + r['n_graded_runs']])
    table('表 1　按任务指定指标比较的公开运行，任务号与运行号均可点击',
          ['任务号', '数据集', '运行号', '指标', '原最佳', '本次', '原账号数', '名次 / 记录'],
          table_rows, [1.5, 3.31, 2.05, 1.65, 2.0, 1.98, 2.04, 2.37], left=(0, 1, 2), fs=8.2, line=12.8)
    note('排名由作者按 [OpenML 服务器评分](https://docs.openml.org/concepts/runs/)计算，准确率越高越好，平均绝对误差（MAE）越低越好。每项均无并列。分母包含本次提交，原账号数只统计此前的上传者。[3,725 条原有分数](' + FILE + 'code/openml/prior_scores.tsv)及[复查表](' + FILE + 'code/openml/scores_20261228.tsv)可供核对。')
    note('任务 4377 在相同的 8,192 个样本上重复十次十折，第一轮与 3672 的划分相同。任务 3843 和 3858 均只比原最佳多判对 1 条。任务 4999 预测测线编号，空间位置已提供较强提示。')


def discrepancy():
    heading('3　高维点集的改进有多大', True)
    paragraph('在单位超立方体中放置 n 个点，取一个角在原点的长方体。若长方体内的点占全部点的比例接近其体积，点集在这个尺度上就较均匀。[MinMax Arena 的 P59](https://minmaxarena.com/en/problems/l2-star-discrepancy) 对所有这样的长方体求误差平方的积分，再取平方根，得到 L₂ 星偏差。偏差越小，点集在这一指标下越均匀。')
    sub('3.1　从随机分层点集到九位小数坐标')
    paragraph('给定维度 d 和点集 P，记第 i 个点的第 k 个坐标为 xᵢₖ。我们采用[平台公布的 Warnock 闭式公式](https://minmaxarena.com/en/problems/l2-star-discrepancy/p59-d8-n32-v1)计算平方偏差。下式中 i、j 遍历所有点，k 遍历全部维度。')
    paragraph('D² = 3⁻ᵈ − (2¹⁻ᵈ / n) Σᵢ Πₖ (1 − xᵢₖ²) + (1 / n²) Σᵢⱼ Πₖ [1 − max(xᵢₖ, xⱼₖ)]',
              11.2, 22, 7, 2, NAVY, align=Align.CENTER,
              md=r'$$D^2 = 3^{-d} - \frac{2^{1-d}}{n} \sum_i \prod_k (1-x_{ik}^2) + \frac{1}{n^2} \sum_{i,j} \prod_k [1-\max(x_{ik},x_{jk})].$$')
    paragraph('固定其余维度和当前轴上的点序后，每个坐标的目标项都是二次函数。程序利用这一性质更新坐标，以插入和交换改变点序，用模拟退火探索其他排列。最后把结果投到步长为 10⁻⁹ 的格点上，用整数运算微调。三组搜索都从随机分层点集开始，原纪录只用于计分比较。')
    plot('fig3_points', '图 3　三份提交点集的前两维投影。横轴、纵轴分别为第一、第二个坐标。图中可见近邻投影，站内分数按全部维度计算。数据取自[提交点集](' + PIN + '/code/minmax/answers)。')
    sub('3.2　精确计分与站内纪录')
    result = []
    for r in rows('minmax/records.tsv'):
        label = r['题号'].split('-')
        drop = 1 - float(r['新分数']) / float(r['原分数'])
        result.append([f"[{label[1][1:]} 维 {label[2][1:]} 点]({r['公开题页']})", r['原保持者'],
                       r['原分数'], r['新分数'], f'{drop:.4%}', f"[方法与种子]({r['公开方法']})"])
    table('表 2　P59 三个实例的 L₂ 星偏差，按网站规则向上取至小数点后十二位',
          ['实例', '原保持者', '原纪录', '本次', '相对降幅', '复核'], result,
          [2.28, 2.96, 3.65, 3.62, 2.04, 2.35], left=(0, 1), fs=8.7, line=17.5)
    paragraph('八维 32 点的相对降幅最大，约为 0.0326%。若仅保留四位小数，新旧成绩都显示为 0.0063。我们将两组坐标转换成分数，在同一分母下比较平方偏差的整数分子。三个实例的分子都比原纪录小，并与[服务器回执](' + FILE + 'code/minmax/receipts.json)逐位一致。', before=8)
    paragraph('从种子重跑搜索还检验了解的来源。在原计算环境中，三个实例均复现了提交坐标。浮点优化轨迹可能随处理器和编译器变化。只要保留九位小数的点集，读者就能用[有理数程序](' + FILE + 'code/minmax/verify.py)独立比较两个解，无需重跑搜索。')
    note('记录范围　[玩家 466](https://minmaxarena.com/en/players/466)的题页署名为 guo，归档时个人页标题显示 Anonymous#466。三项均为站内纪录，结果未给出全局最优性证明。')


def packing():
    heading('4　拼块布局的改进幅度与原解来源', True)
    paragraph('Shape Packing 要求拼块互不重叠且不越界。所选扩展题均无外部文献参照值。我们以提交前站内最小容器尺度 s 为基线，计算新布局使 s 降低的百分比。')
    sub('4.1　从完整铺盖中取出 94 个拼块')
    paragraph('图 1 的容器由 20 × 20 方格去掉一角的 10 × 10 方格而成，余下 300 格。每块占 3 格。[整格求解器](' + FILE + 'code/shape_packing/method/tiles.py)优先覆盖可选方案最少的空格，用回溯法铺满 100 块，再按位置保留 94 块。为避开舍入误差，导出时将容器尺度与中心坐标乘以 1 + 2 × 10⁻¹¹，拼块大小不变。')
    paragraph('面积下界为 √94，约为 9.69536。新尺度 10.0000000002 比原纪录低 9.47%，仍比下界高 3.14%。[三角形构造程序](' + FILE + 'code/shape_packing/method/triangle_pack.py)结合矩形切分与斜边交错排列，适用于长方形、L 形和正方形容器。')
    sub('4.2　按原布局的来源比较')
    plot('fig4_reductions', '图 4　每点代表一题，纵向错开以免遮挡。橙线为中位数，括号内为各来源题数。[逐题数据](' + FILE + 'code/shape_packing/records.tsv)')
    paragraph('217 题的尺度降幅中位数为 10.00%。原解来自 grid.py 的 167 题为 11.72%，原解标注多智能体搜索的 8 题为 2.89%。组间题型和拼块数不同，不能把差异完全归因于原求解器。')
    selected = [r for r in rows('shape_packing/records.tsv') if 'AI agent swarm' in r['原来源']]
    data = [[f"[{r['题号']}](https://targed.github.io/shape-packing/problem?id={r['题号']})",
             f"{float(r['原纪录']):.6f}", f"{float(r['新纪录']):.6f}", f"{float(r['降幅百分比']):.2f}%",
             f"[坐标]({FILE}code/shape_packing/{r['证据文件']})"] for r in selected]
    table('表 3　原解注明使用多智能体搜索的 8 道题', ['题目', '原尺度', '新尺度', '尺度降幅', '输入文件'],
          data, [5.15, 3.02, 3.03, 2.9, 2.8], left=(0,), fs=9.0, line=14)
    note('符号　L 为 L 形，TAN 为等腰直角三角形，DOMINO 为长宽比 2 比 1 的长方形。原解的来源标注为 omp、deepseek-v4.1-flash 和 packer_rs。降幅按未舍入值计算。')
    note('核验　全部 217 份坐标均可由题号重建，并通过[上游验证器](https://github.com/targed/shape-packing/blob/847b447baa63a442d9d24d5b909d70f9d343f47d/scripts/verify_exact.py)的 60 位十进制和有理数检查。共有 7 个解距[面积下界](' + FILE + 'code/shape_packing/area.tsv)不足 1%。')


def layout_study():
    heading('5　设施布局中的路线筛选与隐藏测试', True)
    paragraph('ALPS-Bench 给出场地边界、出入口和设施尺寸。[布局程序](' + FILE + 'code/alps_bench/engine.py)按功能分组放置矩形并预留通道。每轮先按组合、邻近和朝向评分筛选，再检查几何约束和车辆通行。若首轮失败，后两轮增加候选数。程序开发时参考了公开样例，未在该数据集上训练或微调模型。')
    paragraph('在 100 个公开验证布局中，我们事后比较首次排在前面的方案与最终提交规则选出的方案。80 个布局未变，沿用原评分。重新评分的 20 个布局中，17 个提高，3 个持平。平均综合得分从 0.65055 提至 0.72470。路线检查和失败后追加采样同时发生，无法分离两者各自的贡献。')
    plot('fig5_alps', '图 5　左图为 [Codabench 测试榜](https://www.codabench.org/competitions/18592/#/results-tab)的综合得分（AGG）、约束满足度（CS）与路线效率（RE）。右图为[公开验证集](' + FILE + 'code/alps_bench/validation_pairs.tsv)上得分提高的 17 例，其余 83 例得分持平。两组图来自不同的数据划分。')
    paragraph('提交前，官方校验程序确认 100 个测试布局的编号齐全，共 1,748 个矩形。隐藏测试由平台计分。[公开接口](https://www.codabench.org/api/leaderboards/20763/?format=json)显示，本次提交 1169501 的 AGG 为 0.744，CANDO 的 1046763 为 0.624。两者相差 0.120，本文方案在两条公开记录中排名第一。公开材料可核对榜单，无法重算隐藏参考布局上的逐例得分。')
    heading('6　可复核的结论与局限')
    paragraph('同样是排名第一，机械臂模型比原最佳多判对 321 条，两个数字识别任务各多判对 1 条。点集问题的三次改进都小于 0.04%，需要保留高精度计分。即便坐标能够完全复现，纪录的解释仍取决于比较对象。')
    paragraph('数据划分也会改变结论。OpenML 任务 361111 在官方划分下准确率为 65.65%，按阅读任务分组留出后为 56.68%。另有四项任务存在训练折与测试折特征完全相同的样本，双方同时剔除后，本次结果仍优于原最佳运行。研究没有设置无 AI 辅助的等资源对照，无法据此估计 AI 单独带来的增益。')
    sub('研究材料与参考来源')
    note('本研究使用 AI 辅助选题、算法设计、编程、搜索、核验与写作。详见[参与说明](' + FILE + 'AI_DISCLOSURE.md)、[署名与账号](' + FILE + 'AUTHORS.md)、[重复样本检验](' + FILE + 'code/openml/controls/repeated-control.json)和[分组留出](' + FILE + 'code/openml/controls/stress-eye.json)。下载[代码与证据](' + PIN + ')后，可在根目录运行 python3 -B verify_all.py。')
    refs = [
        'Denavit, J., & Hartenberg, R. S. (1955). [A kinematic notation for lower-pair mechanisms based on matrices](https://doi.org/10.1115/1.4011045). Journal of Applied Mechanics, 22(2), 215–221.',
        'Vanschoren, J., van Rijn, J. N., Bischl, B., & Torgo, L. (2013). [OpenML: Networked science in machine learning](https://doi.org/10.1145/2641190.2641198). SIGKDD Explorations, 15(2), 49–60.',
        'Masouris, A., Jing, Z., Chandler, B. S., & Jamali-Rad, H. (2026). [CANDO: Cooperative Agentic Network for Layout Design Optimization](https://arxiv.org/abs/2610.10044). arXiv:2610.10044. [Scoring code](https://github.com/Shell-OSS/cando/blob/37e456086737d77b2d055d5ea71cb8494454885f/src/cando/evaluation/scorer.py).',
    ]
    for i, ref in enumerate(refs, 1):
        paragraph(f'{i}. {ref}', 9.1, 11.7, 3.5, 0, NOTE, align=Align.LEFT)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pdf', action='store_true', help='Export the DOCX to PDF using soffice on PATH')
    args = cli.parse_args()
    running_matter()
    opening()
    learning()
    discrepancy()
    packing()
    layout_study()
    (MS / 'MANUSCRIPT.md').write_text('\n'.join(MD), encoding='utf-8')
    docx = MS / (STEM + '.docx')
    DOC.save(docx)
    if args.pdf:
        from pypdf import PdfReader
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(['soffice', '-env:UserInstallation=' + Path(td).resolve().as_uri(),
                            '--headless', '--convert-to', 'pdf', '--outdir', td, str(docx)], check=True)
            pdf = Path(td) / (STEM + '.pdf')
            pages = PdfReader(pdf).pages
            markers = (TITLE, '机械臂运动学', '高维点集', '拼块布局', '设施布局')
            if len(pages) != len(markers) or any(
                marker not in re.sub(r'\s+', '', page.extract_text())
                for marker, page in zip(markers, pages)
            ):
                raise RuntimeError('Check CJK font availability and pagination before exporting the PDF.')
            (MS / pdf.name).write_bytes(pdf.read_bytes())
