"""0.53: micrófono para la búsqueda por voz de YouTube TV.

Steam deniega getUserMedia en sus vistas web (NotAllowedError aunque el permiso diga «granted»; ver FICHA_TECNICA). La página
sustituye getUserMedia por un flujo propio (page.js, `__ytmMicPush`) y avisa con `__ytmcmd__mic:on` / `mic:off`; aquí se graba
el micrófono con PipeWire (`parec`, 16 kHz mono s16le) y se le pasan trozos de 100 ms en base64 por CDP (sin esperar respuesta).
Solo graba mientras YouTube escucha, con un tope de MAX_S segundos. El audio no se guarda en ningún sitio.
Si el micrófono del sistema está silenciado, se activa solo mientras dura la escucha y después se deja como estaba.
"""
import base64
import shutil
import subprocess
import threading
import time

RATE = 16000
CHUNK = RATE * 2 // 10          # 100 ms de s16le mono
MAX_S = 20                      # tope de seguridad: YouTube suele cortar a los ~8 s de silencio

_state = {"proc": None, "thread": None, "until": 0.0, "unmuted": None}
_lock = threading.Lock()


def recorder_cmd():
    """Orden para grabar el micrófono por defecto en crudo; None si no hay herramienta."""
    if shutil.which("parec"):
        return ["parec", "--raw", "--format=s16le", "--rate=%d" % RATE, "--channels=1", "--latency-msec=60"]
    if shutil.which("pw-record"):
        return ["pw-record", "--format=s16", "--rate=%d" % RATE, "--channels=1", "-"]
    return None


def _pactl(*args):
    try:
        return subprocess.run(["pactl", *args], capture_output=True, text=True, timeout=3).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def parse_mute(text: str):
    """Puro (probado): «Mute: yes» → True, «Mute: no» → False, otra cosa → None."""
    t = (text or "").strip().lower()
    return True if t.endswith("yes") else False if t.endswith("no") else None


def _unmute_for_listening(log):
    src = _pactl("get-default-source")
    if src and parse_mute(_pactl("get-source-mute", src)):
        _pactl("set-source-mute", src, "0")
        _state["unmuted"] = src
        log("micrófono: estaba silenciado; activado mientras YouTube escucha")


def _restore_mute(log):
    src = _state.get("unmuted")
    if src:
        _state["unmuted"] = None
        _pactl("set-source-mute", src, "1")
        log("micrófono: vuelve a quedar silenciado")


def push_expr(chunk: bytes) -> str:
    """Puro (probado): expresión JS que entrega un trozo de audio a la página."""
    return "window.__ytmMicPush&&window.__ytmMicPush('%s')" % base64.b64encode(chunk).decode("ascii")


def _pump(conn, proc, log):
    n = 0
    try:
        while time.time() < _state["until"] and proc.poll() is None and conn and conn.alive:
            data = proc.stdout.read(CHUNK)
            if not data:
                break
            conn.send("Runtime.evaluate", {"expression": push_expr(data)})
            n += 1
    except Exception as e:  # noqa: BLE001
        log("micrófono: error", repr(e))
    finally:
        stop(log, quiet=True)
        log("micrófono: parado (%.1f s enviados)" % (n / 10.0))


def start(conn, log=print) -> str:
    with _lock:
        _state["until"] = time.time() + MAX_S
        if _state["proc"] and _state["proc"].poll() is None:
            return "ya grabando"
        cmd = recorder_cmd()
        if not cmd:
            log("micrófono: no hay parec ni pw-record")
            return "sin grabador"
        if shutil.which("pactl"):
            _unmute_for_listening(log)
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        _state["proc"] = proc
        t = threading.Thread(target=_pump, args=(conn, proc, log), daemon=True)
        _state["thread"] = t
        t.start()
    log("micrófono: grabando para la búsqueda por voz")
    return "grabando"


def stop(log=print, quiet=False) -> str:
    with _lock:
        p = _state["proc"]
        _state["proc"] = None
        _state["until"] = 0.0
    _restore_mute(log)
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            p.kill()
        return "parado"
    return "no grababa"
