"""
Load OHLC from the local data lake ($AUDITS_LAKE) and build NY-clock bars.

Lake schema: (ts: UTC, open, high, low, close, volume), one parquet per year.

FX trading day = the 17:00 NY -> 17:00 NY session, labelled by the date it
closes on (Sunday-evening trading belongs to Monday). That is the FX standard
and removes ICT's "Sunday candle" problem (M01-E04 @14:01) by construction.
Weekly bars group trading days by ISO week; monthly bars by calendar month
of the trading day.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

import os

# Data is not shipped with this repo. Point AUDITS_LAKE at your own copy (see ../data/README.md).
LAKE_ROOT = Path(os.environ.get("AUDITS_LAKE", Path(__file__).resolve().parents[2] / "data" / "lake"))
NY = "America/New_York"

FX_MAJORS = ["EURUSD", "GBPUSD", "AUDUSD", "NZDUSD", "USDJPY", "USDCAD", "USDCHF"]
FX_ALL = FX_MAJORS + ["EURGBP", "EURJPY", "GBPJPY"]

# ICE DXY weights. SEK (4.2%) is not in the lake, so the index is rebuilt
# from the other five legs with the exponents rescaled to sum to 1.
_DXY_W = {"EURUSD": -0.576, "USDJPY": 0.136, "GBPUSD": -0.119, "USDCAD": 0.091, "USDCHF": 0.036}


def pip_size(symbol: str) -> float:
    if symbol.endswith("JPY"):
        return 0.01
    if symbol == "XAUUSD":
        return 0.1
    return 0.0001


@lru_cache(maxsize=64)
def load_raw(symbol: str, timeframe: str = "H1", asset_class: str = "fx") -> pd.DataFrame:
    d = LAKE_ROOT / asset_class / symbol / timeframe
    files = sorted(d.glob("*.parquet"))
    if not files:
        raise FileNotFoundError(d)
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    df = df.drop_duplicates("ts", keep="last").sort_values("ts").reset_index(drop=True)
    df["ts"] = pd.to_datetime(df["ts"], utc=True)
    return df[["ts", "open", "high", "low", "close", "volume"]]


def with_ny(df: pd.DataFrame) -> pd.DataFrame:
    """Add NY-local time and the FX trading-day label (17:00 NY roll)."""
    out = df.copy()
    out["ny"] = out["ts"].dt.tz_convert(NY)
    # +7h moves 17:00 NY to midnight, so the date is the session's closing day.
    out["tday"] = (out["ny"] + pd.Timedelta(hours=7)).dt.tz_localize(None).dt.normalize()
    out = out[out["tday"].dt.dayofweek < 5]
    return out.reset_index(drop=True)


def _agg(g: pd.core.groupby.DataFrameGroupBy) -> pd.DataFrame:
    return g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                 close=("close", "last"), nbars=("close", "size"))


@lru_cache(maxsize=64)
def daily(symbol: str, asset_class: str = "fx", min_bars: int = 12) -> pd.DataFrame:
    """NY-17:00 daily bars from H1. Thin days (holidays) with < min_bars hours are dropped."""
    return daily_from_h1(load_raw(symbol, "H1", asset_class), min_bars)


def daily_from_h1(h1: pd.DataFrame, min_bars: int = 12) -> pd.DataFrame:
    h = with_ny(h1)
    d = _agg(h.groupby("tday"))
    d = d[d["nbars"] >= min_bars].drop(columns="nbars")
    d.index.name = "date"
    return d


def resample_days(d: pd.DataFrame, rule: str) -> pd.DataFrame:
    """rule: 'W' (ISO week, labelled by its first trading day) or 'M' (calendar month)."""
    idx = d.index
    if rule == "W":
        key = idx - pd.to_timedelta(idx.dayofweek, unit="D")
    elif rule == "M":
        key = idx.to_period("M").to_timestamp()
    else:
        raise ValueError(rule)
    out = _agg(d.groupby(key)).drop(columns="nbars")
    out.index.name = "date"
    return out


def weekly(symbol: str) -> pd.DataFrame:
    return resample_days(daily(symbol), "W")


def monthly(symbol: str) -> pd.DataFrame:
    return resample_days(daily(symbol), "M")


@lru_cache(maxsize=1)
def dxy_hourly() -> pd.DataFrame:
    """Synthetic DXY (5 of 6 ICE legs, SEK missing, exponents rescaled) from H1 closes.

    Each hourly value is the geometric index of the legs' hourly closes, so
    bar highs/lows are the max/min of hourly index closes: slightly
    understates true extremes, but it's consistent, which is what SMT
    comparisons need.
    """
    wsum = sum(abs(w) for w in _DXY_W.values())
    closes = pd.concat({s: load_raw(s, "H1").set_index("ts")["close"] for s in _DXY_W}, axis=1).dropna()
    logi = sum((w / wsum) * np.log(closes[s]) for s, w in _DXY_W.items())
    idx = 100.0 * np.exp(logi - logi.iloc[0])
    return pd.DataFrame({"ts": idx.index, "open": idx.shift(1).fillna(idx).values, "high": idx.values,
                         "low": idx.values, "close": idx.values, "volume": 0.0})


@lru_cache(maxsize=1)
def dxy_daily() -> pd.DataFrame:
    h = with_ny(dxy_hourly())
    d = _agg(h.groupby("tday"))
    d = d[d["nbars"] >= 12].drop(columns="nbars")
    d["high"] = np.maximum(d["high"], d[["open", "close"]].max(axis=1))
    d["low"] = np.minimum(d["low"], d[["open", "close"]].min(axis=1))
    d.index.name = "date"
    return d
