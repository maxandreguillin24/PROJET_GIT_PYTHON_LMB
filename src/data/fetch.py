from datetime import date, timedelta

import pandas as pd
import yfinance as yf

from src.data.validation import VALID_SYMBOLS, is_valid_date


def fetch_prices(symbols, start, end):
    """Fetch daily closes between two inclusive ISO dates, up to yesterday in Paris."""
    symbols = list(symbols)

    if sorted(symbols) != sorted(VALID_SYMBOLS):
        raise ValueError(f"Expected each symbol exactly once: {VALID_SYMBOLS}")

    if not is_valid_date(start) or not is_valid_date(end):
        raise ValueError("Dates must use YYYY-MM-DD.")

    first_day = date.fromisoformat(start)
    today = pd.Timestamp.now(tz="Europe/Paris").date()
    last_day = min(date.fromisoformat(end), today - timedelta(days=1))

    if first_day > last_day:
        raise ValueError("Invalid date range or no completed day in the period.")

    # Yahoo excludes the end date.
    try:
        data = yf.download(
            tickers=symbols,
            start=start,
            end=(last_day + timedelta(days=1)).isoformat(),
            interval="1d",
            auto_adjust=False,
            ignore_tz=False,
            keepna=True,
            progress=False,
            threads=False,
            timeout=15,
        )
    except Exception as exc:
        raise RuntimeError("Yahoo Finance unavailable. Please retry.") from exc

    if data is None or data.empty or "Close" not in data:
        raise RuntimeError("No closing prices returned by Yahoo Finance.")

    prices = data["Close"]

    if not isinstance(prices, pd.DataFrame) or not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Unexpected Yahoo Finance format.")

    if prices.index.hasnans:
        raise ValueError("Missing trading date.")

    if prices.index.tz is not None:
        prices = prices.tz_convert("Europe/Paris")

    dates = prices.index.date
    prices = prices[(dates >= first_day) & (dates <= last_day)]

    for symbol in symbols:
        if symbol not in prices or prices[symbol].isna().all():
            raise ValueError(f"No closing prices for {symbol}.")

    return {
        "prices": prices[symbols].sort_index(),
        "metadata": {
            "source": "Yahoo Finance",
            "interval": "1d",
            "timezone": "Europe/Paris",
            "price_field": "Close",
            "auto_adjust": False,
            "start": start,
            "end": end,
            "last_day_requested": last_day.isoformat(),
        },
    }
