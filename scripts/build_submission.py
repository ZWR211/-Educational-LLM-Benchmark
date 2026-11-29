# -*- coding: utf-8 -*-
"""
生成提交用的统一模板数据集：
  1) 中考真题（data/math_benchmark.json，173 题）
  2) 学而思 TAL-SCQ5K-CN 初中子集（mid_math）

输出：
  dataset/questions.json / dataset/questions.jsonl
"""
import re
import json
import os
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTERNAL = os.path.join(BASE, "data", "math_benchmark.json")
TAL_FILES = [r"C:\temp_math\ds\talcn_train.jsonl", r"C:\temp_math\ds\talcn_test.jsonl"]
OUT_DIR = os.path.join(BASE, "dataset")

GROUP = "初中数学 Educational-LLM Benchmark"
FIG = re.compile(r"如图|图中|下图|右图|左图|上图|示意图|统计图|频数分布|坐标图|图象如图|如下表")
DIFF_MAP = {"0": "基础", "1": "基础", "2": "中等", "3": "较难", "4": "较难"}


def split_choice(s):
    m = re.match(r"\s*([A-E])\s*[.、．:：]\s*(.*)", s, re.S)
    return (m.group(1), m.group(2).strip()) if m else (None, s.strip())


def clean_latex(s):
    s = re.sub(r"\$\$([^$]+)\$\$", r"$\1$", str(s))
    s = re.sub(r"\\uline\{[^}]*\}", "____", s)
    s = s.replace("~", " ")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def from_internal(q):
    qtype = {"单选题": "single_choice", "填空题": "fill_blank"}.get(q["type"], "short_answer")
    choices = {}
    if qtype == "single_choice":
        for opt in q.get("options") or []:
            k, v = split_choice(opt)
            if k:
                choices[k] = v
    return {
        "question_type": qtype,
        "question": q["question"],
        "img_url": None,
        "choices": choices,
        "answers": [q["answer"].strip()] if q.get("answer") else [],
        "grade": 9,
        "subject": "数学",
        "source": q.get("source", ""),
        "source_url": None,
        "meta_data": {
            "group_name": GROUP,
            "subset": "中考真题",
            "domain": q.get("domain"),
            "difficulty": q.get("difficulty"),
            "knowledge_points": [q["knowledge_point"]] if q.get("knowledge_point") else [],
            "explanation": q.get("analysis", ""),
            "paper_name": q.get("batch"),
            "question_number": q.get("source_id"),
            "source_type": q.get("source_type"),
            "verify_status": q.get("verify_status"),
            "original_id": q.get("id"),
        },
    }


GEOM_RE = re.compile(r"几何|三角形|四边形|圆|相似|全等|对称|视图|角|线|面积|周长|立体|坐标")
STAT_RE = re.compile(r"统计|概率|数据|频率|抽样|平均数|中位数|众数|方差")


def guess_domain(text):
    if STAT_RE.search(text):
        return "统计与概率"
    if GEOM_RE.search(text):
        return "图形与几何"
    return "数与代数"


def from_tal(r):
    opts = r.get("answer_option_list") or []
    choices = {}
    for o in opts:
        if o:
            choices[o[0]["aoVal"]] = clean_latex(o[0]["content"])
    srcs = r.get("competition_source_list") or []
    src = "；".join(s.strip() for s in srcs if s and s.strip())
    kps = []
    for route in r.get("knowledge_point_routes") or []:
        parts = [p for p in route.split("->") if p]
        if parts:
            kps.append(parts[-1])
    return {
        "question_type": "single_choice",
        "question": clean_latex(r["problem"]),
        "img_url": None,
        "choices": choices,
        "answers": [r["answer_value"]],
        "grade": 9,
        "subject": "数学",
        "source": ("学而思 TAL-SCQ5K-CN 初中数学｜" + src) if src else "学而思 TAL-SCQ5K-CN 初中数学",
        "source_url": "https://huggingface.co/datasets/math-eval/TAL-SCQ5K",
        "meta_data": {
            "group_name": GROUP,
            "subset": "初中竞赛与名校试题",
            "domain": guess_domain(r["problem"] + " " + " ".join(kps)),
            "difficulty": DIFF_MAP.get(str(r.get("difficulty")), "中等"),
            "knowledge_points": list(dict.fromkeys(kps))[:3],
            "explanation": " ".join(r.get("answer_analysis") or [])[:800],
            "paper_name": None,
            "question_number": r.get("qid"),
            "source_type": "竞赛/校内试题",
            "verify_status": "答案来自原始题集",
            "original_id": "TAL-" + str(r.get("queId", ""))[:10],
        },
    }


