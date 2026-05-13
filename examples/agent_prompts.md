# Agent prompts that work on first run

Copy-paste these into Claude Code / Cursor / Cline. They call FalsifyLab tools, ground every claim in returned numbers, and produce useful research output.

All work on the **free tier** (no signup, no key, no email).

---

## 1. Daily macro brief

```
Use macro_tape. Tell me the macro regime in 3 sentences. Cite specific
numbers from the tool — last price, 1d return, 5d return. Then list 2
tickers from sec8k_material_today that might benefit from this regime.
Be terse.
```

What you get: lowercase, grounded paragraph + 2-ticker watchlist. ~5 seconds.

---

## 2. Insider cluster + 8-K alignment

```
Run insider_buy_clusters (min_insiders=3) and sec8k_material_today
(items=["2.02","8.01","5.02"]). Find any ticker that appears in both
within the last 24h. For each match, summarize what the insiders bought
and what the 8-K said. End with the bear case in one sentence.
```

What you get: ticker-by-ticker analysis with bull + bear framing.

---

## 3. Confluence scan

```
Use confluence_today with min_signals=2. For each asset/ticker returned,
explain in 2 sentences why these signals stacking is meaningful. Skip
the obvious ones (DeFi LP pools with stablecoins are noisy). Highlight
the most contrarian or surprising stack.
```

What you get: filtered, ranked confluence narrative. The differentiator.

---

## 4. Hyperliquid vault deep-dive

```
Use hl_vault_leaderboard with sort_by=score, limit=5. For each vault,
check if the 30d return is supported by reasonable Sharpe (use the
composite_score as proxy). Flag any vault with high return but high
drawdown — that's noise, not signal. Give me 2 you'd actually copy-trade.
```

What you get: ranked vault picks with risk-adjusted framing.

---

## 5. DeFi yield audit

```
Use top_yield_farms with min_apy=15. Strip any pool where realistic_apy >
500% (probably broken data) or TVL < $1M (illiquid). For the survivors,
rank by realistic_apy / sqrt(TVL) as a proxy for crowded vs uncrowded.
Recommend 3 entries with reasonable APY-to-risk profile.
```

What you get: sanity-filtered yield picks.

---

## 6. ETF flow → momentum check

```
Use etf_flow_today and macro_tape. Check if BTC ETF inflow direction
matches BTC's 5d return direction. If they diverge (e.g. ETF inflow but
BTC down 5d), that's a leading signal. Tell me which way and what it
might mean.
```

What you get: cross-checked institutional vs price action.

---

## 7. Airdrop hunting

```
Use active_airdrop_farms with min_tvl_usd=5000000 and min_apy=10.
For each, the gap_apy is what you earn while waiting for the airdrop
(airdrop itself is bonus, not promised). Pick 3 with the cleanest setup
— positive gap_apy means the farm pays you to wait.
```

What you get: airdrop opportunities where you don't bleed waiting.

---

## 8. Polymarket whale copy

```
Use polymarket_whale_positions with min_position_usd=50000. For each
whale, calculate win_rate × position_size_USD as a "conviction" score.
List the top 3 by conviction and tell me which crypto-related markets
they're betting on. Don't blindly copy — assess each market thesis.
```

What you get: copy-trade reference with conviction weighting.

---

## 9. Build-your-own daily research bot

```
Write a Python script that:
1. Calls confluence_today every hour via the MCP server
2. Keeps a deduplicated log of all unique tickers/assets seen in the last 24h
3. At end of day, emails me a summary via SMTP

Use the FL_API_KEY env var if set. Output should be `daily_research_bot.py`
in the current directory, ready to run.
```

What you get: a working cron-able Python script. ~30-60s.

---

## 10. Backtest a confluence strategy (advanced)

```
Write a Python script that:
1. Reads historical confluence data from R2 archive
   (https://pub-398a03ffe5f74f028efecfc820449035.r2.dev/archive/YYYY-MM-DD/confluence.json)
2. For each historical day in the last 30, identifies tickers with
   signal_count >= 3
3. Simulates buying those tickers at next-day open, holding 5 days,
   exits at close
4. Reports total P&L, win rate, and Sharpe approximation

Use yfinance for price data. Print results as a table.
```

What you get: backtest scaffold. Cline will write 60-100 lines of Python that work.

---

## 11. Killboard postmortem dive

```
Read https://falsifylab.com/fleet — find the dead bots. Pick one and
write a paragraph explaining what likely killed it based on the public
metrics (monthly return, profit factor, max drawdown). Then propose
2 ways to retry the strategy with different parameters.
```

What you get: structured forensics on real dead bots.

---

## 12. Build a /research command

```
I want a custom slash command in Claude Code that, when I type `/research
$TICKER`, automatically calls insider_buy_clusters, sec8k_material_today,
and macro_tape, then writes a 200-word brief on the ticker. Help me wire
this up using Claude Code's command file format.
```

What you get: Claude Code skill file. Ready to use.

---

If you build something else useful, [open an issue](https://github.com/opsfalsifylab/falsifylab-agent-starter/issues) and we'll add it here.
