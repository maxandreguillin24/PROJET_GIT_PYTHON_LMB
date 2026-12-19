import csv
from pathlib import Path

import pytest

from src.data.validation import is_valid_price, validate_data

FIXTURES = Path(__file__).parent / "fixtures"


def load_data(filename):
    """Load synthetic market data from a CSV file."""

    with open(FIXTURES / filename, encoding="utf-8") as file:
        return list(csv.DictReader(file))


def test_valid_data():
    rows = load_data("prices_valid.csv")
    cleaned, rejected = validate_data(rows)

    assert len(cleaned) == 9
    assert sum(rejected.values()) == 0


def test_invalid_prices():
    rows = load_data("prices_invalid.csv")
    cleaned, rejected = validate_data(rows)

    assert len(cleaned) == 6
    assert sum(rejected.values()) == 6
    assert rejected["AI.PA"] == 2
    assert rejected["TTE.PA"] == 2
    assert rejected["^FCHI"] == 2


def test_invalid_date():
    rows = load_data("prices_invalid_date.csv")
    cleaned, rejected = validate_data(rows)

    assert len(cleaned) == 8
    assert rejected["AI.PA"] == 1


def test_invalid_symbol():
    rows = load_data("prices_invalid_symbol.csv")
    cleaned, rejected = validate_data(rows)

    assert len(cleaned) == 8
    assert rejected["UNKNOWN"] == 1


def test_boolean_prices():
    assert is_valid_price(True) is False
    assert is_valid_price(False) is False


def test_missing_date():
    rows = load_data("prices_missing_date.csv")
    cleaned, rejected = validate_data(rows)

    assert len(cleaned) == 8
    assert sum(rejected.values()) == 0


def test_duplicate():
    rows = load_data("prices_duplicate.csv")
    cleaned, rejected = validate_data(rows)

    assert len(cleaned) == 9
    assert sum(rejected.values()) == 0


def test_duplicate_conflict():
    rows = load_data("prices_duplicate_conflict.csv")

    with pytest.raises(ValueError, match="Conflicting prices"):
        validate_data(rows)


def test_empty_series():
    rows = load_data("prices_empty_series.csv")

    with pytest.raises(ValueError, match="Empty series"):
        validate_data(rows)
