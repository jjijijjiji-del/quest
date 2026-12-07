"""받아쓰기 속도 비교용: 고른 문장만 여러 속도로 만듦 (0.70은 지금 쓰는 것과 같은 설정)
Supertonic은 0.7배보다 느리게 못 만들어서, 0.7배로 만든 뒤 ffmpeg atempo(음높이 유지)로 늘림
python speedtest.py dict.json out "0,22,48" "0.60,0.65,0.70" """
import json, os, sys, subprocess
import numpy as np, soundfile as sf
from supertonic import TTS
src, out, ids, speeds = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(out, exist_ok=True)
items = {it["id"]: it for it in json.load(open(src, encoding="utf-8"))}
tts = TTS(auto_download=True); sr = getattr(tts, "sample_rate", None) or 44100
style = tts.get_voice_style(voice_name="F1")
for i in [int(x) for x in ids.split(",")]:
    for sp in [float(x) for x in speeds.split(",")]:
        w, _ = tts.synthesize(items[i]["say"], voice_style=style, lang="ko", total_steps=10, speed=max(sp, 0.7), silence_duration=0.15)
        w = np.asarray(w, dtype=np.float32).reshape(-1); a = np.abs(w)
        idx = np.where(a > 0.01 * max(a.max(), 1e-6))[0]
        if len(idx): w = w[max(0, idx[0] - int(sr * .03)): min(len(w), idx[-1] + int(sr * .12))]
        sf.write("/tmp/x.wav", w, sr)
        tag = f"{int(round(sp * 100))}"
        af = ["-af", f"atempo={sp / 0.7:.4f}"] if sp < 0.7 else []
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "/tmp/x.wav", *af, "-ac", "1", "-ar", "24000", "-c:a", "libopus", "-b:a", "32k", f"{out}/{i}_{tag}.ogg"], check=True)
        print(i, tag, round(len(w) / sr, 2), flush=True)
