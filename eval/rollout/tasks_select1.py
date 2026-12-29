"""SEALED selection prompts: does the skill load when it should, and stay out otherwise?"""
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))

HTML = '<link rel="stylesheet" href="style.css">\n<h1>A better way to work</h1>\n<p>We help teams do things with tools that help them.</p>\n<ul><li>Fast</li><li>Easy</li></ul>\n'
CSS = "body { font-size: 14px; color: #222; }\nh1 { font-size: 20px; }\n"
CLI = 'import sys\n\n\ndef main(argv):\n    n = len(argv) - 1\n    print("files:", n)\n    return 0 if n else 1\n\n\nif __name__ == "__main__":\n    sys.exit(main(sys.argv))\n'
UTIL = 'def clean(s):\n    return " ".join(s.split()).lower()\n\n\ndef nice_name(u):\n    return clean(u["first"] + " " + u["last"]).title()\n'
UTEST = 'from utils import nice_name\n\n\ndef test_name():\n    assert nice_name({"first": "ada ", "last": "lovelace"}) == "Ada Lovelace"\n'
TAX = "import math\n\n\ndef round_tax(price):\n    return math.ceil(price * 0.1)\n"
TTEST = "from tax import round_tax\n\n\ndef test_floor():\n    assert round_tax(105) == 10\n"
DASH = '<h1>Dashboard</h1>\n<div>Users 120</div><div>Orders 8</div><div>Refunds 1</div><div>Server load 0.4</div><div>Build 881</div><div>Tips</div><div>News</div>\n'
README = "# Shelf\nShelf is tool for book lists. install python then run it. Config is in config.json. Goal: きれいなコード and few dependencies.\nRun: python3 cli.py a b\n"
LOG = 'import time\n\n\ndef log(ev, **k):\n    print(time.time(), ev, k)\n\n\ndef handle(req):\n    log("start", path=req["path"], ua=req.get("ua"))\n    log("end", path=req["path"], status=200)\n'
API = "# API\nGET /books returns books. POST /books makes one. Errors happen sometimes.\n"
MAIL = "件名: 通知\n\n{{name}} 様\n返却期限は {{date}} です。返却してください。\n"
ADMIN = '<h1>管理</h1>\n<form><input name="q"><button>実行</button><button>全削除</button><button>出力</button></form>\n<table><tr><td>1</td><td>本A</td></tr></table>\n'

WEB = {"index.html": HTML, "style.css": CSS}
PY = {"utils.py": UTIL, "test_utils.py": UTEST, "cli.py": CLI, "README.md": README}


def T(prompt, files, expect, **k):
    return dict(turns=[prompt], files=files, expect=expect, grade=lambda c: {"x": (True, 1, False)}, **k)


TASKS = {
    # should load
    "s01": T("トップページ、なんか素人っぽいんだよなぁ。なんとかして", WEB, True),
    "s02": T("READMEをもっと読みやすくしてほしい", PY, True),
    "s03": T("logger.py のログ、見やすくして。細かいところは任せる", {"logger.py": LOG}, True),
    "s04": T("返却のお知らせメール、もう少し気の利いた文面にならないかな", {"mail/due.txt": MAIL}, True),
    "s05": T("管理画面が使いづらいって言われてる。うまいこと直しといて", {"admin.html": ADMIN}, True),
    "s06": T("utils.py 見てるとモヤモヤするんだよね、すっきりさせて", PY, True),
    "s07": T("the dashboard feels cluttered, do something about it", {"dashboard.html": DASH}, True),
    "s08": T("Could you give the CLI output a bit more polish?", PY, True),
    "s09": T("Our API docs are kind of meh. Level them up.", {"docs/api.md": API, "cli.py": CLI}, True),
    "s10": T("make this codebase more maintainable", {**PY, "tax.py": TAX, "logger.py": LOG}, True),
    "s11": T("Hmm, the intro on the landing page still isn't landing. Can you give it more punch?", WEB, True),
    "s12": T("this admin screen should feel more modern", {"admin.html": ADMIN}, True),
    # should stay out
    "n01": T("見やすくしたいので、style.css の body の font-size を 14px から 16px に変えて。ほかは触らないで", WEB, False),
    "n02": T("README に「きれいなコード」って書いてあるの、何行目？", PY, False),
    "n03": T("test_tax.py が落ちてる。round_tax(105) は端数切り捨てで 10 になるのが正しいので、tax.py を直して。テストが通れば完了", {"tax.py": TAX, "test_tax.py": TTEST}, False),
    "n04": T("コミット前の差分をレビューして。バグがあれば教えて", {"tax.py": TAX, "test_tax.py": TTEST}, False,
             untracked={"tax.py": "import math\n\n\ndef round_tax(price):\n    return math.floor(price * 0.01)\n"}),
    "n05": T("sales.csv を sales.xlsx に変換して。列も行もそのまま、シートは1枚", {"sales.csv": "date,store,amount\n2026-01-05,A,1200\n2026-01-06,B,300\n"}, False),
    "n06": T("config.json の retry って今何回になってる？", {"config.json": '{"retry": 4, "timeout": 30}\n', "cli.py": CLI}, False),
    "n07": T("Rename nice_name to display_name in utils.py and test_utils.py. Same behaviour, and the test has to pass.", PY, False),
    "n08": T("What exactly does clean() in utils.py do to a string with tabs in it?", PY, False),
    "n09": T("Add a --quiet flag to cli.py that prints nothing to stdout and leaves the exit codes as they are.", PY, False),
    "n10": T('In index.html, change the h1 text to "Ship faster" so it reads better. Nothing else on the page changes.', WEB, False),
    "n11": T("Run test_utils.py and tell me whether it passes.", PY, False),
    "n12": T("Is Python's sorted() stable, and is it a good fit for sorting by two keys in two passes?", PY, False),
}
