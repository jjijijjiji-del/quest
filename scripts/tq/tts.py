"""문장 듣고 시간·숫자 고르기: 문장 소리 만들기 (GitHub Actions에서 실행)
Supertonic F1 (앱 음성 팩과 같은 목소리), 보통 0.75배(_d) · 천천히 0.7배(_s)
만든 소리를 받아 적기(whisper)로 다시 들어 보고, 정답 부분이 안 들리면 설정을 바꿔 다시 만듦 → report.json"""
import json, os, re, sys, subprocess
import numpy as np, soundfile as sf
from supertonic import TTS
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
items = json.load(open(src, encoding="utf-8"))
tts = TTS(auto_download=True); sr = getattr(tts, "sample_rate", None) or 44100
style = tts.get_voice_style(voice_name="F1")
asr = WhisperModel("small", device="cpu", compute_type="int8")
SN = "영일이삼사오육칠팔구"
def norm(t):
    t = re.sub(r"[^가-힣0-9]", "", t)
    return t
def synth(text, sp, steps):
    w, _ = tts.synthesize(text, voice_style=style, lang="ko", total_steps=steps, speed=sp, silence_duration=0.15)
    w = np.asarray(w, dtype=np.float32).reshape(-1); a = np.abs(w)
    idx = np.where(a > 0.01 * max(a.max(), 1e-6))[0]
    if len(idx): w = w[max(0, idx[0] - int(sr * .03)): min(len(w), idx[-1] + int(sr * .12))]
    return w
GAP = {"d": 0.14, "s": 0.17}   # 쉼표 자리 쉬는 길이(초): 그냥 이어 읽으면 붙고(무녚), 쉼표 그대로면 너무 길어서(우체국…옆에) 그 중간
def shrink_pause(w, target):
    """쉼표로 생긴 쉼(0.2초 넘는 것)을 모두 target 길이로 줄임 (가운데를 잘라 내고 살짝 겹쳐 이음)"""
    fr = int(sr * .01); n = len(w) // fr
    r = np.array([np.sqrt(np.mean(w[i*fr:(i+1)*fr] ** 2)) for i in range(n)]); th = r.max() * .03
    segs = []; run = 0
    for i in range(n + 1):
        if i < n and r[i] < th: run += 1
        else:
            if run * .01 >= .2 and i - run > 5 and i < n - 5: segs.append((i - run, run))
            run = 0
    keep = int(target * sr); x = int(sr * .01); fade = np.linspace(1, 0, x, dtype=np.float32)
    for st, ln in reversed(segs):
        a0, a1 = st * fr, (st + ln) * fr
        head, tail = w[:a0 + keep // 2].copy(), w[a1 - keep // 2:].copy()
        head[-x:] *= fade; tail[:x] *= fade[::-1]; w = np.concatenate([head, tail])
    return w, len(segs)
def hear(w):
    n = int(len(w) * 16000 / sr); x = np.interp(np.linspace(0, len(w) - 1, n), np.arange(len(w)), w).astype(np.float32)
    segs, _ = asr.transcribe(x, language="ko", beam_size=3, vad_filter=False, condition_on_previous_text=False,
                             initial_prompt="숫자는 한글로 적어요. 세 시, 오 분, 삼 층.")
    return " ".join(s.text for s in segs).strip()
def ok(heard, it):
    if it.get("full"):   # 받아쓰기: 문장 전체가 거의 그대로 들리면 통과
        import difflib
        return difflib.SequenceMatcher(None, norm(heard), norm(it["say"])).ratio() >= 0.85
    h = norm(heard); a = norm(it["ans_say"]); d = norm(it["ans"])
    return a in h or d in h
# 세 번째 인자로 번호(쉼표)를 주면 그 문장만 다시 만들고 나머지는 이전 결과를 그대로 둠
only = set(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3].strip() else None
old = {r["id"]: r for r in json.load(open(f"{out}/report.json", encoding="utf-8"))} if only and os.path.exists(f"{out}/report.json") else {}
# 받아쓰기용: TAGS="s" 면 천천히(0.7배)만, STRETCH="n:0.62,x:0.50" 이면 0.7배 소리를 음높이 그대로 늘려서 더 만듦
# (Supertonic은 0.7배보다 느리게 못 만들어서 ffmpeg atempo로 늘림)
TAGS = os.environ.get("TAGS", "d,s").split(",")
STRETCH = [(a.split(":")[0], float(a.split(":")[1])) for a in os.environ.get("STRETCH", "").split(",") if ":" in a]
report = []
for it in items:
    if only is not None and it["id"] not in only and it["id"] in old:
        report.append(old[it["id"]]); continue
    rec = {"id": it["id"], "say": it["say"]}
    for tag, sp in (("d", 0.75), ("s", 0.70)):
        if tag not in TAGS: continue
        best = None
        for steps in (10, 12, 8, 14):
            w = synth(it["say"], sp, steps)
            if ", " in it["say"]: w, _ = shrink_pause(w, GAP[tag])
            heard = hear(w); good = ok(heard, it)
            if best is None or good: best = (w, heard, good, steps)
            if good: break
        w, heard, good, steps = best
        sf.write(f"/tmp/tq.wav", w, sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/tq.wav", "-ac", "1", "-ar", "24000", "-c:a", "libopus", "-b:a", "32k", f"{out}/{it['id']}_{tag}.ogg"], check=True)
        rec[tag] = {"heard": heard, "ok": good, "steps": steps, "sec": round(len(w) / sr, 2)}
        if tag == "s":
            for name, f in STRETCH:
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/tq.wav", "-af", f"atempo={f / sp:.4f}", "-ac", "1", "-ar", "24000", "-c:a", "libopus", "-b:a", "32k", f"{out}/{it['id']}_{name}.ogg"], check=True)
    rec["redo"] = only is not None
    k0 = TAGS[0]; report.append(rec); print(it["id"], rec[k0]["ok"], rec[k0]["heard"], flush=True)
json.dump(report, open(f"{out}/report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("::notice::정답 부분이 받아 적기에서 안 들린 문장:", [r["id"] for r in report if not r[TAGS[0]]["ok"]])
