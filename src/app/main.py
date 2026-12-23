"""Dash application for MarketPulse comparing ^FCHI, TTE.PA and AI.PA via src.pipeline."""

from __future__ import annotations

import os
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

try:
    from analytics.calculations import (
        BENCHMARK_SYMBOL,
        INSTRUMENT_SYMBOLS,
        PERIOD_DAYS,
        build_analytics_snapshot,
    )
    from data.fetch import fetch_prices
    from pipeline import build_comparison
except ModuleNotFoundError:  # pragma: no cover
    from src.analytics.calculations import (
        BENCHMARK_SYMBOL,
        INSTRUMENT_SYMBOLS,
        PERIOD_DAYS,
        build_analytics_snapshot,
    )
    from src.data.fetch import fetch_prices
    from src.pipeline import build_comparison

INSTRUMENT_LABELS = {
    "^FCHI": "CAC 40 (^FCHI) — Benchmark",
    "TTE.PA": "TotalEnergies (TTE.PA)",
    "AI.PA": "Air Liquide (AI.PA)",
}

METRIC_LABELS = {
    "base_100": "Base 100 (début de période = 100)",
    "cumulative_return_pct": "Rendement cumulé (%)",
}

DEFAULT_FIXTURE_PATH = (
    Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "prices_valid.csv"
)


def fixture_source(
    symbols,
    start: str,
    end: str,
    fixture_path: Path = DEFAULT_FIXTURE_PATH,
) -> dict:
    """Provide offline CSV fixture data matching the fetch_prices contract."""
    if not fixture_path.exists():
        raise FileNotFoundError(f"Offline fixture not found: {fixture_path}")

    data = pd.read_csv(fixture_path, parse_dates=["date"])
    prices = data.pivot(index="date", columns="symbol", values="price")

    return {
        "prices": prices[list(symbols)].sort_index(),
        "metadata": {
            "source": f"Fixture hors ligne ({fixture_path.name})",
            "interval": "1d",
            "timezone": "Europe/Paris",
            "start": start,
            "end": end,
        },
    }


def _fixture_date_bounds(fixture_path: Path = DEFAULT_FIXTURE_PATH) -> tuple[str, str]:
    """Read min and max ISO dates from the offline CSV fixture."""
    data = pd.read_csv(fixture_path)
    dates = data["date"].astype(str)
    return str(dates.min()), str(dates.max())


def _snapshot_to_rows(snapshot: dict) -> list[dict]:
    """Extract normalized rows from a build_comparison snapshot."""
    return [
        {"date": day, "symbol": symbol, "price": snapshot["prices"][symbol][idx]}
        for idx, day in enumerate(snapshot["dates"])
        for symbol in INSTRUMENT_SYMBOLS
    ]


def load_fixture_rows(fixture_path: Path = DEFAULT_FIXTURE_PATH) -> list[dict]:
    """Load validated rows from the offline CSV fixture via build_comparison."""
    start, end = _fixture_date_bounds(fixture_path)
    snapshot = build_comparison(
        lambda syms, s, e: fixture_source(syms, s, e, fixture_path=fixture_path),
        start,
        end,
        period="1Y",
    )
    return _snapshot_to_rows(snapshot)


def load_market_rows(
    use_live: bool | None = None,
    fixture_path: Path = DEFAULT_FIXTURE_PATH,
) -> tuple[list[dict], str, str | None, dict]:
    """Load market rows through build_comparison with automatic offline fallback."""
    if use_live is None:
        use_live = os.getenv("MARKETPULSE_LIVE", "0") == "1"

    if use_live:
        try:
            end_day = pd.Timestamp.now(tz="Europe/Paris").date() - timedelta(days=1)
            start_day = end_day - timedelta(days=365)
            snapshot = build_comparison(
                fetch_prices,
                start_day.isoformat(),
                end_day.isoformat(),
                period="1Y",
            )
            return _snapshot_to_rows(snapshot), "LIVE (Yahoo Finance)", None, snapshot["metadata"]
        except Exception as exc:
            start, end = _fixture_date_bounds(fixture_path)
            snapshot = build_comparison(
                lambda syms, s, e: fixture_source(syms, s, e, fixture_path=fixture_path),
                start,
                end,
                period="1Y",
            )
            warning = (
                f"Source LIVE indisponible ({exc}). "
                "Repli automatique sur le jeu d'essai hors ligne."
            )
            return (
                _snapshot_to_rows(snapshot),
                "HORS LIGNE (repli fixture)",
                warning,
                snapshot["metadata"],
            )

    start, end = _fixture_date_bounds(fixture_path)
    snapshot = build_comparison(
        lambda syms, s, e: fixture_source(syms, s, e, fixture_path=fixture_path),
        start,
        end,
        period="1Y",
    )
    return _snapshot_to_rows(snapshot), "HORS LIGNE (fixture locale)", None, snapshot["metadata"]


