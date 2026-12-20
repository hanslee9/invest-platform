# 개인용 투자 정보 플랫폼

무료 공개 자료로 만드는 개인용 투자 대시보드입니다. 8개 카테고리를 하나씩 완성해 갑니다.

| 번호 | 카테고리 | 상태 |
|---|---|---|
| 1 | 거시지표 (미국·한국 성장·물가·고용·소비·교역) | 사용 가능 |
| 2 | 금리·채권 (기준금리·국채·수익률 곡선·금리차·신용 스프레드) | 사용 가능 |
| 3 | 경제 캘린더 | 준비 중 |
| 4 | 실적·컨센서스 | 준비 중 |
| 5 | 밸류에이션 | 준비 중 |
| 6 | 기관 보유(13F·DART) | 준비 중 |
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
```

## 자료 출처
- 미국 지표, 한국 GDP·실업률·수출: FRED (키 없이 동작)
- 한국 CPI: OECD Data Explorer (키 불필요)
- 둘 다 Streamlit Cloud(해외 서버)에서 접속됩니다. 한국은행 ECOS는 해외 서버에서 막히는 경우가 많아 1번에서는 쓰지 않습니다.

## 선택 설정 (Streamlit Cloud → Manage app → Settings → Secrets)
```
FRED_API_KEY = "FRED 키"      # 없어도 됨. 있으면 FRED 공식 API 사용
APP_PASSWORD = "비밀번호"      # 넣으면 접속 시 비밀번호를 물음
ECOS_API_KEY = "ECOS 키"      # 선택. 로컬 실행 시 한국 국고채 일별 곡선. 클라우드에서는 대부분 막힘
```

## 실행
로컬: `pip install -r requirements.txt` 후 `streamlit run app.py`
클라우드: share.streamlit.io → Create app → 이 저장소, Branch `main`, Main file `app.py` → Deploy
