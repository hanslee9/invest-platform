"""
개인용 투자 정보 플랫폼 (Streamlit)
- 8개 카테고리를 하나씩 붙여 가는 구조. 새 카테고리는 views/ 에 파일을 만들고 아래 CATEGORIES에 한 줄 추가.
"""
import streamlit as st

from views import macro
from views.placeholder import make

st.set_page_config(page_title="투자 정보 플랫폼", page_icon="📊", layout="wide")

st.markdown("""
<style>
h1, h2, h3, h4, h5 { color:#0d7680; }
div[data-testid="stMetricValue"] { font-size:1.5rem; }
div[data-testid="stMetricLabel"] p { font-size:0.85rem; }
</style>
""", unsafe_allow_html=True)


def check_password():
    """Secrets에 APP_PASSWORD가 있으면 비밀번호를 물음. 없으면 그대로 통과."""
    try:
        pw = st.secrets.get("APP_PASSWORD", None)
    except Exception:
        pw = None
    if not pw or st.session_state.get("ok"):
        return
    st.markdown("### 🔒 비밀번호")
    if st.text_input("비밀번호", type="password") == pw:
        st.session_state.ok = True
        st.rerun()
    st.stop()


check_password()

# (번호, 이름, 아이콘, 화면 함수 또는 준비 중 계획)
CATEGORIES = [
    ("1", "거시지표", "🌐", macro.render),
    ("2", "금리·채권", "📈", ["미·한 기준금리와 국채 금리 카드", "수익률 곡선(오늘·1개월 전·1년 전)",
                             "장단기 금리차, 한미 금리차, 신용 스프레드", "역전·급변 자동 메모"]),
    ("3", "경제 캘린더", "🗓️", ["FOMC·금통위 일정", "미국 CPI·고용, 한국 물가·고용 발표일", "이번 주와 다음 주 중심"]),
    ("4", "실적·컨센서스", "🧾", ["관심 종목 실적 발표일", "예상치 대비 실적", "추정치 변화"]),
    ("5", "밸류에이션", "⚖️", ["S&P500·코스피 PER·PBR", "장기 평균 대비 위치", "주식 기대수익률과 금리 비교"]),
    ("6", "기관 보유(13F·DART)", "🏦", ["주요 기관 미국 보유 종목 변화(13F)", "국내 대량보유 공시(DART)"]),
    ("7", "헤드라인 뉴스", "📰", ["국내·해외 경제 헤드라인", "출처별 묶음, 다소 늦은 실시간"]),
    ("8", "관심종목", "⭐", ["내 종목 가격·등락", "카테고리별 핵심 수치를 한 화면에"]),
]


def home():
    st.title("📊 투자 정보 플랫폼")
    st.caption("무료 공개 자료로 만드는 개인용 대시보드 · 카테고리를 하나씩 완성해 갑니다")
    cols = st.columns(4)
    for i, (num, name, icon, body) in enumerate(CATEGORIES):
        done = callable(body)
        with cols[i % 4]:
            st.markdown(f"#### {icon} {num}. {name}")
            st.caption("✅ 사용 가능" if done else "⏳ 준비 중")


pages = {"": [st.Page(home, title="홈", icon="🏠", url_path="home", default=True)]}
cat_pages = []
for num, name, icon, body in CATEGORIES:
    fn = body if callable(body) else make(name, body)

    def _wrap(fn=fn, num=num, name=name, icon=icon):
        st.markdown(f"## {icon} {num}. {name}")
        fn()

    cat_pages.append(st.Page(_wrap, title=f"{num}. {name}", icon=icon, url_path=f"c{num}"))
pages["카테고리"] = cat_pages

st.navigation(pages).run()
