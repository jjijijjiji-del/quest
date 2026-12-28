"""자리 지시: 물건 6 × 자리 8 = 48문장 → place.json (번호 = 물건번호*8 + 자리번호)
python build.py [출력 json]"""
import json, sys
OBJ = ["열쇠", "휴대폰", "지갑", "안경", "컵", "사과"]
PL = [("top", "상자 위에 올려 주세요"), ("in", "바구니 안에 넣어 주세요"), ("under", "식탁 아래에 놔 주세요"),
      ("left", "상자 왼쪽에 놔 주세요"), ("right", "상자 오른쪽에 놔 주세요"), ("front", "상자 앞에 놔 주세요"),
      ("back", "상자 뒤에 놔 주세요"), ("between", "상자하고 바구니 사이에 놔 주세요")]
jo = lambda w: w + ("을" if (ord(w[-1]) - 0xAC00) % 28 else "를")
items = [{"id": oi * 8 + pi, "obj": o, "place": k, "text": f"{jo(o)} {say}"} for oi, o in enumerate(OBJ) for pi, (k, say) in enumerate(PL)]
# 5단계: 물건 두 개를 각각 다른 자리에 (100번부터 60문장). 녹음과 번호가 어긋나지 않게 조합을 고정해 둠
# "열쇠는 바구니 안에 넣고, 휴대폰은 상자 앞에 놔 주세요" — 사이는 뺌
PL5 = {"top": ("상자 위에", "올리고", "올려 주세요"), "in": ("바구니 안에", "넣고", "넣어 주세요"), "under": ("식탁 아래에", "놓고", "놔 주세요"),
       "left": ("상자 왼쪽에", "놓고", "놔 주세요"), "right": ("상자 오른쪽에", "놓고", "놔 주세요"), "front": ("상자 앞에", "놓고", "놔 주세요"), "back": ("상자 뒤에", "놓고", "놔 주세요")}
nun = lambda w: w + ("은" if (ord(w[-1]) - 0xAC00) % 28 else "는")
L5 = [["휴대폰", "left", "컵", "back"], ["안경", "in", "휴대폰", "under"], ["열쇠", "front", "휴대폰", "back"], ["컵", "back", "지갑", "left"], ["지갑", "in", "열쇠", "back"], ["사과", "top", "컵", "left"], ["안경", "in", "사과", "top"], ["휴대폰", "back", "컵", "top"], ["컵", "back", "지갑", "under"], ["지갑", "right", "컵", "front"], ["휴대폰", "in", "열쇠", "right"], ["지갑", "in", "휴대폰", "front"], ["사과", "back", "열쇠", "left"], ["안경", "right", "지갑", "under"], ["지갑", "right", "사과", "front"], ["열쇠", "back", "안경", "right"], ["컵", "front", "사과", "left"], ["지갑", "left", "휴대폰", "back"], ["열쇠", "back", "컵", "left"], ["휴대폰", "front", "열쇠", "in"], ["안경", "front", "열쇠", "in"], ["지갑", "left", "열쇠", "top"], ["휴대폰", "front", "사과", "in"], ["지갑", "under", "휴대폰", "back"], ["사과", "left", "지갑", "under"], ["열쇠", "in", "안경", "right"], ["휴대폰", "back", "안경", "under"], ["열쇠", "under", "지갑", "right"], ["사과", "top", "휴대폰", "under"], ["안경", "in", "지갑", "left"], ["지갑", "back", "열쇠", "under"], ["휴대폰", "right", "지갑", "back"], ["컵", "back", "사과", "right"], ["사과", "under", "지갑", "in"], ["휴대폰", "front", "컵", "back"], ["열쇠", "in", "사과", "back"], ["지갑", "right", "안경", "top"], ["열쇠", "front", "컵", "under"], ["컵", "under", "지갑", "back"], ["컵", "in", "안경", "back"], ["컵", "front", "휴대폰", "left"], ["지갑", "back", "안경", "in"], ["컵", "front", "지갑", "under"], ["지갑", "back", "휴대폰", "front"], ["열쇠", "right", "사과", "back"], ["사과", "top", "지갑", "under"], ["안경", "top", "지갑", "under"], ["컵", "right", "열쇠", "front"], ["컵", "right", "안경", "front"], ["컵", "top", "휴대폰", "in"], ["휴대폰", "in", "열쇠", "top"], ["안경", "top", "컵", "right"], ["휴대폰", "under", "사과", "back"], ["열쇠", "back", "지갑", "left"], ["지갑", "left", "사과", "front"], ["안경", "in", "열쇠", "front"], ["열쇠", "left", "휴대폰", "under"], ["사과", "front", "컵", "top"], ["사과", "top", "컵", "under"], ["안경", "back", "컵", "under"]]
for n, (a, pa, b, pb) in enumerate(L5):
    items.append({"id": 100 + n, "obj": [a, b], "place": [pa, pb],
                  "text": f"{nun(a)} {PL5[pa][0]} {PL5[pa][1]}, {nun(b)} {PL5[pb][0]} {PL5[pb][2]}"})
out = sys.argv[1] if len(sys.argv) > 1 else __file__.replace("build.py", "place.json")
json.dump({"items": items, "questions": []}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "문장 →", out)
