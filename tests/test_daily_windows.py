import pandas as pd

from aqi.agents.cleaner import _daily


def test_eight_hour_pollutant_window_does_not_bridge_hourly_gaps():
    frame = pd.DataFrame({"station": ["A"] * 6,
                          "timestamp": pd.date_range("2024-01-01", periods=6, freq="2h"),
                          "PM2.5": [20.0] * 6, "CO": [1.0] * 6})
    daily = _daily(frame, ["PM2.5", "CO"], min_hours=1)
    assert pd.isna(daily.loc[0, "CO"])


def test_eight_hour_pollutant_window_accepts_contiguous_observations():
    frame = pd.DataFrame({"station": ["A"] * 6,
                          "timestamp": pd.date_range("2024-01-01", periods=6, freq="h"),
                          "PM2.5": [20.0] * 6, "CO": [1.0] * 6})
    daily = _daily(frame, ["PM2.5", "CO"], min_hours=1)
    assert daily.loc[0, "CO"] == 1.0
