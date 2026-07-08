# 광주 구별 맛집 크롤러

네이버 검색 오픈API(지역 검색)를 이용해 광주광역시 5개 구(동구·서구·남구·북구·광산구)의
맛집 정보를 수집하여 CSV 파일로 저장하는 파이썬 프로그램입니다.

- 실행 파일: [naver_gwangju_restaurants.py](naver_gwangju_restaurants.py)
- 결과물: `구, 상호명, 카테고리, 전화번호, 도로명주소, 지번주소, 설명, 링크` 컬럼을 가진 CSV 파일

---

## 1. 사전 준비물

### 1-1. Python 설치 확인

이 프로젝트는 Python 3.14 이상을 기준으로 작성되었습니다. 표준 라이브러리(`urllib`, `csv`, `json` 등)만
사용하므로 **별도 패키지 설치가 필요 없습니다.**

PowerShell에서 아래 명령으로 설치 여부를 확인하세요.

```powershell
python --version
```

버전이 출력되지 않으면 [python.org](https://www.python.org/downloads/)에서 설치한 뒤 다시 시도하세요.

### 1-2. 네이버 API 키 발급 (Client ID / Client Secret)

이 프로그램은 네이버 검색 오픈API를 사용하므로, **네이버 개발자 센터에서 무료로 발급받는 인증키가 반드시 필요**합니다.

1. https://developers.naver.com/apps/#/register 에 접속하여 네이버 계정으로 로그인합니다.
2. "애플리케이션 등록" 화면에서 다음을 입력합니다.
   - **애플리케이션 이름**: 원하는 이름 아무거나 (예: `gwangju-matjip`)
   - **사용 API**: 목록에서 **검색**을 선택 후 오른쪽으로 추가
3. **비로그인 오픈API 서비스 환경**을 설정합니다.
   - `WEB 설정`을 선택하고, 웹 서비스 URL에 아무 주소나 입력합니다 (예: `http://localhost`).
     실제 배포 주소가 아니어도 되며, 로컬에서 스크립트를 실행하는 용도로는 값 검증을 하지 않습니다.
4. "등록하기"를 클릭하면 애플리케이션 상세 화면에 **Client ID**와 **Client Secret**이 표시됩니다.
   이 두 값을 복사해 둡니다. (Client Secret은 "보기" 버튼을 눌러야 표시됩니다.)

> 무료 등급은 하루 25,000회 호출까지 가능하며, 이 프로그램은 한 번 실행에 약 50회 정도만 호출하므로 충분합니다.

---

## 2. API 키 설정하기 (3가지 방법 중 1개 선택)

### 방법 A. PowerShell 환경변수로 설정 (그 세션에서만 유효)

터미널을 새로 열 때마다 다시 입력해야 하지만, 파일에 키를 남기지 않아 가장 간단하고 안전합니다.

```powershell
$env:NAVER_CLIENT_ID = "발급받은 Client ID"
$env:NAVER_CLIENT_SECRET = "발급받은 Client Secret"
```

이후 같은 터미널 창에서 바로 스크립트를 실행하면 됩니다.

터미널을 열 때마다 자동으로 설정되게 하려면(영구 저장), 아래처럼 사용자 환경변수로 등록할 수 있습니다.

```powershell
[System.Environment]::SetEnvironmentVariable("NAVER_CLIENT_ID", "발급받은 Client ID", "User")
[System.Environment]::SetEnvironmentVariable("NAVER_CLIENT_SECRET", "발급받은 Client Secret", "User")
```

이 명령 실행 후에는 **터미널을 새로 열어야** 적용됩니다.

### 방법 B. config.json 파일 생성

저장소에 있는 [config.example.json](config.example.json)을 복사해 `config.json`을 만들고 값을 채웁니다.

```powershell
Copy-Item config.example.json config.json
notepad config.json
```

`config.json` 내용:

```json
{
  "client_id": "발급받은 Client ID",
  "client_secret": "발급받은 Client Secret"
}
```

`config.json`은 `.gitignore`에 등록되어 있어 실수로 git에 커밋되지 않습니다.

### 방법 C. 실행할 때 인자로 직접 전달

키를 파일이나 환경변수에 저장하지 않고 매번 명령줄에서 넘기는 방법입니다.

```powershell
python naver_gwangju_restaurants.py --client-id "발급받은 Client ID" --client-secret "발급받은 Client Secret"
```

---

## 3. 실행하기

프로젝트 폴더(`c:\apps\web_crawling`)에서 PowerShell을 열고 실행합니다.

### 기본 실행 (구별 최대 30건, `gwangju_matjip.csv`로 저장)

```powershell
python naver_gwangju_restaurants.py
```

실행하면 아래와 같이 구별 진행 상황이 출력됩니다.

```
[수집중] 광주 동구 ...
  -> 27건 수집
[수집중] 광주 서구 ...
  -> 30건 수집
[수집중] 광주 남구 ...
  -> 24건 수집
[수집중] 광주 북구 ...
  -> 30건 수집
[수집중] 광주 광산구 ...
  -> 29건 수집

완료: 총 140건을 'gwangju_matjip.csv' 파일로 저장했습니다.
```

### 옵션 사용 예시

| 옵션 | 설명 | 기본값 |
|---|---|---|
| `--output` | 저장할 CSV 파일 경로 | `gwangju_matjip.csv` |
| `--per-district` | 구별 최대 수집 건수 | `30` |
| `--client-id` | Client ID 직접 전달 (환경변수/`config.json` 대신) | 없음 |
| `--client-secret` | Client Secret 직접 전달 | 없음 |

```powershell
# 결과 파일 이름을 바꾸고, 구별로 최대 50건까지 수집
python naver_gwangju_restaurants.py --output result.csv --per-district 50
```

---

## 4. 결과 확인하기

실행이 끝나면 지정한 CSV 파일이 프로젝트 폴더에 생성됩니다. 엑셀에서 바로 열어도 한글이 깨지지 않도록
`UTF-8 (BOM 포함)`으로 저장되어 있습니다.

```powershell
# 엑셀로 열기
Invoke-Item gwangju_matjip.csv

# 터미널에서 앞부분만 보기
Get-Content gwangju_matjip.csv -TotalCount 10
```

CSV 컬럼 구성:

| 컬럼 | 설명 |
|---|---|
| 구 | 동구 / 서구 / 남구 / 북구 / 광산구 |
| 상호명 | 가게 이름 |
| 카테고리 | 예: 한식>육류,고기요리 |
| 전화번호 | 있을 경우에만 표시 |
| 도로명주소 | 도로명 주소 |
| 지번주소 | 지번 주소 |
| 설명 | 네이버 검색 결과에 표시되는 짧은 설명 |
| 링크 | 네이버 상세 페이지 링크 (있을 경우) |

---

## 5. 문제 해결 (트러블슈팅)

**오류: `NAVER_CLIENT_ID / NAVER_CLIENT_SECRET 이 설정되지 않았습니다.`**
→ 2단계의 세 가지 방법 중 하나로 키를 설정했는지 확인하세요. 환경변수로 설정했다면 같은 터미널 창에서
실행 중인지도 확인합니다 (새 창을 열면 방법 A의 임시 환경변수는 초기화됩니다).

**오류: HTTP 401 (Unauthorized)**
→ Client ID/Secret 값이 잘못 복사되었거나 앞뒤에 공백이 포함된 경우입니다. 네이버 개발자 센터에서
값을 다시 복사해 확인하세요.

**오류: HTTP 429 (Too Many Requests)**
→ 하루 호출 한도(25,000회)를 초과했거나 짧은 시간에 너무 많이 요청한 경우입니다. 잠시 후 다시
시도하거나 `--per-district` 값을 줄여보세요.

**수집 건수가 예상보다 적음**
→ 네이버 지역 검색 API는 검색어 하나당 최대 5건만 반환합니다. 이 스크립트는 "맛집/한식/일식/카페" 등
10개의 보조 키워드로 나눠 호출한 뒤 중복을 제거하므로, 구·키워드 조합에 따라 실제 가게 수가 적으면
`--per-district`로 지정한 값보다 적게 모일 수 있습니다.

**PowerShell에 한글이 깨져 보임**
→ 콘솔 인코딩 문제로, CSV 파일 자체는 정상(UTF-8 BOM)입니다. 엑셀이나 VS Code로 열면 정상적으로 보입니다.

---

## 6. 참고 — API를 직접 스크래핑하지 않는 이유

네이버 지도(map.naver.com)의 내부 검색 API를 직접 호출하는 방식도 시도해 보았으나, 봇 차단(캡차)에
걸려 안정적으로 동작하지 않았습니다. 이 프로그램은 대신 네이버가 공식 제공하는 오픈API(지역 검색)를
사용하므로 이용약관을 준수하면서 안정적으로 동작합니다.
