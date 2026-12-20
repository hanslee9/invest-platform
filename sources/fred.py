"""FRED: 키 없이 fredgraph CSV, Secrets에 FRED_API_KEY가 있으면 공식 API."""
import io
import json
import pandas as pd
import streamlit as st
from core.http import http_get


def _key():
    try:
        return st.secrets.get("FRED_API_KEY", None)
    except Exception:
        return None


@st.cache_data(ttl=60 * 60 * 6, show_spinner=False)
def fred_series(code: str, start: str) -> pd.Series:
    key = _key()
    if key:
        txt = http_get("https://api.stlouisfed.org/fred/series/observations",
                       {"series_id": code, "api_key": key, "file_type": "json", "observation_start": start})
        obs = json.loads(txt)["observations"]
        s = pd.Series({o["date"]: o["value"] for o in obs})
    else:
        txt = http_get("https://fred.stlouisfed.org/graph/fredgraph.csv", {"id": code, "cosd": start})
        df = pd.read_csv(io.StringIO(txt))
        s = pd.Series(df.iloc[:, 1].values, index=df.iloc[:, 0].values)
    s.index = pd.to_datetime(s.index)
    return pd.to_numeric(s, errors="coerce").dropna().rename(code)
