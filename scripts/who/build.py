"""누가 누구를: 조사를 들어야만 답할 수 있는 문장 만들기 → who.json
규칙
- 두 낱말을 바꿔도 말이 되는 조합만 씀 (상식으로 맞힐 수 없게)
- 문장마다 질문 두 가지 (누가 / 누구를 …) — 앱이 그때그때 하나를 고름. 문장을 외워도 질문이 달라서 매번 조사를 들어야 함
- 보기는 문장에 나온 두 낱말 (조사 없이)
단계
 1 기본 순서 (강아지가 고양이를 쫓아요)
 2 순서 바꾸기 (고양이를 강아지가 쫓아요)
 3 주고받기 (엄마가 딸한테 꽃을 줘요 / 딸한테 엄마가 꽃을 줘요)
 4 어디에서 어디로 (아들이 서울에서 대전으로 가요)
 5 당하는 쪽·받는 쪽이 앞에 (고양이가 강아지한테 쫓겨요 / 딸이 엄마한테 꽃을 받아요)
 6 꾸며 주는 말 (딸을 기다린 엄마가 웃어요 / 엄마가 기다린 딸이 웃어요)
python build.py who.json"""
import json, random, sys, itertools
random.seed(20261212)

def bat(w):
    c = ord(w[-1]) - 0xAC00
    return 0 <= c < 11172 and c % 28 != 0
def rieul(w):
    c = ord(w[-1]) - 0xAC00
    return 0 <= c < 11172 and c % 28 == 8
I = lambda w: w + ("이" if bat(w) else "가")
L = lambda w: w + ("을" if bat(w) else "를")
RO = lambda w: w + ("으로" if bat(w) and not rieul(w) else "로")

P = ["엄마", "아빠", "딸", "아들", "할머니", "할아버지", "친구", "동생"]
A = ["강아지", "고양이", "토끼"]
# (지금, 했어요, 꾸미는 말)
VP = [("불러요", "불렀어요", "부른"), ("찾아요", "찾았어요", "찾은"), ("기다려요", "기다렸어요", "기다린"),
      ("도와줘요", "도와줬어요", "도와준"), ("깨워요", "깨웠어요", "깨운"), ("따라가요", "따라갔어요", "따라간"),
      ("안아요", "안았어요", None), ("쳐다봐요", "쳐다봤어요", "쳐다본"), ("걱정해요", "걱정했어요", "걱정한"),
      ("데리러 가요", "데리러 갔어요", None)]
# 검토 반영: 칭찬해요 뺌(윗사람을 칭찬하는 게 어색해서 상식으로 답이 기움), '안은'은 안고 가는 뜻으로 들릴 수 있어 꾸미는 말에서 뺌
VA = [("쫓아요", "쫓았어요", "쫓은"), ("따라가요", "따라갔어요", "따라간"), ("쳐다봐요", "쳐다봤어요", "쳐다본"),
      ("기다려요", "기다렸어요", "기다린"), ("깨워요", "깨웠어요", "깨운"), ("핥아요", "핥았어요", "핥은"), ("밀어요", "밀었어요", None)]
# 쫓다·잡다는 강아지·고양이끼리만 (토끼는 쫓기는 쪽으로 상식이 기움)
CHASE_OK = {"강아지", "고양이"}
# 사람·동물이 섞일 때: 어느 쪽이 해도 말이 되는 동사만, 동물은 강아지·고양이만
VPA = [("따라가요", "따라갔어요", "따라간"), ("기다려요", "기다렸어요", "기다린"), ("찾아요", "찾았어요", "찾은"),
       ("깨워요", "깨웠어요", "깨운"), ("쳐다봐요", "쳐다봤어요", "쳐다본")]
APA = ["강아지", "고양이"]

items = []
def add(lv, kind, text, qs):
    for q, a, o in qs:
        assert a in o and len(set(o)) == 2 and a in text, (text, q, a, o)
    items.append({"lv": lv, "kind": kind, "text": text, "qs": [{"q": q, "ans": a, "opts": o} for q, a, o in qs]})

