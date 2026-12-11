"""검토가 끝난 '누가 누구를' 문장을 앱에 넣기
python install.py who-drafts폴더 [뺄 문장 번호,쉼표]
- 소리(s{id}_n/x, q{n}_n)를 www/who/로 복사
- www/index.html의 WHO, WHOQ를 채움 (뺄 문장은 레벨 0으로 남겨서 번호가 밀리지 않게 — 앱은 레벨 0을 안 냄)"""
import json, os, re, shutil, sys
src = sys.argv[1]
drop = set(int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2].strip() else set()
root = os.path.join(os.path.dirname(__file__), "..", "..")
D = json.load(open(f"{src}/who.json", encoding="utf-8"))
out = os.path.join(root, "www", "who"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for it in D["items"]:
    if it["id"] in drop: continue
    for t in "nx": shutil.copy(f"{src}/s{it['id']}_{t}.ogg", out)
for i in range(len(D["questions"])): shutil.copy(f"{src}/q{i}_n.ogg", out)
W = [[0 if it["id"] in drop else it["lv"], it["text"], [[q["qi"], q["ans"]] + q["opts"] for q in it["qs"]]] for it in D["items"]]
p = os.path.join(root, "www", "index.html"); s = open(p, encoding="utf-8").read()
s, n = re.subn(r"const WHO=\[.*?\];const WHOQ=\[.*?\];",
               lambda m: "const WHO=" + json.dumps(W, ensure_ascii=False, separators=(",", ":")) + ";const WHOQ=" + json.dumps(D["questions"], ensure_ascii=False, separators=(",", ":")) + ";", s, count=1, flags=re.S)
assert n == 1
open(p, "w", encoding="utf-8").write(s)
print(len(W) - len(drop), "문장 넣음,", len(drop), "뺌,", len(D["questions"]), "질문")