def _build_empty_figure(message: str) -> go.Figure:
    """Create an empty Plotly figure displaying a clear status message."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 14},
    )
    fig.update_layout(
        template="plotly_white",
        xaxis={"visible": False},
        yaxis={"visible": False},
        margin={"l": 40, "r": 20, "t": 40, "b": 40},
    )
    return fig


def _build_comparison_figure(snapshot: dict, metric: str) -> go.Figure:
    """Build the 3-series comparison chart from an analytics snapshot."""
    dates = snapshot["dates"]
    series_map = snapshot[metric]
    y_title = "Base 100 (pts)" if metric == "base_100" else "Rendement cumulé (%)"
    unit_suffix = " pts" if metric == "base_100" else " %"

    fig = go.Figure()
    for symbol in INSTRUMENT_SYMBOLS:
        values = series_map.get(symbol, [])
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=values,
                mode="lines+markers",
                name=INSTRUMENT_LABELS.get(symbol, symbol),
                hovertemplate=(
                    f"<b>{symbol}</b><br>"
                    "Date : %{x}<br>"
                    f"Valeur : %{{y:.2f}}{unit_suffix}<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        title=f"Comparaison relative — {METRIC_LABELS.get(metric, metric)}",
        template="plotly_white",
        hovermode="x unified",
        xaxis_title="Date (Europe/Paris)",
        yaxis_title=y_title,
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0},
        margin={"l": 50, "r": 20, "t": 70, "b": 50},
    )
    return fig


def _render_kpi_cards(kpis: dict[str, dict[str, float | None]]) -> list[html.Div]:
    """Render KPI summary cards with cumulative return (%) and spread (pp)."""
    cards: list[html.Div] = []
    for symbol in INSTRUMENT_SYMBOLS:
        metrics = kpis.get(symbol, {})
        total_ret = metrics.get("total_return_pct")
        spread_pp = metrics.get("spread_vs_benchmark_pp")

        ret_text = f"{total_ret:+.2f} %" if total_ret is not None else "N/A"
        if symbol == BENCHMARK_SYMBOL or spread_pp is None:
            spread_text = "Référence benchmark (0.00 pp)"
        else:
            spread_text = f"Écart vs ^FCHI : {spread_pp:+.2f} pp"

        cards.append(
            html.Div(
                [
                    html.H4(INSTRUMENT_LABELS.get(symbol, symbol), style={"margin": "0 0 6px 0"}),
                    html.Div(
                        f"Performance cumulée : {ret_text}",
                        style={"fontSize": "18px", "fontWeight": "bold"},
                    ),
                    html.Div(spread_text, style={"fontSize": "13px", "color": "#444"}),
                ],
                style={
                    "flex": "1",
                    "minWidth": "220px",
                    "padding": "12px 16px",
                    "border": "1px solid #d0d7de",
                    "borderRadius": "8px",
                    "backgroundColor": "#f8fafc",
                },
            )
        )
    return cards


def build_layout(
    rows: list[dict],
    source_label: str,
    warning_message: str | None = None,
    metadata: dict | None = None,
) -> html.Div:
    """Build the MarketPulse Dash layout."""
    banner_children = []
    if warning_message:
        banner_children.append(
            html.Div(
                warning_message,
                id="source-warning-banner",
                style={
                    "padding": "10px 14px",
                    "marginBottom": "12px",
                    "backgroundColor": "#fff8c5",
                    "border": "1px solid #d4a72c",
                    "borderRadius": "6px",
                },
            )
        )

    effective_info = ""
    if metadata and metadata.get("effective_start") and metadata.get("effective_end"):
        effective_info = (
            f" | Fenêtre effective : {metadata['effective_start']} → {metadata['effective_end']}"
        )

    return html.Div(
        [
            html.Header(
                [
                    html.H1("MarketPulse — Comparaison CAC 40, TotalEnergies & Air Liquide"),
                    html.P(
                        "Univers : ^FCHI (CAC 40), TTE.PA (TotalEnergies), AI.PA (Air Liquide) "
                        f"| Fréquence : quotidienne (dates communes){effective_info}",
                        style={"margin": "4px 0"},
                    ),
                    html.Div(
                        f"Mode de données : {source_label}",
                        id="data-mode-badge",
                        style={
                            "display": "inline-block",
                            "padding": "4px 10px",
                            "borderRadius": "12px",
                            "backgroundColor": "#e6f4ea" if "LIVE" in source_label else "#eef2ff",
                            "fontWeight": "bold",
                            "fontSize": "13px",
                        },
                    ),
                ],
                style={"marginBottom": "16px"},
            ),
            *banner_children,
            html.Div(id="error-banner"),
            html.Div(
                [
                    html.Div(
                        [
                            html.Label("Fenêtre d'analyse :", htmlFor="period-selector"),
                            dcc.Dropdown(
                                id="period-selector",
                                options=[
                                    {"label": period, "value": period} for period in PERIOD_DAYS
                                ],
                                value="1Y",
                                clearable=False,
                            ),
                        ],
                        style={"width": "220px"},
                    ),
                    html.Div(
                        [
                            html.Label("Métrique affichée :", htmlFor="metric-selector"),
                            dcc.RadioItems(
                                id="metric-selector",
                                options=[
                                    {"label": label, "value": key}
                                    for key, label in METRIC_LABELS.items()
                                ],
                                value="base_100",
                                inline=True,
                                inputStyle={"marginRight": "6px", "marginLeft": "12px"},
                            ),
                        ]
                    ),
                ],
                style={
                    "display": "flex",
                    "flexWrap": "wrap",
                    "gap": "24px",
                    "alignItems": "center",
                    "marginBottom": "16px",
                },
            ),
            html.Div(
                id="kpi-container",
                style={
                    "display": "flex",
                    "flexWrap": "wrap",
                    "gap": "12px",
                    "marginBottom": "16px",
                },
            ),
            dcc.Graph(id="comparison-chart"),
            dcc.Store(id="market-rows-store", data=rows),
            html.Footer(
                f"Dernier rendu : {date.today().isoformat()} — Unités : Base 100 / % / pp.",
                style={"marginTop": "16px", "fontSize": "12px", "color": "#666"},
            ),
        ],
        style={
            "maxWidth": "1100px",
            "margin": "0 auto",
            "padding": "20px",
            "fontFamily": "sans-serif",
        },
    )


def create_app(
    rows: list[dict] | None = None,
    use_live: bool | None = None,
) -> Dash:
    """Create and configure the MarketPulse Dash application."""
    if rows is None:
        loaded_rows, source_label, warning_message, metadata = load_market_rows(use_live=use_live)
    else:
        loaded_rows = rows
        source_label = "HORS LIGNE (données injectées)"
        warning_message = None
        metadata = None

    dash_app = Dash(__name__)
    dash_app.title = "MarketPulse"
    dash_app.layout = build_layout(
        rows=loaded_rows,
        source_label=source_label,
        warning_message=warning_message,
        metadata=metadata,
    )

    @dash_app.callback(
        Output("kpi-container", "children"),
        Output("comparison-chart", "figure"),
        Output("error-banner", "children"),
        Input("period-selector", "value"),
        Input("metric-selector", "value"),
        Input("market-rows-store", "data"),
    )
    def update_dashboard(
        period: str,
        metric: str,
        stored_rows: list[dict] | None,
    ):
        selected_metric = metric if metric in METRIC_LABELS else "base_100"
        if not stored_rows:
            msg = "Aucune donnée disponible. Vérifiez la source ou élargissez la période."
            banner = html.Div(
                msg,
                style={
                    "padding": "10px 14px",
                    "marginBottom": "12px",
                    "backgroundColor": "#ffebe9",
                    "border": "1px solid #cf222e",
                    "borderRadius": "6px",
                },
            )
            return [], _build_empty_figure(msg), banner

        try:
            snapshot = build_analytics_snapshot(stored_rows, period=period or "1Y")
        except ValueError as exc:
            msg = (
                f"Données insuffisantes sur la période {period} ({exc}). "
                "Veuillez élargir la fenêtre d'analyse."
            )
            banner = html.Div(
                msg,
                style={
                    "padding": "10px 14px",
                    "marginBottom": "12px",
                    "backgroundColor": "#ffebe9",
                    "border": "1px solid #cf222e",
                    "borderRadius": "6px",
                },
            )
            return [], _build_empty_figure(msg), banner

        kpi_cards = _render_kpi_cards(snapshot["kpis"])
        figure = _build_comparison_figure(snapshot, selected_metric)
        return kpi_cards, figure, None

    return dash_app


app = create_app(use_live=False)

if __name__ == "__main__":  # pragma: no cover
    app.run(debug=False, host="0.0.0.0", port=8050)
