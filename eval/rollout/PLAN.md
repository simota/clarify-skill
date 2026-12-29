# Registered plans

# Round 1 (written before any holdout run)

Maintained by the reviser. The holdout was written by a separate agent that saw neither the candidates nor
these hypotheses; the reviser saw only counts and hashes until the decision was made.

| File | sha256 |
|---|---|
| `tasks_holdout.py` | `0f104521ef03dee9f236df805e9c30a7a000e059e359a47aa618de2836adee97` |
| `tasks_select.py` | `5f433be2ece17d0f4323a10444ca7db0f9ea9a3bf7485dca73fd1644a5dec15e` |
| `selftest.py` | `5849a3b9ef66c2c0a5e41ed5c2269c9ad2cb01fc0cf7a21602a4ad61a26fa05e` |

## Baseline, from the development tasks (15 tasks, forced invocation)

- Current skill A on the small model: 7 of 45 runs with a critical failure; without the skill (C) 8 of 45.
- On the large model all arms are near the ceiling; A costs about $0.13 a run against $0.08 for C.
- Selection is already right on 20 of 20 development prompts, so `description` is left byte-identical.

## Goal

1. Runs with a critical failure (pooled over both models): at most half of A's.
2. Cost the skill adds over C on the large model: at most half of what A adds.
3. Skill text put in front of the model: at most half of A's.

If A has no critical failure on the holdout, point 1 is reported as not demonstrated.

## Must hold (each model separately)

- Mean of task medians not below A's and not below C's minus 2.
- Runs with a critical failure not above A's.
- Agreement (`agree.py`: reading, range, check, sources) not more than 5 points below A's.
- Selection on `tasks_select.py`: recall at least 90%, false triggers at most 10%.

## Conditions

A = the skill at `3bf1483`. S, M, L = candidates (smallest; fuller judgment text; M plus the one-line lock).
C = no clarify skill. All are text only, so S/M/L also serve as the test of what each amount of text is worth.
Models `claude-opus-5-6` and `claude-haiku-5-5`, effort medium, 3 repetitions per task and arm, order shuffled
within each repetition (seed 1), new HOME, repository and mounts for every run, 420 s and 40 agent turns a message.
Invocation is forced (`/clarify …`) for this comparison; C gets the bare message.

## Choice

Among S, M, L that pass "must hold", take the smallest; a larger one replaces it only if its mean of medians
over both models is at least 2 points higher with no more critical failures. No candidate passes → A stays.
Then the chosen files, unchanged, are run without forcing (natural selection) against A on the same tasks with
the large model, and on `tasks_select.py`. Any later edit to the skill text voids this.

## Accounting

Timeouts and agent errors count as results. A run is void only if the model returned no tokens or an API/limit error;
it is kept on disk and re-run once. Scores: 70 points task probes, 30 points language, needless questions, disclosure
(`judge.py`, `claude-sonnet-5-6`, not told the arm). "Easy to read" is reported, not used to decide: its wording was
written after seeing lock lines. No repetitions are added after seeing results.

## Outcome of round 1 (see `records/round1-holdout.md`)

S and M failed "must hold" on the small model. L passed it, but missed goal 2 (it added 57% of what A adds) and
picked one of two contradicting prices in task h09, where A had asked all three times: every candidate had dropped
A's rule about conflicting requirements. L was not adopted. The set was opened and is development data from then on.

# Round 2 (written before any run on the second holdout)

| File | sha256 |
|---|---|
| second `tasks_holdout.py` (12 tasks, same separate author) | `ab82b1ab45721e964ca3d345754f1cb43ab3d466d0e3683f384ee7c9f3646c8b` |
| `tasks_select.py` (still sealed) | `5f433be2ece17d0f4323a10444ca7db0f9ea9a3bf7485dca73fd1644a5dec15e` |
| candidate T `SKILL.md` | `e36388c8d6af6b1e2598b3b742d75ab140095db1c9d8c02735fdc90ab1c1ff84` |
| candidate U `SKILL.md` | `c04822a1ab3818e2b643b5ed3b7448f4a0cd6ec8f661f295d5a4183ddfcd5814` |

Arms A, T (fuller judgment text), U (T cut to its rules), C. Goal, must-hold, conditions, choice between sizes and
accounting are those of round 1, with one addition that only makes it stricter: a candidate also fails if, on any
task and model where none of A's three runs had a critical failure, two or more of its own three did.

## Outcome of round 2 (see `records/round2-holdout.md`)

U failed "must hold" (below A's mean on the small model). T passed everything and was chosen: goals 2 (45% of the cost
A adds) and 3 were met; goal 1 was not (3 critical runs against A's 4). On the sealed selection set the large model
loaded the skill in 34 of 36 runs that called for it and 0 of 36 that did not; the small model loaded it in **0 of 36**.

A task reading in k08 was disputed. The separate author, not told which arms it affected, ruled that check and six
others too strict and wrote v3 of the grader. Every arm is re-graded with it; both results are reported.

# Round 3 (written before any run on the second selection set or any natural run of F)

The unchanged description is why the small model never loads the skill: on the development prompts a new description
took it from 3 of 10 to 10 of 10. Candidate F = T's body, byte for byte, with that description
(`SKILL.md` sha256 `2d60dbadb9568e7aa80cb364eb8fbd92d301e6321a0fe531992388acd5f75deb`). Its body's round 2 result stands.

- Selection: 30 new sealed prompts, 3 repetitions, both models, A against F. F is adopted if on each model recall is
  at least 80% and not below A's by more than 5 points, and false triggers are at most 10%. Otherwise T is kept.
- End to end, not forced: second holdout tasks, 3 repetitions, both models, arms A, F, C, grader v3. F must have a mean of
  medians not below A's and no more critical runs than A on each model. Reported with cost and time.

Round 3 inputs, fixed before the selection runs: grader v3 `7b2f296a050c6d02644109c5cf5d4b6b8eeb89f59fda8b77795ed58bfbfe94a2`,
second `tasks_select.py` `9286a0fac82d8713dea586fd2a04673661e6357c54587719caf6dcea5a6922a0`.

## Outcome of round 3

F was not adopted: end to end on the small model its mean of medians was 94.7 against A's 95.0 and it had 3 critical
runs against 2 (none of the three had loaded the skill, but the rule was registered without that exception).
Selection was cut short, first by a decoding bug in `run.py` (fixed), then by the account's usage limit, so its
numbers are partial: recall F 5/6 and 10/10, A 0/8 and 2/5 (small, large model), no false triggers in either arm.
The final configuration, T's body with the old description, was then run unforced on the large model: 36 of 36 runs
without a critical failure. That arm ran on its own, not interleaved with A and C.
