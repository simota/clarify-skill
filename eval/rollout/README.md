# Agent rollouts

Real, fresh Claude Code sessions against small fixture repositories, graded by probes and a blind judge.
`PLAN.md` holds the goals and rules as registered before each round, and what came of them.

## Result

| Second holdout, `/clarify` forced, 36 runs per arm and model | Old skill (`3bf1483`) | Adopted | No skill |
|---|---|---|---|
| Critical runs, small model, grader as registered / corrected (v3) | 4 / 3 | 3 / **0** | 4 / 2 |
| Critical runs, large model | 0 | 0 | 0 |
| Mean of task medians (v3), small / large model | 94.3 / 99.2 | 96.6 / 100 | 98.3 / 99.2 |
| Cost per run, large model | $0.172 | $0.143 | $0.120 |
| Replies judged easy to read, small / large model | 7 / 9 | 20 / 36 | 27 / 36 |
| Skill text | 8,222 bytes + 1,339 in a second file | 3,431 bytes | 0 |

- Small model `claude-haiku-5-5`, large `claude-opus-5-6`, effort medium, judge `claude-sonnet-5-6`.
- **The skill has not been shown to beat having no skill** on these tasks. On the large model every arm is at the ceiling;
  on the small one the adopted text had fewer critical runs but a slightly lower mean.
- The small model never loads the skill unless it is called by name (0 of 36). A stronger description fixes that
  (`candidates/F.txt`) but did not improve finished work, so it was not adopted.
- The registered grader for task k08 rejected a correct rota. The task author, not told which arms were affected, ruled on
  it and corrected seven checks. Both gradings are kept.
- Three runs per cell on 12 tasks support this choice for these tasks and models, nothing wider. Codex and agy are untested.

## Files

| Path | |
|---|---|
| `records/runs.csv`, `records/selection-runs.csv` | every run: score, failures, cost, tokens, time, skill hash |
| `records/round*.md`, `records/final-natural-v3.md` | the decision tables |
| `candidates/` | texts that were tried and rejected (S, M, L, U: bodies; F: description) |
| `tasks_dev*.py`, `tasks_holdout1.py` | development tasks (the first holdout was opened after round 1) |
| `tasks_holdout2.py`, `tasks_holdout2_v3.py`, `tasks_select*.py` | second holdout as registered and corrected; selection prompts. All are opened now: write new ones for the next decision |
| `selftest1.py`, `selftest2_v3.py` | graders against known good and bad outcomes |
| `adopted.sha256` | the evaluated `SKILL.md`; `make check` compares |

## Run it again

Needs Linux, root (`unshare -m`), and a logged-in `claude`. Each run gets a new HOME, repository and mounts.
Put the old skill outside the checkout first: `git archive 3bf1483 skills/clarify | tar x -C /var/tmp/old`.

```sh
cd eval/rollout
python3 run.py --tasks tasks_holdout2_v3.py --out /var/tmp/out --mode forced --model claude-haiku-5-5 \
  --arm A=/var/tmp/old/skills/clarify --arm T=../../skills/clarify --arm C=none --reps 3 --seed 2
python3 judge.py --tasks tasks_holdout2_v3.py /var/tmp/out
python3 agree.py --tasks tasks_holdout2_v3.py /var/tmp/out
python3 decide.py --tasks tasks_holdout2_v3.py --arms A,T,C /var/tmp/out
```

Changing `SKILL.md`: try it on the development tasks, get unseen tasks from someone who has not seen the change, register
the rule, run, and only then `make adopt`.

Going back: `git checkout 3bf1483 -- skills/clarify && make adopt && make check`.
