import pytest

from analytics.calculations import (
    align_common_dates,
    build_analytics_snapshot,
    compute_base_100,
    compute_cumulative_returns,
    compute_kpis,
    filter_rows_by_period,
)


def _sample_rows() -> list[dict]:
    return [
        # 2026-01-01 (common)
        {"date": "2026-01-01", "symbol": "TTE.PA", "price": 100.0},
        {"date": "2026-01-01", "symbol": "AI.PA", "price": 50.0},
        {"date": "2026-01-01", "symbol": "^FCHI", "price": 200.0},
        # 2026-01-02 (missing AI.PA -> excluded)
        {"date": "2026-01-02", "symbol": "TTE.PA", "price": 105.0},
        {"date": "2026-01-02", "symbol": "^FCHI", "price": 205.0},
        # 2026-01-15 (common)
        {"date": "2026-01-15", "symbol": "TTE.PA", "price": 110.0},
        {"date": "2026-01-15", "symbol": "AI.PA", "price": 55.0},
        {"date": "2026-01-15", "symbol": "^FCHI", "price": 210.0},
        # 2026-03-10 (common)
        {"date": "2026-03-10", "symbol": "TTE.PA", "price": 120.0},
        {"date": "2026-03-10", "symbol": "AI.PA", "price": 60.0},
        {"date": "2026-03-10", "symbol": "^FCHI", "price": 220.0},
    ]


def test_align_common_dates():
    dates, series, excluded = align_common_dates(_sample_rows())
    assert dates == ["2026-01-01", "2026-01-15", "2026-03-10"]
    assert excluded == ["2026-01-02"]
    assert series["TTE.PA"] == [100.0, 110.0, 120.0]
    assert series["AI.PA"] == [50.0, 55.0, 60.0]
    assert series["^FCHI"] == [200.0, 210.0, 220.0]


def test_align_raises_on_empty_or_too_few_dates():
    with pytest.raises(ValueError, match="empty"):
        align_common_dates([])

    single_date = [
        {"date": "2026-01-01", "symbol": "TTE.PA", "price": 100.0},
        {"date": "2026-01-01", "symbol": "AI.PA", "price": 50.0},
        {"date": "2026-01-01", "symbol": "^FCHI", "price": 200.0},
    ]
    with pytest.raises(ValueError, match="At least 2 common dates"):
        align_common_dates(single_date)


def test_base_100_and_cumulative_returns():
    prices = [200.0, 210.0, 220.0]
    assert compute_base_100(prices) == pytest.approx([100.0, 105.0, 110.0])
    assert compute_cumulative_returns(prices) == pytest.approx([0.0, 5.0, 10.0])


def test_kpis_spread_in_pp():
    series = {
        "TTE.PA": [100.0, 120.0],
        "AI.PA": [50.0, 52.5],
        "^FCHI": [200.0, 210.0],
    }
    kpis = compute_kpis(series)
    assert kpis["TTE.PA"]["total_return_pct"] == pytest.approx(20.0)
    assert kpis["TTE.PA"]["spread_vs_benchmark_pp"] == pytest.approx(15.0)
    assert kpis["AI.PA"]["total_return_pct"] == pytest.approx(5.0)
    assert kpis["AI.PA"]["spread_vs_benchmark_pp"] == pytest.approx(0.0)
    assert kpis["^FCHI"]["total_return_pct"] == pytest.approx(5.0)
    assert kpis["^FCHI"]["spread_vs_benchmark_pp"] is None


def test_filter_before_align_and_snapshot():
    rows = _sample_rows()
    # Add a newer incomplete date (missing AI.PA):
    # window 1M should anchor on 2026-03-20 (not 2026-03-10), leaving < 2 common dates
    rows_with_incomplete_latest = rows + [
        {"date": "2026-03-20", "symbol": "TTE.PA", "price": 122.0},
        {"date": "2026-03-20", "symbol": "^FCHI", "price": 222.0},
    ]
    with pytest.raises(ValueError, match="At least 2 common dates"):
        build_analytics_snapshot(rows_with_incomplete_latest, period="1M")

    with pytest.raises(ValueError, match="Unsupported period"):
        filter_rows_by_period(rows, period="2Y")

    snapshot = build_analytics_snapshot(rows, period="1Y")
    assert snapshot["dates"] == ["2026-01-01", "2026-01-15", "2026-03-10"]
    assert snapshot["excluded_dates"] == ["2026-01-02"]
    assert snapshot["base_100"]["TTE.PA"] == pytest.approx([100.0, 110.0, 120.0])
    assert snapshot["kpis"]["TTE.PA"]["spread_vs_benchmark_pp"] == pytest.approx(10.0)