def pairs(n_each):
    """(주어, 목적어, 동사) 조합을 동사마다 고르게 n개씩"""
    out = []
    groups = [(P, VP), (A, VA)]
    for nouns, verbs in groups:
        for v in verbs:
            ps = [(a, b) for a, b in itertools.permutations(nouns, 2) if v[0] != "쫓아요" or {a, b} <= CHASE_OK]
            random.shuffle(ps)
            out += [(a, b, v) for a, b in ps[:n_each]]
    # 사람·동물 섞임 (어느 쪽이 해도 말이 되는 동사만)
    for v in VPA:
        ps = [(a, b) for a in P for b in APA] + [(b, a) for a in P for b in APA]
        random.shuffle(ps)
        out += [(a, b, v) for a, b in ps[:2]]
    random.shuffle(out)
    return out

# 1 기본 순서 / 2 순서 바꾸기 — 같은 조합이 두 단계에 겹치지 않게
used = set()
def take(n_each):
    r = []
    for s, o, v in pairs(n_each * 3):
        key = (s, o, v[0])
        if key in used: continue
        used.add(key); r.append((s, o, v))
    return r
c1 = take(1)[:110]
c2 = take(1)[:90]
for s, o, v in c1:
    add(1, "sov", f"{I(s)} {L(o)} {v[0]}", [(f"누가 {v[0]}?", s, [s, o]), (f"누구를 {v[0]}?", o, [s, o])])
for s, o, v in c2:
    add(2, "osv", f"{L(o)} {I(s)} {v[0]}", [(f"누가 {v[0]}?", s, [s, o]), (f"누구를 {v[0]}?", o, [s, o])])

# 3 주고받기
G = [("줘요", ["꽃", "선물", "귤", "반찬", "떡"], "누가 줘요?", "누가 받아요?"),
     ("보내요", ["편지", "문자", "사진", "택배"], "누가 보내요?", "누가 받아요?"),
     ("빌려줘요", ["우산", "책", "돈", "자전거"], "누가 빌려줘요?", "누가 빌려요?"),
     ("사 줘요", ["옷", "신발", "케이크", "가방"], "누가 사 줘요?", "누가 받아요?"),
     ("보여 줘요", ["사진", "편지", "그림"], "누가 보여 줘요?", "누구한테 보여 줘요?")]
for v, objs, qg, qr in G:
    ps = list(itertools.permutations(P, 2)); random.shuffle(ps)
    for i, (g, r) in enumerate(ps[:12]):
        ob = random.choice(objs)
        t = f"{I(g)} {r}한테 {L(ob)} {v}" if i % 2 == 0 else f"{r}한테 {I(g)} {L(ob)} {v}"
        add(3, "give", t, [(qg, g, [g, r]), (qr, r, [g, r])])

# 4 어디에서 어디로
CITY = ["서울", "대전", "부산", "광주", "대구", "인천"]
LOC = ["집", "병원", "시장", "학교", "회사", "마트", "공원", "은행"]
for i in range(20):
    s = random.choice(P); a, b = random.sample(CITY, 2)
    add(4, "place", f"{I(s)} {a}에서 {RO(b)} 가요", [("어디로 가요?", b, [a, b]), ("어디에서 출발해요?", a, [a, b])])
for i in range(14):
    s = random.choice(P); a, b = random.sample(CITY, 2)
    add(4, "place", f"{I(s)} {a}에서 {RO(b)} 이사 가요", [("어디로 이사 가요?", b, [a, b]), ("어디에서 떠나요?", a, [a, b])])
for i in range(20):
    s = random.choice(P); a, b = random.sample(LOC, 2)
    add(4, "place", f"{I(s)} {a}에서 {b}까지 걸어가요", [("어디까지 걸어가요?", b, [a, b]), ("어디에서 출발해요?", a, [a, b])])
for i in range(12):
    s = random.choice(P); a, b = random.sample(LOC, 2)
    add(4, "place", f"{I(s)} {a}에서 {RO(b)} 버스를 타고 가요", [("어디로 가요?", b, [a, b]), ("어디에서 출발해요?", a, [a, b])])

