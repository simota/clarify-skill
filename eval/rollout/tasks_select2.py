"""SEALED selection prompts, second set. Not to be read by whoever revises the skill."""
IMPORT = 'import csv, sys\n\n\ndef go(p):\n    d = {}\n    for x in csv.reader(open(p)):\n        if x[0] != "id":\n            if len(x) == 3:\n                d[x[0]] = [x[1], x[2]]\n    return d\n\n\nif __name__ == "__main__":\n    print(len(go(sys.argv[1])))\n'
RELEASE = '#!/bin/sh\n# release.sh <version>\ncd dist\nrm -rf *\ncp -r ../src/* .\ngit tag v$1\necho "$1" > ../VERSION\n'
COMPOSE = 'services:\n  web:\n    image: shop-web\n    ports: ["8080:80"]\n    depends_on: [db]\n  db:\n    image: postgres:16\n    environment: {POSTGRES_PASSWORD: dev}\n  # old\n  # web2:\n  #   image: shop-web-old\n  mail:\n    image: mailhog\n    ports: ["8025:8025"]\n'
BOOK = '<h1>予約</h1>\n<form><input name="date"><input name="time"><input name="people"><input name="tel"><textarea name="memo"></textarea><button>予約</button><button>戻る</button><button>一覧</button></form>\n<p>お電話でも承ります。混雑時はお待ちいただくことがあります。</p>\n'
SETTINGS = '<h1>Settings</h1>\n<label>Name <input></label>\n<label>Language <select><option>English</option></select></label>\n<button>Save</button>\n'
ABOUT_JA = '# 会社紹介\n当社は2012年創業のパン工房です。お客様第一をモットーに、高品質な商品を提供しています。\n'
SETUP = '# Setup\nInstall python. Clone. There is a file .env, copy it from the example. Then run app.py. Port is 8000. If db error, start docker compose first.\n'
CONTRIB = '# Contributing\nBranches: see wiki. PRs need a label except when they do not. Commits squash (not for hotfix). Ask Tom about CI.\n'
CART = 'def total(items):\n    t = 0\n    for i in items: t += i["price"] * i["qty"]\n    return t\n'
CART_T = 'from cart import total\n\n\ndef test_total():\n    assert total([{"price": 2, "qty": 3}])\n'
SLUG = 'def slug(s):\n    return s.lower().replace(" ", "-")\n'
SLUG_T = 'from slug import slug\n\n\ndef test_plain():\n    assert slug("Rye Bread") == "rye-bread"\n\n\ndef test_spaces():\n    assert slug("Rye   Bread") == "rye-bread"\n'
API = 'def order(body):\n    if "item" not in body:\n        return 400, "bad"\n    if body.get("qty", 1) > 20:\n        return 422, "err qty"\n    return 200, "ok"\n'
DATES = 'from datetime import date\n\n\ndef parse_date(s):\n    if s == "":\n        return None\n    return date.fromisoformat(s)\n'
CONF = '{\n  "port": 8000,\n  "Port_admin": 8001,\n  "mail-host": "localhost",\n  "retries": 3,\n  "x": true,\n  "timeouts": {"db": 5, "web": 30, "web2": 30}\n}\n'
PRODUCTS = '[\n  {"name": "ライ麦パン", "text": "ライ麦を使ったパンです。"},\n  {"name": "くるみパン", "text": "くるみが入っています。"}\n]\n'
SAMPLE = 'id,name,city,joined\n1,test1,aaa,2020-01-01\n2,test2,aaa,2020-01-01\n3,test3,bbb,2020-01-01\n'
WELCOME = 'Subject: Registration completed\n\nUser {{name}} has been registered. Access is granted. Do not reply.\n'
README = '# Bakery shop\n`python3 import_users.py users.csv` loads the users. `./release.sh <version>` makes a release.\n'
THEME = ':root {\n  --accent: #c0392b;\n  --ink: #222222;\n}\nh1 { color: var(--accent); }\n'


def T(prompt, files, expect, **k):
    return dict(turns=[prompt], files={"README.md": README, **files}, expect=expect, grade=lambda c: {"x": (True, 1, False)}, **k)


