# Auto-trace from alert 2Cti6x4w…E2mxrRrq

**Investigation aid only.** This report traces on-chain transfers from a starting wallet or transaction. It does not detect exploits automatically, freeze or recover funds, authorize any action, or guarantee safety.

- Generated: 2026-11-30 11:28:11 ET
- Seed: `C1QyPYoWQiueqhtLeaG5Nhkv1LJ8oweBNCbfGJ3LprYT` (address)
- Max hops: 1  |  Fan-out cap: 8  |  RPC: `https://api.mainnet-beta.solana.com`
- Observed window: 2025-04-26 13:35:12 UTC → 2025-05-21 18:48:46 UTC
- Addresses expanded: 1  |  Transfers recorded: 119  |  RPC calls: 11 (cache hits 65)

## Summary

- Inflows to the seed wallet (excluding swaps and wraps; not followed inward): 5,726,725.00 USDC, 1,212.2590 SOL, 1,211.4000 WSOL, 9.7969 5Xbc…nhR7, 1.0000 CPuX…DcXS, 0.061408 upki…mAjV.
- Swap proceeds received by the seed wallet: 38,263.1252 WSOL, 21,774.2875 SOL.
- Outflows from the seed wallet (excluding swaps and wraps): 39,474.8346 SOL, 0.004000 5Xbc…nhR7, 0.001000 upki…mAjV.
- No labeled CEX deposits were hit in this hop window.
- No labeled bridge program received funds directly as a destination in this hop window. (A bridge may still appear as a program on a transaction — see the timeline tags.)
- Unlabeled wallets that received funds: 3 above the display threshold.

- Started automatically by monitor.py after an alert. Alert only; no action taken.

## Where funds ended up

### CEX deposits (freeze-request candidates)

Labels are from the local file and may be incomplete or wrong. Verify the address on the exchange's published proof-of-reserves or your own intel before contacting anyone.

_None found in this trace._

### Bridges (cross-chain follow-up)

_None found as direct transfer destinations. Check timeline tags for bridge program involvement._

### Other wallets

| When (UTC) | Hop | Destination | Label | Amount | Example tx |
|---|---:|---|---|---:|---|
| 2025-04-26 15:37:30 | 0 | `4QsqugQcrCuSVzU9WjeLDoR6HaaSZtMEZr5JCyxwHgCV` | unlabeled | 39,474.5000 SOL | `4uG4fVWm…61KTigN7` |
| 2025-04-26 14:44:34 | 0 | `Hck4jsXYLLsaYgWpjrq5mqQQ6tReFGGrqjL95zbSUvAv` | unlabeled | 0.1353 SOL | `38Kh3ZRg…L6UNWdVe` |
| 2025-04-26 15:17:29 | 0 | `BEeTF3oQv3mhHFrRezhqP8LnEUme3YtEdT3Cz4w6bvJh` | unlabeled | 0.1260 SOL | `3XtXgE3Q…P1yCRXs8` |

## Flow table

Aggregated transfers (self-transfers and WSOL wraps omitted).

