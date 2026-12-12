"""누가 누구를: 조사를 들어야만 답할 수 있는 문장 만들기 → who.json
규칙
- 문장마다 상황(언제·왜·어디서)을 붙여서 장면이 떠오르게. 낱말만 무작위로 붙이면 말은 돼도 재미가 없고 뜻을 붙잡기 어려움 (1차 검토 의견)
- 상황은 누가 해도 말이 되는 것만 (상황이 한쪽을 가리키면 상식으로 답이 나옴): '늦잠을 자서 엄마가 딸을 깨워요' ↔ '늦잠을 자서 딸이 엄마를 깨워요'
- 문장마다 질문 두 가지 (누가 / 누구를 …) — 앱이 지난번과 다른 쪽을 고름. 외워도 질문이 달라서 매번 조사를 들어야 함
- 보기는 문장에 나온 두 낱말 (조사 없이), 앱에서 순서를 섞음
단계
 1 기본 순서 (늦잠을 자서 엄마가 딸을 깨워요)
 2 순서 바꾸기 (늦잠을 자서 딸을 엄마가 깨워요)
 3 주고받기 (생일이라서 엄마가 딸한테 꽃을 줘요 / … 딸한테 엄마가 …)
 4 어디에서 어디로 (날씨가 좋아서 엄마가 집에서 공원까지 걸어가요)
 5 당하는 쪽·받는 쪽이 앞에 (마당에서 고양이가 강아지한테 쫓겨요 / 생일에 딸이 엄마한테 꽃을 받아요)
 6 누가 했는지 알려 주는 말 (아침에 딸을 깨운 사람은 엄마예요 / 아침에 엄마가 깨운 사람은 딸이에요)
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
COP = lambda w: w + ("이에요" if bat(w) else "예요")

P = ["엄마", "아빠", "딸", "아들", "할머니", "할아버지", "친구", "동생"]
FAM = ["엄마", "아빠", "딸", "아들", "할머니", "할아버지", "동생"]          # 집 안 장면 (친구가 집 안에 있으면 어색)
YNG = ["엄마", "아빠", "딸", "아들", "동생"]                                # 데리러 가기 (할머니·할아버지·친구는 어색)
KID = ["딸", "아들", "동생", "친구"]                                        # 술래잡기
DC = ["강아지", "고양이"]
A = DC
SPOUSE = [{"엄마", "아빠"}, {"할머니", "할아버지"}]
# 2차 검토 반영: 동물은 강아지·고양이 장난(쫓아가기·밀기)만, 사람·동물 섞인 문장은 뺌(한쪽만 말이 됨), '산책할 때 따라가요' 뺌(장면이 없음)

# 사람끼리: (지금, 했어요, 꾸미는 말, [상황], 쓸 사람)
VP = [("깨워요", "깨웠어요", "깨운", ["아침에", "늦잠을 자서", "알람이 안 울려서", "일곱 시가 돼서"], FAM),
      ("기다려요", "기다렸어요", "기다린", ["버스 정류장에서", "병원 앞에서", "지하철역에서", "식당 앞에서"], P),
      ("찾아요", "찾았어요", "찾은", ["시장에서", "사람이 많아서", "마트에서", "공원에서"], P),
      ("도와줘요", "도와줬어요", "도와준", ["이사할 때", "김장할 때"], P),
      ("불러요", "불렀어요", "부른", ["밥이 다 돼서", "택배가 와서", "전화가 와서"], FAM),
      ("데리러 가요", "데리러 갔어요", "데리러 간", ["비가 와서", "밤이 늦어서", "눈이 많이 와서"], YNG),
      ("안아요", "안았어요", "안은", ["공항에서", "반가워서", "졸업식에서"], P),
      ("걱정해요", "걱정했어요", "걱정한", ["비가 많이 와서", "연락이 안 돼서", "밤늦게까지 안 와서"], P),
      ("따라가요", "따라갔어요", "따라간", ["길을 몰라서", "처음 가는 곳이라서"], P),
      ("배웅해요", "배웅했어요", "배웅한", ["공항에서", "기차역에서"], P)]
# 동물끼리 (강아지·고양이 장난)
# 3차 검토: '강아지가 고양이를 쫓아요'도 상식(개가 고양이를 쫓음)으로 기움 → 쫓기는 사람끼리 술래잡기로
VA = [("쫓아가요", "쫓아갔어요", "쫓아간", ["술래잡기하다가"], KID),
      ("밀어요", "밀었어요", "민", ["장난치다가"], DC)]
VPA = []

items = []
def add(lv, kind, text, qs):
    for q, a, o in qs:
        assert a in o and len(set(o)) == 2 and a in text, (text, q, a, o)
    items.append({"lv": lv, "kind": kind, "text": text, "qs": [{"q": q, "ans": a, "opts": o} for q, a, o in qs]})

def combos():
    """(상황, 하는 쪽, 받는 쪽, 동사) — 동사마다 상황을 돌려 가며"""
    out = []
    for v in VP:
        ps = [(a, b) for a, b in itertools.permutations(v[4], 2) if not (v[0] in ("안아요", "배웅해요") and {a, b} in SPOUSE)]; random.shuffle(ps)
        out += [(v[3][i % len(v[3])], a, b, v) for i, (a, b) in enumerate(ps[:15])]
    for v in VA:
        ps = list(itertools.permutations(v[4], 2)); random.shuffle(ps)
        out += [(v[3][i % len(v[3])], a, b, v) for i, (a, b) in enumerate(ps[:2 * len(v[3])])]
    for v in VPA:
        ps = [(a, b) for a in P for b in DC] + [(b, a) for a in P for b in DC]; random.shuffle(ps)
        out += [(v[3][i % len(v[3])], a, b, v) for i, (a, b) in enumerate(ps[:6])]
    random.shuffle(out)
    return out

C = combos()
# 1·2·6단계가 같은 조합을 쓰지 않게 셋으로 나눔
c1, c2, c6 = C[0::3], C[1::3], C[2::3]
for ctx, s, o, v in c1[:60]:
    add(1, "sov", f"{ctx} {I(s)} {L(o)} {v[0]}", [(f"누가 {v[0]}?", s, [s, o]), (f"누구를 {v[0]}?", o, [s, o])])
for ctx, s, o, v in c2[:50]:
    add(2, "osv", f"{ctx} {L(o)} {I(s)} {v[0]}", [(f"누가 {v[0]}?", s, [s, o]), (f"누구를 {v[0]}?", o, [s, o])])

# 3 주고받기: (동사, 주는 쪽 질문, 받는 쪽 질문, [(상황, 물건)])
G = [("줘요", "누가 줘요?", "누가 받아요?", [("생일이라서", "꽃"), ("생일이라서", "선물"), ("시장에 다녀와서", "귤"), ("김장을 해서", "김치"), ("여행 다녀와서", "기념품")], P),
     ("보내요", "누가 보내요?", "누가 받아요?", [("여행 가서", "사진"), ("보고 싶어서", "편지"), ("생일이라서", "택배"), ("생일 축하한다고", "문자")], P),
     ("빌려줘요", "누가 빌려줘요?", "누가 빌려요?", [("비가 와서", "우산"), ("돈이 모자라서", "돈"), ("읽어 보라고", "책")], P),
     ("사 줘요", "누가 사 줘요?", "누가 받아요?", [("겨울이라서", "옷"), ("생일이라서", "케이크"), ("운동하라고", "운동화")], FAM)]
for v, qg, qr, CO, WHO_ in G:
    # 같이 사는 부부끼리 보내기·빌려주기는 어색해서 뺌
    ps = [(a, b) for a, b in itertools.permutations(WHO_, 2) if {a, b} not in SPOUSE]; random.shuffle(ps)
    for i, (g, r) in enumerate(ps[:12]):
        ctx, ob = CO[i % len(CO)]
        t = f"{ctx} {I(g)} {r}한테 {L(ob)} {v}" if i % 2 == 0 else f"{ctx} {r}한테 {I(g)} {L(ob)} {v}"
        add(3, "give", t, [(qg, g, [g, r]), (qr, r, [g, r])])
# 보여 주기는 물건을 앞에 (새로 산 휴대폰을 아빠가 친구한테 보여 줘요)
SH = ["새로 산 휴대폰", "여행 가서 찍은 사진", "시장에서 사 온 옷", "새로 산 신발"]
ps = list(itertools.permutations(P, 2)); random.shuffle(ps)
for i, (g, r) in enumerate(ps[:12]):
    ob = SH[i % len(SH)]
    t = f"{L(ob)} {I(g)} {r}한테 보여 줘요" if i % 2 == 0 else f"{L(ob)} {r}한테 {I(g)} 보여 줘요"
    add(3, "give", t, [("누가 보여 줘요?", g, [g, r]), ("누구한테 보여 줘요?", r, [g, r])])

# 4 어디에서 어디로 — 사람과 안 어울리는 곳(회사·학교)은 뺌, 어느 쪽으로 가도 말이 되는 곳끼리
CITY = ["서울", "대전", "부산", "광주", "대구", "인천"]
LOC = ["집", "병원", "시장", "공원", "마트", "은행", "약국", "도서관"]
def two(xs): return random.sample(xs, 2)
used4 = set()
def place(text, key, qs):
    if key in used4: return False
    used4.add(key); add(4, "place", text, qs); return True
n = 0
while n < 16:
    s_ = random.choice(P); a, b = two(CITY); ctx = ["주말에", "연휴에", "봄이 돼서", "날씨가 좋아서"][n % 4]
    n += place(f"{ctx} {I(s_)} {a}에서 {RO(b)} 놀러 가요", ("놀러", s_, a, b), [("어디로 놀러 가요?", b, [a, b]), ("어디에서 출발해요?", a, [a, b])])
n = 0
while n < 12:
    s_ = random.choice(P); a, b = two(CITY); ctx = ["다음 달에", "봄이 되면", "내년에"][n % 3]
    n += place(f"{ctx} {I(s_)} {a}에서 {RO(b)} 이사 가요", ("이사", s_, a, b), [("어디로 이사 가요?", b, [a, b]), ("어디에서 이사 가요?", a, [a, b])])
n = 0
while n < 20:
    s_ = random.choice(P); a, b = two(LOC); ctx = ["아침에", "점심 먹고", "날씨가 좋아서"][n % 3]
    n += place(f"{ctx} {I(s_)} {a}에서 {b}까지 걸어가요", ("걷기", s_, a, b), [("어디까지 걸어가요?", b, [a, b]), ("어디에서 출발해요?", a, [a, b])])
n = 0
NOHOME = [x for x in LOC if x != "집"]
while n < 12:
    s_ = random.choice(P)
    if n % 3 == 2: a = random.choice(["시장", "마트"]); b = "집"; ctx = "짐이 많아서"   # 장 보고 짐이 많으면 집으로
    else: a, b = two(NOHOME); ctx = ["비가 와서", "다리가 아파서"][n % 3]
    n += place(f"{ctx} {I(s_)} {a}에서 {RO(b)} 버스를 타고 가요", ("버스", s_, a, b), [("어디로 가요?", b, [a, b]), ("어디에서 출발해요?", a, [a, b])])

# 5 당하는 쪽·받는 쪽이 앞에: (당하는 말, 하는 말, 쓸 낱말, [상황])
# 밀려요·안겨요는 뺌(어른끼리 어색), 쫓겨요는 강아지·고양이, 잡혀요는 술래잡기
PASS = [("쫓겨요", "쫓아요", KID, ["술래잡기하다가"], 8),
        ("잡혀요", "잡아요", KID, ["술래잡기하다가"], 10)]
for pas, act, AN, CX, N in PASS:
    ps = [(pt, ag, c) for pt, ag in itertools.permutations(AN, 2) for c in CX]; random.shuffle(ps)
    for pt, ag, c in ps[:N]:
        add(5, "pass", f"{c} {I(pt)} {ag}한테 {pas}", [(f"누가 {act}?", ag, [pt, ag]), (f"누가 {pas}?", pt, [pt, ag])])
RECV = [("받아요", "누가 줘요?", "누가 받아요?", [("생일에", "꽃"), ("추석에", "송편"), ("생일에", "선물"), ("집들이에", "화분")]),
        ("배워요", "누가 가르쳐요?", "누가 배워요?", [("주말마다", "요리"), ("저녁마다", "노래"), ("요즘", "그림"), ("방학 동안", "수영")])]
for v, qg, qr, CO in RECV:
    ps = list(itertools.permutations(P, 2)); random.shuffle(ps)
    for i, (r, g) in enumerate(ps[:12]):
        ctx, ob = CO[i % len(CO)]
        add(5, "recv", f"{ctx} {I(r)} {g}한테 {L(ob)} {v}", [(qg, g, [r, g]), (qr, r, [r, g])])

# 6 누가 했는지 알려 주는 말 (꾸며 주는 말). 동물이 끼면 '사람은' 대신 '건'
for i, (ctx, x, y, v) in enumerate(c6[:52]):
    head = "건" if x in A or y in A else "사람은"
    if i % 2 == 0:   # 아침에 딸을 깨운 사람은 엄마예요: 엄마가 깨움
        add(6, "cleft_s", f"{ctx} {L(y)} {v[2]} {head} {COP(x)}", [(f"누가 {v[1]}?", x, [x, y]), (f"누구를 {v[1]}?", y, [x, y])])
    else:            # 아침에 엄마가 깨운 사람은 딸이에요: 엄마가 깨움
        add(6, "cleft_o", f"{ctx} {I(x)} {v[2]} {head} {COP(y)}", [(f"누가 {v[1]}?", x, [x, y]), (f"누구를 {v[1]}?", y, [x, y])])

seen = set(); out = []
for it in items:
    if it["text"] in seen: continue
    seen.add(it["text"]); out.append(it)
for i, it in enumerate(out): it["id"] = i
Q = sorted({q["q"] for it in out for q in it["qs"]})
qid = {q: i for i, q in enumerate(Q)}
for it in out:
    for q in it["qs"]: q["qi"] = qid[q["q"]]
json.dump({"items": out, "questions": Q}, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(len(out), "문장,", len(Q), "질문", dict(sorted(Counter(i["lv"] for i in out).items())))
