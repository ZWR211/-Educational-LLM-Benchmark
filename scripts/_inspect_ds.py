# -*- coding: utf-8 -*-
"""探查 K12 数学数据集：字段分布与样例。"""
import pandas as pd

df = pd.read_parquet(r"C:\temp_math\ds\train0.parquet")
print("行数:", len(df))
print("列:", list(df.columns))
print()
for col in ["problem_type", "question_type", "source"]:
    if col in df.columns:
        print(f"=== {col} 取值分布 ===")
        print(df[col].value_counts().head(15).to_string())
        print()

print("=== 前 3 条 ===")
for i in range(3):
    r = df.iloc[i]
    print(f"\n--- #{i} ---")
    print("problem :", str(r["problem"])[:200])
    print("answer  :", str(r["answer"])[:120])
    print("solution:", str(r["solution"])[:150].replace("\n", " "))
    print("ptype   :", r.get("problem_type"), "| qtype:", r.get("question_type"), "| source:", r.get("source"))
