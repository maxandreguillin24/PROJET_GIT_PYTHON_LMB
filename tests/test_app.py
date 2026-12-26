"""Offline tests for the MarketPulse Dash application (P09 / P11)."""

from app.main import create_app, load_fixture_rows, load_market_rows


def _get_update_callback(dash_app):
    for callback in dash_app.callback_map.values():
        return callback["callback"].__wrapped__
    raise AssertionError("No callback registered on Dash app.")


def test_app_initializes_offline_via_pipeline():
    rows, source_label, warning, metadata = load_market_rows(use_live=False)
    assert "HORS LIGNE" in source_label
    assert warning is None
    assert metadata["effective_start"] == "2026-03-02"
    assert metadata["effective_end"] == "2026-03-04"

    dash_app = create_app(rows=rows)
    assert dash_app.title == "MarketPulse"
    assert dash_app.layout is not None


def test_app_falls_back_cleanly_when_live_source_fails(monkeypatch):
    def broken_fetch(symbols, start, end):
        raise RuntimeError("Simulated Yahoo outage")

    monkeypatch.setattr("app.main.fetch_prices", broken_fetch)
    rows, source_label, warning, metadata = load_market_rows(use_live=True)

    assert len(rows) == 9
    assert "repli" in source_label.lower()
    assert warning is not None
    assert metadata["effective_start"] == "2026-03-02"


def test_dashboard_callback_returns_kpis_and_three_traces():
    rows = load_fixture_rows()
    dash_app = create_app(rows=rows)
    update_fn = _get_update_callback(dash_app)

    kpis, figure, error_banner = update_fn("1Y", "base_100", rows)

    assert error_banner is None
    assert len(kpis) == 3
    assert len(figure.data) == 3
    trace_names = " ".join(trace.name for trace in figure.data)
    assert "^FCHI" in trace_names
    assert "TTE.PA" in trace_names
    assert "AI.PA" in trace_names


def test_dashboard_callback_base_100_starts_at_100():
    rows = load_fixture_rows()
    dash_app = create_app(rows=rows)
    update_fn = _get_update_callback(dash_app)

    _, figure, error_banner = update_fn("1Y", "base_100", rows)

    assert error_banner is None
    assert len(figure.data) == 3
    for trace in figure.data:
        assert trace.y[0] == 100.0


def test_dashboard_callback_cumulative_return_mode():
    rows = load_fixture_rows()
    dash_app = create_app(rows=rows)
    update_fn = _get_update_callback(dash_app)

    _, figure, error_banner = update_fn("1Y", "cumulative_return_pct", rows)

    assert error_banner is None
    assert "%" in figure.layout.yaxis.title.text


def test_dashboard_callback_handles_empty_rows_without_crashing():
    rows = load_fixture_rows()
    dash_app = create_app(rows=rows)
    update_fn = _get_update_callback(dash_app)

    kpis, figure, error_banner = update_fn("1Y", "base_100", [])

    assert kpis == []
    assert len(figure.data) == 0
    assert error_banner is not None


def test_dashboard_callback_handles_insufficient_common_dates():
    single_day_rows = [
        {"date": "2025-01-02", "symbol": "^FCHI", "price": 7400.0},
        {"date": "2025-01-02", "symbol": "TTE.PA", "price": 53.0},
        {"date": "2025-01-02", "symbol": "AI.PA", "price": 156.0},
    ]
    dash_app = create_app(rows=single_day_rows)
    update_fn = _get_update_callback(dash_app)

    kpis, figure, error_banner = update_fn("1M", "base_100", single_day_rows)

    assert kpis == []
    assert len(figure.data) == 0
    assert error_banner is not None


def test_app_respects_marketpulse_live_env_var(monkeypatch):
    monkeypatch.setenv("MARKETPULSE_LIVE", "1")
    called = []

    def fake_fetch(symbols, start, end):
        called.append((list(symbols), start, end))
        raise RuntimeError("Simulated live call")

    monkeypatch.setattr("app.main.fetch_prices", fake_fetch)
    rows, source_label, warning, _ = load_market_rows()
    assert len(called) == 1
    assert len(rows) == 9
    assert warning is not None
