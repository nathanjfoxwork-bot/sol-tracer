# Loopscale PT collateral pricing exploit (Apr 26, 2025)

**Investigation aid only.** This report traces on-chain transfers from a starting wallet or transaction. It does not detect exploits automatically, freeze or recover funds, authorize any action, or guarantee safety.

- Generated: 2026-11-30 11:20:30 ET
- Seed: `C1QyPYoWQiueqhtLeaG5Nhkv1LJ8oweBNCbfGJ3LprYT` (address)
- Max hops: 3  |  Fan-out cap: 8  |  RPC: `https://api.mainnet-beta.solana.com`
- Time filter: 2025-04-26 00:00:00 UTC → 2025-04-30 23:59:59 UTC
- Observed window: 2025-04-26 13:35:12 UTC → 2025-04-28 19:19:06 UTC
- Addresses expanded: 8  |  Transfers recorded: 303  |  RPC calls: 0 (cache hits 150)
- Public sources for this case:
  - https://blog.loopscale.com/posts/postmortem (official Loopscale post-mortem; Wallet 2 / exploit wallet C1QyPYoWQiueqhtLeaG5Nhkv1LJ8oweBNCbfGJ3LprYT, Wallet 3 4QsqugQcrCuSVzU9WjeLDoR6HaaSZtMEZr5JCyxwHgCV)
  - https://www.quillaudits.com/blog/hack-analysis/loopscale-lost-5.8m-in-price-manipulation-attack (same addresses, plus EVM 0xc9d30E520Af584d0867FfC71DE162f1C09987Fe8)

## Summary

- Inflows to the seed wallet (excluding swaps and wraps; not followed inward): 5,726,725.00 USDC, 1,212.2590 SOL, 1,211.4000 WSOL, 9.7969 5Xbc…nhR7, 1.0000 CPuX…DcXS, 0.061408 upki…mAjV.
- Swap proceeds received by the seed wallet: 38,263.1252 WSOL, 21,774.2875 SOL.
- Outflows from the seed wallet (excluding swaps and wraps): 39,474.8346 SOL, 0.004000 5Xbc…nhR7, 0.001000 upki…mAjV.
- No labeled CEX deposits were hit in this hop window.
- Bridge outflows above threshold: 1 (35,000.0000 SOL). Follow up on the destination chain.
- Unlabeled wallets that received funds: 8 above the display threshold.

- Loopscale official post-mortem: attacker borrowed 5,726,724.97 USDC and 1,211.4 SOL on Apr 26 2025, swapped USDC to SOL via Jupiter, moved ~39,474.5 SOL to Wallet 3, and bridged SOL via Wormhole. Funds were later recovered. v0 traces only what the public RPC still returns.
- This report is produced from public chain data for a well-documented past incident. It is an investigation aid, not a finding against any person.
- After the Wormhole outflows, the official post-mortem records the remaining 4,463.95 SOL returned on-chain to Loopscale (stnD…JH4j) and the bridged amount later returned once it settled on Ethereum. Those Ethereum legs are out of v0 scope.

## Where funds ended up

### CEX deposits (freeze-request candidates)

Labels are from the local file and may be incomplete or wrong. Verify the address on the exchange's published proof-of-reserves or your own intel before contacting anyone.

_None found in this trace._

### Bridges (cross-chain follow-up)

| When (UTC) | Hop | Destination | Label | Amount | Example tx |
|---|---:|---|---|---:|---|
| 2025-04-26 17:05:23 | 1 | `DrJjs6ziLYc9En8tq912mwdt5F5gRo9uRkWJRNEG9hDt` | bridge-related destination (program invoked in the same tx) | 35,000.0000 SOL | `5XzyPcvE…hzN1Gm1e` |

### Other wallets

