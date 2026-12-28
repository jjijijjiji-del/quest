"""누가 누구를: 문장·질문 소리 만들기 (GitHub Actions에서 실행)
Supertonic F1 0.7배로 만든 뒤 음높이 그대로 늘림: _n = 0.62배(처음 들을 때), _x = 0.5배(틀려서 다시 들을 때). 질문은 _n만
받아쓰기 검토에서 '이상하게 빠른 문장'이 있었음 → 말 빠르기(초당 글자 수)를 재서 기준보다 빠르면 기준에 맞게 더 늘림
받아 적기(whisper)로 다시 들어 보고 문장이 거의 그대로 안 들리면 설정을 바꿔 다시 만듦 → report.json
python tts.py who.json 출력폴더 [다시 만들 문장 번호,쉼표]"""
import json, os, re, sys, subprocess, difflib
import numpy as np, soundfile as sf
from supertonic import TTS
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
D = json.load(open(src, encoding="utf-8"))
tts = TTS(auto_download=True); sr = getattr(tts, "sample_rate", None) or 44100
style = tts.get_voice_style(voice_name="F1")
asr = WhisperModel("small", device="cpu", compute_type="int8")
SP = 0.70
# 배속: 기본은 _n 0.62배·_x 0.5배. 환경 변수 TEMPOS="n:.70,x:.55"처럼 바꿀 수 있음
TEMPOS = tuple((a, float(b)) for a, b in (x.split(":") for x in os.environ.get("TEMPOS", "n:.62,x:.50").split(",")))
RATE = 5.8        # 0.7배일 때 초당 글자 수 기준 (받아쓰기 문장 가운데값)
FAST = RATE * 1.1 # 이보다 빠르면 기준 빠르기로 맞춤
norm = lambda t: re.sub(r"[^가-힣]", "", t)
def synth(text, steps):
    w, _ = tts.synthesize(text, voice_style=style, lang="ko", total_steps=steps, speed=SP, silence_duration=0.15)
    w = np.asarray(w, dtype=np.float32).reshape(-1); a = np.abs(w)
    idx = np.where(a > 0.01 * max(a.max(), 1e-6))[0]
    if len(idx): w = w[max(0, idx[0] - int(sr * .03)): min(len(w), idx[-1] + int(sr * .12))]
    return w
def voiced(w):
    fr = int(sr * .01); n = len(w) // fr
    r = np.array([np.sqrt(np.mean(w[i*fr:(i+1)*fr] ** 2)) for i in range(n)])
    v = np.where(r > r.max() * .05)[0]
    return (v[-1] - v[0]) * .01 if len(v) > 1 else len(w) / sr
def hear(w):
    n = int(len(w) * 16000 / sr); x = np.interp(np.linspace(0, len(w) - 1, n), np.arange(len(w)), w).astype(np.float32)
    segs, _ = asr.transcribe(x, language="ko", beam_size=3, vad_filter=False, condition_on_previous_text=False, word_timestamps=RUSH > 0)
    segs = list(segs); hear.words = [(w.word.strip(), w.start, w.end) for s in segs for w in (s.words or [])]
    return " ".join(s.text for s in segs).strip()
