"""문장 안에서 한 부분만 빨라지는 곳 찾기: faster-whisper 단어 시간으로 어절마다 초당 글자 수를 재서
같은 문장 가운데값보다 확 빠른 어절을 표시함
python word_rate.py 소리폴더 문장.json 태그(n) 결과.json [번호들]"""
import json, re, sys, statistics
from faster_whisper import WhisperModel
d, js, tag, out = sys.argv[1:5]
only = set(int(x) for x in sys.argv[5].split(",")) if len(sys.argv) > 5 and sys.argv[5] else None
m = WhisperModel("small", device="cpu", compute_type="int8")
syl = lambda s: len(re.findall(r"[가-힣]", s))
R = {}
for it in json.load(open(js, encoding="utf-8"))["items"]:
    if only and it["id"] not in only: continue
    segs, _ = m.transcribe(f"{d}/s{it['id']}_{tag}.ogg", language="ko", word_timestamps=True, beam_size=5,
                           initial_prompt=it["text"])
    W = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in segs for w in s.words]
    rates = [syl(w) / max(e - s, 0.05) for w, s, e in W if syl(w)]
    med = statistics.median(rates) if rates else 0
    words = [{"w": w, "s": s, "e": e, "r": round(syl(w) / max(e - s, 0.05), 2), "x": round(syl(w) / max(e - s, 0.05) / med, 2) if med else 0} for w, s, e in W if syl(w)]
    R[it["id"]] = {"text": it["text"], "med": round(med, 2), "words": words, "fast": [x["w"] for x in words if x["x"] >= 1.3 and syl(x["w"]) >= 2]}
    print(it["id"], R[it["id"]]["fast"], [(x["w"], x["x"]) for x in words], flush=True)
json.dump(R, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