| Hop | From | To | Amount |
|---:|---|---|---:|
| 0 | C1Qy…prYT (`C1Qy…prYT`) | 4Qsq…HgCV (`4Qsq…HgCV`) | 39,474.5000 SOL |
| 0 | 6tv6…f3ns (`6tv6…f3ns`) | 3uxN…YDGG (`3uxN…YDGG`) | 5,735,036.35 USDC |
| 0 | rekt…j8Kx (`rekt…j8Kx`) | 6tv6…f3ns (`6tv6…f3ns`) | 5,735,036.35 USDC |
| 0 | 3uxN…YDGG (`3uxN…YDGG`) | 6tv6…f3ns (`6tv6…f3ns`) | 5,726,725.00 USDC |
| 0 | 6tv6…f3ns (`6tv6…f3ns`) | C1Qy…prYT (`C1Qy…prYT`) | 5,726,725.00 USDC |
| 0 | AVzP…QK49 (`AVzP…QK49`) | C1Qy…prYT (`C1Qy…prYT`) | 21,774.2875 WSOL |
| 0 | BUvd…FSCm (`BUvd…FSCm`) | C1Qy…prYT (`C1Qy…prYT`) | 21,774.2875 SOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | AVzP…QK49 (`AVzP…QK49`) | 3,264,233.25 USDC |
| 0 | CAPh…a1Vj (`CAPh…a1Vj`) | C1Qy…prYT (`C1Qy…prYT`) | 8,815.3137 WSOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | CAPh…a1Vj (`CAPh…a1Vj`) | 1,317,146.75 USDC |
| 0 | g184…KXdg (`g184…KXdg`) | C1Qy…prYT (`C1Qy…prYT`) | 7,673.5240 WSOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | g184…KXdg (`g184…KXdg`) | 1,145,344.97 USDC |
| 0 | 8oCX…nGpu (`8oCX…nGpu`) | DD3A…haXD (`DD3A…haXD`) | 1,214.9041 WSOL |
| 0 | rekt…j8Kx (`rekt…j8Kx`) | 8oCX…nGpu (`8oCX…nGpu`) | 1,214.9041 WSOL |
| 0 | 8oCX…nGpu (`8oCX…nGpu`) | C1Qy…prYT (`C1Qy…prYT`) | 1,211.4000 WSOL |
| 0 | DD3A…haXD (`DD3A…haXD`) | 8oCX…nGpu (`8oCX…nGpu`) | 1,211.4000 WSOL |
| 0 | 2eic…gSLe (`2eic…gSLe`) | C1Qy…prYT (`C1Qy…prYT`) | 1,211.3855 SOL |
| 0 | 4Qsq…HgCV (`4Qsq…HgCV`) | C1Qy…prYT (`C1Qy…prYT`) | 0.4870 SOL |
| 0 | G2Yx…wd3t (`G2Yx…wd3t`) | C1Qy…prYT (`C1Qy…prYT`) | 0.2282 SOL |
| 0 | 25Nm…TaCj (`25Nm…TaCj`) | C1Qy…prYT (`C1Qy…prYT`) | 0.1353 SOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | Hck4…UvAv (`Hck4…UvAv`) | 0.1353 SOL |
| 0 | Hck4…UvAv (`Hck4…UvAv`) | 25Nm…TaCj (`25Nm…TaCj`) | 0.1353 SOL |
| 0 | BEeT…bvJh (`BEeT…bvJh`) | 5qyD…BH9d (`5qyD…BH9d`) | 0.1260 SOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | BEeT…bvJh (`BEeT…bvJh`) | 0.1260 SOL |

## Timeline

