"""Performance bench (same spirit as QAM Rail's bench): latency, open time, CPU per mode, QAM-mode detection.

`./launcher.sh bench [quick]` -> JSON on screen + diag/perf-ytmini.jsonl (one line per run).
Budgets (PRESUPUESTO) are what the bench grades against; adjust them with measurements from the device.
"""
import json
import os
import socket
import statistics
import time

from .config import PORT, ROOT

DIAG = os.path.join(ROOT, "diag")
LOG = os.path.join(DIAG, "perf-ytmini.jsonl")

# [H] Initial budgets, not yet measured on the Ally. ms for latency, % of one core for CPU.
PRESUPUESTO = {"ping_p95_ms": 15, "status_p95_ms": 250, "qam_p95_ms": 120, "open_ms": 6000, "cpu_idle_pct": 25, "cpu_playing_pct": 90}


def pct(vals, p):
    """Percentile by nearest rank (pure, no numpy)."""
    if not vals:
        return None
    v = sorted(vals)
    k = max(0, min(len(v) - 1, int(round(p / 100.0 * len(v) + 0.5)) - 1))
    return round(v[k], 2)


def resumen(vals):
    if not vals:
        return {"n": 0}
    return {"n": len(vals), "p50": pct(vals, 50), "p95": pct(vals, 95), "max": round(max(vals), 2), "media": round(statistics.fmean(vals), 2)}


def call(cmd, timeout=8.0):
    """One command to the daemon through the real socket; returns (reply, ms)."""
    t0 = time.perf_counter()
    s = socket.create_connection(("127.0.0.1", PORT), timeout=timeout)
    try:
        s.sendall((cmd + "\n").encode())
        buf = b""
        while not buf.endswith(b"\n"):
            d = s.recv(65536)
            if not d:
                break
            buf += d
    finally:
        s.close()
    return buf.decode(errors="replace").strip(), (time.perf_counter() - t0) * 1000.0


def medir(cmd, n):
    ms = []
    for _ in range(n):
        try:
            ms.append(call(cmd)[1])
        except OSError:
            break
        time.sleep(0.02)
    return ms


def calificar(res):
    """Compare the measurements with the budgets -> {name: 'ok'|'LENTO'|'sin dato'}."""
    def g(ok, val):
        return "sin dato" if val is None else ("ok" if ok(val) else "LENTO")
    return {
        "ping": g(lambda v: v <= PRESUPUESTO["ping_p95_ms"], res.get("ping", {}).get("p95")),
        "status": g(lambda v: v <= PRESUPUESTO["status_p95_ms"], res.get("status", {}).get("p95")),
        "qam": g(lambda v: v <= PRESUPUESTO["qam_p95_ms"], res.get("qam", {}).get("p95")),
        "cpu_idle": g(lambda v: v <= PRESUPUESTO["cpu_idle_pct"], res.get("cpu_total_pct")),
    }


def correr(quick=False):
    n = 10 if quick else 40
    res = {"t": int(time.time()), "version": None, "modo_qam": None}
    try:
        from . import __version__
        res["version"] = __version__
    except Exception:
        pass
    res["ping"] = resumen(medir("ping", n * 2))
    res["status"] = resumen(medir("status", max(5, n // 4)))
    res["qam"] = resumen(medir("qam", max(5, n // 4)))
    try:
        res["modo_qam"] = json.loads(call("qam")[0]).get("modo")
    except Exception:
        pass
    if not quick:
        try:
            p = json.loads(call("perf", timeout=15)[0])
            res["cpu"] = p.get("cpu_%_de_un_nucleo")
            res["cpu_total_pct"] = p.get("total_cpu_%")
            res["gpu_pct"] = p.get("gpu_%")
            res["bateria_w"] = p.get("bateria_W")
        except Exception:
            pass
        try:
            u = json.loads(call("ultimo")[0])
            if u.get("ms"):
                res["open_ms"] = u["ms"]
        except Exception:
            pass
    res["veredicto"] = calificar(res)
    res["presupuesto"] = PRESUPUESTO
    try:
        os.makedirs(DIAG, exist_ok=True)
        with open(LOG, "a") as f:
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return json.dumps(res, ensure_ascii=False, separators=(',', ':'))
