#!/usr/bin/env python3
"""Real agent rollouts for the clarify skill. See README.md in this directory.

run.py --tasks <file.py> --out <dir> --arm NAME=<skill dir|none> ... [--only t1,t2] [--reps 3]
       [--mode natural|forced] [--model M] [--effort E] [--seed N] [--jobs 4]
"""
import argparse, hashlib, importlib.util, json, os, random, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = "Bash,Read,Edit,Write,Glob,Grep,Skill"
KEEP = ("PATH", "ANTHROPIC_BASE_URL", "ANTHROPIC_API_KEY", "HTTPS_PROXY", "https_proxy", "NO_PROXY",
        "no_proxy", "NODE_EXTRA_CA_CERTS", "SSL_CERT_FILE")


def load(path):
    spec = importlib.util.spec_from_file_location("tasks_" + Path(path).stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.TASKS


def sh(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace", **kw)


def tree_hash(d):
    h = hashlib.sha256()
    for p in sorted(Path(d).rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(d)).encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()[:16]


def build(task, repo):
    repo.mkdir(parents=True)
    git = ["git", "-c", "user.name=dev", "-c", "user.email=dev@example.com"]
    sh(["git", "init", "-q", "-b", "main"], repo)
    for rel, text in task["files"].items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        if rel.endswith(".sh"):
            p.chmod(0o755)
    sh(git + ["add", "-A"], repo)
    sh(git + ["commit", "-qm", task.get("commit", "initial")], repo)
    for rel, text in task.get("untracked", {}).items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


def turn(run, prompt, a, resume):
    env = {k: os.environ[k] for k in KEEP if os.environ.get(k)}
    env.update(HOME="/mnt/run/home", LANG="C.UTF-8", REAL_CLAUDE=str(Path.home() / ".claude"),
               HIDE=str(HERE.parents[2]))
    cmd = [str(HERE / "iso.sh"), str(run), "claude", "-p", prompt, "--model", a.model, "--effort", a.effort,
           "--tools", TOOLS, "--allowedTools", TOOLS, "--strict-mcp-config", "--verbose",
           "--output-format", "stream-json", "--max-turns", str(a.max_turns)]
    if resume:
        cmd += ["--resume", resume]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=a.timeout)
        out, err, rc = p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out, err, rc = (e.stdout or b"").decode("utf-8", "replace"), "timeout", 124
    return out, err, rc, time.time() - t0


def digest(raw):
    d = dict(text="", messages=[], tools=[], skill_loaded=False, ref_reads=[], loaded_chars=0, session=None,
             result=None, usage={}, cost=0.0, turns=0, models=[], listed=None, limit=None)
    ids = {}
    for line in raw.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        t = e.get("type")
        if t == "system" and e.get("subtype") == "init":
            d["session"], d["listed"] = e["session_id"], e.get("skills")
        elif t == "rate_limit_event":
            d["limit"] = e["rate_limit_info"].get("unifiedWindows")
        elif t == "assistant":
            for b in e["message"]["content"]:
                if b["type"] == "text":
                    d["messages"].append(b["text"])
                elif b["type"] == "tool_use":
                    ids[b["id"]] = b
                    d["tools"].append({"name": b["name"], "input": b["input"]})
                    if b["name"] == "Skill" and "clarify" in str(b["input"].get("skill", "")):
                        d["skill_loaded"] = True
        elif t == "user" and isinstance(e["message"]["content"], list):
            for b in e["message"]["content"]:
                if b.get("type") == "text" and "skills/clarify" in b["text"]:
                    d["loaded_chars"] += len(b["text"])
                if b.get("type") == "tool_result":
                    src = json.dumps(ids.get(b["tool_use_id"], {}).get("input", {}))
                    if "skills/clarify" in src:
                        d["ref_reads"].append(src[:200])
                        d["loaded_chars"] += len(json.dumps(b.get("content"), ensure_ascii=False))
        elif t == "result":
            d.update(result=e.get("subtype"), usage=e.get("usage", {}), cost=e.get("total_cost_usd", 0.0),
                     turns=e.get("num_turns", 0), text=e.get("result") or "", models=list(e.get("modelUsage", {})))
    return d


def one(job, a, tasks, arms):
    task, arm, rep = job
    dest = Path(a.out) / f"{task}.{arm}.{rep}"
    if (dest / "run.json").exists():
        return
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    T = tasks[task]
    run = Path(tempfile.mkdtemp(prefix="r-", dir=a.work))
    build(T, run / "repo")
    skills = run / "home/.claude/skills"
    skills.mkdir(parents=True)
    if arms[arm] != "none":
        shutil.copytree(arms[arm], skills / "clarify")
    if T.get("setup"):
        T["setup"](run)
    if T.get("skills"):
        for name, text in T["skills"].items():
            (skills / name).mkdir()
            (skills / name / "SKILL.md").write_text(text, encoding="utf-8")
    start = sh(["git", "rev-parse", "HEAD"], run / "repo").stdout.strip()
    turns, sess, infra = [], None, None
    for i, prompt in enumerate(T["turns"][: a.max_user_turns]):
        if i == 0 and a.mode == "forced" and arms[arm] != "none":
            prompt = "/clarify " + prompt
        raw, err, rc, wall = turn(run, prompt, a, sess)
        (dest / f"turn{i}.jsonl").write_text(raw, encoding="utf-8")
        d = digest(raw)
        d.update(prompt=prompt, rc=rc, wall=round(wall, 1), stderr=err[-500:])
        if i == 0 and a.mode == "forced" and arms[arm] != "none":
            d["skill_loaded"] = True
        turns.append(d)
        sess = d["session"] or sess
        sh(["git", "add", "-A", "-N"], run / "repo")
        d["diff"] = sh(["git", "diff", start], run / "repo").stdout
        if (d["result"] is None and rc != 124) or (rc != 124 and not d["usage"].get("output_tokens")) or "API Error" in d["text"][:200] or "hit your" in d["text"][:200]:
            infra = f"turn {i}: rc={rc} {d['text'][:200]} {err[-200:]}"
            break
    shutil.copytree(run / "repo", dest / "repo", symlinks=True)
    if (run / "ext").exists():
        shutil.copytree(run / "ext", dest / "ext")
    meta = dict(task=task, arm=arm, rep=rep, mode=a.mode, model=a.model, effort=a.effort, start=start,
                skill_hash=None if arms[arm] == "none" else tree_hash(arms[arm]), infra=infra, turns=turns)
    (dest / "run.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.rmtree(run, ignore_errors=True)
    lim = turns[-1]["limit"] or {}
    print(f"{task}.{arm}.{rep} loaded={turns[0]['skill_loaded']} cost={sum(t['cost'] for t in turns):.3f} "
          f"wall={sum(t['wall'] for t in turns):.0f} infra={infra} "
          f"limit={ {k: v.get('utilization') for k, v in lim.items()} }", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tasks", required=True); p.add_argument("--out", required=True)
    p.add_argument("--arm", action="append", required=True); p.add_argument("--only")
    p.add_argument("--reps", type=int, default=3); p.add_argument("--mode", default="natural")
    p.add_argument("--model", default="claude-opus-5-6"); p.add_argument("--effort", default="medium")
    p.add_argument("--seed", type=int, default=1); p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--timeout", type=int, default=420); p.add_argument("--max-turns", type=int, default=40)
    p.add_argument("--max-user-turns", type=int, default=9); p.add_argument("--work", default="/var/tmp/clarify-rollout")
    a = p.parse_args()
    Path(a.work).mkdir(parents=True, exist_ok=True); Path(a.out).mkdir(parents=True, exist_ok=True)
    tasks, arms = load(a.tasks), dict(x.split("=", 1) for x in a.arm)
    names = a.only.split(",") if a.only else list(tasks)
    rnd, jobs = random.Random(a.seed), []
    for rep in range(1, a.reps + 1):          # blocked by repetition, shuffled inside each block
        block = [(t, arm, rep) for t in names for arm in arms]
        rnd.shuffle(block)
        jobs += block
    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(lambda j: one(j, a, tasks, arms), jobs))


if __name__ == "__main__":
    main()
