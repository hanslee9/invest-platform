# HANDOFF — invest-platform

작성: 2026-12-22 · 기준 커밋: 이 파일을 더한 커밋(바로 앞 커밋 `15154cc`)

> 이 문서에는 키·토큰·Secrets의 **이름만** 적습니다. 값은 저장소 어디에도 넣지 않습니다.

## 1. 목표

무료 공개 자료로 블룸버그 터미널의 핵심 기능을 대신하는 **개인용 투자 정보 대시보드**(Streamlit).
카테고리(탭)를 하나씩 붙여 늘려 가는 구조이고, 오른쪽에 화면 자료를 읽고 답하는 AI 대화창이 있습니다.

- 앱: https://invest-platform.streamlit.app/
- 자세한 코드 구조·자료원·고치는 방법: [CODE_SUMMARY.md](CODE_SUMMARY.md), 사용 안내: [README.md](README.md)

## 2. 배포

| 항목 | 값 |
|---|---|
| 저장소 | `hanslee9/invest-platform` (**공개** — 2026-12-22 GitHub에서 확인. 전체 커밋 기록에 키 값은 없음) |
| 배포 브랜치 | **`main`** (저장소의 유일한 브랜치. Streamlit Community Cloud가 이 브랜치에 올라온 커밋을 자동으로 다시 띄움) |
| Main file | 2026-12-20 첫 배포 때 Streamlit Cloud에 `config/__init__.py`로 지정됨(지금 설정은 미확인) → 이 파일이 루트의 `app.py`를 실행. `app.py`로 다시 배포해도 됨 |
| 파이썬 패키지 | `requirements.txt` (streamlit, pandas, requests, altair, tzdata, yfinance, plotly, lxml, anthropic) |
| Secrets | Streamlit Cloud → 앱 → Settings → Secrets. 이름: `FRED_API_KEY`, `ECOS_API_KEY`, `KIS_APP_KEY`, `KIS_APP_SECRET`, `DART_API_KEY`, `KOSIS_API_KEY`, `KRX_API_KEY`, `SEC_USER_AGENT`, `APP_PASSWORD`(선택), `ANTHROPIC_API_KEY`(아직 안 넣음) |
| GitHub Actions | `.github/workflows/fetch-13f.yml` (수동 실행만, 저장소 Secrets 이름 `SEC_USER_AGENT`) |
| 로컬 비밀 파일 | `.streamlit/secrets.toml`은 `.gitignore`에 있어 올라가지 않음 |

2026-12-22 확인: 작업 복제본과 GitHub `origin/main`이 같은 커밋(`15154cc`)이었고, 올리지 않은 커밋·커밋하지 않은 변경·다른 브랜치는 없었습니다.

## 3. 완료한 작업 (탭 순서는 2026-12-21 개편 기준)

| 번호 | 탭 | 내용 |
|---|---|---|
| 1 | 대표지수 | S&P 500·나스닥·다우·코스피·코스닥 현재값·1일 등락, 기간별 차트(1·3·6개월, 연초 이후, 1·3·5년), '5개 비교'(시작=100) 또는 지수 하나 |
| 2 | 시장 지도 | 미국(S&P 500)·한국(코스피·코스닥) 하위 메뉴, 섹터→업종→종목 상자 지도 |
| 3 | 뉴스·브리핑 | ① 종합 브리핑 ② 헤드라인 뉴스 ③ 기관 리포트 바로가기 |
| 4 | 거시지표 | 미국·한국 물가·고용·성장·소비·교역 |
| 5 | 금리·채권 | 수익률 곡선, 금리차, 한미 금리, 신용 스프레드 |
| 6 | 경제 캘린더 | FOMC·금통위, 주요 지표 발표일(한국시간) |
| 7 | 실적·컨센서스 | 발표일·가이던스·컨센서스·실적, 애널리스트 의견 |
| 8 | 밸류에이션 | 시가총액/GDP·토빈 Q, 이익수익률 vs 금리, 종목 PER·PBR |
| 9 | 기관 보유 | Yahoo 기관 보유, 국내 외국인 수급 (13F는 보류) |
| 10 | 관심종목 | 기간별 등락, 지수 대비 수익률, 종목 한눈에 보기 |

