import datetime as dt

import numpy as np
import pandas as pd
import plotly.express as px
import yfinance as yf
from dash import Dash, Input, Output, dcc, html

# -- parametres
TICKERS = ["SPY", "BND", "GLD", "QQQ", "VTI"]
YEARS = 15
PORTFOLIO_VALUE = 1_000_000


# -- donnees
def charger_rendements(tickers, years):
    end = dt.datetime.now()
    start = end - dt.timedelta(days=365 * years)
    prices = pd.DataFrame()
    for ticker in tickers:
        data = yf.download(
            ticker,
            start=start,
            end=end,
            auto_adjust=False,
            multi_level_index=False,
            progress=False,
        )
        prices[ticker] = data["Adj Close"]

    log_returns = np.log(prices / prices.shift(1)).dropna()
    weights = np.full(len(tickers), 1 / len(tickers))
    daily_simple = np.expm1(log_returns).dot(weights)
    return np.log1p(daily_simple)


# -- calcul de la VaR
def calculer_var(historical_returns, days, confidence, portfolio_value):
    range_returns = np.expm1(historical_returns.rolling(window=days).sum()).dropna()
    resultats = range_returns * portfolio_value
    var = -np.percentile(resultats, 100 * (1 - confidence))
    return resultats, var


# -- page
historical_returns = charger_rendements(TICKERS, YEARS)
app = Dash(__name__)

app.layout = html.Div(
    [
        html.H1("VaR historique du portefeuille"),
        html.Label("Durée en jours"),
        dcc.Slider(1, 50, step=1, value=50, marks={1: "1", 10: "10", 25: "25", 50: "50"}, id="jours"),
        html.Label("Niveau de confiance"),
        dcc.Dropdown(
            [{"label": "95 %", "value": 0.95}, {"label": "99 %", "value": 0.99}],
            0.99,
            clearable=False,
            id="confiance",
        ),
        html.H2(id="phrase"),
        dcc.Graph(id="graphique"),
    ],
    style={"maxWidth": "960px", "margin": "40px auto", "fontFamily": "Poppins, Arial, sans-serif", "color": "#182663"},
)


# -- interactivite
@app.callback(
    Output("graphique", "figure"),
    Output("phrase", "children"),
    Input("jours", "value"),
    Input("confiance", "value"),
)
def mettre_a_jour(jours, confiance):
    resultats, var = calculer_var(historical_returns, jours, confiance, PORTFOLIO_VALUE)

    fig = px.histogram(x=resultats, nbins=50, color_discrete_sequence=["#007BC5"])
    fig.add_vline(x=-var, line_dash="dash", line_color="#DB3735", annotation_text="VaR")
    fig.update_layout(
        template="plotly_white",
        bargap=0.05,
        xaxis_title=f"Résultat sur {jours} jour(s), en dollars",
        yaxis_title="Nombre de fenêtres",
    )

    montant = f"{var:,.0f}".replace(",", " ")
    return fig, f"Dans {confiance:.0%} des cas, je ne perds pas plus de {montant} $ en {jours} jour(s)"


# -- lancement
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)