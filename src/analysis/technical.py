import pandas_ta as ta
import pandas as pd
import logging

logger = logging.getLogger(__name__)

def analyze_tech_signals(df: pd.DataFrame):
    """
    Berechnet technische Indikatoren auf OHLCV-Daten und gibt Signale zurück.
    
    Args:
        df (pd.DataFrame): Muss 'open', 'high', 'low', 'close', 'volume' enthalten.
    
    Returns:
        dict: {'signals': list_of_str, 'score': int (0-100), 'indicators': dict}
    """
    # 1. Indikatoren berechnen
    # RSI (Relative Strength Index - 14 Perioden)
    df.ta.rsi(length=14, append=True)
    
    # MACD (Moving Average Convergence Divergence)
    df.ta.macd(fast=12, slow=26, signal=9, append=True)
    
    # Bollinger Bands (20 Perioden, 2 StdDev)
    df.ta.bbands(length=20, std=2, append=True)
    
    # 2. Letzte (aktuelle) Werte auslesen
    latest = df.iloc[-1]
    
    rsi = latest['RSI_14']
    macd = latest['MACD_12_26_9']
    macd_signal = latest['MACDs_12_26_9']
    
    # Bollinger: Close vs Lower Band
    bb_lower = latest['BBL_20_2.0']
    bb_upper = latest['BBU_20_2.0']
    close = latest['close']

    # 3. Signale generieren
    signals = []
    score = 50 # Start bei Neutral
    
    # --- RSI Strategie ---
    # Überverkauft (<30) -> Kaufsignal
    if rsi < 30:
        signals.append(f"RSI Oversold ({rsi:.1f})")
        score += 20
    # Überkauft (>70) -> Verkaufssignal (oder Vorsicht)
    elif rsi > 70:
        signals.append(f"RSI Overbought ({rsi:.1f})")
        score -= 20

    # --- MACD Strategie ---
    # Bullish Crossover (MACD kreuzt Signal von unten nach oben)
    # Check: War MACD gestern < Signal und heute > Signal?
    prev = df.iloc[-2]
    if (prev['MACD_12_26_9'] < prev['MACDs_12_26_9']) and (macd > macd_signal):
        signals.append("MACD Bullish Cross")
        score += 15
    elif (prev['MACD_12_26_9'] > prev['MACDs_12_26_9']) and (macd < macd_signal):
        signals.append("MACD Bearish Cross")
        score -= 15

    # --- Bollinger Bounce ---
    # Preis berührt unteres Band -> Rebound erwartet
    if close <= bb_lower * 1.01: # 1% Toleranz
        signals.append("Price near Lower Bollinger Band")
        score += 10
    
    # Score clampen (0-100)
    score = max(0, min(100, score))
    
    return {
        'score': score,
        'signals': signals,
        'indicators': {
            'rsi': rsi,
            'macd': macd,
            'price': close
        }
    }
