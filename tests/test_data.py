"""Offline tests using synthetic prices from P05."""

from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

from src.data.fetch import fetch_prices
from src.data.preprocessing import normalize_prices
from src.data.validation import VALID_SYMBOLS

CSV = Path(__file__).parent / "fixtures" / "prices_valid.csv"
START = "2026-03-02"
END = "2026-03-04"


@pytest.fixture
def prices():
    table = pd.read_csv(CSV).pivot(
        index="date",
        columns="symbol",
        values="price",
    )
    table.index = pd.to_datetime(table.index)
    return table.iloc[::-1].copy()


@pytest.fixture(autouse=True)
def download(prices):
    with patch("src.data.fetch.yf.download") as mock:
        mock.return_value = pd.concat(
            {"Close": prices, "Adj Close": prices * 0.9},
            axis=1,
        )
        yield mock


def test_normalized_prices():
    raw = fetch_prices(VALID_SYMBOLS, START, END)
    result = normalize_prices(raw)

    pd.testing.assert_frame_equal(
        result["prices"],
        pd.read_csv(CSV),
    )

    assert result["metadata"] == raw["metadata"]
    assert result["metadata"]["source"] == "Yahoo Finance"
    assert sum(result["rejected"].values()) == 0
    assert result["duplicates_removed"] == 0


def test_inclusive_dates(download):
    raw = fetch_prices(VALID_SYMBOLS, "2026-03-03", END)
    options = download.call_args.kwargs

    assert options["start"] == "2026-03-03"
    assert options["end"] == "2026-03-05"
    assert options["interval"] == "1d"
    assert options["auto_adjust"] is False
    assert raw["prices"].index.strftime("%Y-%m-%d").tolist() == ["2026-03-03", END]


def test_reversed_dates(download):
    with pytest.raises(ValueError, match="Invalid date range"):
        fetch_prices(VALID_SYMBOLS, END, START)

    download.assert_not_called()


def test_missing_symbol(download):
    download.return_value = download.return_value.drop(
        columns="AI.PA",
        level=1,
    )

    with pytest.raises(ValueError, match="AI[.]PA"):
        fetch_prices(VALID_SYMBOLS, START, END)


def test_empty_response(download):
    download.return_value = pd.DataFrame()

    with pytest.raises(RuntimeError, match="No closing prices"):
        fetch_prices(VALID_SYMBOLS, START, END)


def test_network_error(download):
    download.side_effect = TimeoutError("Simulated timeout")

    with pytest.raises(RuntimeError, match="Yahoo Finance unavailable"):
        fetch_prices(VALID_SYMBOLS, START, END)


def test_paris_dates(prices):
    prices.index = prices.index.tz_localize("Europe/Paris").tz_convert("UTC")

    result = normalize_prices({"prices": prices, "metadata": {"source": "synthetic"}})

    pd.testing.assert_frame_equal(
        result["prices"],
        pd.read_csv(CSV),
    )


def test_missing_price(prices):
    prices.loc["2026-03-03", "AI.PA"] = float("nan")

    result = normalize_prices({"prices": prices, "metadata": {"source": "synthetic"}})

    assert result["rejected"]["AI.PA"] == 1
    assert len(result["prices"]) == 8
    assert (result["prices"]["date"] == "2026-03-03").sum() == 2


def test_identical_duplicates(prices):
    repeated = pd.concat([prices, prices.iloc[[0]]])

    result = normalize_prices({"prices": repeated, "metadata": {"source": "synthetic"}})

    assert result["duplicates_removed"] == 3
    assert sum(result["rejected"].values()) == 0

    pd.testing.assert_frame_equal(
        result["prices"],
        pd.read_csv(CSV),
    )


def test_conflicting_duplicates(prices):
    repeated = pd.concat([prices, prices.iloc[[0]]])
    repeated.iloc[-1, 0] += 1

    with pytest.raises(ValueError, match="Conflicting prices"):
        normalize_prices({"prices": repeated, "metadata": {"source": "synthetic"}})
