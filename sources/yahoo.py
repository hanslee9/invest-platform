"""Yahoo Finance (yfinance): 실적 발표일, 실적 예상치(컨센서스), 과거 실적, 예상치 변화. 키 불필요."""
import pandas as pd


def _num(v):
    try:
        f = float(v)
        return None if pd.isna(f) else f
    except (TypeError, ValueError):
        return None


def earnings_bundle(symbol: str) -> dict:
    """한 종목의 실적 관련 자료를 한 번에. 빠진 항목은 비어 있는 채로 돌려줌."""
    import yfinance as yf
    t = yf.Ticker(symbol)
    out = {"symbol": symbol, "calendar": {}, "history": pd.DataFrame(), "estimate": pd.DataFrame(),
           "revenue": pd.DataFrame(), "trend": pd.DataFrame(), "revisions": pd.DataFrame(), "errors": []}
    for key, getter in [("calendar", lambda: t.calendar), ("history", lambda: t.earnings_history),
                        ("estimate", lambda: t.earnings_estimate), ("revenue", lambda: t.revenue_estimate),
                        ("trend", lambda: t.eps_trend), ("revisions", lambda: t.eps_revisions)]:
        try:
            v = getter()
            if v is not None:
                out[key] = v
        except Exception as e:
            out["errors"].append(f"{key}: {type(e).__name__}: {str(e)[:80]}")
    return out
