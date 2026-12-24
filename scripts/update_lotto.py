import json
import os
import urllib.request

DATA_PATH = "data.json"
API_URL = "https://www.dhlottery.co.kr/common.do?method=getLottoNumber&drwNo={}"

def fetch_draw(drw_no):
    url = API_URL.format(drw_no)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode("utf-8"))
            if data.get("returnValue") == "success":
                return {
                    "round": data["drwNo"],
                    "date": data["drwNoDate"],
                    "numbers": [
                        data["drwtNo1"], data["drwtNo2"], data["drwtNo3"],
                        data["drwtNo4"], data["drwtNo5"], data["drwtNo6"]
                    ]
                }
    except Exception as e:
        print(f"{drw_no}회차 조회 오류: {e}")
    return None

def load_existing():
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
    return []

def main():
    draws = load_existing()
    existing_nos = {d["round"] for d in draws if "round" in d}

    start_no = max(existing_nos) + 1 if existing_nos else 1200
    current_no = start_no
    added = 0

    while True:
        result = fetch_draw(current_no)
        if not result:
            break
        draws.append(result)
        print(f"✅ {current_no}회차 추가 완료: {result['numbers']}")
        added += 1
        current_no += 1

    if added > 0 or not os.path.exists(DATA_PATH) or len(draws) == 0:
        draws.sort(key=lambda x: x["round"], reverse=True)
        with open(DATA_PATH, "w", encoding="utf-8") as f:
            json.dump(draws, f, ensure_ascii=False, indent=2)
        print(f"총 {added}개 회차 업데이트 완료.")
    else:
        print("이미 최신 회차입니다.")

if __name__ == "__main__":
    main()
