"""모든 카테고리가 같이 쓰는 화면 조각: 수치 카드, 선·막대 차트, 자동 메모."""
import altair as alt
import pandas as pd
import streamlit as st

ACCENT = "#0d7680"
PALETTE = ["#0d7680", "#c05a00", "#990f3d", "#5b6abf", "#7a7a7a", "#2e8b57"]


def fmt_value(v, unit):
    if v is None or pd.isna(v):
        return "-"
    if unit in ("천명", "천건"):
        return f"{v / 10:,.1f}만 {unit[1:]}"
    if unit == "pt":
        return f"{v:.1f}"
    return f"{v:.2f}{unit}" if abs(v) < 10 else f"{v:.1f}{unit}"


def kpi_card(col, label, value, unit, prev=None, when=None, freq_word="전기"):
    with col:
        delta = None
        if prev is not None and value is not None and not pd.isna(prev):
            d = value - prev
            if unit in ("천명", "천건"):
                delta = f"{d / 10:+,.1f}만 {unit[1:]} ({freq_word} 대비)"
            elif unit == "pt":
                delta = f"{d:+.1f} ({freq_word} 대비)"
            else:
                delta = f"{d:+.2f}%p ({freq_word} 대비)"
        st.metric(label, fmt_value(value, unit), delta, delta_color="off")
        st.caption(when or "자료 없음")


def line_chart(df: pd.DataFrame, y_title: str, rule=None, height=260):
    if df.dropna(how="all").empty:
        st.caption("자료를 불러오지 못했습니다.")
        return
    long = df.rename_axis("날짜").reset_index().melt("날짜", var_name="지표", value_name="값").dropna()
    ch = alt.Chart(long).mark_line().encode(
        x=alt.X("날짜:T", title=None),
        y=alt.Y("값:Q", title=y_title, scale=alt.Scale(zero=False)),
        color=alt.Color("지표:N", scale=alt.Scale(range=PALETTE), legend=alt.Legend(orient="bottom", title=None)),
        tooltip=[alt.Tooltip("날짜:T", format="%Y-%m-%d"), "지표", alt.Tooltip("값:Q", format=",.2f")],
    )
    if rule is not None:
        ch = ch + alt.Chart(pd.DataFrame({"y": [rule]})).mark_rule(color="#990f3d", strokeDash=[4, 3]).encode(y="y:Q")
    st.altair_chart(ch.properties(height=height), width="stretch")


def bar_chart(s: pd.Series, y_title: str, height=240):
    s = s.dropna()
    if s.empty:
        st.caption("자료를 불러오지 못했습니다.")
        return
    df = s.rename("값").rename_axis("날짜").reset_index()
    ch = alt.Chart(df).mark_bar().encode(
        x=alt.X("날짜:T", title=None),
        y=alt.Y("값:Q", title=y_title),
        color=alt.condition("datum.값 < 0", alt.value("#990f3d"), alt.value(ACCENT)),
        tooltip=[alt.Tooltip("날짜:T", format="%Y-%m"), alt.Tooltip("값:Q", format=",.2f")],
    )
    st.altair_chart(ch.properties(height=height), width="stretch")


def memo_box(notes, rules_text):
    if notes:
        for level, text in notes:
            icon = {"warn": "🔴", "watch": "🟠", "info": "🔵"}.get(level, "•")
            st.markdown(f"{icon} {text}")
    else:
        st.caption("기준에 걸린 변화가 없습니다.")
    with st.expander("메모 기준 보기"):
        st.markdown(rules_text)
