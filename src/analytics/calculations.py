"""Financial alignment and analytics calculations for MarketPulse (P08)."""

from datetime import date, timedelta

INSTRUMENT_SYMBOLS = ("TTE.PA", "AI.PA", "^FCHI")
BENCHMARK_SYMBOL = "^FCHI"
PERIOD_DAYS = {
    "1M": 30,
    "3M": 90,
    "6M": 180,
    "1Y": 365,
}


def filter_rows_by_period(
    rows: list[dict],
    period: str = "1Y",
    symbols: tuple[str, ...] = INSTRUMENT_SYMBOLS,
) -> list[dict]:
    """Filter raw normalized rows to a period window ending at the latest date."""
    if not rows:
        raise ValueError("Input data is empty.")
    if period not in PERIOD_DAYS:
        valid = ", ".join(PERIOD_DAYS)
        raise ValueError(f"Unsupported period '{period}'. Expected one of: {valid}.")

    relevant_dates = [row["date"] for row in rows if row.get("symbol") in symbols]
    if not relevant_dates:
        raise ValueError("No valid instrument data found.")

    end_date = date.fromisoformat(max(relevant_dates))
    start_date = end_date - timedelta(days=PERIOD_DAYS[period])

    return [
        row
        for row in rows
        if row.get("symbol") in symbols and date.fromisoformat(row["date"]) >= start_date
    ]


def align_common_dates(
    rows: list[dict],
    symbols: tuple[str, ...] = INSTRUMENT_SYMBOLS,
) -> tuple[list[str], dict[str, list[float]], list[str]]:
    """Align normalized rows on common sorted dates and return excluded dates."""
    if not rows:
        raise ValueError("Input data is empty.")

    by_symbol: dict[str, dict[str, float]] = {symbol: {} for symbol in symbols}
    for row in rows:
        symbol = row.get("symbol")
        if symbol not in by_symbol:
            continue
        day = row["date"]
        price = float(row["price"])
        if price <= 0:
            raise ValueError(f"Non-positive price for {symbol} on {day}: {price}")
        by_symbol[symbol][day] = price

    for symbol in symbols:
        if not by_symbol[symbol]:
            raise ValueError(f"Empty series for {symbol}.")

    all_dates = set.union(*(set(by_symbol[s].keys()) for s in symbols))
    common_dates_set = set.intersection(*(set(by_symbol[s].keys()) for s in symbols))
    common_dates = sorted(common_dates_set)
    excluded_dates = sorted(all_dates - common_dates_set)

    if len(common_dates) < 2:
        raise ValueError(
            f"At least 2 common dates are required, found {len(common_dates)}."
        )

    series = {symbol: [by_symbol[symbol][d] for d in common_dates] for symbol in symbols}
    return common_dates, series, excluded_dates


def compute_base_100(prices: list[float]) -> list[float]:
    """Normalize a price series to Base 100 from its first observation."""
    if not prices or prices[0] <= 0:
        raise ValueError("Series must be non-empty with a positive starting price.")
    base = prices[0]
    return [(price / base) * 100.0 for price in prices]


def compute_cumulative_returns(prices: list[float]) -> list[float]:
    """Compute cumulative returns in percent from the first observation."""
    if not prices or prices[0] <= 0:
        raise ValueError("Series must be non-empty with a positive starting price.")
    base = prices[0]
    return [((price / base) - 1.0) * 100.0 for price in prices]


def compute_kpis(
    series: dict[str, list[float]],
    benchmark: str = BENCHMARK_SYMBOL,
) -> dict[str, dict[str, float | None]]:
    """Compute total cumulative return (%) and spread vs benchmark (pp)."""
    if benchmark not in series:
        raise ValueError(f"Benchmark '{benchmark}' is missing from aligned series.")

    perf_pct = {
        symbol: ((prices[-1] / prices[0]) - 1.0) * 100.0
        for symbol, prices in series.items()
    }
    bench_perf = perf_pct[benchmark]

    kpis: dict[str, dict[str, float | None]] = {}
    for symbol, total_return in perf_pct.items():
        spread_pp = None if symbol == benchmark else total_return - bench_perf
        kpis[symbol] = {
            "total_return_pct": total_return,
            "spread_vs_benchmark_pp": spread_pp,
        }
    return kpis


def build_analytics_snapshot(
    rows: list[dict],
    period: str = "1Y",
    benchmark: str = BENCHMARK_SYMBOL,
) -> dict:
    """Filter by period first, align common dates, and build the Dash snapshot."""
    period_rows = filter_rows_by_period(rows, period=period)
    dates, series, excluded_dates = align_common_dates(period_rows)

    return {
        "period": period,
        "dates": dates,
        "excluded_dates": excluded_dates,
        "prices": series,
        "base_100": {symbol: compute_base_100(px) for symbol, px in series.items()},
        "cumulative_return_pct": {
            symbol: compute_cumulative_returns(px) for symbol, px in series.items()
        },
        "kpis": compute_kpis(series, benchmark=benchmark),
    }