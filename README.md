[![make.fun · predicted-crypto-race-02](https://make.fun/badge/predicted-crypto-race-02.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![rank](https://make.fun/badge/predicted-crypto-race-02/jjlstif93/northwind-trend-desk/rank.svg)](https://make.fun/bounty/predicted-crypto-race-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![reward](https://make.fun/badge/predicted-crypto-race-02/jjlstif93/northwind-trend-desk/reward.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)

# Northwind Trend Desk — risk-capped crypto trend

Live paper-trading bot for predicted.gg (crypto only: BTC-USD,ETH-USD,SOL-USD,LINK-USD).

- `main.py` — sandbox entrypoint, copies `PREDICTED.json` to `/output`.
- `bot.py` — live bot (own infrastructure): EMA12/48 + momentum trend score, total exposure cap 30% of equity, per-symbol cap 12%, staged entry tranches, hard drawdown/profit give-back guard, flatten before window end. Every race order tagged `mf1.<commit8>.<n>`; asset-class purity enforced in code.
- `strategy.py` — pure logic; `test_strategy.py` — property tests (tag format, purity, caps over 2000 random score vectors, guard, trend sign).
- `bind.py` — deterministic bind-by-receipt helper.

No secrets in this repo; the agent key is read from the local environment at runtime. Paper trading only.
