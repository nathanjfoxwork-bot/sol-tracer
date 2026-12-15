#!/usr/bin/env python3
"""sol-tracer v0: follow outgoing SOL and SPL transfers and write an incident report.

Investigation aid only. It does not detect exploits automatically, freeze funds,
or guarantee safety. Uses the public Solana RPC with a polite rate limit.
No API keys or paid services.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LAMPORTS_PER_SOL = 1_000_000_000
DEFAULT_RPC = "https://api.mainnet-beta.solana.com"
WSOL = "So11111111111111111111111111111111111111112"
STABLES = {
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": "USDC",
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB": "USDT",
}
SINK_CATEGORIES = {"cex", "bridge"}
SKIP_EXPAND_CATEGORIES = {"cex", "bridge", "swap", "system", "protocol"}
HERE = Path(__file__).resolve().parent

# Public RPC often returns this when history is truncated.
HISTORY_HINTS = (
    "Transaction history is not available",
    "history is not available from this node",
    "-32600",
    "-32004",
    "-32009",
)


def utc_iso(ts: int | float | None) -> str:
    if ts is None:
        return "unknown"
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def et_now() -> str:
    # America/New_York; stdlib zoneinfo is available on this box.
    try:
        from zoneinfo import ZoneInfo

        return datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M:%S ET")
    except Exception:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def short(addr: str, n: int = 4) -> str:
    if not addr:
        return "?"
    if len(addr) <= n * 2 + 1:
        return addr
    return f"{addr[:n]}…{addr[-n:]}"


def looks_like_signature(s: str) -> bool:
    # Base58 signatures are 64 bytes ≈ 87–88 chars; pubkeys are 32 bytes ≈ 32–44.
    return 80 <= len(s) <= 96


def parse_time(s: str | None) -> int | None:
    if not s:
        return None
    s = s.strip()
    if s.isdigit():
        return int(s)
    s = s.replace("Z", "+00:00")
    try:
        return int(datetime.fromisoformat(s).timestamp())
    except ValueError as e:
        raise SystemExit(f"Could not parse time {s!r}: {e}") from e


def fmt_amount(amount: float, symbol: str) -> str:
    if symbol in ("SOL", "WSOL"):
        return f"{amount:,.4f} {symbol}"
    if abs(amount) >= 1000:
        return f"{amount:,.2f} {symbol}"
    if abs(amount) >= 1:
        return f"{amount:,.4f} {symbol}"
    return f"{amount:.6f} {symbol}"


# ---------------------------------------------------------------------------
# Labels
# ---------------------------------------------------------------------------


@dataclass
class Label:
    address: str
    label: str
    category: str
    entity: str
    source: str
    note: str = ""


class LabelBook:
    def __init__(self, path: Path):
        raw = json.loads(path.read_text())
        self.disclaimer = raw.get("disclaimer", "")
        self.by_addr: dict[str, Label] = {}
        for row in raw.get("addresses", []):
            lab = Label(
                address=row["address"],
                label=row["label"],
                category=row["category"],
                entity=row.get("entity") or row["label"],
                source=row.get("source") or "",
                note=row.get("note") or "",
            )
            self.by_addr[lab.address] = lab
        self.mints: dict[str, dict[str, Any]] = {
            m["address"]: m for m in raw.get("mints", [])
        }

    def get(self, addr: str | None) -> Label | None:
        if not addr:
            return None
        return self.by_addr.get(addr)

    def name(self, addr: str) -> str:
        lab = self.get(addr)
        return lab.label if lab else short(addr)

    def symbol(self, mint: str, decimals_hint: int | None = None) -> tuple[str, int | None]:
        if mint == "SOL":
            return "SOL", 9
        m = self.mints.get(mint)
        if m:
            return m.get("symbol") or short(mint), m.get("decimals")
        if mint == WSOL:
            return "WSOL", 9
        if mint in STABLES:
            return STABLES[mint], 6
        return short(mint), decimals_hint


# ---------------------------------------------------------------------------
# RPC
# ---------------------------------------------------------------------------


class RpcError(RuntimeError):
    def __init__(self, message: str, code: int | None = None):
        super().__init__(message)
        self.code = code


class Rpc:
    def __init__(self, url: str, min_interval: float, cache_dir: Path | None, timeout: int = 45):
        self.url = url
        self.min_interval = min_interval
        self.timeout = timeout
        self.cache_dir = cache_dir
        if cache_dir:
            (cache_dir / "tx").mkdir(parents=True, exist_ok=True)
            (cache_dir / "sigs").mkdir(parents=True, exist_ok=True)
        self._next = 0.0
        self.calls = 0
        self.cache_hits = 0
        self.retries = 0
        self.missing_txs: list[str] = []
        self.warnings: list[str] = []

    def _sleep(self) -> None:
        now = time.monotonic()
        wait = self._next - now
        if wait > 0:
            time.sleep(wait)
        self._next = time.monotonic() + self.min_interval

    def call(self, method: str, params: Any, retries: int = 7) -> Any:
        payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        req = urllib.request.Request(
            self.url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "User-Agent": "sol-tracer/0.1 (read-only research; polite rate limit)",
            },
            method="POST",
        )
        last_err: Exception | None = None
        for attempt in range(retries):
            self._sleep()
            self.calls += 1
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    body = json.loads(resp.read().decode())
            except urllib.error.HTTPError as e:
                last_err = e
                if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                    self.retries += 1
                    time.sleep(min(30, 1.5 * (2**attempt)))
                    continue
                raise RpcError(f"HTTP {e.code} from {self.url}: {e.reason}") from e
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
                last_err = e
                if attempt < retries - 1:
                    self.retries += 1
                    time.sleep(min(30, 1.5 * (2**attempt)))
                    continue
                raise RpcError(f"RPC request failed: {e}") from e
            if "error" in body:
                err = body["error"]
                msg = err.get("message", str(err)) if isinstance(err, dict) else str(err)
                code = err.get("code") if isinstance(err, dict) else None
                if any(h.lower() in msg.lower() for h in HISTORY_HINTS) or (
                    code in (-32600, -32004, -32009, -32007)
                ):
                    raise RpcError(msg, code=code)
                # Rate-limit style errors sometimes come as JSON-RPC errors.
                if "rate" in msg.lower() or "too many" in msg.lower() or "429" in msg:
                    if attempt < retries - 1:
                        self.retries += 1
                        time.sleep(min(30, 1.5 * (2**attempt)))
                        continue
                raise RpcError(msg, code=code)
            return body.get("result")
        raise RpcError(f"RPC failed after retries: {last_err}")

    def get_signatures(self, address: str, limit: int = 1000) -> list[dict[str, Any]]:
        cache_path = None
        if self.cache_dir:
            cache_path = self.cache_dir / "sigs" / f"{address}.json"
            if cache_path.exists():
                self.cache_hits += 1
                return json.loads(cache_path.read_text())
        out: list[dict[str, Any]] = []
        before = None
        try:
            while True:
                page_limit = min(1000, limit - len(out))
                if page_limit <= 0:
                    break
                opts: dict[str, Any] = {"limit": page_limit}
                if before:
                    opts["before"] = before
                page = self.call("getSignaturesForAddress", [address, opts]) or []
                if not page:
                    break
                out.extend(page)
                if len(page) < page_limit:
                    break
                before = page[-1]["signature"]
        except RpcError as e:
            self.warnings.append(f"getSignaturesForAddress({short(address)}): {e}")
            if not out:
                raise
        if cache_path is not None:
            cache_path.write_text(json.dumps(out))
        return out

    def get_transaction(self, signature: str) -> dict[str, Any] | None:
        cache_path = None
        if self.cache_dir:
            cache_path = self.cache_dir / "tx" / f"{signature}.json"
            if cache_path.exists():
                self.cache_hits += 1
                data = json.loads(cache_path.read_text())
                return data
        try:
            result = self.call(
                "getTransaction",
                [signature, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0}],
            )
        except RpcError as e:
            self.warnings.append(f"getTransaction({short(signature, 8)}): {e}")
            self.missing_txs.append(signature)
            return None
        if result is None:
            self.missing_txs.append(signature)
            if cache_path is not None:
                cache_path.write_text("null")
            return None
        if cache_path is not None:
            cache_path.write_text(json.dumps(result))
        return result


# ---------------------------------------------------------------------------
# Transaction parsing
# ---------------------------------------------------------------------------


def account_pubkeys(tx: dict[str, Any]) -> list[str]:
    msg = tx["transaction"]["message"]
    keys: list[str] = []
    raw_keys = msg.get("accountKeys") or []
    for k in raw_keys:
        keys.append(k["pubkey"] if isinstance(k, dict) else k)
    meta = tx.get("meta") or {}
    loaded = meta.get("loadedAddresses") or {}
    extra = list(loaded.get("writable") or []) + list(loaded.get("readonly") or [])
    max_idx = -1
    for b in (meta.get("preTokenBalances") or []) + (meta.get("postTokenBalances") or []):
        max_idx = max(max_idx, int(b.get("accountIndex", -1)))
    already_expanded = any(
        isinstance(k, dict) and k.get("source") == "lookupTable" for k in raw_keys
    )
    if extra and not already_expanded and (max_idx >= len(keys)):
        keys.extend(extra)
    return keys


def iter_instructions(tx: dict[str, Any]):
    msg = tx["transaction"]["message"]
    for ix in msg.get("instructions") or []:
        yield ix
    for group in (tx.get("meta") or {}).get("innerInstructions") or []:
        for ix in group.get("instructions") or []:
            yield ix


def program_ids(tx: dict[str, Any]) -> list[str]:
    seen: list[str] = []
    for ix in iter_instructions(tx):
        pid = ix.get("programId")
        if pid and pid not in seen:
            seen.append(pid)
    return seen


def token_account_map(tx: dict[str, Any], keys: list[str]) -> dict[str, dict[str, Any]]:
    """Map token account pubkey -> {mint, owner, decimals}."""
    meta = tx.get("meta") or {}
    out: dict[str, dict[str, Any]] = {}
    for b in (meta.get("preTokenBalances") or []) + (meta.get("postTokenBalances") or []):
        idx = b.get("accountIndex")
        if idx is None or idx >= len(keys):
            continue
        acct = keys[idx]
        ui = b.get("uiTokenAmount") or {}
        out[acct] = {
            "mint": b.get("mint"),
            "owner": b.get("owner"),
            "decimals": ui.get("decimals"),
        }
    for ix in iter_instructions(tx):
        parsed = ix.get("parsed")
        if not isinstance(parsed, dict):
            continue
        info = parsed.get("info") or {}
        typ = parsed.get("type") or ""
        if typ in ("initializeAccount", "initializeAccount2", "initializeAccount3"):
            acct = info.get("account")
            if acct:
                out.setdefault(acct, {})
                if info.get("mint"):
                    out[acct]["mint"] = info["mint"]
                if info.get("owner"):
                    out[acct]["owner"] = info["owner"]
    return out


@dataclass
class Transfer:
    signature: str
    block_time: int | None
    slot: int | None
    asset: str  # "SOL" or mint address
    symbol: str
    amount: float
    decimals: int
    src: str
    dst: str
    src_account: str
    dst_account: str
    hop: int | None = None
    tags: list[str] = field(default_factory=list)
    programs: list[str] = field(default_factory=list)
    failed: bool = False
    via: str = "instruction"  # or "balance"

    def key(self) -> tuple:
        return (self.signature, self.asset, self.src, self.dst, round(self.amount, 9), self.via)


def _ui(amount_raw: int | str, decimals: int) -> float:
    return int(amount_raw) / (10**decimals)


def parse_transfers(tx: dict[str, Any], labels: LabelBook) -> tuple[list[Transfer], dict[str, Any]]:
    meta = tx.get("meta") or {}
    sig = tx.get("transaction", {}).get("signatures", [None])[0]
    block_time = tx.get("blockTime")
    slot = tx.get("slot")
    failed = meta.get("err") is not None
    keys = account_pubkeys(tx)
    tmap = token_account_map(tx, keys)
    progs = program_ids(tx)
    transfers: list[Transfer] = []

    def mint_symbol(mint: str, decimals: int | None) -> tuple[str, int]:
        sym, d = labels.symbol(mint, decimals)
        return sym, int(d if d is not None else (decimals if decimals is not None else 0))

    for ix in iter_instructions(tx):
        parsed = ix.get("parsed")
        if not isinstance(parsed, dict):
            continue
        typ = parsed.get("type") or ""
        info = parsed.get("info") or {}
        prog = ix.get("program")
        if typ in ("transfer", "transferWithSeed") and (prog == "system" or ix.get("programId") == "11111111111111111111111111111111"):
            lamports = int(info.get("lamports") or 0)
            src = info.get("source") or info.get("from") or ""
            dst = info.get("destination") or info.get("to") or ""
            if lamports <= 0 or not src or not dst:
                continue
            transfers.append(
                Transfer(
                    signature=sig,
                    block_time=block_time,
                    slot=slot,
                    asset="SOL",
                    symbol="SOL",
                    amount=lamports / LAMPORTS_PER_SOL,
                    decimals=9,
                    src=src,
                    dst=dst,
                    src_account=src,
                    dst_account=dst,
                    programs=progs,
                    failed=failed,
                )
            )
        elif typ in ("transfer", "transferChecked") and prog in ("spl-token", "spl-token-2022"):
            src_acc = info.get("source") or ""
            dst_acc = info.get("destination") or ""
            authority = info.get("authority") or info.get("multisigAuthority") or ""
            mint = info.get("mint") or (tmap.get(src_acc) or {}).get("mint") or (tmap.get(dst_acc) or {}).get("mint")
            if typ == "transferChecked" and isinstance(info.get("tokenAmount"), dict):
                ta = info["tokenAmount"]
                raw = ta.get("amount")
                decimals = int(ta.get("decimals") or 0)
                ui = ta.get("uiAmount")
                amount = float(ui) if ui is not None else _ui(raw or 0, decimals)
            else:
                raw = info.get("amount") or 0
                decimals = int((tmap.get(src_acc) or {}).get("decimals") or (tmap.get(dst_acc) or {}).get("decimals") or 0)
                amount = _ui(raw, decimals)
            if amount <= 0 or not src_acc or not dst_acc:
                continue
            src_owner = authority or (tmap.get(src_acc) or {}).get("owner") or src_acc
            dst_owner = (tmap.get(dst_acc) or {}).get("owner") or dst_acc
            if not mint:
                mint = "unknown-mint"
            sym, decimals = mint_symbol(mint, decimals)
            transfers.append(
                Transfer(
                    signature=sig,
                    block_time=block_time,
                    slot=slot,
                    asset=mint,
                    symbol=sym,
                    amount=amount,
                    decimals=decimals,
                    src=src_owner,
                    dst=dst_owner,
                    src_account=src_acc,
                    dst_account=dst_acc,
                    programs=progs,
                    failed=failed,
                )
            )

    # Residual SOL balance moves not captured as system transfers (rare programs).
    pre_b = meta.get("preBalances") or []
    post_b = meta.get("postBalances") or []
    fee = int(meta.get("fee") or 0)
    instr_sol = defaultdict(float)
    for t in transfers:
        if t.asset == "SOL":
            instr_sol[(t.src, t.dst)] += t.amount
    if pre_b and post_b and keys and len(pre_b) == len(keys) and len(post_b) == len(keys):
        nets: list[tuple[str, float]] = []
        for i, addr in enumerate(keys):
            delta = int(post_b[i]) - int(pre_b[i])
            if i == 0:
                delta += fee
            if abs(delta) >= 10_000:  # ignore dust rent jitter below 0.00001 SOL? keep 0.00001
                nets.append((addr, delta / LAMPORTS_PER_SOL))
        # If instruction transfers already explain the payer's net, skip residuals.
        explained = sum(t.amount for t in transfers if t.asset == "SOL" and t.via == "instruction")
        residual_mag = sum(abs(d) for _, d in nets) / 2
        instr_out = defaultdict(float)
        for t in transfers:
            if t.asset == "SOL" and t.via == "instruction":
                instr_out[t.src] += t.amount
        # Keep only sources whose instruction outflows don't already cover the net drop.
        net_down = {a: -d for a, d in nets if d < -0.0005}
        unexplained = {
            a: amt - instr_out.get(a, 0.0)
            for a, amt in net_down.items()
            if amt - instr_out.get(a, 0.0) > 0.0005
        }
        if unexplained and residual_mag > explained + 0.001:
            downs = [(a, unexplained[a]) for a in unexplained]
            ups = [(a, d) for a, d in nets if d > 0.0005]
            used_up = [False] * len(ups)
            for src, amt in downs:
                for i, (dst, damt) in enumerate(ups):
                    if used_up[i]:
                        continue
                    match = min(amt, damt)
                    if match < 0.0005:
                        continue
                    if instr_sol[(src, dst)] >= match - 1e-9:
                        used_up[i] = True
                        amt -= match
                        continue
                    transfers.append(
                        Transfer(
                            signature=sig,
                            block_time=block_time,
                            slot=slot,
                            asset="SOL",
                            symbol="SOL",
                            amount=match,
                            decimals=9,
                            src=src,
                            dst=dst,
                            src_account=src,
                            dst_account=dst,
                            programs=progs,
                            failed=failed,
                            via="balance",
                            tags=["inferred-balance"],
                        )
                    )
                    used_up[i] = True
                    amt -= match
                    if amt < 0.0005:
                        break

    tags_common: list[str] = []
    if failed:
        tags_common.append("failed")
    for t in transfers:
        for tag in tags_common:
            if tag not in t.tags:
                t.tags.append(tag)
        if t.src == t.dst:
            t.tags.append("self")
        # WSOL wrap: SOL sent to a WSOL token account owned by the same wallet.
        if t.asset == "SOL":
            dst_meta = tmap.get(t.dst) or tmap.get(t.dst_account) or {}
            if dst_meta.get("mint") == WSOL and dst_meta.get("owner") == t.src:
                t.tags.append("wrap")
                t.dst = t.src
        if t.asset == WSOL and t.src == t.dst:
            t.tags.append("wrap")

    summary = {"programs": progs, "failed": failed, "fee": fee, "keys": keys}
    return transfers, summary


def classify_programs(progs: list[str], labels: LabelBook) -> list[str]:
    tags: list[str] = []
    for p in progs:
        lab = labels.get(p)
        if not lab:
            continue
        if lab.category == "swap" and "swap" not in tags:
            tags.append("swap")
        if lab.category == "bridge" and "bridge" not in tags:
            tags.append("bridge")
        if lab.category == "protocol" and lab.entity not in tags:
            tags.append(lab.entity.lower())
    return tags


# ---------------------------------------------------------------------------
# Tracing
# ---------------------------------------------------------------------------


@dataclass
class TraceResult:
    seed: str
    seed_kind: str
    hops: int
    transfers: list[Transfer]
    expanded: list[str]
    skipped_sinks: list[str]
    not_expanded: list[str]
    missing_txs: list[str]
    warnings: list[str]
    sig_counts: dict[str, int]
    rpc_calls: int
    cache_hits: int


def score_flow(symbol: str, amount: float, sol_price: float) -> float:
    """Ranking only, not a valuation for the report."""
    if symbol in ("SOL", "WSOL"):
        return amount * sol_price
    if symbol in ("USDC", "USDT", "PYUSD", "USDe"):
        return amount
    return amount  # unknown tokens: raw UI units, deprioritized vs stables/SOL of similar size


def is_expandable(addr: str, labels: LabelBook) -> bool:
    lab = labels.get(addr)
    if lab and lab.category in SKIP_EXPAND_CATEGORIES:
        return False
    return True


def trace(
    rpc: Rpc,
    labels: LabelBook,
    seed: str,
    seed_kind: str,
    max_hops: int,
    fanout: int,
    max_sigs: int,
    min_sol: float,
    min_token: float,
    since: int | None,
    until: int | None,
    sol_price: float,
    seed_tx: dict[str, Any] | None = None,
) -> TraceResult:
    all_transfers: list[Transfer] = []
    expanded: list[str] = []
    skipped_sinks: list[str] = []
    not_expanded: list[str] = []
    sig_counts: dict[str, int] = {}
    seen_addrs: set[str] = set()
    seen_transfer_keys: set[tuple] = set()

    # queue of (address, hop_index_of_this_address)
    queue: list[tuple[str, int]] = [(seed, 0)]

    def accept_time(ts: int | None) -> bool:
        if ts is None:
            return True
        if since is not None and ts < since:
            return False
        if until is not None and ts > until:
            return False
        return True

    def add_transfers(items: list[Transfer], hop: int, watched: str) -> None:
        for t in items:
            if t.failed and "failed" in t.tags:
                # still skip failed txs for fund-flow following
                continue
            if t.failed:
                continue
            t.hop = hop
            k = t.key()
            if k in seen_transfer_keys:
                continue
            seen_transfer_keys.add(k)
            all_transfers.append(t)

    # If we started from a signature, always include that tx first.
    if seed_tx is not None:
        items, _ = parse_transfers(seed_tx, labels)
        add_transfers(items, 0, seed)

    while queue:
        addr, hop = queue.pop(0)
        if addr in seen_addrs:
            continue
        seen_addrs.add(addr)
        if hop >= max_hops:
            not_expanded.append(addr)
            continue
        if not is_expandable(addr, labels):
            skipped_sinks.append(addr)
            continue

        print(f"  hop {hop}: fetching signatures for {short(addr)}…", file=sys.stderr, flush=True)
        try:
            sigs = rpc.get_signatures(addr, limit=max_sigs)
        except RpcError as e:
            rpc.warnings.append(f"Could not list signatures for {addr}: {e}")
            not_expanded.append(addr)
            continue

        # newest-first from RPC; filter and cap
        filtered = []
        for row in sigs:
            if row.get("err"):
                continue
            if not accept_time(row.get("blockTime")):
                continue
            filtered.append(row)
        # Keep chronological work but newest can be huge; cap after time filter.
        if len(filtered) > max_sigs:
            filtered = filtered[:max_sigs]
        sig_counts[addr] = len(filtered)
        expanded.append(addr)
        print(f"  hop {hop}: {short(addr)} has {len(filtered)} matching txs", file=sys.stderr, flush=True)

        outgoing_by_dst: dict[str, float] = defaultdict(float)
        outgoing_addrs: dict[str, float] = defaultdict(float)

        for i, row in enumerate(filtered, 1):
            if i % 20 == 0 or i == len(filtered):
                print(f"    txs {i}/{len(filtered)}", file=sys.stderr, flush=True)
            tx = rpc.get_transaction(row["signature"])
            if not tx:
                continue
            items, summary = parse_transfers(tx, labels)
            prog_tags = classify_programs(summary["programs"], labels)
            for t in items:
                for tag in prog_tags:
                    if tag not in t.tags:
                        t.tags.append(tag)
            add_transfers(items, hop, addr)

            # Decide destinations to follow from this watched address.
            # Swap internals: if this tx is a swap and the watched wallet both
            # sent and received value, don't follow the pool/program accounts.
            sent = [t for t in items if t.src == addr and t.dst != addr and "wrap" not in t.tags and "self" not in t.tags]
            recv = [t for t in items if t.dst == addr and t.src != addr]
            swapish = "swap" in prog_tags and sent and recv
            for t in sent:
                if t.amount < (min_sol if t.symbol in ("SOL", "WSOL") else min_token / 10):
                    continue  # too small even to consider for fan-out
                if swapish and labels.get(t.dst) and labels.get(t.dst).category in {"swap", "system", "protocol"}:
                    continue
                if swapish and not labels.get(t.dst):
                    # Likely a pool or intermediate ATA owner; skip unless it's a large unique outflow
                    # with no offsetting inflow. Keep following if dest is a normal wallet later.
                    # Conservative: skip unlabeled dests in a swap tx (pools).
                    continue
                outgoing_addrs[t.dst] += score_flow(t.symbol, t.amount, sol_price)

        # Also aggregate from all_transfers just added for this addr
        for t in all_transfers:
            if t.src != addr or t.dst == addr:
                continue
            if "wrap" in t.tags or "self" in t.tags:
                continue
            # Swap legs go to pools / intermediates; don't expand those as hops.
            if "swap" in t.tags:
                continue
            thresh = min_sol if t.symbol in ("SOL", "WSOL") else min_token
            if t.amount < thresh:
                continue
            outgoing_by_dst[t.dst] += score_flow(t.symbol, t.amount, sol_price)

        # Prefer the post-parse aggregate (includes all txs).
        ranked = sorted(outgoing_by_dst.items(), key=lambda kv: kv[1], reverse=True)
        picked = 0
        for dest, _score in ranked:
            if dest in seen_addrs or dest in {a for a, _ in queue}:
                # still allow later hops if not yet queued from a shallower hop
                if dest in seen_addrs:
                    continue
            if not is_expandable(dest, labels):
                if dest not in skipped_sinks:
                    skipped_sinks.append(dest)
                continue
            if picked >= fanout:
                if dest not in not_expanded:
                    not_expanded.append(dest)
                continue
            queue.append((dest, hop + 1))
            picked += 1

    return TraceResult(
        seed=seed,
        seed_kind=seed_kind,
        hops=max_hops,
        transfers=all_transfers,
        expanded=expanded,
        skipped_sinks=skipped_sinks,
        not_expanded=not_expanded,
        missing_txs=list(rpc.missing_txs),
        warnings=list(rpc.warnings),
        sig_counts=sig_counts,
        rpc_calls=rpc.calls,
        cache_hits=rpc.cache_hits,
    )


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------


def endpoints(result: TraceResult, labels: LabelBook, seed: str) -> dict[str, list[dict[str, Any]]]:
    """Where outgoing value last landed among labeled sinks and unlabeled wallets we didn't expand past."""
    cex: list[dict[str, Any]] = []
    bridges: list[dict[str, Any]] = []
    other: list[dict[str, Any]] = []
    # Aggregate outgoing to each dest, excluding self/wrap.
    agg: dict[tuple[str, str, str], float] = defaultdict(float)  # dest, symbol, asset
    txs: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    times: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    hops: dict[tuple[str, str, str], int] = {}
    for t in result.transfers:
        if t.src == t.dst or "wrap" in t.tags or "self" in t.tags:
            continue
        # Swap conversions are not ending places.
        if "swap" in t.tags:
            continue
        # Count flows that leave a watched/expanded addr or the seed
        if t.src != seed and t.src not in result.expanded:
            continue
        is_bridge_leg = "bridge" in t.tags
        key = (t.dst, t.symbol, t.asset, is_bridge_leg)
        agg[key] += t.amount
        if t.signature not in txs[key]:
            txs[key].append(t.signature)
        if t.block_time:
            times[key].append(t.block_time)
        hops[key] = t.hop if t.hop is not None else hops.get(key, 0)

    for key, amount in sorted(agg.items(), key=lambda kv: kv[1], reverse=True):
        dest, symbol, asset, is_bridge_leg = key
        lab = labels.get(dest)
        row = {
            "address": dest,
            "label": lab.label if lab else None,
            "entity": lab.entity if lab else None,
            "category": lab.category if lab else "unknown",
            "source": lab.source if lab else None,
            "symbol": symbol,
            "asset": asset,
            "amount": amount,
            "signatures": txs[key],
            "first_time": min(times[key]) if times[key] else None,
            "hop": hops.get(key),
        }
        if lab and lab.category == "cex":
            cex.append(row)
        elif lab and lab.category == "bridge" or is_bridge_leg:
            # Custody / temporary accounts used in a bridge tx, not always the program ID.
            if not row["label"]:
                row["label"] = "bridge-related destination (program invoked in the same tx)"
            row["category"] = "bridge"
            bridges.append(row)
        elif lab and lab.category in {"swap", "system", "protocol"}:
            continue  # not an ending place
        else:
            other.append(row)
    return {"cex": cex, "bridges": bridges, "wallets": other}


