# Loopscale Apr 2025 — replay alerts

**Investigation aid only. Alerts only; no automated action. This does not guarantee safety.**

- Generated: 2026-11-30 11:28:11 ET
- Config: `configs/loopscale-replay.json`
- Rules: outflow ≥ 100 SOL or ≥ 100000 tokens; 10% of opening balance in 15 minutes; unknown recipient=True; CEX=True; bridge=True.
- Reference (T+0): `2Cti6x4wMw2CCvDwQYa4JvnHZAeQaSu6krAtMnBjx9mxHpr3LTmbRDwZs21fjRiwU2Z5dV4BTJbkjaD7E2mxrRrq` at 2025-04-26 15:28:05 UTC — First USDC borrow/drain tx, 2025-04-26 15:28:05 UTC (Loopscale post-mortem timeline).
- Alerts fired: 5
- Log: `alerts/loopscale-apr-2025-replay.jsonl`

These alerts are what the monitor would have printed if it had been watching the Loopscale USDC/SOL vaults (and the Loopscale program) at the time of the 26 Apr 2025 drain. Times are on-chain block times, not detection latency.

| T+ | When (UTC) | Rules | Watched | Flows | Signature |
|---|---|---|---|---|---|
| +0s | 2025-04-26 15:28:05 | outflow_threshold, unknown_recipient | Loopscale USDC Genesis Vault (owner observed in borrow txs) | 1,500,000.00 USDC → C1Qy…prYT | `2Cti6x4w…E2mxrRrq` |
| +1m44s | 2025-04-26 15:29:49 | outflow_threshold, unknown_recipient, window_pct | Loopscale USDC Genesis Vault (owner observed in borrow txs) | 1,500,000.00 USDC → C1Qy…prYT | `55dmSjy4…NkQ7eH5Q` |
| +2m09s | 2025-04-26 15:30:14 | outflow_threshold, unknown_recipient, window_pct | Loopscale USDC Genesis Vault (owner observed in borrow txs) | 1,500,000.00 USDC → C1Qy…prYT | `XxksDRzx…SBG5beub` |
| +2m21s | 2025-04-26 15:30:26 | outflow_threshold, unknown_recipient, window_pct | Loopscale USDC Genesis Vault (owner observed in borrow txs) | 1,226,725.00 USDC → C1Qy…prYT | `2SkCkmX2…A9NSF2RJ` |
| +4m19s | 2025-04-26 15:32:24 | outflow_threshold, unknown_recipient | Loopscale SOL vault WSOL account (observed in borrow txs) | 1,211.4000 WSOL → C1Qy…prYT; 1,211.3855 SOL → C1Qy…prYT | `3LcknBma…2SvLZvGP` |

## How to read this

The first 1.5M USDC borrow is T+0. A second, third and fourth USDC borrow follow within about two and a half minutes; the rolling 15-minute window crosses the 10% of opening-balance rule on the second borrow. The SOL vault drain is a few minutes later.

v0 does not measure how long a live WebSocket would have taken to deliver the notification. Public RPC can delay or drop subscriptions.

