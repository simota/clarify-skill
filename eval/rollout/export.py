#!/usr/bin/env python3
"""export.py <label>=<tasks.py>=<out dir> ...: every run as one CSV line on stdout."""
import csv, sys
from pathlib import Path
from grade import grade
from run import load
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow("set task arm rep model mode loaded score critical failed cost_usd output_tokens wall_s tool_calls skill_sha16 void".split())
for spec in sys.argv[1:]:
    label, tf, out = spec.split("="); tasks = load(tf)
    for f in sorted(Path(out).glob("*/run.json")):
        m, g = grade(f.parent, tasks); T = m["turns"]; g = g or dict(score="", critical=[], failed=[])
        w.writerow([label, m["task"], m["arm"], m["rep"], m["model"], m["mode"], int(T[0]["skill_loaded"]), g["score"], "; ".join(g["critical"]),
                    "; ".join(g["failed"]), round(sum(t["cost"] for t in T), 4), sum(t["usage"].get("output_tokens", 0) for t in T),
                    round(sum(t["wall"] for t in T), 1), sum(len(t["tools"]) for t in T), m["skill_hash"], m["infra"] or ""])