def from_extra(cand, a):
    pid = cand["pid"]
    no = pid.split("-")[-1]
    choices = {}
    if cand["type"] == "单选题":
        for opt in cand["options"]:
            k, v = split_choice(opt)
            if k:
                choices[k] = v
    return {
        "question_type": "single_choice" if cand["type"] == "单选题" else "fill_blank",
        "question": cand["question"],
        "img_url": None,
        "choices": choices,
        "answers": [str(a["answer"])],
        "grade": 9,
        "subject": "数学",
        "source": f"{cand['paper_title']} 第{no}题（原题收录）",
        "source_url": f"https://kmath.cn/math/papername.aspx?paperid={cand['paper_id']}",
        "meta_data": {
            "group_name": GROUP,
            "subset": "中考真题",
            "domain": a["domain"],
            "difficulty": a["difficulty"],
            "knowledge_points": [a["kp"]],
            "explanation": a["analysis"],
            "paper_name": None,
            "question_number": pid,
            "source_type": "真题",
            "verify_status": "答案经逐题求解校验",
            "original_id": pid,
        },
    }


def norm_q(t):
    return re.sub(r"\s+", "", str(t)).replace("（", "(").replace("）", ")")


def validate(rows):
    errs = []
    for i, r in enumerate(rows, 1):
        for f in ("question", "question_type", "subject", "source"):
            if not str(r.get(f) or "").strip():
                errs.append(f"#{i} {f} 为空")
        if not r["answers"] or not str(r["answers"][0]).strip():
            errs.append(f"#{i} answers 为空")
        if r["question_type"] in ("single_choice", "multiple_choice"):
            for a in r["answers"]:
                if a not in r["choices"]:
                    errs.append(f"#{i} 答案 {a} 不在 choices")
    return errs


def main():
    rows = [from_internal(q) for q in json.load(open(INTERNAL, encoding="utf-8"))]
    print(f"中考真题：{len(rows)}")

    tal = []
    seen = {norm_q(r["question"]) for r in rows}
    for fp in TAL_FILES:
        if not os.path.exists(fp):
            continue
        with open(fp, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                if "mid_math" not in (r.get("dataset_name") or ""):
                    continue
                if FIG.search(r.get("problem", "")):
                    continue
                rec = from_tal(r)
                k = norm_q(rec["question"])
                if k in seen:
                    continue
                seen.add(k)
                tal.append(rec)
    print(f"TAL 初中可用：{len(tal)}")

    extra_c = os.path.join(BASE, "data", "extra", "candidates.json")
    extra_a = os.path.join(BASE, "data", "extra", "extra_answers.json")
    extra = []
    if os.path.exists(extra_c) and os.path.exists(extra_a):
        cands = {c["pid"]: c for c in json.load(open(extra_c, encoding="utf-8"))}
        answers = json.load(open(extra_a, encoding="utf-8"))
        for pid, a in answers.items():
            if pid not in cands:
                continue
            rec = from_extra(cands[pid], a)
            k = norm_q(rec["question"])
            if k in seen:
                continue
            seen.add(k)
            extra.append(rec)
    print(f"中考真题（求解校验）：{len(extra)}")

    rows.extend(tal)
    rows.extend(extra)

    errs = validate(rows)
    os.makedirs(OUT_DIR, exist_ok=True)
    json.dump(rows, open(os.path.join(OUT_DIR, "questions.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    with open(os.path.join(OUT_DIR, "questions.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(OUT_DIR, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({
            "total": len(rows),
            "by_subset": dict(Counter(r["meta_data"]["subset"] for r in rows)),
            "by_type": dict(Counter(r["question_type"] for r in rows)),
            "by_difficulty": dict(Counter(r["meta_data"]["difficulty"] for r in rows)),
            "sources": [
                {
                    "name": "中考真题（人工校验）",
                    "count": sum(1 for r in rows if r["meta_data"]["verify_status"] == "已人工校验"),
                    "url": "https://github.com/ZWR211/-Educational-LLM-Benchmark/tree/main/data/sources",
                    "detail": "2021–2026 年各省市中考数学原卷 20 份，覆盖 12 省市",
                },
                {
                    "name": "中考真题（求解校验）",
                    "count": sum(1 for r in rows if r["meta_data"]["verify_status"] == "答案经逐题求解校验"),
                    "url": "https://kmath.cn/math/Paper_List.aspx",
                    "detail": "科数网收录的中考原卷 9 份，题目页链接见各题 source_url",
                },
                {
                    "name": "学而思 TAL-SCQ5K-CN",
                    "count": sum(1 for r in rows if r["meta_data"]["verify_status"] == "答案来自原始题集"),
                    "url": "https://huggingface.co/datasets/math-eval/TAL-SCQ5K",
                    "detail": "MIT 许可，取 mid_math（初中）子集",
                },
            ],
        }, f, ensure_ascii=False, indent=2)

    print(f"\n总计：{len(rows)}")
    print("来源构成：", dict(Counter(r["meta_data"]["subset"] for r in rows)))
    print("题型：", dict(Counter(r["question_type"] for r in rows)))
    print("难度：", dict(Counter(r["meta_data"]["difficulty"] for r in rows)))
    print(f"校验问题：{len(errs)}")
    for e in errs[:10]:
        print("  -", e)


if __name__ == "__main__":
    main()
