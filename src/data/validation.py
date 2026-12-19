import math
from datetime import date


def is_valid_price(price):
    """Check if a price is numeric, finite and strictly positive."""

    if isinstance(price, bool):
        return False

    try:
        price = float(price)
    except (ValueError, TypeError):
        return False

    return math.isfinite(price) and price > 0


def is_valid_date(value):
    """Check if a date is valid and follows YYYY-MM-DD."""

    try:
        parsed_date = date.fromisoformat(value)
        return parsed_date.isoformat() == value
    except (ValueError, TypeError):
        return False


VALID_SYMBOLS = ("TTE.PA", "AI.PA", "^FCHI")


def is_valid_symbol(symbol):
    """Check if the symbol belongs to the selected market universe."""

    return isinstance(symbol, str) and symbol in VALID_SYMBOLS


def validate_data(rows):
    """Validate and clean financial market data.

    Identical duplicates are removed without increasing the rejection count.
    Conflicting prices for the same date and symbol raise a ValueError.
    """

    prices = {}
    rejected = {symbol: 0 for symbol in VALID_SYMBOLS}
    rejected["UNKNOWN"] = 0

    for row in rows:
        day = row.get("date")
        symbol = row.get("symbol")
        price = row.get("price")

        # Check the symbol
        if not is_valid_symbol(symbol):
            rejected["UNKNOWN"] += 1
            continue

        # Check the date and price
        if not is_valid_date(day) or not is_valid_price(price):
            rejected[symbol] += 1
            continue

        price = float(price)
        key = (day, symbol)

        # Check for duplicate observations
        if key in prices:
            if prices[key] != price:
                raise ValueError(f"Conflicting prices for {symbol} on {day}")
            continue

        prices[key] = price

    # Check for missing instruments
    available_symbols = {symbol for _, symbol in prices}

    for symbol in VALID_SYMBOLS:
        if symbol not in available_symbols:
            raise ValueError(f"Empty series for {symbol}")

    # Sort and format the validated data
    cleaned_data = []

    for (day, symbol), price in sorted(prices.items()):
        cleaned_data.append(
            {
                "date": day,
                "symbol": symbol,
                "price": price,
            }
        )

    return cleaned_data, rejected
