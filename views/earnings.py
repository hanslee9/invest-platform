"""4번 실적·컨센서스: 관심 종목의 실적 발표일, 예상치, 최근 실적과 예상 비교, 예상치 변화."""
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from config.watchlist import DEFAULT, NAMES
from core.ui import bar_chart, card, line_chart, memo_box, show_table
from sources.yahoo import _num, earnings_bundle

WEEK = "월화수목금토일"
PERIOD_NAMES = {"0q": "이번 분기", "+1q": "다음 분기", "0y": "올해", "+1y": "내년"}
_CACHE = {}
_TTL = 60 * 60 * 6


# ─────────────────────────────────────────────
# 자료 불러오기 (종목별 동시에, 성공한 것만 6시간 저장)
# ─────────────────────────────────────────────
def _get(sym):
    hit = _CACHE.get(sym)
    if hit and time.time() - hit[0] < _TTL:
        return hit[1]
    b = earnings_bundle(sym)
    if len(b["errors"]) < 6:          # 하나라도 받았으면 저장
        _CACHE[sym] = (time.time(), b)
    return b


def load(symbols):
    def one(sym):
        t0 = time.time()
        try:
            b = _get(sym)
        except Exception as e:
            b = {"symbol": sym, "calendar": {}, "history": pd.DataFrame(), "estimate": pd.DataFrame(),
                 "revenue": pd.DataFrame(), "trend": pd.DataFrame(), "revisions": pd.DataFrame(),
                 "errors": [f"{type(e).__name__}: {str(e)[:100]}"]}
        return sym, b, round(time.time() - t0, 1)

    data, timing = {}, {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        for sym, b, sec in ex.map(one, symbols):
            data[sym], timing[sym] = b, sec
    return data, timing


# ─────────────────────────────────────────────
# 계산 도우미
# ─────────────────────────────────────────────
def name_of(sym):
    return NAMES.get(sym, sym)


def is_krw(sym):
    return sym.endswith((".KS", ".KQ"))


def fmt_eps(v, sym):
    if v is None:
        return "-"
    return f"{v:,.0f}원" if is_krw(sym) else f"${v:,.2f}"


def fmt_rev(v, sym):
    if v is None:
        return "-"
    return f"{v / 1e12:,.1f}조 원" if is_krw(sym) else f"{v / 1e8:,.0f}억 달러"


def _cell(df, row, col):
    try:
        return _num(df.loc[row, col])
    except Exception:
        return None


def next_date(b, today):
    cal = b.get("calendar") or {}
    days = [d for d in cal.get("Earnings Date", []) or [] if isinstance(d, date)]
    if not days:
        return None, None
    future = [d for d in days if d >= today]
    d = min(future) if future else max(days)
    return d, bool(cal.get("Is Earnings Date Estimate"))


def history(b):
    """최근 분기 실적: DataFrame(분기말, 실제, 예상, 서프라이즈%)."""
    h = b.get("history")
    if h is None or h.empty or "epsActual" not in h.columns:
        return pd.DataFrame(columns=["실제", "예상", "서프라이즈"])
    h = h.sort_index()
    out = pd.DataFrame({"실제": pd.to_numeric(h["epsActual"], errors="coerce"),
                        "예상": pd.to_numeric(h.get("epsEstimate"), errors="coerce")})
    out["서프라이즈"] = (out["실제"] - out["예상"]) / out["예상"].abs() * 100
    out.loc[out["예상"].abs() < 1e-9, "서프라이즈"] = None
    return out.dropna(subset=["실제"])


def trend_change(b, period, days):
    cur = _cell(b["trend"], period, "current")
    old = _cell(b["trend"], period, f"{days}daysAgo")
    if cur is None or old is None or abs(old) < 1e-9:
        return None
    return (cur / old - 1) * 100


def _pct(v, digits=1):
    return "-" if v is None else f"{v:+.{digits}f}%"


def quarter_label(ts):
    return f"{ts.year}년 {ts.quarter}분기" if ts is not None else "-"


# ─────────────────────────────────────────────
# 화면 조각
# ─────────────────────────────────────────────
def kpis(data, today):
    cols = st.columns(4)
    upcoming = sorted((d, s) for s, b in data.items() for d, _ in [next_date(b, today)]
                      if d is not None and today <= d <= today + timedelta(days=30))
    if upcoming:
        d, s = upcoming[0]
        card(cols[0], "30일 안 실적 발표", f"{len(upcoming)}개 종목",
             f"가장 가까운 것: {name_of(s)} {d.month}/{d.day}", "Yahoo Finance 일정 기준")
    else:
        card(cols[0], "30일 안 실적 발표", "0개 종목", None, "Yahoo Finance 일정 기준")

    lasts = [history(b).iloc[-1] for b in data.values() if not history(b).empty]
    sur = [x["서프라이즈"] for x in lasts if x["서프라이즈"] is not None and not pd.isna(x["서프라이즈"])]
    beat = sum(1 for x in sur if x > 0)
    card(cols[1], "최근 분기 예상 상회", f"{beat} / {len(sur)}개 종목" if sur else "-", None, "EPS 기준, 각 종목 직전 분기")
    avg = sum(sur) / len(sur) if sur else None
    card(cols[2], "평균 서프라이즈", _pct(avg), None, "(실제 − 예상) ÷ 예상", value_num=avg)

    ch = [trend_change(b, "0y", 30) for b in data.values()]
    ch = [c for c in ch if c is not None]
    up, down = sum(1 for c in ch if c > 0.5), sum(1 for c in ch if c < -0.5)
    card(cols[3], "올해 EPS 예상 30일 변화", f"상향 {up} · 하향 {down}" if ch else "-", None, "±0.5% 넘게 바뀐 종목 수")


def schedule(data, today):
    rows = []
    for s, b in data.items():
        d, est = next_date(b, today)
        eps, lo, hi = (_cell(b["estimate"], "0q", c) for c in ("avg", "low", "high"))
        n = _cell(b["estimate"], "0q", "numberOfAnalysts")
        rev, g = _cell(b["revenue"], "0q", "avg"), _cell(b["revenue"], "0q", "growth")
        rows.append({"_d": d or date(2100, 1, 1), "종목": name_of(s), "코드": s,
                     "다음 실적 발표": f"{d.year}-{d.month:02d}-{d.day:02d}({WEEK[d.weekday()]})" if d else "-",
                     "남은 날": (f"D-{(d - today).days}" if d >= today else "지남") if d else "-",
                     "날짜": ("예상일" if est else "확정") if d else "-",
                     "이번 분기 EPS 예상": fmt_eps(eps, s),
                     "예상 범위": f"{fmt_eps(lo, s)} ~ {fmt_eps(hi, s)}" if lo is not None and hi is not None else "-",
                     "애널리스트 수": "-" if n is None else f"{n:.0f}명",
                     "매출 예상": fmt_rev(rev, s),
                     "매출 전년 대비": _pct(None if g is None else g * 100)})
    df = pd.DataFrame(rows).sort_values("_d").drop(columns="_d")
    show_table(df)


def results(data, pick):
    rows = []
    for s, b in data.items():
        h = history(b)
        row = {"종목": name_of(s)}
        for i, (ts, r) in enumerate(h.tail(4).iloc[::-1].iterrows()):
            row[["직전 분기", "2분기 전", "3분기 전", "4분기 전"][i]] = _pct(r["서프라이즈"])
        if not h.empty:
            last = h.iloc[-1]
            row["직전 분기(분기말)"] = quarter_label(h.index[-1])
            row["직전 실제 EPS"] = fmt_eps(_num(last["실제"]), s)
            row["직전 예상 EPS"] = fmt_eps(_num(last["예상"]), s)
        rows.append(row)
    cols = ["종목", "직전 분기(분기말)", "직전 실제 EPS", "직전 예상 EPS", "직전 분기", "2분기 전", "3분기 전", "4분기 전"]
    df = pd.DataFrame(rows).reindex(columns=cols).fillna("-")
    st.caption("오른쪽 네 칸은 EPS 서프라이즈(실제가 예상보다 몇 % 높았나)")
    show_table(df)

    h = history(data[pick])
    st.caption(f"{name_of(pick)} 분기별 서프라이즈(%) · 막대에 마우스를 올리면 값이 나옵니다")
    bar_chart(h["서프라이즈"].rename("서프라이즈(%)"), "서프라이즈(%)", height=220)


def revisions(data, pick):
    rows = []
    for s, b in data.items():
        up, dn = _cell(b["revisions"], "0y", "upLast30days"), _cell(b["revisions"], "0y", "downLast30days")
        rows.append({"종목": name_of(s),
                     "올해 EPS 예상": fmt_eps(_cell(b["trend"], "0y", "current"), s),
                     "30일 전 대비": _pct(trend_change(b, "0y", 30)),
                     "90일 전 대비": _pct(trend_change(b, "0y", 90)),
                     "내년 EPS 예상": fmt_eps(_cell(b["trend"], "+1y", "current"), s),
                     "내년 30일 전 대비": _pct(trend_change(b, "+1y", 30)),
                     "최근 30일 상향 의견": "-" if up is None else f"{up:.0f}명",
                     "최근 30일 하향 의견": "-" if dn is None else f"{dn:.0f}명"})
    show_table(pd.DataFrame(rows))

    tr = data[pick]["trend"]
    if tr is None or tr.empty:
        st.caption(f"{name_of(pick)}의 예상치 변화 자료가 없습니다.")
        return
    today = pd.Timestamp(date.today())
    pts = {}
    for p, label in PERIOD_NAMES.items():
        vals = {today - pd.Timedelta(days=n): _cell(tr, p, c)
                for n, c in [(90, "90daysAgo"), (60, "60daysAgo"), (30, "30daysAgo"), (7, "7daysAgo"), (0, "current")]}
        pts[label] = pd.Series(vals)
    unit = "원" if is_krw(pick) else "달러"
    st.caption(f"{name_of(pick)} EPS 예상치가 지난 90일 동안 어떻게 바뀌었나({unit})")
    line_chart(pd.DataFrame(pts).sort_index(), f"EPS({unit})", height=240)


# ─────────────────────────────────────────────
# 규칙 기반 메모
# ─────────────────────────────────────────────
RULES = """
- **발표 임박**: 실적 발표가 7일 안 (3일 안이면 빨강)
- **직전 분기**: 실제 EPS가 예상보다 낮았음(서프라이즈 마이너스) · 10% 넘게 높았음
- **예상치 변화**: 올해 EPS 예상이 30일 사이 ±3% 넘게 바뀜
- **애널리스트**: 최근 30일 하향 의견이 상향보다 많음
"""


def memo(data, today):
    notes = []
    for s, b in data.items():
        n = name_of(s)
        d, est = next_date(b, today)
        if d is not None and 0 <= (d - today).days <= 7:
            k = (d - today).days
            notes.append(("warn" if k <= 3 else "watch",
                          f"**{n}** 실적 발표가 {d.month}월 {d.day}일({WEEK[d.weekday()]})입니다 (D-{k}{', 예상일' if est else ''})."))
        h = history(b)
        if not h.empty and h["서프라이즈"].notna().iloc[-1]:
            v = float(h["서프라이즈"].iloc[-1])
            if v < 0:
                notes.append(("watch", f"**{n}** 직전 분기 EPS가 예상보다 {v:.1f}% 낮았습니다."))
            elif v > 10:
                notes.append(("info", f"**{n}** 직전 분기 EPS가 예상보다 {v:+.1f}% 높았습니다."))
        c = trend_change(b, "0y", 30)
        if c is not None and abs(c) >= 3:
            notes.append(("watch" if c < 0 else "info", f"**{n}** 올해 EPS 예상이 30일 사이 {c:+.1f}% 바뀌었습니다."))
        up, dn = _cell(b["revisions"], "0y", "upLast30days"), _cell(b["revisions"], "0y", "downLast30days")
        if up is not None and dn is not None and dn > up:
            notes.append(("watch", f"**{n}** 최근 30일 하향 의견({dn:.0f}명)이 상향({up:.0f}명)보다 많습니다."))
    order = {"warn": 0, "watch": 1, "info": 2}
    return sorted(notes, key=lambda x: order[x[0]])


# ─────────────────────────────────────────────
# 페이지
# ─────────────────────────────────────────────
def render():
    default = ", ".join(s for s, _ in DEFAULT)
    raw = st.text_input("관심 종목 (Yahoo Finance 코드, 쉼표로 구분 · 한국 종목은 005930.KS처럼)",
                        value=default, key="earn_tickers")
    symbols = list(dict.fromkeys(x.strip().upper() for x in raw.split(",") if x.strip()))[:20]
    if not symbols:
        st.info("종목 코드를 한 개 이상 넣어 주세요.")
        return
    today = date.today()
    with st.spinner("실적 자료를 불러오는 중..."):
        data, timing = load(symbols)

    kpis(data, today)
    st.markdown("---")
    st.markdown("**① 다음 실적 발표와 이번 분기 예상치** · 날짜는 현지 기준, 가까운 순")
    schedule(data, today)

    st.markdown("---")
    pick = st.selectbox("그래프로 볼 종목", symbols, format_func=lambda s: f"{name_of(s)} ({s})", key="earn_pick")
    st.markdown("**② 최근 실적과 예상 비교** · EPS(주당순이익)")
    results(data, pick)

    st.markdown("---")
    st.markdown("**③ 예상치 변화** · 애널리스트 예상이 올라가는지 내려가는지")
    revisions(data, pick)

    st.markdown("---")
    st.markdown("**④ 자동 메모** · 정해 둔 기준에 걸린 것만")
    memo_box(memo(data, today), RULES)

    failed = [s for s, b in data.items() if len(b["errors"]) >= 6]
    if failed:
        st.warning("자료를 받지 못한 종목: " + ", ".join(f"{name_of(s)}({s})" for s in failed))
    with st.expander("진단 (종목별 소요 시간·오류)"):
        show_table(pd.DataFrame([{"종목": name_of(s), "코드": s, "받는 데 걸린 시간(초)": timing[s],
                                  "과거 실적 분기 수": len(history(b)),
                                  "오류": " / ".join(b["errors"])} for s, b in data.items()]))
    st.caption("출처: Yahoo Finance(애널리스트 예상치·실적·발표일, yfinance로 받음) · 자료는 6시간 동안 저장해 두고 씁니다 · "
               "예상치는 증권사 애널리스트 평균이며, 한국 종목은 예상치가 비어 있을 수 있습니다")
