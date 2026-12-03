import base64
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ytmini import micbridge  # noqa: E402


def test_parse_mute():
    assert micbridge.parse_mute("Mute: yes") is True
    assert micbridge.parse_mute("Mute: no") is False
    assert micbridge.parse_mute("") is None


def test_push_expr_base64():
    e = micbridge.push_expr(b"\x01\x02\x03")
    assert e.startswith("window.__ytmMicPush&&window.__ytmMicPush('")
    inner = e.split("'")[1]
    assert base64.b64decode(inner) == b"\x01\x02\x03"


def test_chunk_is_100ms():
    assert micbridge.CHUNK == micbridge.RATE * 2 // 10
