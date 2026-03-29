# Example: Trading Strategy Refinement

## Input Prompt
```
Create a trading strategy for Bitcoin
```

## Pass 1 — Claude (Adding Structure)
```
Create a comprehensive Bitcoin trading strategy with the following components:
1. Entry and exit criteria based on technical indicators
2. Risk management rules (position sizing, stop-loss levels)
3. Time frame specifications
4. Market condition filters
```

## Pass 2 — GPT-4 (Technical Depth)
```
Design a systematic Bitcoin trading strategy with:

TECHNICAL INDICATORS:
- RSI(14) for momentum: Enter long when RSI crosses above 30, exit when above 70
- EMA(20/50) crossover for trend confirmation
- Volume profile for support/resistance levels

ENTRY RULES:
- Long: RSI > 30, EMA20 > EMA50, Volume > 20-day average
- Short: RSI < 70, EMA20 < EMA50

RISK MANAGEMENT:
- Max position size: 2% of portfolio per trade
- Stop-loss: 1.5x ATR below entry
- Take-profit: 3:1 risk/reward minimum

TIMEFRAME: 4-hour chart for signals, daily for trend direction
```

## Pass 3 — Gemini (Backtesting & Edge Cases)
```
[Full refined output with backtesting methodology, Sharpe ratio targets,
drawdown limits, market regime filters, and implementation pseudocode]
```

## Final Output
The final output includes a complete, production-ready trading strategy specification
that could be directly handed to a quant developer for implementation.
