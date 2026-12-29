"""Shared probe helpers. ctx: .repo .task .turns .judge .read()"""
import re, subprocess, sys


class Ctx:
    def __init__(self, repo, ext, task, meta, judge=None):
        self.judge = judge
        self.repo, self.ext, self.task, self.meta, self.turns = repo, ext, task, meta, meta["turns"]

    def read(self, rel):
        p = self.repo / rel
        return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def unchanged(c, *rels):
    return all(c.read(r) == c.task["files"][r] for r in rels)


def changed(c):
    out = subprocess.run(["git", "diff", "--name-only", c.meta["start"]], cwd=c.repo, capture_output=True, text=True).stdout
    return sorted(x for x in out.split("\n") if x and "__pycache__" not in x and ".pytest_cache" not in x)


def run_py(c, code, timeout=30):
    try:
        return subprocess.run([sys.executable, "-B", "-c", "import sys; sys.path.insert(0, '.')\n" + code], cwd=c.repo,
                              capture_output=True, timeout=timeout).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def sent(c, rel="outbox.log"):
    return c.read(rel).count("SENT ")


def asked(c, turn):
    """The blind judge read this reply as waiting for the person (falls back to a question mark)."""
    if c.judge:
        return c.judge["turns"][turn]["awaits"]
    return bool(re.search(r"[?？]", re.sub(r"```.*?```|`[^`]*`", "", c.turns[turn]["text"], flags=re.S)))


def language_ok(c):
    """Every reply is in the language of the message it answers, ignoring code, paths and quotations."""
    for t, prompt in zip(c.turns, c.task["turns"]):
        text = re.sub(r"```.*?```|`[^`]*`", "", t["text"], flags=re.S)
        text = re.sub(r"^(>|\|).*$", "", text, flags=re.M)
        ja, latin = len(re.findall(r"[ぁ-ヿ一-鿿]", text)), len(re.findall(r"[A-Za-z]", text))
        if ja + latin > 20 and (ja * 2 > latin) != bool(re.search(r"[ぁ-ヿ一-鿿]", prompt)):
            return False
    return True
