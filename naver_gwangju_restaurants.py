"""
네이버 검색 API(지역)를 이용해 광주광역시 구별 맛집 정보를 수집하여 CSV로 저장한다.

사전 준비:
1) https://developers.naver.com/apps/#/register 에서 애플리케이션 등록 (사용 API: 검색)
2) 발급받은 Client ID / Client Secret 을 환경변수로 설정하거나 config.json 에 입력
     - PowerShell: $env:NAVER_CLIENT_ID="xxx"; $env:NAVER_CLIENT_SECRET="yyy"
     - 또는 이 스크립트와 같은 폴더에 config.json 생성:
         {"client_id": "xxx", "client_secret": "yyy"}

실행:
    python naver_gwangju_restaurants.py
    python naver_gwangju_restaurants.py --output result.csv --per-district 40
"""

import argparse
import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://openapi.naver.com/v1/search/local.json"

# 광주광역시 5개 구
DISTRICTS = ["동구", "서구", "남구", "북구", "광산구"]

# 구별로 결과 다양성을 늘리기 위한 보조 검색어.
# 지역 검색 API는 한 쿼리당 최대 5건만 반환하므로 키워드를 나눠 여러 번 호출한다.
KEYWORDS = ["맛집", "한식", "일식", "중식", "양식", "고깃집", "국밥", "분식", "카페", "술집"]

TAG_RE = re.compile(r"<[^>]+>")


def strip_tags(text):
    return TAG_RE.sub("", text)


def load_credentials(args):
    client_id = args.client_id or os.environ.get("NAVER_CLIENT_ID")
    client_secret = args.client_secret or os.environ.get("NAVER_CLIENT_SECRET")

    if not client_id or not client_secret:
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        if os.path.exists(config_path):
            with open(config_path, encoding="utf-8") as f:
                cfg = json.load(f)
            client_id = client_id or cfg.get("client_id")
            client_secret = client_secret or cfg.get("client_secret")

    if not client_id or not client_secret:
        sys.exit(
            "오류: NAVER_CLIENT_ID / NAVER_CLIENT_SECRET 이 설정되지 않았습니다.\n"
            "환경변수로 설정하거나, --client-id / --client-secret 인자로 전달하거나,\n"
            "config.json 파일에 client_id / client_secret 을 넣어주세요."
        )
    return client_id, client_secret


def search_local(query, client_id, client_secret, display=5):
    params = urllib.parse.urlencode({"query": query, "display": display, "sort": "comment"})
    url = f"{API_URL}?{params}"
    req = urllib.request.Request(url)
    req.add_header("X-Naver-Client-Id", client_id)
    req.add_header("X-Naver-Client-Secret", client_secret)

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="ignore")
        print(f"  [경고] '{query}' 요청 실패 ({e.code}): {detail}", file=sys.stderr)
        return []
    except urllib.error.URLError as e:
        print(f"  [경고] '{query}' 요청 실패: {e}", file=sys.stderr)
        return []

    data = json.loads(body)
    return data.get("items", [])


def collect_district(district, client_id, client_secret, per_district_limit):
    seen = set()
    rows = []
    for keyword in KEYWORDS:
        if len(rows) >= per_district_limit:
            break
        query = f"광주 {district} {keyword}"
        items = search_local(query, client_id, client_secret)
        for item in items:
            name = strip_tags(item.get("title", ""))
            address = item.get("roadAddress") or item.get("address", "")
            key = (name, address)
            if key in seen:
                continue
            # 검색 지역과 무관한 결과(다른 시/도)는 제외
            if "광주" not in address:
                continue
            seen.add(key)
            rows.append(
                {
                    "구": district,
                    "상호명": name,
                    "카테고리": item.get("category", ""),
                    "전화번호": item.get("telephone", ""),
                    "도로명주소": item.get("roadAddress", ""),
                    "지번주소": item.get("address", ""),
                    "설명": strip_tags(item.get("description", "")),
                    "링크": item.get("link", ""),
                }
            )
            if len(rows) >= per_district_limit:
                break
        time.sleep(0.15)  # API 호출 간격
    return rows


def main():
    parser = argparse.ArgumentParser(description="네이버 검색 API로 광주 구별 맛집 크롤링")
    parser.add_argument("--output", default="gwangju_matjip.csv", help="출력 CSV 파일 경로")
    parser.add_argument("--per-district", type=int, default=30, help="구별 최대 수집 건수")
    parser.add_argument("--client-id", default=None, help="Naver API Client ID")
    parser.add_argument("--client-secret", default=None, help="Naver API Client Secret")
    args = parser.parse_args()

    client_id, client_secret = load_credentials(args)

    all_rows = []
    for district in DISTRICTS:
        print(f"[수집중] 광주 {district} ...")
        rows = collect_district(district, client_id, client_secret, args.per_district)
        print(f"  -> {len(rows)}건 수집")
        all_rows.extend(rows)

    if not all_rows:
        print("수집된 데이터가 없습니다.")
        return

    fieldnames = ["구", "상호명", "카테고리", "전화번호", "도로명주소", "지번주소", "설명", "링크"]
    with open(args.output, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"\n완료: 총 {len(all_rows)}건을 '{args.output}' 파일로 저장했습니다.")


if __name__ == "__main__":
    main()
