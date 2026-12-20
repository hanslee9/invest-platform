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
    """선 차트. 마우스를 올리면 가장 가까운 날짜에 세로선이 생기고, 그 날짜의 모든 지표 값이 팝업으로 뜸."""
    if df.dropna(how="all").empty:
        st.caption("자료를 불러오지 못했습니다.")
        return
    df = df.copy()
    df.columns = [str(c) for c in df.columns]
    names = list(df.columns)
    long = df.rename_axis("날짜").reset_index().melt("날짜", var_name="지표", value_name="값").dropna()
    color = alt.Color("지표:N", scale=alt.Scale(domain=names, range=PALETTE),
                      legend=alt.Legend(orient="bottom", title=None))
    hover = alt.selection_point(nearest=True, on="pointerover", fields=["날짜"], empty=False, clear="pointerout")

    base = alt.Chart(long).encode(x=alt.X("날짜:T", title=None))
    lines = base.mark_line().encode(
        y=alt.Y("값:Q", title=y_title, scale=alt.Scale(zero=False)), color=color)
    points = lines.mark_point(filled=True, size=45).encode(
        opacity=alt.condition(hover, alt.value(1), alt.value(0)))
    tips = [alt.Tooltip("날짜:T", title="날짜", format="%Y-%m-%d")] + [
        alt.Tooltip(f"{n}:Q", title=n, format=",.2f") for n in names]
    vline = base.transform_pivot("지표", value="값", groupby=["날짜"]).mark_rule(color="#7a7a7a").encode(
        opacity=alt.condition(hover, alt.value(0.6), alt.value(0)), tooltip=tips,
    ).add_params(hover)
    ch = alt.layer(lines, points, vline)
    if rule is not None:
        ch = alt.layer(ch, alt.Chart(pd.DataFrame({"y": [rule]})).mark_rule(
            color="#990f3d", strokeDash=[4, 3]).encode(y="y:Q"))
    st.altair_chart(ch.properties(height=height), width="stretch")


def bar_chart(s: pd.Series, y_title: str, height=240):
    """막대 차트. 마우스를 올린 막대가 진해지고 날짜와 값이 팝업으로 뜸."""
    s = s.dropna()
    if s.empty:
        st.caption("자료를 불러오지 못했습니다.")
        return
    df = s.rename("값").rename_axis("날짜").reset_index()
    hover = alt.selection_point(nearest=True, on="pointerover", fields=["날짜"], empty=False, clear="pointerout")
    ch = alt.Chart(df).mark_bar().encode(
        x=alt.X("날짜:T", title=None),
        y=alt.Y("값:Q", title=y_title),
        color=alt.condition("datum.값 < 0", alt.value("#990f3d"), alt.value(ACCENT)),
        opacity=alt.condition(hover, alt.value(1), alt.value(0.75)),
        tooltip=[alt.Tooltip("날짜:T", title="날짜", format="%Y-%m"), alt.Tooltip("값:Q", title=y_title, format=",.2f")],
    ).add_params(hover)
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
