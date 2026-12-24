import json
import os
import urllib.request
from datetime import datetime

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
                    "drwNo": data["drwNo"],
                    "drwNoDate": data["drwNoDate"],
                    "numbers": [
                        data["drwtNo1"], data["drwtNo2"], data["drwtNo3"],
                        data["drwtNo4"], data["drwtNo5"], data["drwtNo6"]
                    ],
                    "bnusNo": data["bnusNo"]
                }
    except Exception as e:
        print(f"{drw_no}회차 조회 오류: {e}")
    return None

def load_existing():
    if os.path.exists(DATA_PATH):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"updatedAt": "", "draws": []}

def main():
    store = load_existing()
    draws = store.get("draws", [])
    existing_nos = {d["drwNo"] for d in draws}

    start_no = max(existing_nos) + 1 if existing_nos else 1200
    current_no = start_no
    added = 0

    while True:
        result = fetch_draw(current_no)
        if not result:
            break
        draws.append(result)
        print(f"✅ {current_no}회차 추가 완료: {result['numbers']} + {result['bnusNo']}")
        added += 1
        current_no += 1

    if added > 0 or not os.path.exists(DATA_PATH):
        draws.sort(key=lambda x: x["drwNo"], reverse=True)
        store = {
            "updatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "latestDrwNo": draws[0]["drwNo"] if draws else 0,
            "draws": draws
        }
        with open(DATA_PATH, "w", encoding="utf-8") as f:
            json.dump(store, f, ensure_ascii=False, indent=2)
        print(f"총 {added}개 회차 업데이트 완료.")
    else:
        print("이미 최신 회차입니다.")

if __name__ == "__main__":
    main()
