"""Regression checks against an actual compiled generic ESP32-S3 factory image."""
from pathlib import Path
import base64
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "firmware/siedle-1n"))
from provision import encode_settings, inspect_factory


def must_reject(operation, value):
    try:
        operation(value)
    except ValueError:
        return
    raise AssertionError("invalid input accepted")


image = Path(sys.argv[1]).read_bytes()
inspect_factory(image)
must_reject(inspect_factory, image[:0x20000])
for pos in (12, 0x8004, 0x1000c, 0x20000):
    changed = bytearray(image)
    changed[pos] ^= 1
    must_reject(inspect_factory, bytes(changed))
settings = {"wifi_ssid": "test", "wifi_password": "fixtureonly",
            "api_encryption_key": base64.b64encode(bytes(range(32))).decode()}
encode_settings({**settings, "voip_target": "é" * 32})
for route in ("x" * 65, "é" * 33, "", "   ", " x", "x ", "a;b", "a,b", "a|b", "a\nb", "a\rb", "a\tb", "a\x01b", "a\x7f" + "b"):
    must_reject(encode_settings, {**settings, "voip_target": route})
