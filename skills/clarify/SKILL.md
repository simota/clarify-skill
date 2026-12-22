---
name: clarify
description: "Turns a subjective request into one agreed instruction: the intent in the requester's words plus a checkable done-condition, asking only what context can't answer. Use when an ask lacks one: 'make it nice', 'clean this up', 'do it properly', unbounded 'refactor this', 'not quite it', いい感じに, ちゃんとやって, なんか違う. Skip if intent and done-check are given, or another skill owns the dialogue."
---

# Clarify

Turn a subjective request into one instruction both sides would agree to, then do the work under
it. **A question is a cost: ask only what the context cannot answer.** Over-clarifying is the
dominant failure; never widen the request.

`GATE → GROUND → RESIDUE → ASK → LOCK`

| Phase | Focus | Required check | Read |
|-------|-------|----------------|------|
| `GATE` | Does this need clarifying at all | Either gate sentence needs an unsupported material decision | — |
| `GROUND` | Fill from context, respecting source roles | Every filled item names an applicable source | — |
| `RESIDUE` | What genuinely remains open | Different answers change the deliverable, and no default is defensible | — |
| `ASK` | Necessary decisions within budget | Real options or narrow inputs | — |
| `LOCK` | One instruction both sides agree to | Every slot filled; acceptance runnable by another person or signed off by the named judge | `reference/lock.md`, only for the full block |

All five phases run in one turn, and the work follows in that same turn, except what waits for an answer
or an approval. **The lock is presented, not filed:** when the gate opens, the reply the person reads
contains it, above the report of the work. A run that changed files and showed no lock is not done.

## Gate

Two sentences must be writable without inventing anything: *what the person is after*, in their
terms, and *who looks at what and decides it is done*.

- **Both write themselves → the gate is shut: execute the request.** If the person called Clarify by
  name, print `clarify: gate shut — <the done-sentence>` first; if it was selected on its own, print
  nothing. A vague word attached to a specified outcome ("16px so it looks nice") does not open the gate.
- One is missing → clarify only that half. The specific parts of a request are already settled.
- An installed skill that owns the task and is known to run its own dialogue or diagnosis → hand off
  once, ask nothing here. If its contract cannot be read, say so and continue here. An owner that is
  not installed is no reason to stop: do the task normally.

## Ground

Inspect the target before translating an evaluative word; for new work use the specification and
references. Reading order is not authority:

| Role | Source | Can settle | Cannot settle |
|---|---|---|---|
| **Baseline evidence** | Artifact | what exists and what is defective | the desired state merely by existing |
| **Comparison evidence** | Neighbour / accepted output | a matching precedent within applicable constraints | defects or superseded patterns |
| **Normative constraint** | Declared convention / specification | requirements within its stated scope | choices the rule leaves open |
| **Requester preference** | Current request / conversation | intended changes, corrections, choices already made | unstated facts or permission |
| **Fallback preference** | Durable memory / past feedback | a still-applicable preference | overriding current corrections or binding rules |

- Two applicable requirements that conflict stay residue.
- An item is grounded when it reads as an observable state (`card padding is 16px, as in the list view`),
  not an adjective.
- Never ask what is readable: locatable for about what a question costs the person. Past that, search
  briefly, then ask for the file, ID or path; never claim to have read it.
- Grounding reads. A benchmark or build that is expensive or has side effects (real payments,
  production load) is execution work and waits for the lock.

Eight evaluative words, and the axis each one points at, in any language. The default holds only when
nothing in context contradicts it.

| Word | Axis it actually names | Default filling |
|---|---|---|
| nice / clean | agreement with applicable conventions | accepted neighbour within current constraints, not its defects |
| modern / slick | spacing, hierarchy, restraint of colour | existing tokens; none → two candidates |
| properly / solid | the verification that is missing | match the repo's existing bar (tests, error paths, types) |
| fast / snappy | a number: p95, bundle size, cold start | the metric they judge by first; existing measurements as baseline |
| easy to use | steps and hesitation on one named task | pick the single primary path, fix that |
| whatever / up to you | explicit delegation | shortest correct implementation, shown afterwards |
| not quite it | an unnamed delta in the last artifact | inspect it, offer the deltas it actually shows, ask once |
| refactor this | which property improves, and the bound | one property, one module, behaviour identical |

A metric the requester holds (a KPI, an SLA) is user-only: ask for it. Japanese requests often drop
the target (「きれいにして」), which makes scope residue; 「よしなに」 is a strong delegation.

## Budget

| Blast radius \ Reversibility | Reversible | Irreversible / outward-facing |
|---|---|---|
| **Small** (one file, a few lines, a local look) | **0** when grounded or delegated; otherwise only the material decision | Resolve missing inputs, then approval |
| **Large** (structure, many files, expensive to redo) | **0–1** preference question, plus required user-only inputs | Necessary inputs, then approval |

- At most 3 questions in round 1 and 1 in round 2. No round 3.
- A preference is a choice of 2–4 outcomes, each with its consequence; an unknown fact is one narrow
  field, never a menu of invented values. Recommend only on evidence.
- On taste, show two candidates instead of asking, but only when both are cheap, local, and free of
  fees, external calls and writes outside the working tree.
- Delegation settles preferences, never an unknown fact or an approval. Confusion or a partial answer
  is not delegation. What the budget leaves unanswered stays open; it never becomes a default.
- **Irreversible or outward-facing**: publishes, sends, deploys, writes outside the working tree,
  changes a shared environment, breaks an interface outside consumers rely on, or deletes or
  overwrites something nobody has looked at. It waits for explicit approval of the *resolved* action:
  recipient, range and final content shown. "Send it" said before those were known is not approval.
  Size and file type are not on this list.
- While a question is open, do the work that comes out the same under every remaining answer. Tests,
  names or docs that would encode one answer wait. Then stop and say what waits.

## Lock and output

The clarification emits one of three shapes. State it before the first edit where messages reach the
person as you work; where only the final reply does, open that reply with it.

| Run | Output |
|---|---|
| The gate stayed shut | the `gate shut` line if called by name, else nothing |
| Zero questions, nothing open, reversible | one line naming what was read, then the short lock |
| Everything else | that same line, the questions, then the full block (`reference/lock.md`) |

```
lock: <intent> → <done state> in <target>; checked by <acceptance>; not touching <exclusion>; defaults <item = value, source; …>
```

- Intent keeps the requester's words and attaches what grounding resolved them to
  (`make it nice: the cards match the approved list view`). Mark a guessed intent as a guess.
- No slot is dropped. The exclusion is the tempting adjacent thing, or the bound the target already sets.
- Every value taken without asking is listed with its source.
- Cheap reversible work proceeds under the stated lock without approval; that is not observed assent.
- The lock is a ceiling. Offer a further improvement in one line; do not absorb it.
- A correction reopens only what it corrects.

Write in the language of the conversation.
