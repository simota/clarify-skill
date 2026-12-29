import hashlib
import html
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NAME = "clarify"
SKILL = REPO / "skills" / NAME
SKILL_MD = SKILL / "SKILL.md"
PAGE = REPO / "docs" / "index.html"
PIN = REPO / "eval" / "rollout" / "adopted.sha256"
PAGE_COPY = re.compile(r'(<pre id="skill"><code>)(.*?)(</code></pre>)', re.S)

misses = []


def miss(where, problem):
    path = where.relative_to(REPO) if isinstance(where, Path) else where
    misses.append(f"MISS {path}: {problem}")


def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def docs():
    return [p for d in (REPO, SKILL, SKILL / "reference") for p in sorted(d.glob("*.md"))]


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


def body(skill_text):
    return re.sub(r"\A---\n.*?\n---\n+", "", skill_text, flags=re.S).strip()


def check_page(page, skill_text):
    found = PAGE_COPY.search(page)
    if not found:
        miss(PAGE, "holds no <pre id=\"skill\"> copy of the skill")
    elif html.unescape(found[2]).strip() != body(skill_text):
        miss(PAGE, "its copy of the skill differs from SKILL.md; `make adopt` rewrites it")


def check_pin():
    pinned = read(PIN).split()
    if not pinned or pinned[0] != digest():
        miss(SKILL_MD, "is not the text the rollouts evaluated (eval/rollout/adopted.sha256). "
                       "Run eval/rollout on the new text, then `make adopt`")


def digest():
    return hashlib.sha256(SKILL_MD.read_bytes()).hexdigest() if SKILL_MD.is_file() else "missing"


def adopt():
    PIN.write_text(f"{digest()}  skills/{NAME}/SKILL.md\n", encoding="utf-8")
    page = read(PAGE)
    if page:
        copy = html.escape(body(read(SKILL_MD)), quote=False)
        PAGE.write_text(PAGE_COPY.sub(lambda m: m[1] + copy + m[3], page), encoding="utf-8")
    print(f"adopted {digest()[:16]}: pin and page copy written")


def main():
    if sys.argv[1:] == ["--adopt"]:
        adopt()
        return 0
    skill_text = read(SKILL_MD)
    for path in docs():
        check_citations(path, read(path))
    check_reference_dir(skill_text)
    name = re.search(r"^name: *[\"']?([^\"'\s]*)", skill_text, re.M)
    if not name or name[1] != NAME:
        miss(SKILL_MD, f"frontmatter name is {name and name[1]!r}, the skill directory is {NAME!r}")
    page = read(PAGE)
    if page:
        check_page(page, skill_text)
    check_pin()

    if misses:
        print("\n".join(misses), file=sys.stderr)
        return 1
    print(f"ok: references resolve, SKILL.md is the evaluated text, {'page matches it' if page else 'no page'}")
    return 0


sys.exit(main())