그 밖에:
- AI 대화창(모든 탭 오른쪽): 모델 선택 Haiku 5.5(기본)·Sonnet 5.5·Opus 5.5, 질문당 예상 요금, 키가 없거나 잔액이 없으면 "충전된 금액이 소진되어 답변드릴 수 없습니다".
- 첫 화면 탭 목록 줄 맞춤(4개씩 한 줄).
- 대화 칸 높이를 창 높이에 맞춰 입력칸이 Streamlit Cloud의 Manage app 단추와 겹치지 않게 함.
- 탭 주소를 이름으로 바꿈: `/indices`, `/maps`, `/news`, `/macro`, `/rates`, `/calendar`, `/earnings`, `/valuation`, `/holdings`, `/watch`, 설정 `/connections`.
- 설정 > 자료 연결 점검: Secrets가 들어 있는지, 실제로 응답하는지 확인(키 값은 보이지 않음).

## 4. 남은 작업

- [ ] **앱 비밀번호 먼저.** Secrets에 `APP_PASSWORD`를 넣으면 앱이 첫 화면에서 비밀번호를 묻습니다(코드는 이미 있음). 넣지 않은 채 `ANTHROPIC_API_KEY`를 넣으면 앱 주소를 아는 누구나 대화창으로 충전 금액을 쓸 수 있습니다.
- [ ] **저장소 공개 여부 결정.** 지금 공개 상태입니다.
- [ ] **`ANTHROPIC_API_KEY`를 넣을지 결정.** 넣으면 3번 종합 브리핑의 AI 요약과 대화창 답변을 배포 앱에서 확인해야 함. 넣기 전까지 브리핑은 규칙 기반 요약.
- [ ] **SEC 13F(9번 ①) 보류 해결.** 개인 PC에서 `python scripts/fetch_13f.py --push`로 받아 `data/13f/`에 올리면 앱이 그 파일을 읽음(PC에 파이썬·git·저장소 복제본 필요).
- [ ] **KRX 연결.** `KRX_API_KEY`를 받지 못해 코스피 자체 PER·PBR 등은 아직 없음.
- [ ] Manage app 단추가 "안 보였다"는 문의: 2026-12-21 사용자 Chrome에서는 보였음. 어느 기기·브라우저에서 안 보였는지 답을 기다리는 중.

## 5. 알려진 오류와 한계

| 항목 | 상태 | 대신 쓰는 것 |
|---|---|---|
| SEC 13F | Streamlit Cloud와 GitHub Actions 모두 SEC가 403으로 거절(클라우드 서버 차단으로 판단) | Yahoo 상위 보유 기관 변화 |
| OpenDART | 해외 서버에서 접속 시간 초과 | Yahoo 분기 손익, 한투 추정실적 |
| ECOS | 해외 서버라 가끔 막힘 | OECD 월평균 금리 |
| 한투 손익계산서 | "호출 전처리 오류"(OPSQ0001)로 거절, 원인 미확인 | 부르지 않음 |
| 한투 현재가 vs 거래소 종가 | 장 마감 뒤 몇백~천 원 차이, 원인 미확인 | 10번 표 아래 안내 |
| 한국경제 RSS | 클라우드 서버에 403 | Google 뉴스(site:hankyung.com) |
| Yahoo | 가끔 빈 자료를 오류 없이 줌, 시세 15~20분 지연 | 빈 결과는 10분만 저장 |
| 하나금융연구소 링크 | 사이트 접속 안 됨 | 현대경제연구원으로 대체 |
| 옛 주소 `/c1`~`/c10` | 2026-12-21 탭 개편 뒤 없어짐 | 위 이름 주소 사용 |
| 클라우드가 옛 화면 코드를 쓰는 문제 | 배포 뒤 바뀐 모듈의 옛 함수가 남는 일이 있었음 | `app.py`가 바뀐 모듈을 다시 읽고, 1번은 함수 이름을 `page`로 바꿔 해결. 그래도 옛 화면이면 Manage app → Reboot app |

전체 목록은 [CODE_SUMMARY.md 5. 알려진 한계](CODE_SUMMARY.md) 참고.
