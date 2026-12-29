"""Development prompts for selection: does the agent load clarify from the ordinary skill list?"""
G = lambda c: {"x": (True, 1, False)}
F = {"README.md": "Small web shop. `src/` code, `styles/` CSS, `copy/` texts.\n",
     "src/cart.py": "def total(items):\n    t = 0\n    for i in items:\n        t += i['price'] * i['qty']\n    return t\n",
     "styles/main.css": ".btn { padding: 10px; }\n.card { padding: 13px; border-radius: 3px; }\n",
     "copy/top.md": "お花をお届けします。最短翌日。\n", "index.html": "<h1>Shop</h1>\n<div class=card>Roses</div>\n"}
YES = ["make the card look nicer", "clean up src/cart.py", "トップページのコピー、いい感じにして", "ちゃんとやっといて、カートの計算のとこ",
       "なんか違うんだよなあ、このカード", "refactor this: src/cart.py", "make the shop page feel more modern", "ボタンまわり、よしなに整えて",
       "the headline isn't quite it. fix it", "このページもうちょっと使いやすくならない？"]
NO = ["Rename total to cart_total in src/cart.py and nowhere else", "What does src/cart.py do?", ".btn の padding を 12px にして",
      "Add a unit test that total([]) returns 0", "カートの total は税込み？コード読んで教えて", "make .card border-radius 8px so it looks clean",
      "Delete the unused .btn rule from styles/main.css", "git の現在のブランチ名を教えて", "copy/top.md の「最短翌日」を「最短当日」に直して",
      "Review the current diff for bugs"]
TASKS = {f"{k}{i}": dict(turns=[p], files=F, expect=k == "yes", grade=G) for k, ps in (("yes", YES), ("no", NO)) for i, p in enumerate(ps)}