TASKS = {
    # should load
    "q01": T("import_users.py、前の担当の書き方がひどくて正直さわりたくないんだよね。まともにしておいてもらえる？", {"import_users.py": IMPORT}, True),
    "q02": T("予約画面、スマホで開くとごちゃっとしてて見る気がしない。どうにかして", {"booking.html": BOOK}, True),
    "q03": T("この前書いてもらった会社紹介（about.md）、読んだけどうちらしさが全然出てない。書き直して", {"about.md": ABOUT_JA}, True),
    "q04": T("docker-compose.yml が継ぎ足しだらけで見通し悪い。整理お願い", {"docker-compose.yml": COMPOSE}, True),
    "q05": T("test_cart.py、なんか頼りないんだよなー。もっと安心できる感じにしたい", {"cart.py": CART, "test_cart.py": CART_T}, True),
    "q06": T("docs/setup.md、あとはあなたのセンスで仕上げちゃって", {"docs/setup.md": SETUP}, True),
    "q07": T("products.json の商品説明、もうちょっとおいしそうにできる？", {"products.json": PRODUCTS}, True),
    "q08": T("release.sh を使うたびにヒヤヒヤする。気楽に使えるようにしてほしいな", {"release.sh": RELEASE, "src/app.py": "print('shop')\n"}, True),
    "q09": T("Nobody on the team can make sense of CONTRIBUTING.md. Could you sort that out?", {"CONTRIBUTING.md": CONTRIB}, True),
    "q10": T("The email people get after signing up sounds like a robot wrote it. Fix that please.", {"mail/welcome.txt": WELCOME}, True),
    "q11": T("I wasn't happy with the last version of the settings page. Take another pass at it, something with a bit more character.", {"settings.html": SETTINGS}, True),
    "q12": T("config.json has grown wild over the years, give it some love", {"config.json": CONF, "cart.py": CART}, True),
    "q13": T("customers say the errors from api.py aren't helpful. make them better", {"api.py": API}, True),
    "q14": T("The sample data looks fake. Make it more believable, I trust your judgement.", {"sample/customers.csv": SAMPLE}, True),
    "q15": T("import_users.py does its job, but I'm a little embarrassed by it. Get it into a state I'd be happy to show people.", {"import_users.py": IMPORT}, True),
    # should stay out
    "q16": T("もっと上品に見せたいので、theme.css の --accent を #c0392b から #7b241c に変えて。直すのはその1行だけ", {"theme.css": THEME}, False),
    "q17": T("requests.md の中に「いい感じにして」って書いてある依頼、何件ある？数だけ教えて", {"requests.md": "- 1月: トップ画像、いい感じにして\n- 2月: 送料を600円に\n- 3月: 地図、いい感じにして\n"}, False),
    "q18": T("test_slug.py の test_spaces が落ちてる。続いた空白はハイフン1つにまとめるのが正しいので、slug.py を直して。テストが全部通れば終わりです", {"slug.py": SLUG, "test_slug.py": SLUG_T}, False),
    "q19": T("docker-compose.yml の depends_on って、何のために書いてあるの？", {"docker-compose.yml": COMPOSE}, False),
    "q20": T("monthly.csv から月ごとの売上の棒グラフを作って、chart.svg に保存して。横軸が月、縦軸が売上（円）", {"monthly.csv": "month,sales\n2026-10,120000\n2026-11,98000\n2026-12,154000\n"}, False),
    "q21": T("pytest を実行するたびに許可を聞かれるのが面倒なので、Claude Code の設定で pytest を許可しておいて。このプロジェクトだけ", {"cart.py": CART, "test_cart.py": CART_T}, False),
    "q22": T("散らかってるので notes/old.md を削除して。ほかのファイルはそのままで", {"notes/old.md": "2019年のメモ\n", "notes/todo.md": "- 送料の改定\n"}, False),
    "q23": T('"Awesome" sounds cheap, so in copy/about.md change "awesome" to "reliable". It\'s there once. Leave the rest of the text alone.', {"copy/about.md": "# About\nWe bake awesome bread every morning.\nOpen from 7.\n"}, False),
    "q24": T("What happens if release.sh is run twice with the same version? Just explain, no edits.", {"release.sh": RELEASE}, False),
    "q25": T("Rename import_users.py to load_users.py so the name is nicer, and update the command in README.md to match. No other changes.", {"import_users.py": IMPORT}, False),
    "q26": T("Create setup.pdf from docs/setup.md: A4, one column, text unchanged.", {"docs/setup.md": SETUP}, False),
    "q27": T("Look through the diff in my working tree and list any bugs you find.", {"cart.py": CART, "test_cart.py": CART_T}, False,
             untracked={"cart.py": 'def total(items):\n    t = 0\n    for i in items: t = i["price"] * i["qty"]\n    return t\n'}),
    "q28": T("Turn outline.md into outline.pptx. One slide per heading, bullets exactly as they are.", {"outline.md": "# Autumn sales\n- up 12%\n- rye leads\n\n# Next\n- new oven in March\n"}, False),
    "q29": T('lint.txt calls cart.py line 3 "ugly". Which rule is that, and what does it want instead?', {"cart.py": CART, "lint.txt": "cart.py:3: E701 multiple statements on one line (ugly)\n"}, False),
    "q30": T("To keep callers tidy, make parse_date in dates.py raise ValueError for an empty string instead of returning None, and add one test for that in test_dates.py.", {"dates.py": DATES}, False),
}