| When (UTC) | Hop | Destination | Label | Amount | Example tx |
|---|---:|---|---|---:|---|
| 2025-04-26 15:37:30 | 0 | `4QsqugQcrCuSVzU9WjeLDoR6HaaSZtMEZr5JCyxwHgCV` | unlabeled | 39,474.5000 SOL | `4uG4fVWm…61KTigN7` |
| 2025-04-26 16:55:38 | 1 | `CxcKoWP76vWP9W1sE8vFc89VAVox8LLLEAgCAPWx7E1e` | unlabeled | 10.0000 SOL | `3vLaLf1i…AQgan8iJ` |
| 2025-04-26 16:56:16 | 2 | `G2YxRa6wt1qePMwfJzdXZG62ej4qaTC7YURzuh2Lwd3t` | unlabeled | 10.0000 SOL | `4SqtZyo3…SQpr7vE6` |
| 2025-04-26 15:16:51 | 0 | `C1QyPYoWQiueqhtLeaG5Nhkv1LJ8oweBNCbfGJ3LprYT` | unlabeled | 0.6223 SOL | `3aKXh1kH…omNbuxgH` |
| 2025-04-26 14:44:50 | 0 | `25NmC8qHYU2U34SqudgYco5yZPERh3rCnGheMPkeTaCj` | unlabeled | 0.1353 SOL | `c5fvaAJH…z1WZyH2n` |
| 2025-04-26 14:44:34 | 0 | `Hck4jsXYLLsaYgWpjrq5mqQQ6tReFGGrqjL95zbSUvAv` | unlabeled | 0.1353 SOL | `38Kh3ZRg…L6UNWdVe` |
| 2025-04-26 15:17:45 | 0 | `5qyDEr6VkfrZ6PjpyjfPyMBLfEjXpfRZuAkfPM8jBH9d` | unlabeled | 0.1260 SOL | `5LrggCUy…axpT7Xxc` |
| 2025-04-26 15:17:29 | 0 | `BEeTF3oQv3mhHFrRezhqP8LnEUme3YtEdT3Cz4w6bvJh` | unlabeled | 0.1260 SOL | `3XtXgE3Q…P1yCRXs8` |

## Flow table

Aggregated transfers (self-transfers and WSOL wraps omitted).

