import pandas as pd

from aqi.agents.features import _calendar_lag, _calendar_rolling


def test_calendar_lags_do_not_cross_missing_days_or_stations():
    frame = pd.DataFrame({"station": ["A", "A", "A", "B", "B"],
                          "date": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-04",
                                                  "2024-01-01", "2024-01-02"]),
                          "aqi_f": [10, 20, 40, 100, 200]})
    lag1 = _calendar_lag(frame, "aqi_f", 1)
    assert pd.isna(lag1.iloc[0]) and lag1.iloc[1] == 10
    assert pd.isna(lag1.iloc[2]) and pd.isna(lag1.iloc[3])
    assert lag1.iloc[4] == 100


def test_calendar_lag_keeps_a_true_two_day_lag():
    frame = pd.DataFrame({"station": ["A", "A", "A"],
                          "date": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"]),
                          "aqi_f": [10, 20, 30]})
    assert _calendar_lag(frame, "aqi_f", 2).iloc[2] == 10


def test_two_day_lag_survives_a_missing_intermediate_day():
    frame = pd.DataFrame({"station": ["A", "A"],
                          "date": pd.to_datetime(["2024-01-01", "2024-01-03"]),
                          "aqi_f": [10, 30]})
    assert _calendar_lag(frame, "aqi_f", 2).iloc[1] == 10


def test_rolling_window_uses_calendar_days_and_respects_stations():
    frame = pd.DataFrame({"station": ["A", "A", "A", "B", "B"],
                          "date": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-05",
                                                  "2024-01-04", "2024-01-05"]),
                          "aqi_f": [10, 20, 50, 100, 200]})
    result = _calendar_rolling(frame, "aqi_f", 3, "mean")
    assert result.iloc[1] == 15
    assert pd.isna(result.iloc[2])
    assert result.iloc[4] == 150
