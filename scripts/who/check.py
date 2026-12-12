"""만든 소리를 자동으로 검사 (사람이 듣기 전에 거르기)
1) 말 사이 쉼이 너무 긴 곳: 소리가 끊긴 구간 중 가장 긴 것 (0.62배 소리 기준)
2) 같은 말 두 번 (문자문자): 받아 적은 글에 원래 문장에 없는 글자가 끼었는지 + 낱말마다 한 글자당 걸린 시간이 튀는지
3) 끝이 올라가는 말투 (갑자기 묻는 말처럼): 마지막 소리의 음 높이가 문장 평균보다 얼마나 높은지
python check.py 폴더 → 폴더/check.json"""
import json, os, re, sys, subprocess, difflib
import numpy as np, librosa
from faster_whisper import WhisperModel
src = sys.argv[1]
D = json.load(open(f"{src}/who.json", encoding="utf-8"))
asr = WhisperModel("small", device="cpu", compute_type="int8")
norm = lambda t: re.sub(r"[^가-힣]", "", t)
def load(f):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def feats(f, text):
    w = load(f); fr = 160; n = len(w) // fr
    e = np.array([np.sqrt(np.mean(w[i*fr:(i+1)*fr] ** 2)) for i in range(n)])
    v = e > e.max() * 0.04; idx = np.where(v)[0]; v = v[idx[0]:idx[-1] + 1]
    gaps = []; c = 0
    for x in v:
        if not x: c += 1
        else:
            if c: gaps.append(c * 0.01)
            c = 0
    segs, _ = asr.transcribe(w, language="ko", beam_size=5, vad_filter=False, condition_on_previous_text=False, word_timestamps=True)
    segs = list(segs); heard = " ".join(s.text for s in segs).strip()
    words = [(x.word.strip(), x.end - x.start) for s in segs for x in (s.words or [])]
    a, b = norm(text), norm(heard)
    ins = sum(j2 - j1 for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes() if op in ("insert", "replace") and (j2 - j1) > (i2 - i1))
    per = [d / max(1, len(norm(t))) for t, d in words if norm(t)]
    slow_word = round(max(per) / (np.median(per) or 1), 2) if per else 0
    f0, vflag, _ = librosa.pyin(w, fmin=120, fmax=450, sr=16000, frame_length=1024)
    f0 = f0[~np.isnan(f0)]
    rise = round(float(np.median(f0[-8:]) / np.median(f0)), 2) if len(f0) > 20 else 0
    return {"gap": round(max(gaps) if gaps else 0, 2), "heard": heard, "sim": round(difflib.SequenceMatcher(None, a, b).ratio(), 2),
            "extra": ins, "slow_word": slow_word, "rise": rise}
out = {"items": {}, "questions": {}}
for it in D["items"]:
    out["items"][str(it["id"])] = r = feats(f"{src}/s{it['id']}_n.ogg", it["text"]); print(it["id"], r, flush=True)
for i, q in enumerate(D["questions"]):
    out["questions"][str(i)] = r = feats(f"{src}/q{i}_n.ogg", q); print("q", i, r, flush=True)
json.dump(out, open(f"{src}/check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
