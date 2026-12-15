# Auto-trace from alert 2Cti6x4w…E2mxrRrq

**Investigation aid only.** This report traces on-chain transfers from a starting wallet or transaction. It does not detect exploits automatically, freeze or recover funds, authorize any action, or guarantee safety.

- Generated: 2026-11-30 11:27:34 ET
- Seed: `6tv6XYnXUFjLSaAeap4T1GQusYeEw3nK6KTcVyyHf3ns` (address)
- Max hops: 1  |  Fan-out cap: 8  |  RPC: `https://api.mainnet-beta.solana.com`
- Observed window: 2026-11-30 03:06:25 UTC → 2026-11-30 16:01:35 UTC
- Addresses expanded: 1  |  Transfers recorded: 86  |  RPC calls: 104 (cache hits 0)

## Summary

- Inflows to the seed wallet (excluding swaps and wraps; not followed inward): 9,397.43 USDC.
- Outflows from the seed wallet (excluding swaps and wraps): 5,066.41 USDC.
- No labeled CEX deposits were hit in this hop window.
- No labeled bridge program received funds directly as a destination in this hop window. (A bridge may still appear as a program on a transaction — see the timeline tags.)
- Unlabeled wallets that received funds: 2 above the display threshold.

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
| 2026-11-30 13:32:50 | 0 | `3TwB4SGmBYDRbaKGPRvYofVrxJmNvoVgvjKDpwHB4haE` | unlabeled | 5,038.39 USDC | `5cMVCr8W…qLYm4ZYj` |
| 2026-11-30 14:32:42 | 0 | `DKYiurDc3LizGuGANroduzc7ZDeBcET3WMeTWuoNAabJ` | unlabeled | 26.0000 USDC | `5Ar4A7Yj…yLvY7w46` |

## Flow table

Aggregated transfers (self-transfers and WSOL wraps omitted).

| Hop | From | To | Amount |
|---:|---|---|---:|
| 0 | 3TwB…4haE (`3TwB…4haE`) | 6tv6…f3ns (`6tv6…f3ns`) | 5,952.21 USDC |
| 0 | 6tv6…f3ns (`6tv6…f3ns`) | 3TwB…4haE (`3TwB…4haE`) | 5,038.39 USDC |
| 0 | FPUq…ZEGV (`FPUq…ZEGV`) | 6tv6…f3ns (`6tv6…f3ns`) | 2,287.27 USDC |
| 0 | 3iCc…ueVA (`3iCc…ueVA`) | ARu4…5SZn (`ARu4…5SZn`) | 1,806.52 USDC |
| 0 | ARu4…5SZn (`ARu4…5SZn`) | 5k9E…iUF6 (`5k9E…iUF6`) | 1,806.52 USDC |
| 0 | 9R9n…SkPQ (`9R9n…SkPQ`) | ARu4…5SZn (`ARu4…5SZn`) | 1,806.30 2b1k…4GXo |
| 0 | ARu4…5SZn (`ARu4…5SZn`) | DXK4…FAXt (`DXK4…FAXt`) | 1,806.30 2b1k…4GXo |
| 0 | ArPw…4U22 (`ArPw…4U22`) | 5k9E…iUF6 (`5k9E…iUF6`) | 1,683.32 3b8X…3Uu7 |
| 0 | 5k9E…iUF6 (`5k9E…iUF6`) | ARu4…5SZn (`ARu4…5SZn`) | 1,683.32 3b8X…3Uu7 |
| 0 | ARu4…5SZn (`ARu4…5SZn`) | 9R9n…SkPQ (`9R9n…SkPQ`) | 1,683.32 3b8X…3Uu7 |
| 0 | 5k9E…iUF6 (`5k9E…iUF6`) | 6tv6…f3ns (`6tv6…f3ns`) | 1,064.64 USDC |
| 0 | 3uxN…YDGG (`3uxN…YDGG`) | 55SK…wCfJ (`55SK…wCfJ`) | 93.3067 USDC |
| 0 | 55SK…wCfJ (`55SK…wCfJ`) | 6tv6…f3ns (`6tv6…f3ns`) | 93.3067 USDC |
| 0 | 3TwB…4haE (`3TwB…4haE`) | FPYA…39fS (`FPYA…39fS`) | 87.9511 BULK…fxrn |
| 0 | FPYA…39fS (`FPYA…39fS`) | 3TwB…4haE (`3TwB…4haE`) | 87.9511 BULK…fxrn |
| 0 | HDDU…vnqf (`HDDU…vnqf`) | DKYi…AabJ (`DKYi…AabJ`) | 41.6615 Hj3a…vNz5 |
| 0 | 6tv6…f3ns (`6tv6…f3ns`) | DKYi…AabJ (`DKYi…AabJ`) | 26.0000 USDC |
| 0 | 7jhh…gAvX (`7jhh…gAvX`) | D5Yq…N9cM (`D5Yq…N9cM`) | 21.9968 USDC |
| 0 | D5Yq…N9cM (`D5Yq…N9cM`) | AtkC…WasB (`AtkC…WasB`) | 21.9968 USDC |
| 0 | AtkC…WasB (`AtkC…WasB`) | 9Drv…Wpmo (`9Drv…Wpmo`) | 21.1101 USDC |
| 0 | AtkC…WasB (`AtkC…WasB`) | D5Yq…N9cM (`D5Yq…N9cM`) | 18.7994 5Y8N…cxp5 |
| 0 | D5Yq…N9cM (`D5Yq…N9cM`) | 7jhh…gAvX (`7jhh…gAvX`) | 18.7994 5Y8N…cxp5 |
| 0 | DKYi…AabJ (`DKYi…AabJ`) | HDDU…vnqf (`HDDU…vnqf`) | 18.3990 Hj3a…vNz5 |
| 0 | AtkC…WasB (`AtkC…WasB`) | D5Yq…N9cM (`D5Yq…N9cM`) | 17.0000 USDC |
| 0 | D5Yq…N9cM (`D5Yq…N9cM`) | 7jhh…gAvX (`7jhh…gAvX`) | 17.0000 USDC |
| 0 | 7jhh…gAvX (`7jhh…gAvX`) | D5Yq…N9cM (`D5Yq…N9cM`) | 14.5275 5Y8N…cxp5 |
| 0 | D5Yq…N9cM (`D5Yq…N9cM`) | AtkC…WasB (`AtkC…WasB`) | 14.5275 5Y8N…cxp5 |
| 0 | 3PnK…GaGf (`3PnK…GaGf`) | 3TwB…4haE (`3TwB…4haE`) | 14.3298 J1to…GCPn |
| 0 | 3TwB…4haE (`3TwB…4haE`) | 3PnK…GaGf (`3PnK…GaGf`) | 14.3298 J1to…GCPn |
| 0 | B1AP…NPMb (`B1AP…NPMb`) | 3TwB…4haE (`3TwB…4haE`) | 14.3298 J1to…GCPn |
| 0 | 9Drv…Wpmo (`9Drv…Wpmo`) | AtkC…WasB (`AtkC…WasB`) | 10.7329 USDC |

