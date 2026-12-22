import html
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NAME = "clarify"
SKILL = REPO / "skills" / NAME
SKILL_MD = SKILL / "SKILL.md"
PAGE = REPO / "docs" / "index.html"
NUMBERS = {w: n for n, w in enumerate("three four five six seven eight nine ten".split(), 3)}
CHAIN = re.compile(r"[A-Z]+(?: → [A-Z]+)+")

misses = []


def miss(where, problem):
    path = where.relative_to(REPO) if isinstance(where, Path) else where
    misses.append(f"MISS {path}: {problem}")


def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def docs():
    return [p for d in (REPO, SKILL, SKILL / "reference") for p in sorted(d.glob("*.md"))]


def table(text, header):
    lines = iter(text.splitlines())
    for line in lines:
        if line.startswith(header):
            break
    rows = []
    for line in lines:
        if not line.startswith("|"):
            break
        if not re.match(r"\| *:?---", line):
            rows.append([re.sub(r"\*\*|`", "", cell).strip() for cell in line.strip().strip("|").split("|")])
    return rows


def outside_fences(text):
    fence = None
    for line in text.splitlines():
        mark = re.match(r" {0,3}(`{3,}|~{3,})(.*)", line)
        if fence is None:
            if mark:
                fence = mark[1]
            else:
                yield line
        elif mark and mark[1].startswith(fence) and not mark[2].strip():
            fence = None


def check_citations(path, text):
    roots = [SKILL, SKILL / "reference"] + ([REPO] if path.parent == REPO else [])
    for ref in sorted(set(re.findall(r"`(?:\./)?([A-Za-z][A-Za-z0-9._/-]*\.md)`", text))):
        if not any((root / ref).is_file() for root in roots):
            miss(path, f"cites {ref}, which does not exist" + ("" if path.parent == REPO else " inside the skill"))
    prose = "\n".join(re.sub(r"`[^`]*`", "", line) for line in outside_fences(text))
    for ref in sorted(set(re.findall(r"\]\(<?([^)# <>\n]*\.md)[)# >]", prose))):
        if "://" not in ref and not (path.parent / ref).is_file():
            miss(path, f"links to {ref}, which does not exist")
    for number, line in enumerate(text.splitlines(), 1):
        for cited in re.findall(r"`[^`]*`|\]\([^)]*\)", line):
            if "../" in cited and "://" not in cited:
                miss(path, f"line {number} cites a path through a parent directory: {cited}")


def check_reference_dir(skill_text):
    for entry in sorted((SKILL / "reference").glob("[!.]*")):
        if entry.is_dir():
            miss(entry, "is a directory; reference/ stays flat because only reference/*.md is read")
        elif f"reference/{entry.name}" not in skill_text:
            miss(entry, "exists but SKILL.md never names it")


def check_count(sources, noun, label, tabulated):
    word = re.compile(rf"(?<![A-Za-z])({'|'.join(NUMBERS)})[- ]{noun}", re.I)
    digit = re.compile(rf"(?<![0-9A-Za-z.])([0-9]+)[- ]{noun}", re.I)
    claimed = False
    for path, text in sources:
        for claim in word.findall(text) + digit.findall(text):
            claimed = True
            if (NUMBERS.get(claim.lower()) or int(claim)) != tabulated:
                miss(path, f"claims {claim} {label}, SKILL.md tabulates {tabulated}")
    if not claimed:
        miss("README.md, skills/, docs/", f"no {label} count is stated anywhere, so nothing was compared")


def check_phases(sources, skill_text, phases):
    declared = re.search(rf"^`({CHAIN.pattern})`", skill_text, re.M)
    chain = declared[1].split(" → ") if declared else []
    if not chain or chain != phases:
        miss(SKILL_MD, f"the phase chain names {chain}, the Workflow table names {phases}")
    for path, text in sources:
        for other in sorted(set(CHAIN.findall(text))):
            names = other.split(" → ")
            if set(names) & set(chain) and names != chain:
                miss(path, f"prints the phase chain {other}, SKILL.md runs {' → '.join(chain)}")


def check_page(page, skill_text, words):
    def plain(fragment):
        return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", "", fragment))).strip()

    def same(what, ours, source, theirs):
        if not theirs or ours != theirs:
            miss(PAGE, f"{what} differs from {source.relative_to(REPO)}\n  page:   {ours}\n  source: {theirs}")

    def block(pattern, text):
        found = re.search(pattern, text, re.M | re.S)
        return plain(found[1]) if found else ""

    section = re.search(r'<section id="words">.*?</section>', page, re.S)
    rows = re.findall(r"<tr><td>([^<]*)</td>", section[0]) if section else []
    same("the translation table's words", rows, SKILL_MD, words)

    grounding = re.search(r"<th>Role</th><th>Source</th>.*?</tbody>", page, re.S)
    rows = re.findall(r"<tr>(<td>.*?)</tr>", grounding[0]) if grounding else []
    same("the grounding table", [[plain(c) for c in re.findall(r"<td>(.*?)</td>", row)] for row in rows],
         SKILL / "reference" / "grounding.md", table(read(SKILL / "reference" / "grounding.md"), "| Role | Source |"))

    lock_md = SKILL / "reference" / "lock.md"
    short = re.search(r"^lock: .*$", read(lock_md), re.M)
    same("the short lock", block(r"<pre><code>(lock: .*?)</code></pre>", page),
         lock_md, re.sub(r"\s+", " ", short[0]) if short else "")

    full = re.search(r"^(## Locked instruction$.*?)^```", read(lock_md), re.M | re.S)
    same("the lock block", block(r"<pre><code>(## Locked instruction.*?)</code></pre>", page),
         lock_md, re.sub(r"\s+", " ", full[1]).strip() if full else "")


def check_triggers(words):
    detect = SKILL / "reference" / "detect.md"
    rows = table(read(detect), "| Japanese | Lands on the row |")
    if not rows:
        miss(detect, "has no trigger table, so nothing was compared")
    for trigger, word in rows:
        if word not in words:
            miss(detect, f"maps {trigger} onto row {word!r}, which the translation table does not define")


def main():
    skill_text = read(SKILL_MD)
    texts = [(path, read(path)) for path in docs()]
    for path, text in texts:
        check_citations(path, text)
    check_reference_dir(skill_text)

    page = read(PAGE)
    joined = [(path, re.sub(r"\s+", " ", text)) for path, text in texts]
    if page:
        joined.append((PAGE, re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", page))))
    phases = [row[0] for row in table(skill_text, "| Phase | Focus |")]
    words = [row[0] for row in table(skill_text, "| Word | Axis")]
    check_count(joined, "phase", "phases", len(phases))
    check_count(joined, "evaluative", "evaluative words", len(words))
    check_phases(joined, skill_text, phases)
    check_triggers(words)

    name = re.search(r"^name: *[\"']?([^\"'\s]*)", skill_text, re.M)
    if not name or name[1] != NAME:
        miss(SKILL_MD, f"frontmatter name is {name and name[1]!r}, the skill directory is {NAME!r}")
    if page:
        check_page(page, skill_text, words)

    if misses:
        print("\n".join(misses), file=sys.stderr)
        return 1
    print(f"ok: references resolve, {len(phases)} phases, {len(words)} evaluative words, page matches the skill"
          if page else f"ok: references resolve, {len(phases)} phases, {len(words)} evaluative words, no page")
    return 0


sys.exit(main())
