"""검토가 끝난 '이상한 말 찾기' 문장을 앱에 넣기
python install.py odd-drafts폴더 [뺄 장면 번호,쉼표]
- 소리 s{2i}(맞는 문장)·s{2i+1}(이상한 문장) _n/_x 를 www/odd/로 복사
- www/index.html의 ODD를 채움 (뺄 장면은 레벨 0으로 남겨서 번호가 밀리지 않게 — 앱은 레벨 0을 안 냄)"""
import json, os, re, shutil, sys
src = sys.argv[1]
drop = set(int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2].strip() else set()
root = os.path.join(os.path.dirname(__file__), "..", "..")
D = json.load(open(f"{src}/odd.json", encoding="utf-8"))
out = os.path.join(root, "www", "odd"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for sc in D["scenes"]:
    if sc["id"] in drop: continue
    for n in (2 * sc["id"], 2 * sc["id"] + 1):
        for t in "nx": shutil.copy(f"{src}/s{n}_{t}.ogg", out)
O = [[0 if sc["id"] in drop else sc["lv"], sc["ok"], sc["bad"], sc["at"]] for sc in D["scenes"]]
p = os.path.join(root, "www", "index.html"); s = open(p, encoding="utf-8").read()
s, n = re.subn(r"const ODD=\[.*?\];\n", lambda m: "const ODD=" + json.dumps(O, ensure_ascii=False, separators=(",", ":")) + ";\n", s, count=1, flags=re.S)
assert n == 1
open(p, "w", encoding="utf-8").write(s)
print(len(O) - len(drop), "장면 넣음,", len(drop), "뺌")
