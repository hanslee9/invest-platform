# 개인용 투자 정보 플랫폼

무료 공개 자료로 만드는 개인용 투자 대시보드입니다. 8개 카테고리를 하나씩 완성해 갑니다.

| 번호 | 카테고리 | 상태 |
|---|---|---|
| 1 | 거시지표 (미국·한국 성장·물가·고용·소비·교역) | 사용 가능 |
| 2 | 금리·채권 (기준금리·국채·수익률 곡선·금리차·신용 스프레드) | 사용 가능 |
| 3 | 경제 캘린더 (FOMC·금통위, 미국·한국 주요 지표 발표일, 한국시간) | 사용 가능 |
| 4 | 실적·컨센서스 (관심 종목 실적 발표일·예상치·서프라이즈·예상치 변화) | 사용 가능 |
| 5 | 밸류에이션 (시가총액/GDP·토빈 Q 장기 위치, 이익수익률 vs 금리, 관심 종목 PER·PBR) | 사용 가능 |
| 6 | 기관 보유 (대표 기관 13F 분기 변화, 관심 종목 기관 보유, 국내 외국인·기관 수급) | 사용 가능 (DART 대량보유는 해외 서버 차단으로 보류) |
| 7 | 헤드라인 뉴스 | 준비 중 |
| 8 | 관심종목 | 준비 중 |

## 폴더 구성
```
app.py                    메뉴(8개 카테고리)와 홈 화면
views/macro.py            1번 거시지표 화면, 자동 메모 규칙
views/placeholder.py      준비 중 카테고리 자리
config/macro_indicators.py  거시지표 목록 (지표 추가·변경은 여기만)
core/http.py              접속 (requests 실패 시 curl로 재시도)
core/ui.py                수치 카드, 차트, 메모 등 공통 화면 조각
sources/fred.py           FRED
sources/oecd.py           OECD (한국 CPI)
sources/ecos.py           한국은행 ECOS (ECOS_API_KEY 있을 때만)
views/rates.py            2번 금리·채권 화면
config/rates_series.py    금리 시리즈 코드
views/calendar.py         3번 경제 캘린더 화면
config/calendar_events.py 일정표 (매년 새 일정을 여기에 넣음, 확인 출처 기록)
views/earnings.py         4번 실적·컨센서스 화면
views/valuation.py        5번 밸류에이션 화면
views/holdings.py         6번 기관 보유 화면
sources/sec.py            SEC EDGAR 13F
scripts/fetch_13f.py      GitHub Actions가 하루 한 번 13F를 받아 data/13f/에 저장 (.github/workflows/fetch-13f.yml)
config/institutions.py    6번 대표 기관 목록(CIK)과 종목 CUSIP
config/watchlist.py       관심 종목 기본값 (화면에서도 바꿀 수 있음)
sources/kis.py            한국투자증권 Open API (조회 전용)
sources/dart.py           OpenDART
sources/kosis.py, krx.py  KOSIS, KRX (연결 점검, 이후 카테고리에서 사용)
core/secrets.py           Secrets 읽기, 오류 문장에서 키 값 가리기
views/connections.py      자료 연결 점검 화면
sources/yahoo.py          Yahoo Finance (yfinance) 실적·예상치·손익계산서·투자의견·목표주가
config/guidance.py        회사 가이던스 (실적 발표 뒤 직접 확인해 추가)
```

## 표시 규칙
- 마이너스 숫자는 카드·표·자동 메모에서 붉은 글씨로 표시합니다 (core/ui.py의 NEG 색).
- 진단표에는 자료 이름과 원래 코드(FRED 코드 등)를 함께 적습니다.

## 일정표 관리 (3번)
- `config/calendar_events.py`의 일정은 연준·BLS·백악관(OMB 발표 일정)·한국은행 발표로 확인해 넣었습니다.
- 등록된 일정이 끝나기 60일 전부터 화면 메모에 '갱신 필요'가 뜹니다.
- FRED_API_KEY가 있으면 가까운 미국 지표 일정(주간 실업수당 청구 등)을 FRED 발표 일정으로 자동 보충합니다.

## 자료 출처
- 미국 지표, 한국 GDP·실업률·수출: FRED (키 없이 동작)
- 한국 CPI: OECD Data Explorer (키 불필요)
- 둘 다 Streamlit Cloud(해외 서버)에서 접속됩니다. 한국은행 ECOS는 해외 서버에서 막히는 경우가 많아 1번에서는 쓰지 않습니다.

## 선택 설정 (Streamlit Cloud → Manage app → Settings → Secrets)
앱 왼쪽 메뉴 '설정 → 자료 연결 점검'에서 키가 들어 있는지와 실제 응답 여부를 확인할 수 있습니다(키 값은 보이지 않음).
```
KIS_APP_KEY = "한국투자증권 앱키"        # 국내 종목 시세·투자의견·추정실적·수급 (조회만 사용, 주문·계좌 API는 쓰지 않음)
KIS_APP_SECRET = "한국투자증권 앱시크릿"
DART_API_KEY = "OpenDART 인증키"         # 국내 종목 분기 실적·공시
KOSIS_API_KEY = "KOSIS 인증키"
KRX_API_KEY = "KRX Open API 인증키"
SEC_USER_AGENT = "이름 연락처"   # 선택: SEC가 13F 요청을 거절할 때만
FRED_API_KEY = "FRED 키"      # 없어도 됨. 있으면 FRED 공식 API 사용
APP_PASSWORD = "비밀번호"      # 넣으면 접속 시 비밀번호를 물음
ECOS_API_KEY = "ECOS 키"      # 선택. 로컬 실행 시 한국 국고채 일별 곡선. 클라우드에서는 대부분 막힘
```

## 실행
로컬: `pip install -r requirements.txt` 후 `streamlit run app.py`
클라우드: share.streamlit.io → Create app → 이 저장소, Branch `main`, Main file `app.py` → Deploy


## 7. 헤드라인 뉴스 (views/news.py)
- 해외·국내 언론 RSS(config/news_feeds.py), Yahoo 종목 뉴스(yfinance), 한국투자증권 뉴스 제목(조회용 API), Google 뉴스 RSS.
- 제목·출처·시각·링크만 보여 주고 기사 본문은 가져오지 않음. 15분마다 새로 받음.
- 안 되는 출처는 화면 맨 아래 진단 표에 이유가 나옴. 주소는 config/news_feeds.py에서 바꿈.

## 8. 관심종목 (views/watch.py)
- 가격·기간별 등락(Yahoo 일별 종가, 국내 현재가는 한투), 등락 지도, 지수 대비 수익률 비교(config/benchmarks.py).
- 종목 하나를 고르면 4~7번 탭의 핵심 수치(실적 일정, PER, 애널리스트, 기관·외국인 보유, 최근 뉴스)를 한 화면에.