## Timeline

| When (UTC) | Hop | From | To | Amount | Tags | Signature |
|---|---:|---|---|---:|---|---|
| 2026-11-30 03:06:25 | 0 | 3uxN…YDGG | 55SK…wCfJ | 93.3067 USDC | loopscale | `41bHE8LN…b9vnPCU4` |
| 2026-11-30 03:06:25 | 0 | 55SK…wCfJ | 6tv6…f3ns | 93.3067 USDC | loopscale | `41bHE8LN…b9vnPCU4` |
| 2026-11-30 06:35:12 | 0 | B1AP…NPMb | 3TwB…4haE | 14.3298 J1to…GCPn | loopscale | `4t4DRka5…gyDReRLP` |
| 2026-11-30 06:35:12 | 0 | 3TwB…4haE | 6tv6…f3ns | 913.6824 USDC | loopscale | `4t4DRka5…gyDReRLP` |
| 2026-11-30 06:58:20 | 0 | FPUq…ZEGV | 6tv6…f3ns | 2,287.27 USDC | loopscale | `zmjARQpt…e972VURS` |
| 2026-11-30 13:32:50 | 0 | 3TwB…4haE | 3PnK…GaGf | 14.3298 J1to…GCPn | loopscale | `47YEwYNC…buy6tGCi` |
| 2026-11-30 13:32:50 | 0 | 6tv6…f3ns | 3TwB…4haE | 975.0933 USDC | loopscale | `47YEwYNC…buy6tGCi` |
| 2026-11-30 13:47:44 | 0 | 3TwB…4haE | FPYA…39fS | 87.9511 BULK…fxrn | loopscale | `5cMVCr8W…qLYm4ZYj` |
| 2026-11-30 13:47:44 | 0 | 6tv6…f3ns | 3TwB…4haE | 4,063.30 USDC | loopscale | `5cMVCr8W…qLYm4ZYj` |
| 2026-11-30 14:32:42 | 0 | HDDU…vnqf | DKYi…AabJ | 41.6615 Hj3a…vNz5 | loopscale | `5Ar4A7Yj…yLvY7w46` |
| 2026-11-30 14:32:42 | 0 | DKYi…AabJ | HDDU…vnqf | 18.3990 Hj3a…vNz5 | loopscale | `5Ar4A7Yj…yLvY7w46` |
| 2026-11-30 14:32:42 | 0 | 6tv6…f3ns | DKYi…AabJ | 26.0000 USDC | loopscale | `5Ar4A7Yj…yLvY7w46` |
| 2026-11-30 14:41:43 | 0 | 3PnK…GaGf | 3TwB…4haE | 14.3298 J1to…GCPn | loopscale | `2u2kwdfj…q1P5Q5be` |
| 2026-11-30 14:41:43 | 0 | 3TwB…4haE | 6tv6…f3ns | 975.1006 USDC | loopscale | `2u2kwdfj…q1P5Q5be` |
| 2026-11-30 14:42:44 | 0 | 3TwB…4haE | 6tv6…f3ns | 1,024.90 USDC | loopscale | `2fQjKq2o…BNaKzByE` |
| 2026-11-30 15:28:02 | 0 | FPYA…39fS | 3TwB…4haE | 87.9511 BULK…fxrn | loopscale | `5Prx71Db…PaLkXBzt` |
| 2026-11-30 15:28:02 | 0 | 3TwB…4haE | 6tv6…f3ns | 3,038.44 USDC | loopscale | `5Prx71Db…PaLkXBzt` |
| 2026-11-30 16:01:32 | 0 | 9R9n…SkPQ | ARu4…5SZn | 1,806.30 2b1k…4GXo | loopscale | `3ZZkMGTg…EHeLj7Sd` |
| 2026-11-30 16:01:32 | 0 | ARu4…5SZn | DXK4…FAXt | 1,806.30 2b1k…4GXo | loopscale | `3ZZkMGTg…EHeLj7Sd` |
| 2026-11-30 16:01:32 | 0 | ArPw…4U22 | 5k9E…iUF6 | 1,683.32 3b8X…3Uu7 | loopscale | `3ZZkMGTg…EHeLj7Sd` |
| 2026-11-30 16:01:32 | 0 | 5k9E…iUF6 | ARu4…5SZn | 1,683.32 3b8X…3Uu7 | loopscale | `3ZZkMGTg…EHeLj7Sd` |
| 2026-11-30 16:01:32 | 0 | ARu4…5SZn | 9R9n…SkPQ | 1,683.32 3b8X…3Uu7 | loopscale | `3ZZkMGTg…EHeLj7Sd` |
| 2026-11-30 16:01:32 | 0 | 3iCc…ueVA | ARu4…5SZn | 1,806.52 USDC | loopscale | `3ZZkMGTg…EHeLj7Sd` |
| 2026-11-30 16:01:32 | 0 | ARu4…5SZn | 5k9E…iUF6 | 1,806.52 USDC | loopscale | `3ZZkMGTg…EHeLj7Sd` |
| 2026-11-30 16:01:32 | 0 | 5k9E…iUF6 | 6tv6…f3ns | 1,064.64 USDC | loopscale | `3ZZkMGTg…EHeLj7Sd` |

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
- Expanded addresses: 6tv6…f3ns.

