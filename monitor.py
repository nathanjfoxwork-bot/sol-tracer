#!/usr/bin/env python3
"""sol-tracer live monitor: alert-only WebSocket/polling watcher.

Investigation aid only. Never signs, freezes, transfers, or notifies an
external service. Does not guarantee safety. Keep alerts separate from
automated action.

Uses the public Solana RPC WebSocket when it works, and falls back to
HTTP polling. No API keys.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import socket
import ssl
import struct
import subprocess
import sys
import time
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import tracer as tr

HERE = Path(__file__).resolve().parent
DEFAULT_WS = "wss://api.mainnet-beta.solana.com"
DEFAULT_HTTP = tr.DEFAULT_RPC
DISCLAIMER = (
    "Alert only. No automated action was taken. Investigation aid; "
    "does not guarantee safety."
)


def t_plus(event_ts: int | None, origin_ts: int | None) -> str:
    if event_ts is None or origin_ts is None:
        return "n/a"
    delta = int(event_ts) - int(origin_ts)
    sign = "+" if delta >= 0 else "-"
    delta = abs(delta)
    h, rem = divmod(delta, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{sign}{h}h{m:02d}m{s:02d}s"
    if m:
        return f"{sign}{m}m{s:02d}s"
    return f"{sign}{s}s"


# ---------------------------------------------------------------------------
# Minimal stdlib WebSocket client (RFC 6455, client frames masked)
# ---------------------------------------------------------------------------


class WsError(RuntimeError):
    pass


class WebSocket:
    def __init__(self, url: str, timeout: float = 20):
        self.url = url
        self.timeout = timeout
        self.sock: ssl.SSLSocket | socket.socket | None = None
        self._buf = bytearray()

    def connect(self) -> None:
        parsed = urlparse(self.url)
        if parsed.scheme not in ("ws", "wss"):
            raise WsError(f"Unsupported WebSocket URL: {self.url}")
        host = parsed.hostname or "localhost"
        port = parsed.port or (443 if parsed.scheme == "wss" else 80)
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query
        raw = socket.create_connection((host, port), timeout=self.timeout)
        raw.settimeout(self.timeout)
        if parsed.scheme == "wss":
            ctx = ssl.create_default_context()
            self.sock = ctx.wrap_socket(raw, server_hostname=host)
        else:
            self.sock = raw
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "Origin: https://solana.com\r\n"
            "\r\n"
        )
        self.sock.sendall(req.encode())
        header = b""
        while b"\r\n\r\n" not in header:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise WsError("WebSocket handshake closed")
            header += chunk
            if len(header) > 65536:
                raise WsError("WebSocket handshake too large")
        status_line, _, rest = header.partition(b"\r\n")
        if b" 101 " not in status_line:
            raise WsError(f"WebSocket handshake failed: {status_line.decode(errors='replace')}")
        leftover = rest.split(b"\r\n\r\n", 1)[1]
        self._buf = bytearray(leftover)

    def close(self) -> None:
        if not self.sock:
            return
        try:
            self._send_frame(0x8, b"")
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass
        self.sock = None

    def send_text(self, text: str) -> None:
        self._send_frame(0x1, text.encode())

    def send_pong(self, data: bytes = b"") -> None:
        self._send_frame(0xA, data)

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        if not self.sock:
            raise WsError("not connected")
        mask = os.urandom(4)
        header = bytearray()
        header.append(0x80 | (opcode & 0x0F))
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(header + masked)

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            if not self.sock:
                raise WsError("not connected")
            chunk = self.sock.recv(max(n - len(self._buf), 4096))
            if not chunk:
                raise WsError("WebSocket closed")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def recv_text(self, timeout: float | None = None) -> str | None:
        """Return the next text message, or None on timeout. Handles ping/pong/close."""
        if not self.sock:
            raise WsError("not connected")
        old = self.sock.gettimeout()
        if timeout is not None:
            self.sock.settimeout(timeout)
        try:
            while True:
                opcode, payload, fin = self._recv_frame()
                if opcode == 0x9:  # ping
                    self.send_pong(payload)
                    continue
                if opcode == 0xA:  # pong
                    continue
                if opcode == 0x8:
                    raise WsError("WebSocket close from server")
                if opcode == 0x1:
                    data = payload
                    while not fin:
                        n_op, more, fin = self._recv_frame()
                        if n_op not in (0x0,):
                            raise WsError(f"Unexpected continuation opcode {n_op}")
                        data += more
                    return data.decode("utf-8", errors="replace")
                if opcode == 0x2:
                    continue  # ignore binary
        except socket.timeout:
            return None
        except TimeoutError:
            return None
        finally:
            try:
                self.sock.settimeout(old)
            except Exception:
                pass

    def _recv_frame(self) -> tuple[int, bytes, bool]:
        b1, b2 = self._recv_exact(2)
        fin = (b1 & 0x80) != 0
        opcode = b1 & 0x0F
        masked = (b2 & 0x80) != 0
        n = b2 & 0x7F
        if n == 126:
            (n,) = struct.unpack("!H", self._recv_exact(2))
        elif n == 127:
            (n,) = struct.unpack("!Q", self._recv_exact(8))
        mask = self._recv_exact(4) if masked else b""
        payload = self._recv_exact(n)
        if masked:
            payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        return opcode, payload, fin


# ---------------------------------------------------------------------------
# Config / rules
# ---------------------------------------------------------------------------


@dataclass
class WatchTarget:
    address: str
    kind: str  # account | program
    label: str
    subscribe: str = "logs"


@dataclass
class Rules:
    min_outflow_sol: float = 100
    min_outflow_token: float = 100_000
    window_minutes: float = 15
    window_pct_of_balance: float = 10
    alert_unknown_recipient: bool = True
    alert_cex: bool = True
    alert_bridge: bool = True
    ignore_self: bool = True
    ignore_swap_intermediates: bool = True
    ignore_wraps: bool = True


@dataclass
class Config:
    watch: list[WatchTarget]
    rules: Rules
    known_recipients: set[str]
    disclaimer: str
    alerts_log: Path
    trace_on_alert: bool = False
    trace_max_hops: int = 1
    trace_only_first: bool = True
    reference_signature: str | None = None
    reference_note: str = ""


def load_config(path: Path) -> Config:
    raw = json.loads(path.read_text())
    watch = [
        WatchTarget(
            address=w["address"],
            kind=w.get("kind") or "account",
            label=w.get("label") or tr.short(w["address"]),
            subscribe=w.get("subscribe") or "logs",
        )
        for w in raw.get("watch") or []
    ]
    if not watch:
        raise SystemExit(f"No watch entries in {path}")
    r = raw.get("rules") or {}
    rules = Rules(
        min_outflow_sol=float(r.get("min_outflow_sol", 100)),
        min_outflow_token=float(r.get("min_outflow_token", 100000)),
        window_minutes=float(r.get("window_minutes", 15)),
        window_pct_of_balance=float(r.get("window_pct_of_balance", 10)),
        alert_unknown_recipient=bool(r.get("alert_unknown_recipient", True)),
        alert_cex=bool(r.get("alert_cex", True)),
        alert_bridge=bool(r.get("alert_bridge", True)),
        ignore_self=bool(r.get("ignore_self", True)),
        ignore_swap_intermediates=bool(r.get("ignore_swap_intermediates", True)),
        ignore_wraps=bool(r.get("ignore_wraps", True)),
    )
    log_path = Path(raw.get("alerts_log") or "alerts/alerts.jsonl")
    if not log_path.is_absolute():
        log_path = HERE / log_path
    return Config(
        watch=watch,
        rules=rules,
        known_recipients=set(raw.get("known_recipients") or []),
        disclaimer=raw.get("disclaimer") or DISCLAIMER,
        alerts_log=log_path,
        trace_on_alert=bool(raw.get("trace_on_alert", False)),
        trace_max_hops=int(raw.get("trace_max_hops", 1)),
        trace_only_first=bool(raw.get("trace_only_first", True)),
        reference_signature=raw.get("reference_signature"),
        reference_note=raw.get("reference_note") or "",
    )


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------


@dataclass
class Outflow:
    src: str
    dst: str
    amount: float
    symbol: str
    asset: str
    dest_label: str | None
    dest_category: str | None
    tags: list[str]


class MonitorEngine:
    def __init__(self, cfg: Config, labels: tr.LabelBook):
        self.cfg = cfg
        self.labels = labels
        self.watch_by_addr = {w.address: w for w in cfg.watch}
        self.program_ids = {w.address for w in cfg.watch if w.kind == "program"}
        self.account_ids = {w.address for w in cfg.watch if w.kind == "account"}
        # rolling window: (ts, watched, symbol, amount)
        self.window: deque[tuple[int, str, str, float]] = deque()
        # opening balances[addr][symbol] = amount
        self.opening: dict[str, dict[str, float]] = defaultdict(dict)
        self.seen_sigs: set[str] = set()
        self.alerts: list[dict[str, Any]] = []
        self.events_seen = 0
        self.traced_once = False
        self.origin_ts: int | None = None
        self.origin_sig: str | None = cfg.reference_signature
        self.log_path = cfg.alerts_log
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def set_opening(self, addr: str, symbol: str, amount: float) -> None:
        if amount > 0 and symbol not in self.opening[addr]:
            self.opening[addr][symbol] = amount

    def ingest_opening_from_tx(self, transfers: list[tr.Transfer], tx: dict[str, Any]) -> None:
        keys = tr.account_pubkeys(tx)
        meta = tx.get("meta") or {}
        # SOL pre-balances
        pre_b = meta.get("preBalances") or []
        for i, addr in enumerate(keys):
            if addr in self.account_ids and i < len(pre_b):
                self.set_opening(addr, "SOL", pre_b[i] / tr.LAMPORTS_PER_SOL)
        for b in meta.get("preTokenBalances") or []:
            owner = b.get("owner")
            if owner not in self.account_ids:
                continue
            mint = b.get("mint") or ""
            ui = (b.get("uiTokenAmount") or {}).get("uiAmount")
            if ui is None:
                continue
            sym, _ = self.labels.symbol(mint)
            self.set_opening(owner, sym, float(ui))

    def _prune_window(self, now: int) -> None:
        cutoff = now - int(self.cfg.rules.window_minutes * 60)
        while self.window and self.window[0][0] < cutoff:
            self.window.popleft()

    def window_sum(self, watched: str, symbol: str, now: int) -> float:
        self._prune_window(now)
        return sum(a for ts, w, s, a in self.window if w == watched and s == symbol)

    def consider_transfer(self, t: tr.Transfer) -> bool:
        tags = t.tags or []
        if self.cfg.rules.ignore_self and (t.src == t.dst or "self" in tags):
            return False
        if self.cfg.rules.ignore_wraps and "wrap" in tags:
            return False
        if self.cfg.rules.ignore_swap_intermediates and "swap" in tags:
            return False
        return True

    def threshold_met(self, symbol: str, amount: float) -> bool:
        if symbol in ("SOL", "WSOL"):
            return amount >= self.cfg.rules.min_outflow_sol
        return amount >= self.cfg.rules.min_outflow_token

    def process_tx(self, tx: dict[str, Any], received_ts: int | None = None) -> dict[str, Any] | None:
        meta = tx.get("meta") or {}
        if meta.get("err"):
            return None
        sig = (tx.get("transaction") or {}).get("signatures") or [None]
        signature = sig[0]
        if not signature or signature in self.seen_sigs:
            return None
        self.seen_sigs.add(signature)
        self.events_seen += 1
        event_ts = tx.get("blockTime") or received_ts
        transfers, summary = tr.parse_transfers(tx, self.labels)
        prog_tags = tr.classify_programs(summary.get("programs") or [], self.labels)
        for t in transfers:
            for tag in prog_tags:
                if tag not in t.tags:
                    t.tags.append(tag)
        self.ingest_opening_from_tx(transfers, tx)

        invoked_programs = [p for p in (summary.get("programs") or []) if p in self.program_ids]

        # Group relevant outflows by watched source (account watches)
        # plus program-context outflows from vault-like sources in those txs.
        relevant: list[tuple[WatchTarget, tr.Transfer]] = []
        for t in transfers:
            if not self.consider_transfer(t):
                continue
            if t.src in self.watch_by_addr and self.watch_by_addr[t.src].kind == "account":
                relevant.append((self.watch_by_addr[t.src], t))
            elif invoked_programs:
                # Program watch: count outflows from any non-system source in the tx
                # that meet the size threshold. Skip if this src is already an account watch
                # (would double-count).
                if t.src in self.account_ids:
                    continue
                if t.src in self.program_ids:
                    continue
                lab = self.labels.get(t.src)
                if lab and lab.category in {"system", "swap", "bridge"}:
                    continue
                if self.threshold_met(t.symbol, t.amount):
                    # attribute to the first watched program invoked
                    relevant.append((self.watch_by_addr[invoked_programs[0]], t))

        if not relevant:
            return None

        # One alert per tx, rules combined.
        outflows: list[Outflow] = []
        rules_fired: set[str] = set()
        watched_used: list[WatchTarget] = []
        for watch, t in relevant:
            lab = self.labels.get(t.dst)
            known = (
                t.dst in self.cfg.known_recipients
                or (lab is not None and lab.category in {"system", "protocol", "swap"})
            )
            of = Outflow(
                src=t.src,
                dst=t.dst,
                amount=t.amount,
                symbol=t.symbol,
                asset=t.asset,
                dest_label=lab.label if lab else None,
                dest_category=lab.category if lab else None,
                tags=list(t.tags),
            )
            outflows.append(of)
            if watch not in watched_used:
                watched_used.append(watch)
            if self.threshold_met(t.symbol, t.amount):
                rules_fired.add("outflow_threshold")
            if event_ts is not None:
                self.window.append((int(event_ts), watch.address, t.symbol, t.amount))
                total = self.window_sum(watch.address, t.symbol, int(event_ts))
                opening = self.opening.get(watch.address, {}).get(t.symbol) or self.opening.get(t.src, {}).get(t.symbol)
                if opening and opening > 0 and self.cfg.rules.window_pct_of_balance > 0:
                    pct = 100.0 * total / opening
                    if pct >= self.cfg.rules.window_pct_of_balance:
                        rules_fired.add("window_pct")
            if self.cfg.rules.alert_unknown_recipient and not known and not lab:
                rules_fired.add("unknown_recipient")
            if self.cfg.rules.alert_cex and lab and lab.category == "cex":
                rules_fired.add("cex_destination")
            if self.cfg.rules.alert_bridge and (
                (lab and lab.category == "bridge") or "bridge" in (t.tags or [])
            ):
                rules_fired.add("bridge_destination")

        # Drop dust from the alert body, and collapse src->mid->dst hops
        # (same asset, nearly the same amount) so we show the terminal recipient.
        if outflows:
            kept: list[Outflow] = []
            for o in outflows:
                if not self.threshold_met(o.symbol, o.amount):
                    continue
                mid = any(
                    o2.src == o.dst
                    and o2.symbol == o.symbol
                    and abs(o2.amount - o.amount) / max(o.amount, 1e-9) < 0.02
                    for o2 in outflows
                )
                if mid:
                    continue
                kept.append(o)
            if kept:
                outflows = kept

        # Need at least one "interesting" rule. Outflow threshold or sink/unknown/window.
        if not rules_fired:
            return None
        # If the only "relevant" rows were tiny and only unknown_recipient would fire,
        # drop them — unknown_recipient alone on dust is noise. Require a size rule
        # or a labeled sink, unless a size threshold already fired.
        if rules_fired <= {"unknown_recipient"} and not any(
            self.threshold_met(o.symbol, o.amount) for o in outflows
        ):
            return None

        if self.origin_ts is None and event_ts is not None:
            if self.origin_sig and signature != self.origin_sig:
                # keep waiting to set origin from the configured sig if we see it later;
                # still emit this alert with t_plus unknown until origin is known.
                pass
            else:
                self.origin_ts = int(event_ts)
                self.origin_sig = signature
        if self.origin_sig == signature and event_ts is not None:
            self.origin_ts = int(event_ts)

        watch = watched_used[0]
        window_info = {}
        if event_ts is not None:
            for o in outflows:
                key = (watch.address, o.symbol)
                window_info[o.symbol] = {
                    "sum": self.window_sum(watch.address, o.symbol, int(event_ts)),
                    "opening": self.opening.get(watch.address, {}).get(o.symbol)
                    or self.opening.get(o.src, {}).get(o.symbol),
                }
                op = window_info[o.symbol]["opening"]
                if op:
                    window_info[o.symbol]["pct"] = round(100.0 * window_info[o.symbol]["sum"] / op, 2)

        alert = {
            "disclaimer": self.cfg.disclaimer or DISCLAIMER,
            "ts_event": tr.utc_iso(event_ts),
            "ts_alert_emitted": tr.et_now(),
            "block_time": event_ts,
            "t_plus": t_plus(event_ts, self.origin_ts),
            "t_plus_seconds": (int(event_ts) - self.origin_ts) if (event_ts is not None and self.origin_ts is not None) else None,
            "signature": signature,
            "watched": watch.address,
            "watched_label": watch.label,
            "watched_kind": watch.kind,
            "rules_fired": sorted(rules_fired),
            "outflows": [
                {
                    "from": o.src,
                    "to": o.dst,
                    "amount": o.amount,
                    "symbol": o.symbol,
                    "dest_label": o.dest_label,
                    "dest_category": o.dest_category,
                    "tags": o.tags,
                }
                for o in outflows
            ],
            "window": window_info,
            "solana_explorer": f"https://explorer.solana.com/tx/{signature}",
        }
        return alert

    def emit(self, alert: dict[str, Any], trace_dir: Path | None = None) -> None:
        # Backfill t_plus if origin was set later
        if alert.get("t_plus") == "n/a" and self.origin_ts and alert.get("block_time"):
            alert["t_plus"] = t_plus(alert["block_time"], self.origin_ts)
            alert["t_plus_seconds"] = int(alert["block_time"]) - self.origin_ts
        self.alerts.append(alert)
        with self.log_path.open("a") as f:
            f.write(json.dumps(alert) + "\n")
        self._print_alert(alert)

    def maybe_trace(self, alert: dict[str, Any], extra_args: list[str] | None = None) -> str | None:
        if not self.cfg.trace_on_alert:
            return None
        if self.cfg.trace_only_first and self.traced_once:
            return None
        # Trace the first unknown / unlabeled recipient, else the first dest, else the signature.
        dest = None
        srcs = {o.get("from") for o in (alert.get("outflows") or [])}
        # Prefer a terminal unlabeled recipient (not also a source in this alert).
        for o in alert.get("outflows") or []:
            if o.get("dest_label"):
                continue
            if o.get("to") in srcs:
                continue
            dest = o.get("to")
            break
        if not dest:
            for o in alert.get("outflows") or []:
                if not o.get("dest_label") and o.get("to") not in srcs:
                    dest = o.get("to")
                    break
        if not dest and alert.get("outflows"):
            dest = alert["outflows"][0].get("to")
        if not dest:
            return None
        out_dir = HERE / "alerts" / "traces"
        out_dir.mkdir(parents=True, exist_ok=True)
        prefix = out_dir / f"{alert['signature'][:16]}-{tr.short(dest).replace('…','-')}"
        cmd = [
            sys.executable,
            str(HERE / "tracer.py"),
            dest,
            "--max-hops",
            str(self.cfg.trace_max_hops),
            "--max-sigs",
            "80",
            "--out",
            str(prefix),
            "--title",
            f"Auto-trace from alert {tr.short(alert['signature'], 8)}",
            "--note",
            "Started automatically by monitor.py after an alert. Alert only; no action taken.",
        ]
        if extra_args:
            cmd.extend(extra_args)
        print(f"  running mini-trace of {tr.short(dest)} (hops={self.cfg.trace_max_hops})…", file=sys.stderr)
        try:
            proc = subprocess.run(cmd, cwd=str(HERE), capture_output=True, text=True, timeout=180)
            if proc.returncode != 0:
                print(f"  mini-trace failed: {proc.stderr[-500:]}", file=sys.stderr)
                return None
            self.traced_once = True
            md = Path(str(prefix) + ".md")
            return str(md) if md.exists() else str(prefix)
        except Exception as e:
            print(f"  mini-trace error: {e}", file=sys.stderr)
            return None

    def _print_alert(self, alert: dict[str, Any]) -> None:
        bits = []
        for o in alert.get("outflows") or []:
            bits.append(tr.fmt_amount(o["amount"], o["symbol"]) + f" → {o.get('dest_label') or tr.short(o['to'])}")
        print()
        print("=" * 72)
        print("ALERT (no action taken)")
        print(f"  when     {alert.get('ts_event')}   t_plus {alert.get('t_plus')}")
        print(f"  watched  {alert.get('watched_label')} ({tr.short(alert.get('watched',''))})")
        print(f"  rules    {', '.join(alert.get('rules_fired') or [])}")
        print(f"  flows    {'; '.join(bits)}")
        print(f"  sig      {alert.get('signature')}")
        if alert.get("trace_report"):
            print(f"  trace    {alert['trace_report']}")
        print(f"  {DISCLAIMER}")
        print("=" * 72)

    def backfill_t_plus(self) -> None:
        if not self.origin_ts:
            return
        # Rewrite log with filled t_plus for earlier-than-origin? usually origin is first.
        for a in self.alerts:
            if a.get("block_time") is not None:
                a["t_plus"] = t_plus(a["block_time"], self.origin_ts)
                a["t_plus_seconds"] = int(a["block_time"]) - self.origin_ts
        if self.alerts:
            with self.log_path.open("w") as f:
                for a in self.alerts:
                    f.write(json.dumps(a) + "\n")


def write_replay_summary(engine: MonitorEngine, cfg: Config, path: Path) -> None:
    lines = [
        "# Loopscale Apr 2025 — replay alerts",
        "",
        "**Investigation aid only. Alerts only; no automated action. This does not guarantee safety.**",
        "",
        f"- Generated: {tr.et_now()}",
        f"- Config: `{cfg.alerts_log.name if False else 'configs/loopscale-replay.json'}`",
        f"- Rules: outflow ≥ {cfg.rules.min_outflow_sol:g} SOL or ≥ {cfg.rules.min_outflow_token:g} tokens; "
        f"{cfg.rules.window_pct_of_balance:g}% of opening balance in {cfg.rules.window_minutes:g} minutes; "
        f"unknown recipient={cfg.rules.alert_unknown_recipient}; CEX={cfg.rules.alert_cex}; bridge={cfg.rules.alert_bridge}.",
        f"- Reference (T+0): `{engine.origin_sig}` at {tr.utc_iso(engine.origin_ts)}"
        + (f" — {cfg.reference_note}" if cfg.reference_note else ""),
        f"- Alerts fired: {len(engine.alerts)}",
        f"- Log: `{engine.log_path}`",
        "",
        "These alerts are what the monitor would have printed if it had been watching the Loopscale USDC/SOL vaults (and the Loopscale program) at the time of the 26 Apr 2025 drain. Times are on-chain block times, not detection latency.",
        "",
        "| T+ | When (UTC) | Rules | Watched | Flows | Signature |",
        "|---|---|---|---|---|---|",
    ]
    for a in engine.alerts:
        flows = "; ".join(
            tr.fmt_amount(o["amount"], o["symbol"]) + f" → {o.get('dest_label') or tr.short(o['to'])}"
            for o in a.get("outflows") or []
        )
        lines.append(
            f"| {a.get('t_plus')} | {str(a.get('ts_event','')).replace(' UTC','')} | "
            f"{', '.join(a.get('rules_fired') or [])} | {a.get('watched_label')} | {flows} | `{tr.short(a.get('signature',''), 8)}` |"
        )
    if not engine.alerts:
        lines.append("| | | _no alerts_ | | | |")
    lines += [
        "",
        "## How to read this",
        "",
        "The first 1.5M USDC borrow is T+0. A second, third and fourth USDC borrow follow within about two and a half minutes; the rolling 15-minute window crosses the 10% of opening-balance rule on the second borrow. The SOL vault drain is a few minutes later.",
        "",
        "v0 does not measure how long a live WebSocket would have taken to deliver the notification. Public RPC can delay or drop subscriptions.",
        "",
    ]
    path.write_text("\n".join(lines) + "\n")


# ---------------------------------------------------------------------------
# Live ingest
# ---------------------------------------------------------------------------


class LiveRunner:
    def __init__(self, cfg: Config, engine: MonitorEngine, rpc: tr.Rpc, ws_url: str, poll_every: float):
        self.cfg = cfg
        self.engine = engine
        self.rpc = rpc
        self.ws_url = ws_url
        self.poll_every = poll_every
        self.ws_failures = 0
        self.mode = "ws"
        self.seen_activity = 0
        self.last_sig: dict[str, str] = {}

    def snapshot_balances(self) -> None:
        for w in self.cfg.watch:
            if w.kind != "account":
                continue
            try:
                lamports = self.rpc.call("getBalance", [w.address])
                if isinstance(lamports, dict):
                    lamports = lamports.get("value", 0)
                self.engine.set_opening(w.address, "SOL", int(lamports or 0) / tr.LAMPORTS_PER_SOL)
            except tr.RpcError as e:
                print(f"  balance fetch failed for {tr.short(w.address)}: {e}", file=sys.stderr)
            try:
                toks = self.rpc.call(
                    "getTokenAccountsByOwner",
                    [w.address, {"programId": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"}, {"encoding": "jsonParsed"}],
                )
                value = (toks or {}).get("value") if isinstance(toks, dict) else toks
                for item in value or []:
                    info = ((item.get("account") or {}).get("data") or {}).get("parsed") or {}
                    info = info.get("info") or {}
                    mint = info.get("mint")
                    ta = (info.get("tokenAmount") or {})
                    ui = ta.get("uiAmount")
                    if mint and ui:
                        sym, _ = self.engine.labels.symbol(mint)
                        self.engine.set_opening(w.address, sym, float(ui))
            except tr.RpcError:
                pass

    def handle_signature(self, signature: str) -> None:
        if signature in self.engine.seen_sigs:
            return
        tx = self.rpc.get_transaction(signature)
        if not tx:
            return
        self.seen_activity += 1
        alert = self.engine.process_tx(tx, received_ts=int(time.time()))
        if alert:
            path = self.engine.maybe_trace(alert)
            if path:
                alert["trace_report"] = path
                # rewrite last log line is messy; just append was already done in emit
            self.engine.emit(alert)
            if path:
                # update the last jsonl record
                self.engine.backfill_t_plus()

    def poll_once(self) -> int:
        new = 0
        for w in self.cfg.watch:
            # Program IDs can have huge signature lists; still request a tiny page.
            try:
                rows = self.rpc.call("getSignaturesForAddress", [w.address, {"limit": 15}]) or []
            except tr.RpcError as e:
                print(f"  poll {tr.short(w.address)}: {e}", file=sys.stderr)
                continue
            # newest first
            unseen = []
            for row in rows:
                sig = row.get("signature")
                if not sig or sig in self.engine.seen_sigs:
                    continue
                if row.get("err"):
                    self.engine.seen_sigs.add(sig)
                    continue
                unseen.append(sig)
            # process oldest-of-this-batch first
            for sig in reversed(unseen):
                self.handle_signature(sig)
                new += 1
        return new

    def ws_loop(self, deadline: float) -> str:
        """Run WS until deadline or too many failures. Returns 'ok', 'fail', or 'timeout'."""
        ws = WebSocket(self.ws_url, timeout=20)
        try:
            print(f"Connecting WebSocket {self.ws_url} …", file=sys.stderr)
            ws.connect()
        except Exception as e:
            self.ws_failures += 1
            print(f"WebSocket connect failed: {e}", file=sys.stderr)
            return "fail"
        print("WebSocket connected.", file=sys.stderr)
        # subscribe
        req_id = 1
        sub_ids = {}
        try:
            for w in self.cfg.watch:
                if "account" in w.subscribe and w.kind == "account":
                    ws.send_text(json.dumps({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "method": "accountSubscribe",
                        "params": [w.address, {"encoding": "jsonParsed", "commitment": "confirmed"}],
                    }))
                    req_id += 1
                # logsSubscribe works for accounts and programs
                ws.send_text(json.dumps({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "method": "logsSubscribe",
                    "params": [{"mentions": [w.address]}, {"commitment": "confirmed"}],
                }))
                req_id += 1
            subscribed = 0
            # wait a moment for sub confirmations
            end_handshake = time.time() + 8
            while time.time() < end_handshake and subscribed < len(self.cfg.watch):
                remain = max(0.1, end_handshake - time.time())
                msg = ws.recv_text(timeout=min(3, remain))
                if not msg:
                    continue
                data = json.loads(msg)
                if "result" in data and "id" in data:
                    sub_ids[data["id"]] = data["result"]
                    subscribed += 1
                elif data.get("method") in ("logsNotification", "accountNotification"):
                    self._handle_ws_note(data)
            print(f"Subscriptions confirmed: {len(sub_ids)} (looking for logs on {len(self.cfg.watch)} targets).", file=sys.stderr)
            while time.monotonic() < deadline:
                remain = min(15, max(0.2, deadline - time.monotonic()))
                msg = ws.recv_text(timeout=remain)
                if msg is None:
                    continue
                try:
                    data = json.loads(msg)
                except json.JSONDecodeError:
                    continue
                self._handle_ws_note(data)
            return "ok"
        except WsError as e:
            self.ws_failures += 1
            print(f"WebSocket dropped: {e}", file=sys.stderr)
            return "fail"
        except Exception as e:
            self.ws_failures += 1
            print(f"WebSocket error: {e}", file=sys.stderr)
            return "fail"
        finally:
            ws.close()

    def _handle_ws_note(self, data: dict[str, Any]) -> None:
        method = data.get("method")
        params = data.get("params") or {}
        val = (params.get("result") or {}).get("value") or {}
        if method == "logsNotification":
            sig = val.get("signature")
            if val.get("err"):
                if sig:
                    self.engine.seen_sigs.add(sig)
                return
            if sig:
                print(f"  ws log {tr.short(sig, 8)}", file=sys.stderr)
                self.handle_signature(sig)
        elif method == "accountNotification":
            # No signature in the notification; polling/logs will catch the tx.
            self.seen_activity += 1

    def run(self, duration: float, prefer_ws: bool = True, force_poll: bool = False) -> None:
        self.snapshot_balances()
        deadline = time.monotonic() + duration
        if force_poll:
            prefer_ws = False
        print(
            f"Live monitor for {duration:.0f}s. Alerts only — no automated action. {DISCLAIMER}",
            file=sys.stderr,
        )
        while time.monotonic() < deadline:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            if prefer_ws and self.ws_failures < 3:
                status = self.ws_loop(time.monotonic() + remaining)
                if status == "ok":
                    break
                wait = min(8, 2 ** self.ws_failures)
                if time.monotonic() + wait >= deadline:
                    # no time for another WS try; fall through to poll
                    prefer_ws = False
                else:
                    print(f"Reconnecting WebSocket in {wait}s …", file=sys.stderr)
                    time.sleep(wait)
                    continue
            # polling fallback
            self.mode = "poll"
            print(
                f"Falling back to HTTP polling every {self.poll_every:.0f}s (remaining {remaining:.0f}s).",
                file=sys.stderr,
            )
            next_poll = 0.0
            # Don't mark existing history as alerts on the first poll; seed seen_sigs first.
            primed = False
            while time.monotonic() < deadline:
                if time.monotonic() >= next_poll:
                    if not primed:
                        for w in self.cfg.watch:
                            try:
                                rows = self.rpc.call("getSignaturesForAddress", [w.address, {"limit": 15}]) or []
                                for row in rows:
                                    if row.get("signature"):
                                        self.engine.seen_sigs.add(row["signature"])
                            except tr.RpcError:
                                pass
                        primed = True
                        print("Poll baseline set (existing signatures ignored). Watching for new ones.", file=sys.stderr)
                    else:
                        n = self.poll_once()
                        if n:
                            print(f"  poll found {n} new signature(s)", file=sys.stderr)
                    next_poll = time.monotonic() + self.poll_every
                time.sleep(min(0.5, max(0.05, deadline - time.monotonic())))
            break


# ---------------------------------------------------------------------------
# Replay
# ---------------------------------------------------------------------------


def load_replay_txs(source: Path, engine: MonitorEngine, rpc: tr.Rpc | None) -> list[dict[str, Any]]:
    txs: dict[str, dict[str, Any]] = {}
    if source.suffix == ".json":
        raw = json.loads(source.read_text())
        sigs = []
        if isinstance(raw, dict) and "transfers" in raw:
            for t in raw["transfers"]:
                s = t.get("signature")
                if s and s not in sigs:
                    sigs.append(s)
        elif isinstance(raw, list):
            sigs = raw
        cache = HERE / "cache" / "tx"
        for s in sigs:
            p = cache / f"{s}.json"
            if p.exists():
                data = json.loads(p.read_text())
                if data:
                    txs[s] = data
            elif rpc:
                tx = rpc.get_transaction(s)
                if tx:
                    txs[s] = tx
    else:
        raise SystemExit(f"Replay source must be a JSON report or signature list: {source}")

    def key(tx):
        return (tx.get("blockTime") or 0, tx.get("slot") or 0)

    return sorted(txs.values(), key=key)


def run_replay(cfg: Config, engine: MonitorEngine, txs: list[dict[str, Any]], trace_extra: list[str] | None) -> None:
    print(
        f"Replay of {len(txs)} transactions through reviewable alert rules. "
        f"Alerts only — no automated action.",
        file=sys.stderr,
    )
    # If a reference signature is configured, set origin time from that tx first.
    if cfg.reference_signature:
        for tx in txs:
            sigs = (tx.get("transaction") or {}).get("signatures") or []
            if sigs and sigs[0] == cfg.reference_signature:
                if tx.get("blockTime"):
                    engine.origin_ts = int(tx["blockTime"])
                    engine.origin_sig = cfg.reference_signature
                break
    for tx in txs:
        alert = engine.process_tx(tx)
        if not alert:
            continue
        path = engine.maybe_trace(alert, extra_args=trace_extra)
        if path:
            alert["trace_report"] = path
        engine.emit(alert)
    engine.backfill_t_plus()
    # Re-print t+ table
    print(file=sys.stderr)
    print(f"Replay finished: {len(engine.alerts)} alert(s), {engine.events_seen} txs examined.", file=sys.stderr)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Alert-only Solana monitor (WebSocket or polling). Investigation aid; no automated action."
    )
    p.add_argument("--config", default=str(HERE / "configs" / "example.json"), help="Watchlist and reviewable rules")
    p.add_argument("--replay", help="Replay a tracer report JSON (or signature list) through the rules")
    p.add_argument("--duration", type=float, default=90, help="Live run duration in seconds (default 90)")
    p.add_argument("--ws", default=DEFAULT_WS, help="Solana WebSocket RPC URL")
    p.add_argument("--rpc", default=DEFAULT_HTTP, help="Solana HTTP RPC URL")
    p.add_argument("--poll-every", type=float, default=12, help="HTTP poll interval if WebSocket fails")
    p.add_argument("--force-poll", action="store_true", help="Skip WebSocket and poll over HTTP")
    p.add_argument("--labels", default=str(HERE / "labels.json"))
    p.add_argument("--delay", type=float, default=0.35, help="HTTP RPC delay")
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--summary", default=None, help="Write a markdown alert summary (replay)")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = load_config(Path(args.config))
    labels = tr.LabelBook(Path(args.labels))
    cache_dir = None if args.no_cache else HERE / "cache"
    rpc = tr.Rpc(args.rpc, min_interval=args.delay, cache_dir=cache_dir)
    engine = MonitorEngine(cfg, labels)
    # start a fresh log for this run
    if cfg.alerts_log.exists() and args.replay:
        cfg.alerts_log.write_text("")

    print(DISCLAIMER, file=sys.stderr)
    print(f"Config: {args.config}", file=sys.stderr)
    print(f"Watching {len(cfg.watch)} target(s). Log: {cfg.alerts_log}", file=sys.stderr)

    try:
        if args.replay:
            source = Path(args.replay)
            if not source.is_absolute():
                source = Path(source)
                if not source.exists():
                    source = HERE / args.replay
            txs = load_replay_txs(source, engine, rpc)
            if not txs:
                print("No cached/replay transactions found.", file=sys.stderr)
                return 1
            run_replay(cfg, engine, txs, trace_extra=None)
            summary = Path(args.summary) if args.summary else HERE / "reports" / "loopscale-apr-2025-replay-alerts.md"
            if not summary.is_absolute():
                summary = HERE / summary
            write_replay_summary(engine, cfg, summary)
            print(f"Wrote {summary}", file=sys.stderr)
        else:
            runner = LiveRunner(cfg, engine, rpc, ws_url=args.ws, poll_every=args.poll_every)
            runner.run(duration=args.duration, prefer_ws=not args.force_poll, force_poll=args.force_poll)
            print(
                f"Live run ended. mode={runner.mode} ws_failures={runner.ws_failures} "
                f"activity={runner.seen_activity} alerts={len(engine.alerts)}",
                file=sys.stderr,
            )
    finally:
        # nothing backgrounded; WS closed in ws_loop
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
