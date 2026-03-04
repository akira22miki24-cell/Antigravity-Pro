import yfinance as yf
import pandas as pd
import datetime

tickers = [
    "8035.T", # 東京エレクトロン
    "6857.T", # アドバンテスト
    "6146.T", # ディスコ
    "9983.T", # ファーストリテイリング
    "9984.T", # ソフトバンクグループ
    "6954.T", # ファナック
    "6762.T", # TDK
    "4062.T", # イビデン
    "6526.T", # ソシオネクスト
    "7735.T", # SCREENホールディングス
    "6920.T", # レーザーテック
    "7974.T", # 任天堂
    "6367.T", # ダイキン工業
    "4519.T", # 中外製薬
    "6098.T"  # リクルートホールディングス
]

# Fetch last 3 months data
try:
    data = yf.download(tickers, period="3mo", interval="1d", progress=False)
except Exception as e:
    print("Error fetching data:", e)
    exit(1)

closes = data['Close']
highs = data['High']
lows = data['Low']

results = []
for ticker in tickers:
    if ticker not in closes.columns:
        continue
    c = closes[ticker].dropna()
    h = highs[ticker].dropna()
    l = lows[ticker].dropna()
    
    if len(c) < 20: 
        continue
        
    latest_close = c.iloc[-1]
    if latest_close < 5000:
        continue
        
    prev_close = c.iloc[-2]
    pct_change = (latest_close - prev_close) / prev_close * 100
    
    # Simple SMA 20
    sma20 = c.rolling(window=20).mean().iloc[-1]
    
    # Ichimoku calculations (approximate)
    # Tenkan-sen: 9-period high + low / 2
    period9_high = h.rolling(window=9).max().iloc[-1]
    period9_low = l.rolling(window=9).min().iloc[-1]
    tenkan = (period9_high + period9_low) / 2
    
    # Kijun-sen: 26-period high + low / 2
    period26_high = h.rolling(window=26).max().iloc[-1]
    period26_low = l.rolling(window=26).min().iloc[-1]
    kijun = (period26_high + period26_low) / 2
    
    # Senkou Span A: (Tenkan + Kijun) / 2 (shifted 26 periods ahead, but we look at current cloud)
    # Current cloud A was calculated 26 periods ago
    if len(h) >= 52:
        past_tenkan = (h.shift(26).rolling(window=9).max().iloc[-1] + l.shift(26).rolling(window=9).min().iloc[-1]) / 2
        past_kijun = (h.shift(26).rolling(window=26).max().iloc[-1] + l.shift(26).rolling(window=26).min().iloc[-1]) / 2
        senkou_a = (past_tenkan + past_kijun) / 2
        
        past_52_high = h.shift(26).rolling(window=52).max().iloc[-1]
        past_52_low = l.shift(26).rolling(window=52).min().iloc[-1]
        senkou_b = (past_52_high + past_52_low) / 2
    else:
        senkou_a = 0
        senkou_b = 0
        
    results.append({
        'Ticker': ticker,
        'Close': latest_close,
        'Change (%)': round(pct_change, 2),
        'SMA20': round(sma20, 2),
        'Tenkan': round(tenkan, 2),
        'Kijun': round(kijun, 2),
        'Senkou_A': round(senkou_a, 2),
        'Senkou_B': round(senkou_b, 2),
    })

df = pd.DataFrame(results)
print(df.to_string())
