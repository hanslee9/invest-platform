"""모든 화면 맨 위의 대표지수 5개 띠(현재값·1일 등락)와 기간별 차트(최대 5년). 자료는 Yahoo(yfinance)."""
import html
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from config.benchmarks import INDICES
from core import context
from core.ui import NEG, line_chart
from sources.yahoo import price_history
from views import watch as W

# 기간 이름 → 기준일 계산(8번 관심종목과 같은 방식). 최대 5년.
PERIODS = [("1개월", {"months": 1}), ("3개월", {"months": 3}), ("6개월", {"months": 6}), ("연초 이후", {"ytd": True}),
           ("1년", {"years": 1}), ("3년", {"years": 3}), ("5년", {"years": 5})]
COMPARE = "5개 비교"
KR = ("^KS11", "^KQ11")


def _hist5(sym):
    """5년 일별 종가. 15분 저장(성공했을 때만)."""
    return W._cached(("hist5", sym), lambda: price_history(sym, "5y"), ok=lambda h: not h.empty)


def _safe(sym):
    try:
        return _hist5(sym)
    except Exception:
        return pd.DataFrame(columns=["Close", "Volume"])


def load():
    with ThreadPoolExecutor(max_workers=5) as ex:
        return dict(zip([c for c, _ in INDICES], ex.map(_safe, [c for c, _ in INDICES])))


def start_of(h, kw):
    """기간 시작 기준일: 그 기간 전 날짜 이전의 마지막 거래일(연초 이후는 지난해 마지막 거래일)."""
    last = h.index[-1]
    if kw.get("ytd"):
        prior = h[h.index < pd.Timestamp(last.year, 1, 1)].index
    else:
        ref = last - pd.DateOffset(months=kw.get("months", 0), years=kw.get("years", 0))
        prior = h[h.index <= ref].index
    return prior[-1] if len(prior) else h.index[0]


def _when(sym, h):
    now = datetime.now(timezone(timedelta(hours=9)))
    d = h.index[-1]
    live = d.date() >= now.date() and sym in KR and (now.hour, now.minute) < (15, 40)   # 한국장 마감(15:30) 뒤면 종가
    return d.strftime("%m-%d") + (" 장중·지연" if live else " 종가")


def strip(hists):
    """지수 5개를 한 줄로: 이름, 현재값, 전 거래일 대비 등락률."""
    cells = []
    for sym, name in INDICES:
        h = hists.get(sym)
        if h is None or len(h) < 2:
            cells.append(f'<div class="ix"><div class="ix-n">{name}</div><div class="ix-v">-</div>'
                         f'<div class="ix-c">Yahoo 자료 없음</div></div>')
            continue
        cur, prev = float(h["Close"].iloc[-1]), float(h["Close"].iloc[-2])
        d = (cur / prev - 1) * 100
        color = NEG if d < 0 else "#0d7680"
        when = _when(sym, h)
        cells.append(f'<div class="ix"><div class="ix-n">{html.escape(name)}</div>'
                     f'<div class="ix-v">{cur:,.2f} <span style="color:{color};font-size:0.85rem;">{d:+.2f}%</span></div>'
                     f'<div class="ix-c">{when}</div></div>')
        context.add("지수", f"{name}: {cur:,.2f} ({d:+.2f}%, {when}, Yahoo)")
    st.markdown(f'<div class="ix-row">{"".join(cells)}</div>', unsafe_allow_html=True)


def chart(hists):
    pick = st.segmented_control("지수", [COMPARE] + [n for _, n in INDICES], default=COMPARE, key="idx_pick") or COMPARE
    per = st.segmented_control("기간", [p for p, _ in PERIODS], default="1년", key="idx_period") or "1년"
    kw = dict(PERIODS)[per]
    series, chg = {}, []
    for sym, name in INDICES:
        h = hists.get(sym)
        if h is None or len(h) < 2 or (pick != COMPARE and pick != name):
            continue
        c = h.loc[h.index >= start_of(h, kw), "Close"]
        if len(c) < 2:
            continue
        series[name] = c / c.iloc[0] * 100 if pick == COMPARE else c
        chg.append((name, (c.iloc[-1] / c.iloc[0] - 1) * 100, c.index[0]))
    if not series:
        st.caption("지수 자료를 받지 못했습니다.")
        return
    df = pd.DataFrame(series).sort_index()
    if pick == COMPARE:
        line_chart(df, f"{per} 전 = 100", rule=100, height=300)
    else:
        line_chart(df, f"{pick} (pt)", height=300)
    parts = [f"{n} <b style='color:{NEG if v < 0 else '#0d7680'}'>{v:+.1f}%</b>" for n, v, _ in chg]
    since = min(s for _, _, s in chg).strftime("%Y-%m-%d")
    st.markdown(f"<div style='font-size:0.85rem;'>{per} 등락({since} 종가 기준): {' · '.join(parts)}</div>",
                unsafe_allow_html=True)
    context.add("지수", f"{per} 등락: " + ", ".join(f"{n} {v:+.1f}%" for n, v, _ in chg))
    st.caption("Yahoo 일별 종가. '5개 비교'는 시작일 종가를 100으로 맞춘 값이고, 지수 하나를 고르면 실제 지수 값입니다. "
               "미국과 한국은 쉬는 날이 달라 선이 끊겨 보일 수 있습니다.")


def render(expanded=False):
    hists = load()
    strip(hists)
    with st.expander("📈 대표지수 기간별 차트 (최대 5년)", expanded=expanded):
        chart(hists)