| When (UTC) | Hop | From | To | Amount | Tags | Signature |
|---|---:|---|---|---:|---|---|
| 2025-04-26 13:35:12 | 0 | 84dz…dA4V | C1Qy…prYT | 9.7969 5Xbc…nhR7 |  | `3616Vmbz…j3PHFi4e` |
| 2025-04-26 13:39:29 | 0 | 84dz…dA4V | C1Qy…prYT | 0.0110 SOL |  | `hAyB2qfW…TuhQPkh5` |
| 2025-04-26 14:15:49 | 0 | G2Yx…wd3t | C1Qy…prYT | 0.2282 SOL |  | `7UZNXH1B…DVtCy65M` |
| 2025-04-26 14:21:00 | 0 | C1Qy…prYT | B94A…huVi | 0.0120 SOL |  | `3iGsB3iX…qjnk22VH` |
| 2025-04-26 14:33:59 | 0 | 3ryd…3qRt | C1Qy…prYT | 0.0120 SOL |  | `2bzbkkLa…XDxsABpK` |
| 2025-04-26 14:44:34 | 0 | C1Qy…prYT | Hck4…UvAv | 0.1353 SOL |  | `38Kh3ZRg…L6UNWdVe` |
| 2025-04-26 14:44:50 | 0 | Hck4…UvAv | 25Nm…TaCj | 0.1353 SOL |  | `c5fvaAJH…z1WZyH2n` |
| 2025-04-26 15:16:51 | 0 | 25Nm…TaCj | C1Qy…prYT | 0.1353 SOL |  | `5WRVYSyu…WDe7tBCg` |
| 2025-04-26 15:17:29 | 0 | C1Qy…prYT | BEeT…bvJh | 0.1260 SOL |  | `3XtXgE3Q…P1yCRXs8` |
| 2025-04-26 15:17:45 | 0 | BEeT…bvJh | 5qyD…BH9d | 0.1260 SOL |  | `5LrggCUy…axpT7Xxc` |
| 2025-04-26 15:28:05 | 0 | C1Qy…prYT | 8RxG…zyDt | 0.0104 SOL | loopscale | `2Cti6x4w…E2mxrRrq` |
| 2025-04-26 15:28:05 | 0 | 3uxN…YDGG | 6tv6…f3ns | 1,500,000.00 USDC | loopscale | `2Cti6x4w…E2mxrRrq` |
| 2025-04-26 15:28:05 | 0 | 6tv6…f3ns | C1Qy…prYT | 1,500,000.00 USDC | loopscale | `2Cti6x4w…E2mxrRrq` |
| 2025-04-26 15:29:49 | 0 | C1Qy…prYT | A5V1…tVKa | 0.0124 SOL | loopscale | `55dmSjy4…NkQ7eH5Q` |
| 2025-04-26 15:29:49 | 0 | 3uxN…YDGG | 6tv6…f3ns | 1,500,000.00 USDC | loopscale | `55dmSjy4…NkQ7eH5Q` |
| 2025-04-26 15:29:49 | 0 | 6tv6…f3ns | C1Qy…prYT | 1,500,000.00 USDC | loopscale | `55dmSjy4…NkQ7eH5Q` |
| 2025-04-26 15:30:14 | 0 | C1Qy…prYT | AHUp…dyhy | 0.0124 SOL | loopscale | `XxksDRzx…SBG5beub` |
| 2025-04-26 15:30:14 | 0 | 3uxN…YDGG | 6tv6…f3ns | 1,500,000.00 USDC | loopscale | `XxksDRzx…SBG5beub` |
| 2025-04-26 15:30:14 | 0 | 6tv6…f3ns | C1Qy…prYT | 1,500,000.00 USDC | loopscale | `XxksDRzx…SBG5beub` |
| 2025-04-26 15:30:26 | 0 | C1Qy…prYT | J6VK…LDh7 | 0.0124 SOL | loopscale | `2SkCkmX2…A9NSF2RJ` |
| 2025-04-26 15:30:26 | 0 | 3uxN…YDGG | 6tv6…f3ns | 1,226,725.00 USDC | loopscale | `2SkCkmX2…A9NSF2RJ` |
| 2025-04-26 15:30:26 | 0 | 6tv6…f3ns | C1Qy…prYT | 1,226,725.00 USDC | loopscale | `2SkCkmX2…A9NSF2RJ` |
| 2025-04-26 15:31:11 | 0 | BUvd…FSCm | C1Qy…prYT | 21,774.2875 SOL | swap | `bR4YweLn…4aCqLz7H` |
| 2025-04-26 15:31:11 | 0 | C1Qy…prYT | AVzP…QK49 | 3,264,233.25 USDC | swap | `bR4YweLn…4aCqLz7H` |
| 2025-04-26 15:31:11 | 0 | C1Qy…prYT | CAPh…a1Vj | 1,317,146.75 USDC | swap | `bR4YweLn…4aCqLz7H` |
| 2025-04-26 15:31:11 | 0 | C1Qy…prYT | g184…KXdg | 1,145,344.97 USDC | swap | `bR4YweLn…4aCqLz7H` |
| 2025-04-26 15:31:11 | 0 | AVzP…QK49 | C1Qy…prYT | 21,774.2875 WSOL | swap | `bR4YweLn…4aCqLz7H` |
| 2025-04-26 15:31:11 | 0 | CAPh…a1Vj | C1Qy…prYT | 8,815.3137 WSOL | swap | `bR4YweLn…4aCqLz7H` |
| 2025-04-26 15:31:11 | 0 | g184…KXdg | C1Qy…prYT | 7,673.5240 WSOL | swap | `bR4YweLn…4aCqLz7H` |
| 2025-04-26 15:32:24 | 0 | 2eic…gSLe | C1Qy…prYT | 1,211.3855 SOL | loopscale | `3LcknBma…2SvLZvGP` |
| 2025-04-26 15:32:24 | 0 | DD3A…haXD | 8oCX…nGpu | 1,211.4000 WSOL | loopscale | `3LcknBma…2SvLZvGP` |
| 2025-04-26 15:32:24 | 0 | 8oCX…nGpu | C1Qy…prYT | 1,211.4000 WSOL | loopscale | `3LcknBma…2SvLZvGP` |
| 2025-04-26 15:37:30 | 0 | C1Qy…prYT | 4Qsq…HgCV | 39,474.5000 SOL |  | `4uG4fVWm…61KTigN7` |
| 2025-04-26 17:38:33 | 0 | 4Qsq…HgCV | C1Qy…prYT | 0.4870 SOL |  | `3aKXh1kH…omNbuxgH` |
| 2025-05-09 20:16:40 | 0 | rekt…j8Kx | 8oCX…nGpu | 1,214.9041 WSOL | loopscale | `25njv4gj…FBzNYMXg` |
| 2025-05-09 20:16:40 | 0 | 8oCX…nGpu | DD3A…haXD | 1,214.9041 WSOL | loopscale | `25njv4gj…FBzNYMXg` |
| 2025-05-09 21:14:28 | 0 | rekt…j8Kx | 6tv6…f3ns | 1,228,504.78 USDC | loopscale | `2s9kiyCR…6a1yREPr` |
| 2025-05-09 21:14:28 | 0 | 6tv6…f3ns | 3uxN…YDGG | 1,228,504.78 USDC | loopscale | `2s9kiyCR…6a1yREPr` |
| 2025-05-09 21:20:43 | 0 | rekt…j8Kx | 6tv6…f3ns | 1,502,177.04 USDC | loopscale | `5BU7g7yP…jUe1QqkP` |
| 2025-05-09 21:20:43 | 0 | 6tv6…f3ns | 3uxN…YDGG | 1,502,177.04 USDC | loopscale | `5BU7g7yP…jUe1QqkP` |
| 2025-05-09 21:21:12 | 0 | rekt…j8Kx | 6tv6…f3ns | 1,502,177.30 USDC | loopscale | `66Z7Mfip…4v3kyt7H` |
| 2025-05-09 21:21:12 | 0 | 6tv6…f3ns | 3uxN…YDGG | 1,502,177.30 USDC | loopscale | `66Z7Mfip…4v3kyt7H` |
| 2025-05-09 21:22:44 | 0 | rekt…j8Kx | 6tv6…f3ns | 1,502,177.23 USDC | loopscale | `55AMn6Z7…LbqyZ3Kr` |
| 2025-05-09 21:22:44 | 0 | 6tv6…f3ns | 3uxN…YDGG | 1,502,177.23 USDC | loopscale | `55AMn6Z7…LbqyZ3Kr` |