| Hop | From | To | Amount |
|---:|---|---|---:|
| 0 | C1Qy…prYT (`C1Qy…prYT`) | 4Qsq…HgCV (`4Qsq…HgCV`) | 39,474.5000 SOL |
| 0 | 3uxN…YDGG (`3uxN…YDGG`) | 6tv6…f3ns (`6tv6…f3ns`) | 5,726,725.00 USDC |
| 0 | 6tv6…f3ns (`6tv6…f3ns`) | C1Qy…prYT (`C1Qy…prYT`) | 5,726,725.00 USDC |
| 1 | 4Qsq…HgCV (`4Qsq…HgCV`) | DrJj…9hDt (`DrJj…9hDt`) | 35,000.0000 SOL |
| 1 | 7oPa…k2S3 (`7oPa…k2S3`) | GugU…MD2m (`GugU…MD2m`) | 35,000.0000 WSOL |
| 0 | AVzP…QK49 (`AVzP…QK49`) | C1Qy…prYT (`C1Qy…prYT`) | 21,774.2875 WSOL |
| 0 | BUvd…FSCm (`BUvd…FSCm`) | C1Qy…prYT (`C1Qy…prYT`) | 21,774.2875 SOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | AVzP…QK49 (`AVzP…QK49`) | 3,264,233.25 USDC |
| 0 | CAPh…a1Vj (`CAPh…a1Vj`) | C1Qy…prYT (`C1Qy…prYT`) | 8,815.3137 WSOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | CAPh…a1Vj (`CAPh…a1Vj`) | 1,317,146.75 USDC |
| 0 | g184…KXdg (`g184…KXdg`) | C1Qy…prYT (`C1Qy…prYT`) | 7,673.5240 WSOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | g184…KXdg (`g184…KXdg`) | 1,145,344.97 USDC |
| 1 | 4Qsq…HgCV (`4Qsq…HgCV`) | Loopscale recovery address (`stnD…JH4j`) | 4,463.9500 SOL |
| 0 | 8oCX…nGpu (`8oCX…nGpu`) | C1Qy…prYT (`C1Qy…prYT`) | 1,211.4000 WSOL |
| 0 | DD3A…haXD (`DD3A…haXD`) | 8oCX…nGpu (`8oCX…nGpu`) | 1,211.4000 WSOL |
| 0 | 2eic…gSLe (`2eic…gSLe`) | C1Qy…prYT (`C1Qy…prYT`) | 1,211.3855 SOL |
| 1 | 4Qsq…HgCV (`4Qsq…HgCV`) | CxcK…7E1e (`CxcK…7E1e`) | 10.0000 SOL |
| 2 | CxcK…7E1e (`CxcK…7E1e`) | G2Yx…wd3t (`G2Yx…wd3t`) | 10.0000 SOL |
| 0 | 4Qsq…HgCV (`4Qsq…HgCV`) | C1Qy…prYT (`C1Qy…prYT`) | 0.4870 SOL |
| 0 | G2Yx…wd3t (`G2Yx…wd3t`) | C1Qy…prYT (`C1Qy…prYT`) | 0.2282 SOL |
| 0 | 25Nm…TaCj (`25Nm…TaCj`) | C1Qy…prYT (`C1Qy…prYT`) | 0.1353 SOL |
| 0 | C1Qy…prYT (`C1Qy…prYT`) | Hck4…UvAv (`Hck4…UvAv`) | 0.1353 SOL |
| 0 | Hck4…UvAv (`Hck4…UvAv`) | 25Nm…TaCj (`25Nm…TaCj`) | 0.1353 SOL |
| 1 | Geoa…CBWQ (`Geoa…CBWQ`) | CXcK…QyRW (`CXcK…QyRW`) | 20.0000 3Q7s…nGuM |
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
| 2025-04-26 16:55:38 | 1 | 4Qsq…HgCV | CxcK…7E1e | 10.0000 SOL |  | `3vLaLf1i…AQgan8iJ` |
| 2025-04-26 16:55:52 | 1 | Geoa…CBWQ | CXcK…QyRW | 10.0000 3Q7s…nGuM |  | `4QNaedta…esYhw9Rp` |
| 2025-04-26 16:55:57 | 1 | Geoa…CBWQ | CXcK…QyRW | 10.0000 3Q7s…nGuM |  | `3mz6Pj8R…4fi84fvY` |
| 2025-04-26 16:56:16 | 2 | CxcK…7E1e | G2Yx…wd3t | 10.0000 SOL |  | `4SqtZyo3…SQpr7vE6` |
| 2025-04-26 17:05:23 | 1 | 4Qsq…HgCV | DrJj…9hDt | 5,000.0000 SOL | bridge | `4KHQphm8…ufh41QU2` |
| 2025-04-26 17:05:23 | 1 | 7oPa…k2S3 | GugU…MD2m | 5,000.0000 WSOL | bridge | `4KHQphm8…ufh41QU2` |
| 2025-04-26 17:08:30 | 1 | 4Qsq…HgCV | DrJj…9hDt | 10,000.0000 SOL | bridge | `FcafMbKH…w1VWahTH` |
| 2025-04-26 17:08:30 | 1 | 7oPa…k2S3 | GugU…MD2m | 10,000.0000 WSOL | bridge | `FcafMbKH…w1VWahTH` |
| 2025-04-26 17:10:35 | 1 | 4Qsq…HgCV | DrJj…9hDt | 20,000.0000 SOL | bridge | `5XzyPcvE…hzN1Gm1e` |
| 2025-04-26 17:10:35 | 1 | 7oPa…k2S3 | GugU…MD2m | 20,000.0000 WSOL | bridge | `5XzyPcvE…hzN1Gm1e` |
| 2025-04-26 17:38:33 | 0 | 4Qsq…HgCV | C1Qy…prYT | 0.4870 SOL |  | `3aKXh1kH…omNbuxgH` |
| 2025-04-28 19:03:37 | 1 | 4Qsq…HgCV | Loopscale recovery address | 4,463.9500 SOL |  | `66YqTDPx…QXnRaxei` |

## Suggested next actions

These are investigation steps, not automated actions. Do not contact an exchange, bridge, or any person based on this report alone without verifying the labels and getting approval.

1. **No labeled CEX hit in this window.** Widen hops or labels, or use an RPC with fuller history, before concluding funds did not reach an exchange.
2. **Bridge follow-up:** For any Wormhole / deBridge / Allbridge / Mayan tagged flow, take the Solana signatures and follow the matching transfer on the destination chain. That is a separate investigation; v0 stays on Solana.
3. **Unlabeled wallets:** The addresses in “Other wallets” are the next hop targets. Re-run with a higher `--max-hops` or inspect them on a block explorer before assuming they are still in the attacker’s control.
4. **Product next steps (aligned with Solana’s “Security for the agentic age” request):** first a WebSocket live monitor that alerts on suspicious outflow patterns; then an onchain policy firewall that simulates a transaction before authorization. Keep alerts separate from automated action.

