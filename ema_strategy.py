import pandas as pd
import numpy as np

# Load data (CSV with columns: time, open, high, low, close)
df = pd.read_csv("data.csv")

# Indicators
df['EMA_10'] = df['close'].ewm(span=10).mean()

# RSI Function
def compute_rsi(data, period=14):
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

df['RSI'] = compute_rsi(df['close'])

# Strategy
balance = 1000
position = 0
entry_price = 0
tp = 0.001   # small TP (scalping style)
sl = 0.002   # slightly bigger SL

trades = []

for i in range(15, len(df)):
    price = df['close'][i]
    ema = df['EMA_10'][i]
    rsi = df['RSI'][i]

    # No open trade
    if position == 0:
        # BUY condition
        if price > ema and rsi > 50 and abs(price - ema) < 0.001:
            position = 1
            entry_price = price

        # SELL condition
        elif price < ema and rsi < 50 and abs(price - ema) < 0.001:
            position = -1
            entry_price = price

    # Manage trade
    elif position == 1:
        if price >= entry_price * (1 + tp):
            balance += balance * tp
            trades.append("BUY TP")
            position = 0

        elif price <= entry_price * (1 - sl):
            balance -= balance * sl
            trades.append("BUY SL")
            position = 0

    elif position == -1:
        if price <= entry_price * (1 - tp):
            balance += balance * tp
            trades.append("SELL TP")
            position = 0

        elif price >= entry_price * (1 + sl):
            balance -= balance * sl
            trades.append("SELL SL")
            position = 0

print("Final Balance:", balance)
print("Total Trades:", len(trades))