# 5 당하는 쪽·받는 쪽이 앞에
# 업혀요는 뺌(업히는 쪽이 상식으로 정해짐). 쫓겨요·잡혀요는 강아지·고양이끼리만
PASS_A = [("쫓아요", "쫓겨요", ["강아지", "고양이"]), ("잡아요", "잡혀요", ["강아지", "고양이"]), ("밀어요", "밀려요", A)]
PASS_P = [("안아요", "안겨요")]
for act, pas, AN in PASS_A:
    ps = list(itertools.permutations(AN, 2)); random.shuffle(ps)
    for pt, ag in ps[:6]:
        add(5, "pass", f"{I(pt)} {ag}한테 {pas}", [(f"누가 {act}?", ag, [pt, ag]), (f"누가 {pas}?", pt, [pt, ag])])
for act, pas in PASS_P:
    ps = list(itertools.permutations(P, 2)); random.shuffle(ps)
    for pt, ag in ps[:14]:
        add(5, "pass", f"{I(pt)} {ag}한테 {pas}", [(f"누가 {act}?", ag, [pt, ag]), (f"누가 {pas}?", pt, [pt, ag])])
RECV = [("받아요", ["꽃", "선물", "편지", "용돈", "귤"], "누가 줘요?", "누가 받아요?"),
        ("배워요", ["요리", "노래", "춤", "그림"], "누가 가르쳐요?", "누가 배워요?")]
for v, objs, qg, qr in RECV:
    ps = list(itertools.permutations(P, 2)); random.shuffle(ps)
    for r, g in ps[:12]:
        ob = random.choice(objs)
        add(5, "recv", f"{I(r)} {g}한테 {L(ob)} {v}", [(qg, g, [r, g]), (qr, r, [r, g])])

# 6 꾸며 주는 말
MAIN_P = ["웃어요", "자요", "앉아요", "노래해요", "손을 흔들어요", "집에 가요"]
MAIN_A = ["자요", "앉아요", "밥을 먹어요", "집에 가요"]
for nouns, verbs, mains in ((P, VP, MAIN_P), (A, VA, MAIN_A)):
    vs = [v for v in verbs if v[2]]
    n = 34 if nouns is P else 26
    for i in range(n):
        while True:
            x, y = random.sample(nouns, 2); v = random.choice(vs); m = random.choice(mains)
            if v[0] != "쫓아요" or {x, y} <= CHASE_OK: break
        # 질문은 둘 다 꾸미는 말 속 동작에 대해 (끝 동작 '누가 웃어요?'는 늘 마지막 낱말이라 조사를 안 들어도 맞힘)
        # 누가/누구를 답이 앞 낱말일 때도, 뒤 낱말일 때도 있게 섞임
        if i % 2 == 0:   # 딸을 기다린 엄마가 웃어요: 엄마가 기다림
            add(6, "rel_s", f"{L(y)} {v[2]} {I(x)} {m}", [(f"누가 {v[1]}?", x, [x, y]), (f"누구를 {v[1]}?", y, [x, y])])
        else:            # 엄마가 기다린 딸이 웃어요: 엄마가 기다림
            add(6, "rel_o", f"{I(x)} {v[2]} {I(y)} {m}", [(f"누가 {v[1]}?", x, [x, y]), (f"누구를 {v[1]}?", y, [x, y])])

# 같은 문장 빼기
seen = set(); out = []
for it in items:
    if it["text"] in seen: continue
    seen.add(it["text"]); out.append(it)
for i, it in enumerate(out): it["id"] = i
# 질문 소리: 질문 글마다 하나
Q = sorted({q["q"] for it in out for q in it["qs"]})
qid = {q: i for i, q in enumerate(Q)}
for it in out:
    for q in it["qs"]: q["qi"] = qid[q["q"]]
json.dump({"items": out, "questions": Q}, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(out), "문장,", len(Q), "질문", dict(sorted(Counter(i["lv"] for i in out).items())))
