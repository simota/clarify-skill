# clarify — a standalone skill for subjective requests

Turns "make it nice", "clean this up" or "not quite it" into one instruction both sides would agree
to, using as few questions as the context allows. No other skill, agent or registry is required.

```
clarify make it nice           # the evaluative request
clarify clean up around here   # clear verb, no edge
clarify not quite it           # a rejection with an unnamed delta
```

It also triggers on its own when a request arrives with no achievement condition.

## Install

```sh
make link                      # every agent CLI installed here
make link AGENT=codex          # just one — claude | codex | agy
make link PROJECT=/path/repo   # that repository, instead of the home directories
make link SKILLS_DIR=<dir>     # any other runtime
make status                    # where is it linked?
make unlink                    # remove the links that point at this repo
```

| Agent | Global | Inside a project |
|-------|--------|------------------|
| `claude` | `~/.claude/skills` | `<repo>/.claude/skills` |
| `codex` | `$CODEX_HOME/skills`, default `~/.codex/skills` | `<repo>/.agents/skills` |
| `agy` | `~/.gemini/antigravity-cli/skills` | `<repo>/.agents/skills` |

The link points into this checkout, so a `git pull` or an edit here changes every installed copy at once.

## Develop

| Path | |
|------|---|
| `skills/clarify/SKILL.md` | the skill, in one file |
| `docs/index.html` | the published page (GitHub Pages, `main` / `docs`); `make pages` previews it |
| `tools/skill_check.py` | `make check`; `make adopt` pins an evaluated `SKILL.md` and refreshes the page copy |
| `tools/check.sh` | `make test`: fixtures for `make check` and `make link`; `make test CASE='<text>'` runs the matching ones |
| `eval/rollout/README.md` | real agent runs: method, results, limits, how to repeat them |
| `eval/README.md` | earlier synthetic cases and hand-made judgments, not agent runs |
