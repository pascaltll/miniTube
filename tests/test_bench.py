import json, os, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ytmini import bench


def test_pct_nearest_rank():
    assert bench.pct([], 95) is None
    assert bench.pct([5], 50) == 5
    assert bench.pct([1, 2, 3, 4, 100], 95) == 100
    assert bench.pct(list(range(1, 101)), 50) == 50


def test_resumen_and_veredicto():
    r = bench.resumen([1, 2, 3])
    assert r["n"] == 3 and r["max"] == 3
    v = bench.calificar({"ping": {"p95": 99}, "status": {"p95": 10}, "cpu_total_pct": 5})
    assert v["ping"] == "LENTO" and v["status"] == "ok" and v["cpu_idle"] == "ok" and v["qam"] == "sin dato"


def test_call_against_real_socket(monkeypatch):
    class H(socketserver.StreamRequestHandler):
        def handle(self):
            c = self.rfile.readline().decode().strip()
            self.wfile.write((("pong" if c == "ping" else json.dumps({"modo": "rail"})) + "\n").encode())
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setattr(bench, "PORT", srv.server_address[1])
    out, ms = bench.call("ping")
    assert out == "pong" and ms < 1000
    assert len(bench.medir("ping", 5)) == 5
    assert json.loads(bench.call("qam")[0])["modo"] == "rail"
    srv.shutdown()


def test_correr_writes_log(monkeypatch, tmp_path):
    monkeypatch.setattr(bench, "DIAG", str(tmp_path)); monkeypatch.setattr(bench, "LOG", str(tmp_path / "p.jsonl"))
    monkeypatch.setattr(bench, "call", lambda c, timeout=8: ("{}", 1.0))
    out = json.loads(bench.correr(quick=True))
    assert out["ping"]["n"] == 20 and (tmp_path / "p.jsonl").read_text().count("\n") == 1
