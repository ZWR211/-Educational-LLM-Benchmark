# 初中数学 Educational-LLM Benchmark

面向**初中数学教育能力评测**的中文基准数据集，参考 CMMLU 的构建方式。
题目由两部分组成：中考真题 + 学而思初中数学题集，全部为**客观题**（单选、填空），
全部带标准答案。

## 数据集文件位置

| 文件 | 说明 |
|---|---|
| **`dataset/questions.json`** | 主交付文件，JSON 数组 |
| **`dataset/questions.jsonl`** | 同样内容，一行一题 |
| **`dataset/manifest.json`** | 规模、来源构成、维度分布清单 |
| `data/math_benchmark.json` | 中考真题源数据（含额外字段） |
| `data/sources/*.json` | 中考真题按试卷分片的原始题目 |

`dataset/` 下的文件采用课程**统一 10 字段模板**，可直接提交。

## 数据集概览

| 指标 | 数值 |
|---|---|
| 题目总数 | **1205** |
| 中考真题 | 228（173 人工校验 + 55 求解校验） |
| 初中竞赛与名校试题 | 977（学而思 TAL-SCQ5K-CN 初中子集） |
| 知识点标签 | 38（中考部分） |

**题型分布**

| 题型 | question_type | 数量 |
|---|---|---:|
| 单选题 | `single_choice` | 1119 |
| 填空题 | `fill_blank` | 86 |

**领域分布**

| 领域 | 数量 |
|---|---:|
| 数与代数 | 911 |
| 图形与几何 | 219 |
| 统计与概率 | 74 |
| 综合与实践 | 1 |

**难度分布**

| 难度 | 数量 |
|---|---:|
| 基础 | 731 |
| 中等 | 418 |
| 较难 | 56 |

## 数据格式（统一模板）

```json
{
  "question_type": "single_choice",
  "question": "截至 2021 年 12 月 31 日，……用科学记数法表示应为（　）",
  "img_url": null,
  "choices": {
    "A": "26.2883×10¹⁰",
    "B": "2.62883×10¹¹",
    "C": "2.62883×10¹²",
    "D": "0.262883×10¹²"
  },
  "answers": ["B"],
  "grade": 9,
  "subject": "数学",
  "source": "2022年北京市中考数学试卷 第2题（原题收录）",
  "source_url": null,
  "meta_data": {
    "group_name": "初中数学 Educational-LLM Benchmark",
    "subset": "中考真题",
    "domain": "数与代数",
    "difficulty": "基础",
    "knowledge_points": ["科学记数法与近似数"],
    "explanation": "262883000000 共 12 位整数，写成 2.62883×10¹¹。",
    "paper_name": "北京2022",
    "question_number": "BJ2022-02",
    "source_type": "真题",
    "verify_status": "已人工校验",
    "original_id": "NA-0001"
  }
}
```

字段说明：

| 字段 | 说明 |
|---|---|
| `question_type` | `single_choice` 单选 / `fill_blank` 填空 |
| `question` | 完整题干，可含 LaTeX |
| `img_url` | 纯文本题目，无图，固定为 `null` |
| `choices` | 单选题为 `{"A": "...", "B": ...}`；填空题为 `{}` |
| `answers` | 单选题填选项编号；填空题填完整答案 |
| `grade` | 固定 `9`（初三） |
| `subject` | 固定 `数学` |
| `source` | 年份 + 地区 + 试卷名 + 原题号，可回溯 |
| `source_url` | 无公开稳定链接，填 `null` |
| `meta_data` | `subset` 区分来源，另含领域、难度、知识点、解析等 |

## 目录结构

```
.
├── dataset/
│   ├── questions.json          # 交付用数据集（统一模板）
│   ├── questions.jsonl         # 同上，一行一题
│   ├── manifest.json           # 规模与来源清单
│   └── SOURCES.md              # 数据来源说明（人工可读）
├── data/
│   ├── math_benchmark.json     # 中考真题源数据
│   └── sources/*.json          # 按试卷分片的原始题目
└── scripts/
    ├── build_dataset.py        # 由分片构建中考真题数据集
    ├── to_template.py          # 中考部分转模板
    ├── build_submission.py     # 合并中考 + 学而思，生成提交文件
    ├── dataset_stats.py        # 校验与分布统计
    └── evaluate.py             # 模型评测脚本（含自动判分）
```

## 使用方法

```bash
# 重新构建提交文件（dataset/questions.json）
uv run python scripts/build_submission.py
```

## 数据来源说明

> 完整来源清单见 **`dataset/SOURCES.md`**（含网站入口、试卷 ID、许可协议与字段对应关系）。
> 1205 题中 1032 题的 `source_url` 已填入可直达的链接，其余 173 题为早期收录、无稳定单题链接。

**1. 中考真题（228 题）**
来自公开可访问的各地中考原卷，每题在 `source` 标注年份、地区与题号，可回溯核对。

其中 173 题答案为人工逐题复算校验（`verify_status = 已人工校验`）；
另有 55 题取自补充的中考原卷，答案经逐题求解并回代验证
（`verify_status = 答案经逐题求解校验`），非官方答案，使用时可结合 `explanation` 复核。

**2. 学而思初中数学题（977 题）**
来自公开数据集 `math-eval/TAL-SCQ5K` 的中文版 `TAL-SCQ5K-CN`，只取 `mid_math`
（初中）子集。该数据集由学而思（TAL Education Group）构建，MIT 许可，题目为选择题，
自带标准答案、详细解析与原始出处（`competition_source_list`）。

## 说明

- 全部题目为真实试题，无合成或生成题目
- 剔除规则：依赖图形的题目不进库（纯文本基准，模型看不到图）
- 已去重：同学段内题干完全相同的记录只保留一条
- 数据用于课程项目与非商业研究
