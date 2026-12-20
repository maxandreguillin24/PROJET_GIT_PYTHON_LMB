import pandas as pd

from src.data.validation import validate_data


def normalize_prices(raw):
    """Convert daily closes into validated date, symbol and price rows."""

    if not isinstance(raw, dict) or not isinstance(raw.get("metadata"), dict):
        raise ValueError("Missing or invalid metadata.")

    prices = raw.get("prices")

    if not isinstance(prices, pd.DataFrame) or prices.empty:
        raise ValueError("Missing or empty price table.")

    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Expected a DatetimeIndex.")

    # Convert timestamps to Paris time
    if prices.index.tz is not None:
        prices = prices.tz_convert("Europe/Paris")
    elif not prices.index.equals(prices.index.normalize()):
        raise ValueError("Intraday timestamps require a timezone.")

    # Convert wide format to long format
    table = prices.rename_axis("date").reset_index()

    table = table.melt(
        id_vars="date",
        var_name="symbol",
        value_name="price",
    )

    # Convert dates to ISO format
    table["date"] = table["date"].dt.strftime("%Y-%m-%d")

    # Reuse validation rules implemented in P05
    rows = table.to_dict("records")
    cleaned, rejected = validate_data(rows)

    # Count identical duplicates separately
    duplicates = len(rows) - len(cleaned) - sum(rejected.values())

    return {
        "prices": pd.DataFrame(cleaned, columns=["date", "symbol", "price"]),
        "metadata": raw["metadata"].copy(),
        "rejected": rejected,
        "duplicates_removed": duplicates,
    }
