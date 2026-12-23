"""Offline integration tests for the MarketPulse pipeline."""

from pathlib import Path

import pandas as pd
import pytest

from src.pipeline import build_comparison

FIXTURES = Path(__file__).parent / "fixtures"
START = "2026-03-02"
END = "2026-03-04"


def local_source(symbols, start, end):
    """Simulate a market data source using synthetic prices."""
    data = pd.read_csv(
        FIXTURES / "prices_valid.csv",
        parse_dates=["date"],
    )

    prices = data.pivot(
        index="date",
        columns="symbol",
        values="price",
    )

    return {
        "prices": prices[list(symbols)],
        "metadata": {
            "source": "Synthetic CSV",
            "interval": "1d",
            "timezone": "Europe/Paris",
            "start": start,
            "end": end,
        },
    }


def test_pipeline_three_series():
    result = build_comparison(local_source, START, END)

    assert set(result["base_100"]) == {"TTE.PA", "AI.PA", "^FCHI"}
    assert len(result["dates"]) == 3


def test_pipeline_base_100():
    result = build_comparison(local_source, START, END)

    assert result["base_100"]["TTE.PA"] == pytest.approx([100, 110, 121])
    assert result["base_100"]["AI.PA"] == pytest.approx([100, 90, 108])
    assert result["base_100"]["^FCHI"] == pytest.approx([100, 105, 110])


def test_pipeline_performances():
    result = build_comparison(local_source, START, END)
    kpis = result["kpis"]

    assert len(kpis) == 3
    assert kpis["TTE.PA"]["total_return_pct"] == pytest.approx(21)
    assert kpis["AI.PA"]["total_return_pct"] == pytest.approx(8)
    assert kpis["^FCHI"]["total_return_pct"] == pytest.approx(10)


def test_pipeline_benchmark_spreads():
    result = build_comparison(local_source, START, END)
    kpis = result["kpis"]

    assert kpis["TTE.PA"]["spread_vs_benchmark_pp"] == pytest.approx(11)
    assert kpis["AI.PA"]["spread_vs_benchmark_pp"] == pytest.approx(-2)
    assert kpis["^FCHI"]["spread_vs_benchmark_pp"] is None


def test_pipeline_metadata():
    result = build_comparison(
        local_source,
        "2026-03-01",
        "2026-03-05",
    )

    metadata = result["metadata"]

    assert metadata["source"] == "Synthetic CSV"
    assert metadata["interval"] == "1d"
    assert metadata["effective_start"] == START
    assert metadata["effective_end"] == END


def test_pipeline_date_filtering():
    result = build_comparison(local_source, "2026-03-03", END)

    assert result["dates"] == ["2026-03-03", "2026-03-04"]
    assert all(values[0] == 100 for values in result["base_100"].values())


def test_pipeline_invalid_dates():
    with pytest.raises(ValueError, match="Expected"):
        build_comparison(local_source, END, START)


def test_pipeline_network_failure():
    def unavailable_source(symbols, start, end):
        raise ConnectionError("Simulated network failure")

    with pytest.raises(RuntimeError, match="Market data unavailable"):
        build_comparison(unavailable_source, START, END)