def mermaid_chart(result: TraceResult, labels: LabelBook, seed: str, max_edges: int = 30) -> str:
    # Build aggregated edges src->dst with top amounts
    edges: dict[tuple[str, str, str], float] = defaultdict(float)
    for t in result.transfers:
        if t.src == t.dst or "wrap" in t.tags or "self" in t.tags:
            continue
        if t.amount <= 0:
            continue
        edges[(t.src, t.dst, t.symbol)] += t.amount
    ranked = sorted(edges.items(), key=lambda kv: score_flow(kv[0][2], kv[1], 150), reverse=True)[:max_edges]
    nodes: dict[str, str] = {}

    def nid(addr: str) -> str:
        if addr not in nodes:
            nodes[addr] = f"n{len(nodes)+1}"
        return nodes[addr]

    lines = ["flowchart LR"]
    # declare nodes after collecting from edges
    for (src, dst, _sym), _amt in ranked:
        nid(src)
        nid(dst)
    for addr, i in nodes.items():
        lab = labels.get(addr)
        title = lab.label if lab else short(addr)
        if addr == seed:
            title = f"SEED {title}"
        safe = title.replace('"', "'")
        shape = f'{i}["{safe}"]'
        if lab and lab.category == "cex":
            shape = f'{i}["{safe}"]:::cex'
        elif lab and lab.category == "bridge":
            shape = f'{i}["{safe}"]:::bridge'
        elif addr == seed:
            shape = f'{i}["{safe}"]:::seed'
        lines.append(f"  {shape}")
    for (src, dst, sym), amt in ranked:
        lines.append(f"  {nid(src)} -->|{fmt_amount(amt, sym)}|{nid(dst)}")
    lines += [
        "  classDef seed fill:#1f2937,stroke:#93c5fd,color:#fff",
        "  classDef cex fill:#7c2d12,stroke:#fdba74,color:#fff",
        "  classDef bridge fill:#1e3a8a,stroke:#93c5fd,color:#fff",
    ]
    return "\n".join(lines) + "\n"


