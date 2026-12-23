"""Connect market data sources to the financial calculations."""

from src.analytics.calculations import build_analytics_snapshot
from src.data.preprocessing import normalize_prices
from src.data.validation import VALID_SYMBOLS, is_valid_date


def build_comparison(source, start, end, *, period="1Y"):
    """Build a comparison from a source with the same signature as fetch_prices."""

    if not is_valid_date(start) or not is_valid_date(end) or start > end:
        raise ValueError("Expected YYYY-MM-DD dates with start <= end.")

    # Fetch market data from the selected source
    try:
        raw = source(VALID_SYMBOLS, start, end)
    except (OSError, RuntimeError) as exc:
        raise RuntimeError(f"Market data unavailable: {exc}") from exc

    try:
        # Normalize and validate market prices
        data = normalize_prices(raw)

        if not data["metadata"].get("source"):
            raise ValueError("Missing data source.")

        # Keep observations within the requested date range
        prices = data["prices"]
        rows = prices[prices["date"].between(start, end)].to_dict("records")

        # Compute financial indicators
        result = build_analytics_snapshot(rows, period=period)

    except ValueError as exc:
        raise ValueError(f"Cannot compare market prices: {exc}") from exc

    # Preserve source information and effective comparison dates
    result["metadata"] = {
        **data["metadata"],
        "effective_start": result["dates"][0],
        "effective_end": result["dates"][-1],
    }

    # Include data quality information
    result["rejected"] = data["rejected"]
    result["duplicates_removed"] = data["duplicates_removed"]

    return result
