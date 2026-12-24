# source: https://ryanoconnellfinance.com/value-at-risk-historical-method/

# VaR (Value at Risk) using historical portfolio of stocks 
# tools : yfinance (python library) => historical stocks price data
# Goal => calculate VaR for an equally weighted portfolio

# libraries 
import numpy as np
import pandas as pd
import datetime as dt 
import yfinance as yf
import matplotlib.pyplot as plt

# -- SETTING THE RANGE AND TICKERS
years = 15 
endDate = dt.datetime.now()
startDate = endDate - dt.timedelta(days=365*years) # timedelata ne connais pas les années => on convertit en jours
# 15 * 365 = 5475 jours

# print(startDate) => 2011-12-28 22:45:56.835856

tickers = ['SPY', 'BND', 'GLD', 'QQQ', 'VTI'] # code court d'un produit coté en bourse. Ceux-ci sont des ETFs


# -- DOWNLOADING ADJUSTED CLOSE PRICES
# download the daily adjusted close prices for each ticker in our list using the yfinance library
adj_close_df = pd.DataFrame()
for ticker in tickers :
    data = yf.download(ticker, start = startDate, end = endDate, auto_adjust=False, multi_level_index=False, progress=False)
    adj_close_df[ticker] = data['Adj Close'] # prend les prix d'un produit et les range dans un colonne du Dataframe 'adj_close_df'
print(f"ADJUSTED CLOSE PRICE DATAFRAME : \n{adj_close_df}") # j'affiche le résultat


# -- CALCULATING DAILY LOG RETURNS AND DROPPING NAs
# once close prices adjusted, we can calculate daily log returns for e/stocks and drop NAs :
log_returns = np.log(adj_close_df / adj_close_df.shift(1))
log_returns = log_returns.dropna()
print(f"LOG_RETURNS : \n{log_returns}")
# Un return = "combien le prix à bougé en 1 jour" (e.g. : 100 à 102 EUR => return ou rendement est de +2%)
# log return = meme chose avec une autre formule, utilisé pour faciliter l'addition des pourcentages.
# on additionne les rendements de plusieurs jours pour obtenir la VaR sur une période donnée ici
# la première ligne du df donnera NaN car le 1er jour n'a pas de veille (d'où l'utilité du .dropna())


# -- CREATING AN EQUALLY WEIGHTED PORTFOLIO
# now we create an eq. weighted portfolio w/ a total value of $1.000.000 :
portfolio_value = 1000000 # portfolio = l'ensemble de mes placements
weights = np.array([1/len(tickers)] * len(tickers)) # exemple simple: on garde le meme poids partout
# len(tickers): le nombre de produits, donc 5
# 1/5: 0.2, soit 20% chacun
#[0.2]*5: répète la valeur 5x ([0.2, 0.2, 0.2, 0.2, 0.2])
# np.array(...) en fait un tableau NumPy pour permettre la multiplication facilement
# la somme des poids doit faire 1 (1/len(tickers), memes poids pour chaque + somme = 1)


# --CALCULATING HISTORICAL PORTFOLIO RETURNS
daily_portfolio_simple = np.expm1(log_returns).dot(weights) 
# * np.expm1(log_returns) : retransforme les log returns en % normaux. 
#   C'est l'inverse de log1p, la formule est e^x - 1. 
#   Exemple : 0,0953 redevient 0,10, soit +10 %.
# * .dot(weights) : pour chaque jour, multiplie chaque rendement par son poids, puis additionne tout. 
#   c'est la même chose que (... * weights).sum(axis=1), en plus court.
historical_returns = np.log1p(daily_portfolio_simple) # .log1p() => ln(1 + x)
print(f"HISTORICAL RETURN DATAFRAME : \n{historical_returns}")


# -- FINDING X-DAY HISTORICAL RETURNS 
# Earlier, we had the daily return (per day).
# Next, sum portfolio log returns over a 50-trading-day window (rendement sur 50 jours en bourse = 2 mois et demi), 
# objectif : répondre à la quest. "combien je peux perdre en 50 j ???"
# then convert with expm1 to the exact compounded 
# simple return under the daily-rebalancing convention. 

days = 50 # 50-trading-day window
range_returns = np.expm1(historical_returns.rolling(window=days).sum()) 
# rolling(window=50).sum() fait glisser une fenêtre de 50 jours (1-50; 2-51; 3-52; ...)
range_returns = range_returns.dropna()
print(f"\nRANGE RETURNS DATAFRAME : \n{range_returns}")

# NB: plus la durée est longue, moins ma VaR est fiable.



# -- CALCULATING VaR USING THE HISTORICAL METHOD
# Now, we can specify a confidence interval and calculate the Value at Risk (VaR) using the historical method.
confidence_interval = 0.99 # à quel point je veux etre sur. e.g.: pour 0.99 => "dans 99% des cas, je ne perds pas plus que ça"
VaR = -np.percentile(range_returns, 100 - (confidence_interval*100)) * portfolio_value
print(f"\nVaR: \n{VaR}") # ~$102.842
# lecture: avec $1M dans ce portefeuille, dans 99% des cas, je ne perdrais pas plus de $102.842 en 50 jours.


# -- PLOTTING THE RESULTS OF THE HISTORICAL RETURNS
# Finally, let’s plot the results of the historical returns to visualize 
# the distribution of portfolio returns and the VaR at the specified confidence level.
return_window = days
range_returns = np.expm1(historical_returns.rolling(window=return_window).sum())
range_returns = range_returns.dropna()
range_returns_dollar = range_returns * portfolio_value
plt.hist(range_returns_dollar.dropna(), bins=50, density=True)
plt.xlabel(f'{return_window}-DAY PORTFOLIO RETURN (Dollar Value)')
plt.ylabel('Frequency')
plt.title(f'DISTRIBUTION OF PORTFOLIO {return_window}-DAY RETURNS (Dollar Value)')
plt.axvline(-VaR, color='r', linestyle='dashed', linewidth=2, label=f'VaR at {confidence_interval:.0%} confidence level')
plt.legend()
plt.show()