## Suggested next actions

These are investigation steps, not automated actions. Do not contact an exchange, bridge, or any person based on this report alone without verifying the labels and getting approval.

1. **No labeled CEX hit in this window.** Widen hops or labels, or use an RPC with fuller history, before concluding funds did not reach an exchange.
2. **No labeled bridge destination in this window.** Re-check program tags on large outflows; some bridge flows go through intermediary accounts.
3. **Unlabeled wallets:** The addresses in “Other wallets” are the next hop targets. Re-run with a higher `--max-hops` or inspect them on a block explorer before assuming they are still in the attacker’s control.
4. **Product next steps (aligned with Solana’s “Security for the agentic age” request):** first a WebSocket live monitor that alerts on suspicious outflow patterns; then an onchain policy firewall that simulates a transaction before authorization. Keep alerts separate from automated action.

## Method and limits

- Read-only `getSignaturesForAddress` and `getTransaction` (`jsonParsed`) against the configured public RPC. No API key, no websocket, no simulation in v0.
- Follows outgoing SOL (system transfers) and SPL / Token-2022 transfers. Swap internals (Jupiter, Raydium) are tagged and not followed as hops when the watched wallet also received value in the same transaction.
- WSOL wraps and self-transfers are omitted from the flow tables.
- Fan-out is capped; smaller peels can be missed. There is no USD price feed — `--sol-price` is only used to rank which branches to follow.
- CEX labels come from the local `labels.json` (Dune Spellbook, community-maintained) and are incomplete. Bridge and swap program IDs come from official project docs. See `labels.json` for per-entry sources.
- Public mainnet RPC may truncate historical signatures or return null transactions. If that happens, use a free-tier indexed RPC (Helius, Triton, QuickNode, Alchemy, PublicNode) — those usually need a signup. This tool will not sign up for you.
- Expanded addresses: C1Qy…prYT.

