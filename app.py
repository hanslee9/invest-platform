"""
개인용 투자 정보 플랫폼 (Streamlit)
- 10개 카테고리를 하나씩 붙여 가는 구조. 새 카테고리는 views/ 에 파일을 만들고 아래 CATEGORIES에 한 줄 추가.
"""
import streamlit as st

APP_VERSION = "2026-12-21.tabs2"


def _reload_changed_modules():
    """클라우드는 GitHub에서 새 코드를 받아도 이미 읽어 둔 화면 코드(views/core/config/sources)를
    다시 읽지 않음. 파일이 바뀐 모듈만 골라 다시 읽음."""
    import importlib
    import os
    import sys
    seen = sys.__dict__.setdefault("_ip_mtimes", {})
    for prefix in ("config", "sources", "core", "views"):
        for name in sorted(n for n in list(sys.modules) if n == prefix or n.startswith(prefix + ".")):
            mod = sys.modules.get(name)
            path = getattr(mod, "__file__", None)
            if not path or not os.path.exists(path):
                continue
            mt = os.path.getmtime(path)
            if seen.get(name) != mt:          # 처음 보거나 파일이 바뀌었으면 다시 읽음
                importlib.reload(mod)
            seen[name] = mt
    # Streamlit이 바뀐 파일의 모듈을 sys.modules에서 지우기도 함. 그러면 패키지(views 등)에 남은 옛 모듈을
    # 'from views import x'가 그대로 돌려주므로, 그런 것은 새로 읽어 패키지에 다시 붙임.
    for prefix in ("config", "sources", "core", "views"):
        pkg = sys.modules.get(prefix)
        if pkg is None:
            continue
        for short, mod in list(vars(pkg).items()):
            full = f"{prefix}.{short}"
            if isinstance(mod, type(sys)) and getattr(mod, "__name__", "") == full and full not in sys.modules:
                new = importlib.import_module(full)
                setattr(pkg, short, new)
                path = getattr(new, "__file__", None)
                if path and os.path.exists(path):
                    seen[full] = os.path.getmtime(path)


_reload_changed_modules()

from views import briefing, calendar, chat, connections, earnings, holdings, indices, macro, market_map, news, rates, valuation, watch
from core import context
from views.placeholder import make

st.set_page_config(page_title="투자 정보 플랫폼", page_icon="📊", layout="wide")

st.markdown("""
<style>
h1, h2, h3, h4, h5 { color:#0d7680; }
div[data-testid="stMetricValue"] { font-size:1.5rem; }
div[data-testid="stMetricLabel"] p { font-size:0.85rem; }
.kpi { padding:2px 0 10px 0; }
.kpi-l { font-size:0.85rem; color:#31333f; margin-bottom:2px; }
.kpi-v { font-size:1.5rem; font-weight:600; line-height:1.3; }
.kpi-d { font-size:0.85rem; margin-top:2px; }
.kpi-c { font-size:0.78rem; color:#808495; margin-top:4px; }
/* 1번 대표지수 띠 */
.ix-row { display:flex; flex-wrap:wrap; gap:6px 18px; padding:6px 10px; margin:-8px 0 4px; border:1px solid #e6eaea;
          border-radius:8px; background:#f7fafa; }
.ix { flex:1 1 120px; min-width:120px; }
.ix-n { font-size:0.78rem; color:#31333f; }
.ix-v { font-size:1.05rem; font-weight:600; white-space:nowrap; }
.ix-c { font-size:0.7rem; color:#808495; }
/* 첫 화면 탭 목록: 제목 칸 높이를 두 줄로 고정해 줄이 맞게 */
.cat-t { font-size:1.15rem; font-weight:700; color:#0d7680; line-height:1.3; min-height:2.6em; margin-top:10px; }
.cat-s { font-size:0.85rem; color:#808495; }
/* AI 대화창: 창 높이에 맞춰 대화 칸을 줄여 입력칸이 화면 아래 끝(Manage app 단추 자리)까지 내려가지 않게 */
.st-key-ai_chat_box, div:has(> .st-key-ai_chat_box) { height:clamp(200px, calc(100vh - 380px), 480px) !important;
    flex-basis:clamp(200px, calc(100vh - 380px), 480px) !important; }
/* 페이지 맨 아래에 여백: 끝까지 내리면 내용이 오른쪽 아래 단추에 가리지 않음 */
div[data-testid="stMainBlockContainer"] { padding-bottom:5rem; }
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

# (번호, 이름, 아이콘, 화면 함수 또는 준비 중 계획, 주소)
CATEGORIES = [
    ("1", "대표지수", "📉", indices.render, "indices"),
    ("2", "시장 지도", "🗺️", market_map.render, "maps"),
    ("3", "뉴스·브리핑", "📰", briefing.render, "news"),
    ("4", "거시지표", "🌐", macro.render, "macro"),
    ("5", "금리·채권", "📈", rates.render, "rates"),
    ("6", "경제 캘린더", "🗓️", calendar.render, "calendar"),
    ("7", "실적·컨센서스", "🧾", earnings.render, "earnings"),
    ("8", "밸류에이션", "⚖️", valuation.render, "valuation"),
    ("9", "기관 보유(13F·DART)", "🏦", holdings.render, "holdings"),
    ("10", "관심종목", "⭐", watch.render, "watch"),
]


def home():
    st.title("📊 투자 정보 플랫폼")
    st.caption("무료 공개 자료로 만드는 개인용 대시보드 · 카테고리를 하나씩 완성해 갑니다")
    for start in range(0, len(CATEGORIES), 4):          # 4개씩 한 줄: 줄마다 새 칸이라 세로 위치가 맞음
        cols = st.columns(4)
        for col, (num, name, icon, body, _) in zip(cols, CATEGORIES[start:start + 4]):
            done = callable(body)
            col.markdown(f'<div class="cat-t">{icon} {num}. {name}</div>'
                         f'<div class="cat-s">{"✅ 사용 가능" if done else "⏳ 준비 중"}</div>', unsafe_allow_html=True)


pages = {"": [st.Page(home, title="홈", icon="🏠", url_path="home", default=True)]}
cat_pages = []
for num, name, icon, body, slug in CATEGORIES:
    fn = body if callable(body) else make(name, body)

    def _wrap(fn=fn, num=num, name=name, icon=icon):
        context.set_tab(f"{num}. {name}")
        st.markdown(f"## {icon} {num}. {name}")
        fn()

    cat_pages.append(st.Page(_wrap, title=f"{num}. {name}", icon=icon, url_path=slug))
pages["카테고리"] = cat_pages
pages["설정"] = [st.Page(connections.render, title="자료 연결 점검", icon="⚙️", url_path="connections")]

pg = st.navigation(pages)
context.reset(pg.title)
show_chat = st.sidebar.toggle("AI 대화창 보이기", value=True, key="show_chat")
if show_chat:
    width = st.sidebar.select_slider("AI 대화창 폭", options=[20, 25, 30, 35, 40], value=25, key="chat_pct")
    main, side = st.columns([100 - width, width], gap="medium")
    with main:
        pg.run()
    with side:
        chat.panel()
else:
    pg.run()
