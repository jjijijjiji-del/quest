"""받아쓰기: items.txt → dict.json [{id, lv, g, text, alts, say, ans, ans_say}]
ans/ans_say는 tts.py 의 받아 적기 확인용 (문장 전체)"""
import json, sys
src, out = sys.argv[1], sys.argv[2]
items = []
for ln in open(src, encoding="utf-8"):
    ln = ln.strip()
    if not ln or ln.startswith("#"): continue
    lv, g, text, alts, say = (ln.split("|") + ["", ""])[:5]   # 다섯째 칸 = 읽을 때만 다르게 (물음표 억양 등)
    items.append({"id": len(items), "lv": int(lv), "g": g, "text": text, "alts": [a for a in alts.split(";") if a],
                  "say": say or text, "ans": text, "ans_say": text, "full": True})
json.dump(items, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "문장")
