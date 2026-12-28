"""녹음 속도 맞추기: 쉼을 뺀 말소리 구간의 초당 글자 수를 재서, 가운데값보다 4% 넘게 빠른 파일만 음높이 그대로 느리게 함
python rate_fix.py 소리폴더 문장.json [태그들=n,x] [번호들(쉼표)=전부]"""
import json, re, subprocess, statistics, sys
d, js = sys.argv[1], sys.argv[2]
tags = (sys.argv[3] if len(sys.argv) > 3 else "n,x").split(",")
only = set(int(x) for x in sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] else None
items = {it["id"]: it["text"] for it in json.load(open(js, encoding="utf-8"))["items"]}
def speech(f):
    o = subprocess.run(["ffmpeg", "-i", f, "-af", "silencedetect=n=-38dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
    dur = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", o).group(3))
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", o)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", o)]
    en += [dur] * (len(st) - len(en))
    return dur - sum(e - s for s, e in zip(st, en))
for t in tags:
    R = {i: len(re.findall(r"[가-힣]", s)) / speech(f"{d}/s{i}_{t}.ogg") for i, s in items.items()}
    med = statistics.median(R.values())
    for i, r in R.items():
        if r > 1.04 * med and (only is None or i in only):
            f = f"{d}/s{i}_{t}.ogg"; a = 1.04 * med / r
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-af", f"atempo={a:.4f}", "-c:a", "libopus", "-b:a", "48k", "/tmp/rf.ogg"], check=True)
            subprocess.run(["mv", "/tmp/rf.ogg", f], check=True)
            print(f"속도 맞춤 {t} {i}: {r / med:.2f}배 → atempo {a:.3f}", flush=True)
