# sol-tracer

A small, read-only Solana fund-flow tracer and an alert-only live monitor, written in Python (standard library only, no API keys, no installs).

- **`tracer.py`** takes an attacker wallet or an exploit transaction and follows outgoing SOL and SPL / Token-2022 transfers hop by hop. It tags known exchange and bridge destinations and writes a markdown incident report (every line cites a transaction signature), a JSON graph, and a Mermaid flow chart.
- **`monitor.py`** takes a watchlist of vaults or programs plus a rules file you can read and edit (size threshold, % of balance leaving in a time window, unknown recipient, exchange, bridge). It prints alerts and appends them to a local log. It can also replay a past incident through the rules.
- **`labels.json`** is a public-sourced list of exchange wallets, bridges, and swap programs. Each entry has a source.

## Alert-only. It never signs or acts.

This is an investigation aid. It does **not** detect every exploit, freeze or recover funds, authorize transactions, or guarantee safety. The monitor **only alerts**: it never holds keys, never signs, never sends a freeze request, and never notifies an outside service. Alerts go to your terminal and a local JSONL file. Keep alerts separate from any automated action.

## Quickstart

Requires Python 3.11+. Nothing to install.

```bash
git clone https://github.com/nathanjfoxwork-bot/sol-tracer
cd sol-tracer

# Replay a past incident through the monitor rules (offline, no network)
python3 monitor.py --config configs/loopscale-replay.json \
  --replay reports/loopscale-apr-2025.json \
  --summary /tmp/loopscale-replay-alerts.md

# Trace a wallet (uses the public Solana RPC, rate-limited)
python3 tracer.py <ADDRESS> --max-hops 3 --out reports/my-case

# Or trace from a transaction signature (uses the fee payer unless you pass --address)
python3 tracer.py <SIGNATURE> --max-hops 3 --out reports/my-case
```

Tracer flags worth knowing: `--max-hops` (default 3), `--fanout` (8), `--max-sigs` (500), `--min-sol` (0.05), `--min-token` (10), `--since` / `--until`, `--rpc` (default `https://api.mainnet-beta.solana.com`), `--delay` (0.35s between calls), `--labels`, `--out`, `--source`, `--no-cache`. Outputs are `<out>.md`, `.json`, and `.mmd`.

### Live monitor

```bash
cp configs/example.json configs/mine.json   # put your vault or treasury address in "watch"
python3 monitor.py --config configs/mine.json --duration 90
```

Always pass `--duration` so it exits; it does not run as a daemon. It uses WebSocket subscriptions with an HTTP polling fallback. Other flags: `--ws`, `--rpc`, `--poll-every` (12s), `--force-poll`, `--summary`.

Rules in the config (each one only raises a local alert):

- `min_outflow_sol` / `min_outflow_token`: size threshold
- `window_minutes` + `window_pct_of_balance`: cumulative outflow vs. opening balance
- `alert_unknown_recipient`: destination is not in `labels.json` or `known_recipients`
- `alert_cex` / `alert_bridge`: destination (or transaction) matches a labeled exchange or bridge
- `trace_on_alert`: optionally run the tracer on the terminal recipient and attach a mini report (still local, still not an action)

## Example: Loopscale, April 26, 2025

The test case is the Loopscale price-manipulation drain. Everything below comes from the public post-mortems linked in the command.

```bash
python3 tracer.py C1QyPYoWQiueqhtLeaG5Nhkv1LJ8oweBNCbfGJ3LprYT \
  --max-hops 3 \
  --since 2025-04-26T00:00:00Z \
  --until 2025-05-02T00:00:00Z \
  --out reports/loopscale-apr-2025 \
  --title "Loopscale PT collateral pricing exploit (Apr 26, 2025)" \
  --source "https://blog.loopscale.com/posts/postmortem" \
  --source "https://www.quillaudits.com/blog/hack-analysis/loopscale-lost-5.8m-in-price-manipulation-attack"
```

The saved result is in `reports/loopscale-apr-2025.md`: 303 transfers across 8 expanded addresses, including a Wormhole bridge exit of 35,000 SOL. The monitor replay (`reports/loopscale-apr-2025-replay-alerts.md`) fires 5 alerts, the first at T+0 on the first 1.5M USDC borrow. Replay uses on-chain block times, so it shows when a rule would have fired, not how fast a live subscription would have delivered it. Live latency has not been measured yet. Note that the public RPC may truncate old history, so a fresh re-run can differ from the saved report.

## Labels

`labels.json` is a small local list with a public source for each entry:

- CEX wallets from [Dune Spellbook](https://github.com/duneanalytics/spellbook/blob/main/dbt_subprojects/hourly_spellbook/models/_sector/cex/addresses/chains/solana/cex_solana_addresses.sql). It's community-maintained, incomplete, and can be wrong, so verify before any freeze request.
- Bridges (Wormhole, deBridge, Allbridge Core, Mayan), swaps (Jupiter, Raydium), and Loopscale programs, from official docs.

Add your own entries in the same shape. Never treat an unlabeled address as "not an exchange."

## Limits

- The public `api.mainnet-beta.solana.com` can truncate history or return null transactions, especially for older exploits. The tool says so and lists free-tier indexed RPCs. It will not sign up for any.
- The public WebSocket is rate-limited and can drop. The monitor reconnects a few times, then falls back to HTTP polling, which will not catch every program log and is not real-time.
- Only outgoing SOL and SPL / Token-2022 transfers are followed. Custom program data is not decoded. Mixers and most OTC desks are unlabeled.
- Swap pool accounts are skipped when the watched wallet also received value in the same transaction, so a Jupiter swap is tagged instead of treated as money leaving to a pool.
- Fan-out is capped, so small peel chains can be missed. `--sol-price` is only a ranking heuristic, not a valuation.
- No USD pricing, no destination-chain follow-up after a bridge, no transaction simulation, no signing.
- The exchange list is short and not every deposit address a venue has ever used.

## Roadmap

Richer labels, indexed-RPC support for older incidents, destination-chain follow-up after Wormhole / CCTP exits, a library of public incident replays, and tested live alert latency. Any future policy or firewall layer must keep alerts separate from automated action.

Built as a first cut of the workflow in Solana's [Requests for Startups](https://solana.com/request-for-startups.md#agentic-security) brief, *Security for the agentic age*.

## License

MIT. See [LICENSE](LICENSE).