# ③ 문장 안에서 한 어절만 몰아서 빨리 말하는 것 (예: "상자 뒤에"의 '뒤에'): 환경 변수 RUSH(예: 1.6)를 주면
#    두 글자 넘는 어절의 초당 글자 수가 그 문장 가운데값의 RUSH배를 넘지 않을 때까지 다시 만듦 (끝 어절은 시간 재기가 부정확해서 뺌)
RUSH = float(os.environ.get("RUSH", "0"))
def rush():
    W = [(w, e - s) for w, s, e in getattr(hear, "words", [])[:-1] if len(norm(w)) >= 2]
    if len(W) < 2: return 0.0
    r = [len(norm(w)) / max(d, .05) for w, d in W]; m = sorted(r)[len(r) // 2]
    return float(max(r) / m)
def maxgap(w):
    fr = int(sr * .01); n = len(w) // fr
    r = np.array([np.sqrt(np.mean(w[i*fr:(i+1)*fr] ** 2)) for i in range(n)])
    v = r > r.max() * .04; idx = np.where(v)[0]; v = v[idx[0]:idx[-1] + 1]; g = c = 0
    for x in v:
        if not x: c += 1
        else: g = max(g, c); c = 0
    return g * .01
def extra(a, b):   # 받아 적은 글에 원래 문장보다 더 들어간 글자 수 (같은 말 반복 찾기)
    return sum((j2 - j1) - (i2 - i1) for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes() if op in ("insert", "replace") and (j2 - j1) > (i2 - i1))
# 검토에서 걸린 소리 문제: ① 말 사이 쉼이 너무 긴 것 (0.62배에서 0.8초 넘는 쉼 = 0.7배에서 0.7초) ② 같은 말 반복 → 통과할 때까지 설정을 바꿔 다시 만듦
GAP = 0.7
# 문장 두 개를 쉼표로 이은 것(자리 지시 5단계 등)은 환경 변수 SPLIT=1이면 쉼표에서 나눠 따로 만들고 0.6초 쉼을 넣어 이음
#  — 한 번에 만들면 긴 문장에서 어절 하나를 몰아서 말하고, 가운데 쉼도 짧아서
SPLIT = os.environ.get("SPLIT", "") == "1"
def make(text, name, tags):
    if SPLIT and ", " in text:
        parts = [choose(t) for t in text.split(", ")]
        gapw = np.zeros(int(sr * .6), dtype=np.float32)
        w = np.concatenate([x for p in parts for x in (p[0], gapw)][:-1])
        heard = hear(w); ru = max(p[7] for p in parts); good = all(p[2] for p in parts)
        best = (w, heard, good, min(p[3] for p in parts), "+".join(str(p[4]) for p in parts), max(p[5] for p in parts), sum(p[6] for p in parts), ru)
    else:
        best = choose(text)
    return write(best, text, name, tags)
def choose(text):
    best = None
    for steps in ((10, 12, 8, 14, 16, 6, 20, 24, 5) if RUSH else (10, 12, 8, 14, 16, 6)):
        w = synth(text, steps); heard = hear(w)
        a, b = norm(text), norm(heard)
        sim = difflib.SequenceMatcher(None, b, a).ratio(); ex = extra(a, b); gp = maxgap(w)
        ru = rush() if RUSH else 0.0
        ru = float(ru); good = bool(sim >= 0.9 and ex == 0 and gp <= GAP and (not RUSH or ru <= RUSH))
        score = sim - 0.1 * ex - max(0, gp - GAP) - (0.2 * max(0, ru - RUSH) if RUSH else 0)
        if best is None or score > best[3]: best = (w, heard, good, score, steps, gp, ex, ru)
        if good: break
    return best
def write(best, text, name, tags):
    w, heard, good, sim, steps, gp, ex, ru = best
    rate = len(norm(text)) / max(voiced(w), .2)
    fix = RATE / rate if rate > FAST else 1.0
    sf.write("/tmp/who.wav", w, sr)
    for tag, f in tags:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/who.wav", "-af", f"atempo={f / SP * fix:.4f}",
                        "-ac", "1", "-ar", "24000", "-c:a", "libopus", "-b:a", "32k", f"{out}/{name}_{tag}.ogg"], check=True)
    return {"heard": heard, "ok": good, "sim": round(float(sim), 2), "steps": steps, "rate": round(rate, 2), "slowed": round(fix, 2), "gap": round(gp, 2), "extra": ex, "rush": round(ru, 2)}
only = set(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3].strip() else None
qonly = set(int(x) for x in sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4].strip() else set()   # 다시 만들 질문 번호
oldp = f"{out}/report.json"
old = json.load(open(oldp, encoding="utf-8")) if only and os.path.exists(oldp) else {"items": {}, "questions": {}}
rep = {"items": {}, "questions": {}}
for it in D["items"]:
    k = str(it["id"])
    if only is not None and it["id"] not in only and k in old["items"]:
        rep["items"][k] = old["items"][k]; continue
    rep["items"][k] = r = make(it["text"], f"s{it['id']}", TEMPOS)
    print(it["id"], r["ok"], r["rate"], r.get("rush"), r["heard"], flush=True)
oldq = json.load(open(f"{out}/who.json", encoding="utf-8"))["questions"] if only is not None and os.path.exists(f"{out}/who.json") else []
# 질문은 앱에서 글로만 보여 줘서 소리를 만들지 않음
for i, q in enumerate([] if os.environ.get("NOQ", "1") == "1" else D["questions"]):
    k = str(i)
    # 질문은 번호가 밀릴 수 있어서, 같은 번호에 같은 글일 때만 예전 소리를 그대로 씀
    if only is not None and k in old["questions"] and i < len(oldq) and oldq[i] == q and i not in qonly:
        rep["questions"][k] = old["questions"][k]; continue
    rep["questions"][k] = r = make(q, f"q{i}", (("n", .62),))
    print("q", i, r["ok"], r["heard"], flush=True)
json.dump(rep, open(oldp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("::notice::받아 적기에서 다르게 들린 문장:", [k for k, r in rep["items"].items() if not r["ok"]],
      "질문:", [k for k, r in rep["questions"].items() if not r["ok"]],
      "빨라서 늘린 문장:", [k for k, r in rep["items"].items() if r["slowed"] < 1])