Flow chart (Mermaid) is in the sibling `.mmd` file and below:

```mermaid
flowchart LR
  n1["3TwB…4haE"]
  n2["SEED 6tv6…f3ns"]:::seed
  n3["FPUq…ZEGV"]
  n4["3iCc…ueVA"]
  n5["ARu4…5SZn"]
  n6["5k9E…iUF6"]
  n7["9R9n…SkPQ"]
  n8["DXK4…FAXt"]
  n9["ArPw…4U22"]
  n10["3uxN…YDGG"]
  n11["55SK…wCfJ"]
  n12["FPYA…39fS"]
  n13["HDDU…vnqf"]
  n14["DKYi…AabJ"]
  n15["7jhh…gAvX"]
  n16["D5Yq…N9cM"]
  n17["AtkC…WasB"]
  n18["9Drv…Wpmo"]
  n19["3PnK…GaGf"]
  n20["B1AP…NPMb"]
  n1 -->|5,952.21 USDC|n2
  n2 -->|5,038.39 USDC|n1
  n3 -->|2,287.27 USDC|n2
  n4 -->|1,806.52 USDC|n5
  n5 -->|1,806.52 USDC|n6
  n7 -->|1,806.30 2b1k…4GXo|n5
  n5 -->|1,806.30 2b1k…4GXo|n8
  n9 -->|1,683.32 3b8X…3Uu7|n6
  n6 -->|1,683.32 3b8X…3Uu7|n5
  n5 -->|1,683.32 3b8X…3Uu7|n7
  n6 -->|1,064.64 USDC|n2
  n10 -->|93.3067 USDC|n11
  n11 -->|93.3067 USDC|n2
  n12 -->|87.9511 BULK…fxrn|n1
  n1 -->|87.9511 BULK…fxrn|n12
  n13 -->|41.6615 Hj3a…vNz5|n14
  n2 -->|26.0000 USDC|n14
  n15 -->|21.9968 USDC|n16
  n16 -->|21.9968 USDC|n17
  n17 -->|21.1101 USDC|n18
  n17 -->|18.7994 5Y8N…cxp5|n16
  n16 -->|18.7994 5Y8N…cxp5|n15
  n14 -->|18.3990 Hj3a…vNz5|n13
  n17 -->|17.0000 USDC|n16
  n16 -->|17.0000 USDC|n15
  n15 -->|14.5275 5Y8N…cxp5|n16
  n16 -->|14.5275 5Y8N…cxp5|n17
  n19 -->|14.3298 J1to…GCPn|n1
  n1 -->|14.3298 J1to…GCPn|n19
  n20 -->|14.3298 J1to…GCPn|n1
  classDef seed fill:#1f2937,stroke:#93c5fd,color:#fff
  classDef cex fill:#7c2d12,stroke:#fdba74,color:#fff
  classDef bridge fill:#1e3a8a,stroke:#93c5fd,color:#fff
```

