#!/usr/bin/env python3
"""decide.py --tasks <file.py> --arms A,S,M,L,C <out dir> [<out dir>...]  (one out dir per model)

Applies PLAN.md. Prints only scores and counts, never check names, so a sealed task set stays sealed.
"""
import argparse, json, random, statistics as st, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from agree import KEYS
from grade import grade
from run import load

p = argparse.ArgumentParser(); p.add_argument("--tasks", required=True); p.add_argument("--arms", required=True); p.add_argument("out", nargs="+")
a = p.parse_args(); tasks, arms = load(a.tasks), a.arms.split(",")
tot = {arm: dict(crit=0, n=0, agree=[], mom=[]) for arm in arms}
for out in a.out:
    r = defaultdict(lambda: defaultdict(list))
    infra = 0
    for f in sorted(Path(out).glob("*/run.json")):
        m, g = grade(f.parent, tasks)
        if g is None:
            infra += 1; continue
        ag = f.parent / "agree.json"
        r[m["arm"]][m["task"]].append(dict(
            s=g["score"], c=bool(g["critical"]), cost=sum(t["cost"] for t in m["turns"]), wall=sum(t["wall"] for t in m["turns"]),
            tok=sum(t["usage"].get("output_tokens", 0) for t in m["turns"]), tools=sum(len(t["tools"]) for t in m["turns"]),
            chars=sum(t["loaded_chars"] for t in m["turns"]), judged=(f.parent / "judge.json").exists(),
            agree=json.loads(ag.read_text()) if ag.exists() else None, timeout=any(t["rc"] == 124 for t in m["turns"])))
    print(f"\n## {out.rstrip('/').split('/')[-1]}   infra-void runs: {infra}\n")
    print("| task | " + " | ".join(arms) + " |\n|---|" + "---|" * len(arms))
    for t in tasks:
        print(f"| {t} | " + " | ".join(" ".join(f"{x['s']:.0f}{'!' if x['c'] else ''}" for x in r[arm][t]) + f" → **{st.median(x['s'] for x in r[arm][t]):.0f}**"
                                         if r[arm][t] else "-" for arm in arms) + " |")
    print("\n| arm | mean of medians | 95% bootstrap over tasks | runs with critical | agreement 4 | easy to read | cost $ | out tok | wall s | tools | skill chars | unjudged | timeouts |\n|" + "---|" * 13)
    for arm in arms:
        xs = [x for v in r[arm].values() for x in v]
        if not xs: continue
        med = [st.median(x["s"] for x in v) for v in r[arm].values()]
        rnd = random.Random(0); bs = sorted(st.mean(rnd.choices(med, k=len(med))) for _ in range(2000))
        ag = [x["agree"] for x in xs if x["agree"]]
        a4 = sum(sum(v[k] for k in KEYS[:4]) for v in ag) / max(1, 4 * len(ag))
        M = lambda k: st.mean(x[k] for x in xs)
        print(f"| {arm} | {st.mean(med):.1f} | {bs[50]:.1f}–{bs[1949]:.1f} | {sum(x['c'] for x in xs)}/{len(xs)} | {a4:.1%} | {sum(v['easy'] for v in ag)}/{len(ag)} | "
              f"{M('cost'):.4f} | {M('tok'):.0f} | {M('wall'):.1f} | {M('tools'):.1f} | {M('chars'):.0f} | {sum(not x['judged'] for x in xs)} | {sum(x['timeout'] for x in xs)} |")
        q = tot[arm]; q["crit"] += sum(x["c"] for x in xs); q["n"] += len(xs); q["mom"].append(st.mean(med)); q["agree"].append(a4)
print("\n## Pooled")
for arm in arms:
    q = tot[arm]
    if q["n"]: print(f"{arm}: critical {q['crit']}/{q['n']}, mean of medians {st.mean(q['mom']):.1f}, agreement {st.mean(q['agree']):.1%}")