def write_outputs(
    out_prefix: Path,
    result: TraceResult,
    labels: LabelBook,
    args: argparse.Namespace,
    title: str,
    sources: list[str],
    notes: list[str],
) -> tuple[Path, Path, Path]:
    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    ends = endpoints(result, labels, result.seed)

    # Timeline: outgoing (and large incoming to seed) sorted by time
    timeline = [t for t in result.transfers if "wrap" not in t.tags and "self" not in t.tags]
    timeline.sort(key=lambda t: (t.block_time or 0, t.signature, t.symbol))

    # Flow table: aggregate src -> dst per asset
    flows: dict[tuple[str, str, str], float] = defaultdict(float)
    flow_hops: dict[tuple[str, str, str], int] = {}
    for t in timeline:
        k = (t.src, t.dst, t.symbol)
        flows[k] += t.amount
        if t.hop is not None:
            flow_hops[k] = min(flow_hops.get(k, t.hop), t.hop)

    times = [t.block_time for t in result.transfers if t.block_time]
    tmin, tmax = (min(times), max(times)) if times else (None, None)

    # Incoming to seed (context: the drain itself)
    inflows = [t for t in timeline if t.dst == result.seed and t.src != result.seed]
    inflow_agg: dict[str, float] = defaultdict(float)
    swap_in_agg: dict[str, float] = defaultdict(float)
    for t in inflows:
        if "wrap" in t.tags:
            continue
        if "swap" in t.tags:
            swap_in_agg[t.symbol] += t.amount
        else:
            inflow_agg[t.symbol] += t.amount

    outflows_from_seed = [t for t in timeline if t.src == result.seed and t.dst != result.seed]
    outflow_agg: dict[str, float] = defaultdict(float)
    for t in outflows_from_seed:
        if "wrap" in t.tags or "swap" in t.tags:
            continue
        outflow_agg[t.symbol] += t.amount

    md_path = out_prefix.with_suffix(".md")
    json_path = out_prefix.with_suffix(".json")
    mmd_path = out_prefix.with_suffix(".mmd")

    mermaid = mermaid_chart(result, labels, result.seed)
    mmd_path.write_text(mermaid)

    # Markdown
    lines: list[str] = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append("**Investigation aid only.** This report traces on-chain transfers from a starting wallet or transaction. It does not detect exploits automatically, freeze or recover funds, authorize any action, or guarantee safety.")
    lines.append("")
    lines.append(f"- Generated: {et_now()}")
    lines.append(f"- Seed: `{result.seed}` ({result.seed_kind})")
    lines.append(f"- Max hops: {result.hops}  |  Fan-out cap: {args.fanout}  |  RPC: `{args.rpc}`")
    if args.since or args.until:
        lines.append(f"- Time filter: {utc_iso(parse_time(args.since)) if args.since else 'open'} → {utc_iso(parse_time(args.until)) if args.until else 'open'}")
    if tmin:
        lines.append(f"- Observed window: {utc_iso(tmin)} → {utc_iso(tmax)}")
    lines.append(f"- Addresses expanded: {len(result.expanded)}  |  Transfers recorded: {len(timeline)}  |  RPC calls: {result.rpc_calls} (cache hits {result.cache_hits})")
    if sources:
        lines.append("- Public sources for this case:")
        for s in sources:
            lines.append(f"  - {s}")
    lines.append("")

    lines.append("## Summary")
    lines.append("")
    if inflow_agg:
        bits = ", ".join(fmt_amount(v, k) for k, v in sorted(inflow_agg.items(), key=lambda kv: -kv[1]))
        lines.append(f"- Inflows to the seed wallet (excluding swaps and wraps; not followed inward): {bits}.")
    if swap_in_agg:
        bits = ", ".join(fmt_amount(v, k) for k, v in sorted(swap_in_agg.items(), key=lambda kv: -kv[1]))
        lines.append(f"- Swap proceeds received by the seed wallet: {bits}.")
    if outflow_agg:
        bits = ", ".join(fmt_amount(v, k) for k, v in sorted(outflow_agg.items(), key=lambda kv: -kv[1]))
        lines.append(f"- Outflows from the seed wallet (excluding swaps and wraps): {bits}.")
    def _above(rows):
        out = []
        for r in rows:
            thresh = args.min_sol if r["symbol"] in ("SOL", "WSOL") else args.min_token
            if r["amount"] >= thresh:
                out.append(r)
        return out
    cex_big = _above(ends["cex"])
    bridge_big = _above(ends["bridges"])
    if cex_big:
        lines.append(f"- CEX deposit candidates: {len(cex_big)} labeled flow(s). These are freeze-request candidates after you verify the label.")
    else:
        lines.append("- No labeled CEX deposits were hit in this hop window.")
    if bridge_big:
        bits = ", ".join(fmt_amount(r["amount"], r["symbol"]) for r in bridge_big)
        lines.append(f"- Bridge outflows above threshold: {len(bridge_big)} ({bits}). Follow up on the destination chain.")
    else:
        lines.append("- No labeled bridge program received funds directly as a destination in this hop window. (A bridge may still appear as a program on a transaction — see the timeline tags.)")
    unlabeled_big = [w for w in ends["wallets"] if w["amount"] >= (args.min_sol if w["symbol"] in ("SOL", "WSOL") else args.min_token)]
    lines.append(f"- Unlabeled wallets that received funds: {len(unlabeled_big)} above the display threshold.")
    if notes:
        lines.append("")
        for n in notes:
            lines.append(f"- {n}")
    lines.append("")

    lines.append("## Where funds ended up")
    lines.append("")

    def end_table(rows: list[dict[str, Any]], empty: str) -> None:
        if not rows:
            lines.append(empty)
            lines.append("")
            return
        lines.append("| When (UTC) | Hop | Destination | Label | Amount | Example tx |")
        lines.append("|---|---:|---|---|---:|---|")
        for r in rows:
            when = utc_iso(r["first_time"]).replace(" UTC", "")
            lab = r["label"] or "unlabeled"
            dest = f"`{r['address']}`"
            tx = f"`{short(r['signatures'][0], 8)}`" if r["signatures"] else ""
            lines.append(f"| {when} | {r.get('hop', '')} | {dest} | {lab} | {fmt_amount(r['amount'], r['symbol'])} | {tx} |")
        lines.append("")

    lines.append("### CEX deposits (freeze-request candidates)")
    lines.append("")
    lines.append("Labels are from the local file and may be incomplete or wrong. Verify the address on the exchange's published proof-of-reserves or your own intel before contacting anyone.")
    lines.append("")
    end_table(ends["cex"], "_None found in this trace._")

    lines.append("### Bridges (cross-chain follow-up)")
    lines.append("")
    end_table(bridge_big, "_None found as direct transfer destinations. Check timeline tags for bridge program involvement._")

    # Also mention txs tagged bridge even if dest wasn't the program id
    bridge_txs = [t for t in timeline if "bridge" in t.tags]
    if bridge_txs and not ends["bridges"]:
        sigs = []
        for t in bridge_txs:
            if t.signature not in sigs:
                sigs.append(t.signature)
        lines.append(f"Transactions that invoked a labeled bridge program: {len(sigs)}.")
        for s in sigs[:15]:
            lines.append(f"- `{s}`")
        if len(sigs) > 15:
            lines.append(f"- … and {len(sigs) - 15} more")
        lines.append("")

    lines.append("### Other wallets")
    lines.append("")
    # show top 20 unlabeled
    top_w = sorted(unlabeled_big, key=lambda r: score_flow(r["symbol"], r["amount"], args.sol_price), reverse=True)[:20]
    end_table(top_w, "_None above the amount threshold._")

    lines.append("## Flow table")
    lines.append("")
    lines.append("Aggregated transfers (self-transfers and WSOL wraps omitted).")
    lines.append("")
    lines.append("| Hop | From | To | Amount |")
    lines.append("|---:|---|---|---:|")
    flow_rows = sorted(flows.items(), key=lambda kv: (-score_flow(kv[0][2], kv[1], args.sol_price), kv[0][0]))
    shown = 0
    for (src, dst, sym), amt in flow_rows:
        thresh = args.min_sol if sym in ("SOL", "WSOL") else args.min_token
        if amt < thresh:
            continue
        if shown >= 80:
            lines.append("| | | _truncated; see JSON for the rest_ | |")
            break
        hop = flow_hops.get((src, dst, sym), "")
        lines.append(f"| {hop} | {labels.name(src)} (`{short(src)}`) | {labels.name(dst)} (`{short(dst)}`) | {fmt_amount(amt, sym)} |")
        shown += 1
    if shown == 0:
        lines.append("| | _no transfers above threshold_ | | |")
    lines.append("")

    lines.append("## Timeline")
    lines.append("")
    lines.append("| When (UTC) | Hop | From | To | Amount | Tags | Signature |")
    lines.append("|---|---:|---|---|---:|---|---|")
    shown = 0
    # Prefer larger movements in the visible timeline; still keep chronological.
    interesting = []
    for t in timeline:
        thresh = args.min_sol if t.symbol in ("SOL", "WSOL") else args.min_token
        # Always keep labeled-sink flows and seed in/out above a looser dust floor
        dust = thresh / 5
        if t.amount < dust:
            continue
        lab_dst = labels.get(t.dst)
        keep = t.amount >= thresh or t.src == result.seed or t.dst == result.seed or (lab_dst and lab_dst.category in SINK_CATEGORIES) or "bridge" in t.tags
        if keep:
            interesting.append(t)
    for t in interesting:
        if shown >= 120:
            lines.append("| | | | _truncated; see JSON_ | | | |")
            break
        tags = ",".join(x for x in t.tags if x not in ("inferred-balance",)) or ""
        lines.append(
            f"| {utc_iso(t.block_time).replace(' UTC','')} | {t.hop if t.hop is not None else ''} | {labels.name(t.src)} | {labels.name(t.dst)} | {fmt_amount(t.amount, t.symbol)} | {tags} | `{short(t.signature, 8)}` |"
        )
        shown += 1
    if shown == 0:
        lines.append("| | | | _no transfers to show_ | | | |")
    lines.append("")

    lines.append("## Suggested next actions")
    lines.append("")
    lines.append("These are investigation steps, not automated actions. Do not contact an exchange, bridge, or any person based on this report alone without verifying the labels and getting approval.")
    lines.append("")
    if ends["cex"]:
        lines.append("1. **CEX freeze-request candidates:** Verify each labeled deposit address against the venue's own published wallets (proof-of-reserves or your intel). If confirmed, a security team can prepare a freeze request with the exact signatures, amounts, and timestamps above. This tool does not send that request.")
    else:
        lines.append("1. **No labeled CEX hit in this window.** Widen hops or labels, or use an RPC with fuller history, before concluding funds did not reach an exchange.")
    if ends["bridges"] or bridge_txs:
        lines.append("2. **Bridge follow-up:** For any Wormhole / deBridge / Allbridge / Mayan tagged flow, take the Solana signatures and follow the matching transfer on the destination chain. That is a separate investigation; v0 stays on Solana.")
    else:
        lines.append("2. **No labeled bridge destination in this window.** Re-check program tags on large outflows; some bridge flows go through intermediary accounts.")
    lines.append("3. **Unlabeled wallets:** The addresses in “Other wallets” are the next hop targets. Re-run with a higher `--max-hops` or inspect them on a block explorer before assuming they are still in the attacker’s control.")
    lines.append("4. **Product next steps (aligned with Solana’s “Security for the agentic age” request):** first a WebSocket live monitor that alerts on suspicious outflow patterns; then an onchain policy firewall that simulates a transaction before authorization. Keep alerts separate from automated action.")
    lines.append("")

    lines.append("## Method and limits")
    lines.append("")
    lines.append("- Read-only `getSignaturesForAddress` and `getTransaction` (`jsonParsed`) against the configured public RPC. No API key, no websocket, no simulation in v0.")
    lines.append("- Follows outgoing SOL (system transfers) and SPL / Token-2022 transfers. Swap internals (Jupiter, Raydium) are tagged and not followed as hops when the watched wallet also received value in the same transaction.")
    lines.append("- WSOL wraps and self-transfers are omitted from the flow tables.")
    lines.append("- Fan-out is capped; smaller peels can be missed. There is no USD price feed — `--sol-price` is only used to rank which branches to follow.")
    lines.append("- CEX labels come from the local `labels.json` (Dune Spellbook, community-maintained) and are incomplete. Bridge and swap program IDs come from official project docs. See `labels.json` for per-entry sources.")
    lines.append("- Public mainnet RPC may truncate historical signatures or return null transactions. If that happens, use a free-tier indexed RPC (Helius, Triton, QuickNode, Alchemy, PublicNode) — those usually need a signup. This tool will not sign up for you.")
    if result.missing_txs:
        lines.append(f"- **Missing transactions in this run:** {len(result.missing_txs)} `getTransaction` calls returned nothing. History may be incomplete.")
    if result.warnings:
        lines.append("- RPC warnings:")
        for w in result.warnings[:20]:
            lines.append(f"  - {w}")
    lines.append(f"- Expanded addresses: {', '.join(short(a) for a in result.expanded) or 'none'}.")
    lines.append("")
    lines.append("Flow chart (Mermaid) is in the sibling `.mmd` file and below:")
    lines.append("")
    lines.append("```mermaid")
    lines.append(mermaid.rstrip())
    lines.append("```")
    lines.append("")

    md_path.write_text("\n".join(lines) + "\n")

    graph = {
        "generated": et_now(),
        "disclaimer": "Investigation aid only. Does not guarantee safety or authorize any action.",
        "title": title,
        "seed": result.seed,
        "seed_kind": result.seed_kind,
        "params": {
            "max_hops": result.hops,
            "fanout": args.fanout,
            "max_sigs": args.max_sigs,
            "min_sol": args.min_sol,
            "min_token": args.min_token,
            "rpc": args.rpc,
            "since": args.since,
            "until": args.until,
        },
        "sources": sources,
        "notes": notes,
        "stats": {
            "transfers": len(result.transfers),
            "expanded": result.expanded,
            "skipped_sinks": result.skipped_sinks,
            "not_expanded": result.not_expanded,
            "sig_counts": result.sig_counts,
            "rpc_calls": result.rpc_calls,
            "cache_hits": result.cache_hits,
            "missing_txs": result.missing_txs,
            "warnings": result.warnings,
            "window": {"from": utc_iso(tmin) if tmin else None, "to": utc_iso(tmax) if tmax else None},
        },
        "inflows_to_seed": inflow_agg,
        "outflows_from_seed": outflow_agg,
        "endpoints": ends,
        "transfers": [
            {
                "signature": t.signature,
                "time": utc_iso(t.block_time),
                "block_time": t.block_time,
                "slot": t.slot,
                "asset": t.asset,
                "symbol": t.symbol,
                "amount": t.amount,
                "from": t.src,
                "to": t.dst,
                "hop": t.hop,
                "tags": t.tags,
                "via": t.via,
            }
            for t in timeline
        ],
    }
    json_path.write_text(json.dumps(graph, indent=2) + "\n")
    return md_path, json_path, mmd_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

