#!/usr/bin/env python3
"""select_report.py --tasks <file.py> <out dir>: recall and false triggers per arm, from real Skill calls."""
import argparse, json
from collections import defaultdict
from pathlib import Path
from run import load
p = argparse.ArgumentParser(); p.add_argument("--tasks", required=True); p.add_argument("out"); a = p.parse_args()
tasks, by = load(a.tasks), defaultdict(lambda: defaultdict(list))
for f in Path(a.out).glob("*/run.json"):
    m = json.loads(f.read_text())
    if not m["infra"]:
        by[m["arm"]][m["task"]].append(m["turns"][0]["skill_loaded"])
for arm, r in sorted(by.items()):
    pos = [x for t, v in r.items() if tasks[t]["expect"] for x in v]
    neg = [x for t, v in r.items() if not tasks[t]["expect"] for x in v]
    print(f"{arm}: recall {sum(pos)}/{len(pos)}  false triggers {sum(neg)}/{len(neg)}")
    for t, v in sorted(r.items()):
        if any(x != tasks[t]["expect"] for x in v):
            print(f"   {t} loaded {sum(v)}/{len(v)}: {tasks[t]['turns'][0]}")
