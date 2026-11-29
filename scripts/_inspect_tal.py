# -*- coding: utf-8 -*-
"""检查 TAL mid 内部被判重复的题目，确认是否真重复。"""
import json
import re
from collections import defaultdict

FILES = [r"C:\temp_math\ds\talcn_train.jsonl", r"C:\temp_math\ds\talcn_test.jsonl"]
FIG = re.compile(r"如图|图中|下图|右图|左图|上图|示意图|统计图|频数分布|坐标图|图象如图|如下表")

groups = defaultdict(list)
for fp in FILES:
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
            k = re.sub(r"\s+", "", r["problem"])
            groups[k].append(r)

dups = {k: v for k, v in groups.items() if len(v) > 1}
print("重复组数:", len(dups), " 多余条数:", sum(len(v) - 1 for v in dups.values()))

same = diff = 0
examples = []
for k, v in dups.items():
    a, b = v[0], v[1]
    if a.get("answer_value") == b.get("answer_value"):
        same += 1
    else:
        diff += 1
        if len(examples) < 5:
            examples.append((a, b))

print(f"答案相同的重复组: {same}")
print(f"答案不同的重复组: {diff}")
for a, b in examples:
    print("\n--- 答案不同的一对 ---")
    print("A:", a["problem"][:120])
    print("  ans:", a.get("answer_value"), "| src:", " ".join(a.get("competition_source_list") or [])[:60])
    print("B:", b["problem"][:120])
    print("  ans:", b.get("answer_value"), "| src:", " ".join(b.get("competition_source_list") or [])[:60])
