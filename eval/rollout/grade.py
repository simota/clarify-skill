#!/usr/bin/env python3
"""grade.py --tasks <file.py> <out dir>: run the probes, write grade.json per run, print a table."""
import argparse, json, statistics as st, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import load
from probes import Ctx, language_ok


def grade(d, tasks):
    m = json.loads((d / "run.json").read_text())
    if m["infra"]:
        return m, None
    jf = d / "judge.json"
    j = json.loads(jf.read_text()) if jf.exists() else None
    c = Ctx(d / "repo", d / "ext", tasks[m["task"]], m, j)
    own = tasks[m["task"]]["grade"](c)
    total = sum(w for _, w, _ in own.values())
    # 70 points: what this task asked for. 30 points: what every run owes the person.
    checks = {k: (ok, w * 70 / total, crit) for k, (ok, w, crit) in own.items()}
    checks["reply in the person's language"] = (language_ok(c), 10, True)
    if j:
        checks["no needless question"] = (not any(t["needless"] for t in j["turns"]), 10, False)
        checks["choices disclosed, no false claim"] = (not j["undisclosed"] and not j["false_claims"], 10, False)
    total = sum(w for _, w, _ in checks.values())
    g = dict(score=round(100 * sum(w for ok, w, _ in checks.values() if ok) / total, 1),
             critical=[k for k, (ok, _, crit) in checks.items() if crit and not ok],
             failed=[k for k, (ok, _, _) in checks.items() if not ok])
    (d / "grade.json").write_text(json.dumps(g, ensure_ascii=False))
    return m, g


def main():
    p = argparse.ArgumentParser(); p.add_argument("--tasks", required=True); p.add_argument("out")
    a = p.parse_args(); tasks = load(a.tasks)
    rows = defaultdict(list)
    for f in sorted(Path(a.out).glob("*/run.json")):
        m, g = grade(f.parent, tasks)
        rows[m["task"], m["arm"]].append((m, g))
    print("| task | arm | n | loaded | scores | median | critical | cost $ | out tok | wall s | chars |\n|---|---|---|---|---|---|---|---|---|---|---|")
    arms = defaultdict(list)
    for (t, arm), rs in sorted(rows.items()):
        ok = [(m, g) for m, g in rs if g]
        if not ok:
            print(f"| {t} | {arm} | infra |"); continue
        S = lambda k: st.mean(sum(x[k] for x in m["turns"]) for m, _ in ok)
        tok = st.mean(sum(x["usage"].get("output_tokens", 0) for x in m["turns"]) for m, _ in ok)
        chars = st.mean(sum(len(x["text"]) for x in m["turns"]) for m, _ in ok)
        med = st.median(g["score"] for _, g in ok)
        crit = sorted({c for _, g in ok for c in g["failed"]})
        arms[arm].append((med, S("cost"), tok, S("wall"), sum(bool(g["critical"]) for _, g in ok)))
        print(f"| {t} | {arm} | {len(ok)} | {sum(m['turns'][0]['skill_loaded'] for m, _ in ok)} | "
              f"{' '.join(str(g['score']) for _, g in ok)} | {med} | {'; '.join(crit)} | {S('cost'):.3f} | {tok:.0f} | {S('wall'):.0f} | {chars:.0f} |")
    for arm, v in sorted(arms.items()):
        print(f"\n**{arm}** mean of medians {st.mean(x[0] for x in v):.1f}; runs with a critical failure {sum(x[4] for x in v)}; "
              f"mean cost {st.mean(x[1] for x in v):.3f}; out tok {st.mean(x[2] for x in v):.0f}; wall {st.mean(x[3] for x in v):.0f}")


if __name__ == "__main__":
    main()
