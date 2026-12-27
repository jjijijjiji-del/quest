"""자리 지시: 물건 6 × 자리 8 = 48문장 → place.json (번호 = 물건번호*8 + 자리번호)
python build.py [출력 json]"""
import json, sys
OBJ = ["열쇠", "휴대폰", "지갑", "안경", "컵", "사과"]
PL = [("top", "상자 위에 올려 주세요"), ("in", "바구니 안에 넣어 주세요"), ("under", "식탁 아래에 놔 주세요"),
      ("left", "상자 왼쪽에 놔 주세요"), ("right", "상자 오른쪽에 놔 주세요"), ("front", "상자 앞에 놔 주세요"),
      ("back", "상자 뒤에 놔 주세요"), ("between", "상자하고 바구니 사이에 놔 주세요")]
jo = lambda w: w + ("을" if (ord(w[-1]) - 0xAC00) % 28 else "를")
items = [{"id": oi * 8 + pi, "obj": o, "place": k, "text": f"{jo(o)} {say}"} for oi, o in enumerate(OBJ) for pi, (k, say) in enumerate(PL)]
out = sys.argv[1] if len(sys.argv) > 1 else __file__.replace("build.py", "place.json")
json.dump({"items": items, "questions": []}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "문장 →", out)
