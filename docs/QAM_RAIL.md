# MiniTube + QAM Rail (dual mode)

MiniTube works with **both** panels. Detection is automatic, every 120 ms (`window.__bvmode`):

| Mode | How it is detected | Width used to shift the mini card |
|---|---|---|
| `rail` | `window.__qamRailModalEl` is connected (QAM Rail's own panel) | `innerWidth - panel.left` of the modal window |
| `classic` | Steam's own QAM window (nav tree `QuickAccess*`) is visible | right edge of the QAM column |
| `` (none) | neither | 0 (card at its corner) |

Rail wins when both exist. Interaction is the same in both: the mini is locked over a game unless the panel is open;
In rail mode, **double Left** (within 0.45 s, never while typing in a text box) from the panel's left-most column focuses the mini; in classic mode a single Left does (D-pad moves, A pauses, L1/R1 size, B back).
`[H]` "left-most column" in rail mode = focused element whose left edge is within 130 px of the panel's left edge. Not yet checked on device.

## Contract with QAM Rail
- Launch: the non-Steam shortcut (`launcher.sh toggle`). QAM Rail's `curate()` already pins shortcuts named *MiniTube*.
- Status for the launcher (optional): `echo ping | nc 127.0.0.1 8799` -> `pong`; `qam` -> JSON `{modo, ancho, rail, mando, juego, desplaz}`.
- No change is required in QAM Rail. MiniTube only *reads* `__qamRailModalEl`.

## Performance
`./launcher.sh bench` (or `bench quick`) -> JSON + one line in `diag/perf-ytmini.jsonl`:
latency p50/p95 of `ping`/`status`/`qam` through the real socket, CPU per process (`perf`), last open time (`ultimo.ms`),
and a verdict against `PRESUPUESTO` in `ytmini/bench.py` (initial budgets, to be adjusted with Ally measurements).
Tests: `python -m pytest tests` and `node tests/mini_rail.test.js`.