Flow chart (Mermaid) is in the sibling `.mmd` file and below:

```mermaid
flowchart LR
  n1["SEED C1Qy…prYT"]:::seed
  n2["4Qsq…HgCV"]
  n3["rekt…j8Kx"]
  n4["6tv6…f3ns"]
  n5["3uxN…YDGG"]
  n6["AVzP…QK49"]
  n7["BUvd…FSCm"]
  n8["CAPh…a1Vj"]
  n9["g184…KXdg"]
  n10["8oCX…nGpu"]
  n11["DD3A…haXD"]
  n12["2eic…gSLe"]
  n13["G2Yx…wd3t"]
  n14["25Nm…TaCj"]
  n15["Hck4…UvAv"]
  n16["BEeT…bvJh"]
  n17["5qyD…BH9d"]
  n18["84dz…dA4V"]
  n19["A5V1…tVKa"]
  n20["BUwY…HPkQ"]
  n21["J6VK…LDh7"]
  n22["AHUp…dyhy"]
  n1 -->|39,474.5000 SOL|n2
  n3 -->|5,735,036.35 USDC|n4
  n4 -->|5,735,036.35 USDC|n5
  n5 -->|5,726,725.00 USDC|n4
  n4 -->|5,726,725.00 USDC|n1
  n6 -->|21,774.2875 WSOL|n1
  n7 -->|21,774.2875 SOL|n1
  n1 -->|3,264,233.25 USDC|n6
  n8 -->|8,815.3137 WSOL|n1
  n1 -->|1,317,146.75 USDC|n8
  n9 -->|7,673.5240 WSOL|n1
  n1 -->|1,145,344.97 USDC|n9
  n3 -->|1,214.9041 WSOL|n10
  n10 -->|1,214.9041 WSOL|n11
  n11 -->|1,211.4000 WSOL|n10
  n10 -->|1,211.4000 WSOL|n1
  n12 -->|1,211.3855 SOL|n1
  n2 -->|0.4870 SOL|n1
  n13 -->|0.2282 SOL|n1
  n14 -->|0.1353 SOL|n1
  n15 -->|0.1353 SOL|n14
  n1 -->|0.1353 SOL|n15
  n16 -->|0.1260 SOL|n17
  n1 -->|0.1260 SOL|n16
  n18 -->|9.7969 5Xbc…nhR7|n1
  n19 -->|0.0124 SOL|n3
  n20 -->|0.0124 SOL|n12
  n12 -->|0.0124 SOL|n20
  n1 -->|0.0124 SOL|n21
  n1 -->|0.0124 SOL|n22
  classDef seed fill:#1f2937,stroke:#93c5fd,color:#fff
  classDef cex fill:#7c2d12,stroke:#fdba74,color:#fff
  classDef bridge fill:#1e3a8a,stroke:#93c5fd,color:#fff
```