FREE_RPC_OPTIONS = """
If the public RPC is missing history, these free-tier providers usually keep
longer indexed history. They typically require a signup. This tool will not
create an account for you:

  - Helius (free tier)
  - Triton / RPC Pool (free/public endpoints vary)
  - QuickNode free tier
  - Alchemy free tier
  - Solana PublicNode (https://solana.publicnode.com) — sometimes usable without a key
  - Official public RPC (what v0 uses): https://api.mainnet-beta.solana.com
"""


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Trace outgoing Solana transfers from a wallet or transaction and write an incident report. Investigation aid only."
    )
    p.add_argument("target", nargs="?", help="Wallet address or transaction signature")
    p.add_argument("--address", help="Attacker / start wallet")
    p.add_argument("--signature", help="Start from a specific transaction signature")
    p.add_argument("--max-hops", type=int, default=3, help="Outgoing hops to follow (default 3)")
    p.add_argument("--fanout", type=int, default=8, help="Max new destinations to expand per address")
    p.add_argument("--max-sigs", type=int, default=500, help="Max signatures to pull per address")
    p.add_argument("--min-sol", type=float, default=0.05, help="Min SOL to expand / show as a major flow")
    p.add_argument("--min-token", type=float, default=10.0, help="Min token UI amount to expand / show as a major flow")
    p.add_argument("--sol-price", type=float, default=150.0, help="SOL USD guess used only to rank branches, not reported as a valuation")
    p.add_argument("--since", help="Only include txs at or after this UTC time (ISO-8601 or unix)")
    p.add_argument("--until", help="Only include txs at or before this UTC time")
    p.add_argument("--rpc", default=DEFAULT_RPC, help="RPC HTTP URL (no API key)")
    p.add_argument("--delay", type=float, default=0.35, help="Minimum seconds between RPC calls")
    p.add_argument("--labels", default=str(HERE / "labels.json"))
    p.add_argument("--cache-dir", default=str(HERE / "cache"))
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--out", default=None, help="Output prefix, e.g. reports/loopscale-apr-2025")
    p.add_argument("--title", default=None, help="Report title")
    p.add_argument("--source", action="append", default=[], help="Public citation for the start address (repeatable)")
    p.add_argument("--note", action="append", default=[], help="Extra note to include in the report")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    address = args.address
    signature = args.signature
    if args.target:
        if looks_like_signature(args.target):
            signature = signature or args.target
        else:
            address = address or args.target
    if not address and not signature:
        print("Pass a wallet address or a transaction signature.", file=sys.stderr)
        return 2

    labels_path = Path(args.labels)
    if not labels_path.exists():
        print(f"Labels file not found: {labels_path}", file=sys.stderr)
        return 2
    labels = LabelBook(labels_path)
    cache_dir = None if args.no_cache else Path(args.cache_dir)
    rpc = Rpc(args.rpc, min_interval=args.delay, cache_dir=cache_dir)

    seed_tx = None
    seed_kind = "address"
    if signature:
        print(f"Fetching seed transaction {short(signature, 8)}…", file=sys.stderr)
        seed_tx = rpc.get_transaction(signature)
        if seed_tx is None:
            print(
                "Could not load that transaction from this RPC (null or history pruned).\n" + FREE_RPC_OPTIONS,
                file=sys.stderr,
            )
            # If we also have an address, we can still try tracing the wallet.
            if not address:
                return 1
        else:
            if not address:
                keys = seed_tx.get("transaction", {}).get("message", {}).get("accountKeys") or []
                first = keys[0]
                address = first["pubkey"] if isinstance(first, dict) else first
            seed_kind = "signature+address"
    if not address:
        print("No start address.", file=sys.stderr)
        return 2

    print(f"Tracing {address} up to {args.max_hops} hops via {args.rpc}", file=sys.stderr)
    try:
        result = trace(
            rpc=rpc,
            labels=labels,
            seed=address,
            seed_kind=seed_kind,
            max_hops=args.max_hops,
            fanout=args.fanout,
            max_sigs=args.max_sigs,
            min_sol=args.min_sol,
            min_token=args.min_token,
            since=parse_time(args.since),
            until=parse_time(args.until),
            sol_price=args.sol_price,
            seed_tx=seed_tx,
        )
    except RpcError as e:
        print(f"RPC error: {e}\n{FREE_RPC_OPTIONS}", file=sys.stderr)
        return 1

    history_blocked = any(
        "history" in (w.lower()) for w in result.warnings
    ) or (not result.transfers and not result.expanded)
    if history_blocked and not result.transfers:
        print(
            "This RPC did not return usable transaction history for the start address.\n" + FREE_RPC_OPTIONS,
            file=sys.stderr,
        )

    out = Path(args.out) if args.out else HERE / "reports" / short(address).replace("…", "-")
    if not out.is_absolute():
        out = HERE / out
    title = args.title or f"Solana fund-flow trace of {short(address)}"
    md, js, mmd = write_outputs(
        out_prefix=out,
        result=result,
        labels=labels,
        args=args,
        title=title,
        sources=list(args.source),
        notes=list(args.note),
    )
    print(f"Wrote {md}", file=sys.stderr)
    print(f"Wrote {js}", file=sys.stderr)
    print(f"Wrote {mmd}", file=sys.stderr)
    if result.missing_txs:
        print(f"Note: {len(result.missing_txs)} transactions were missing from the RPC.", file=sys.stderr)
        print(FREE_RPC_OPTIONS, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