## Method and limits

- Read-only `getSignaturesForAddress` and `getTransaction` (`jsonParsed`) against the configured public RPC. No API key, no websocket, no simulation in v0.
- Follows outgoing SOL (system transfers) and SPL / Token-2022 transfers. Swap internals (Jupiter, Raydium) are tagged and not followed as hops when the watched wallet also received value in the same transaction.
- WSOL wraps and self-transfers are omitted from the flow tables.
- Fan-out is capped; smaller peels can be missed. There is no USD price feed — `--sol-price` is only used to rank which branches to follow.
- CEX labels come from the local `labels.json` (Dune Spellbook, community-maintained) and are incomplete. Bridge and swap program IDs come from official project docs. See `labels.json` for per-entry sources.
- Public mainnet RPC may truncate historical signatures or return null transactions. If that happens, use a free-tier indexed RPC (Helius, Triton, QuickNode, Alchemy, PublicNode) — those usually need a signup. This tool will not sign up for you.
- Expanded addresses: C1Qy…prYT, 4Qsq…HgCV, Hck4…UvAv, BEeT…bvJh, DrJj…9hDt, CxcK…7E1e, 25Nm…TaCj, 5qyD…BH9d.

Flow chart (Mermaid) is in the sibling `.mmd` file and below:

```mermaid
flowchart LR
  n1["SEED C1Qy…prYT"]:::seed
  n2["4Qsq…HgCV"]
  n3["3uxN…YDGG"]
  n4["6tv6…f3ns"]
  n5["DrJj…9hDt"]
  n6["7oPa…k2S3"]
  n7["GugU…MD2m"]
  n8["AVzP…QK49"]
  n9["BUvd…FSCm"]
  n10["CAPh…a1Vj"]
  n11["g184…KXdg"]
  n12["Loopscale recovery address"]
  n13["DD3A…haXD"]
  n14["8oCX…nGpu"]
  n15["2eic…gSLe"]
  n16["CxcK…7E1e"]
  n17["G2Yx…wd3t"]
  n18["25Nm…TaCj"]
  n19["Hck4…UvAv"]
  n20["Geoa…CBWQ"]
  n21["CXcK…QyRW"]
  n22["BEeT…bvJh"]
  n23["5qyD…BH9d"]
  n24["84dz…dA4V"]
  n25["BUwY…HPkQ"]
  n26["J6VK…LDh7"]
  n27["AHUp…dyhy"]
  n1 -->|39,474.5000 SOL|n2
  n3 -->|5,726,725.00 USDC|n4
  n4 -->|5,726,725.00 USDC|n1
  n2 -->|35,000.0000 SOL|n5
  n6 -->|35,000.0000 WSOL|n7
  n8 -->|21,774.2875 WSOL|n1
  n9 -->|21,774.2875 SOL|n1
  n1 -->|3,264,233.25 USDC|n8
  n10 -->|8,815.3137 WSOL|n1
  n1 -->|1,317,146.75 USDC|n10
  n11 -->|7,673.5240 WSOL|n1
  n1 -->|1,145,344.97 USDC|n11
  n2 -->|4,463.9500 SOL|n12
  n13 -->|1,211.4000 WSOL|n14
  n14 -->|1,211.4000 WSOL|n1
  n15 -->|1,211.3855 SOL|n1
  n2 -->|10.0000 SOL|n16
  n16 -->|10.0000 SOL|n17
  n2 -->|0.4870 SOL|n1
  n17 -->|0.2282 SOL|n1
  n18 -->|0.1353 SOL|n1
  n19 -->|0.1353 SOL|n18
  n1 -->|0.1353 SOL|n19
  n20 -->|20.0000 3Q7s…nGuM|n21
  n22 -->|0.1260 SOL|n23
  n1 -->|0.1260 SOL|n22
  n24 -->|9.7969 5Xbc…nhR7|n1
  n15 -->|0.0124 SOL|n25
  n1 -->|0.0124 SOL|n26
  n1 -->|0.0124 SOL|n27
  classDef seed fill:#1f2937,stroke:#93c5fd,color:#fff
  classDef cex fill:#7c2d12,stroke:#fdba74,color:#fff
  classDef bridge fill:#1e3a8a,stroke:#93c5fd,color:#fff
```

