#!/usr/bin/env bash
set -euo pipefail
umask 077
out="${1:?supply an evidence directory}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
root="$(cd "$(dirname "$0")/.." && pwd)"
test "$(esphome version)" = 'Version: 2026.11.2'
g++ -std=c++17 -Wall -Wextra -Werror "$root/engineering/tests/call_control.cpp" -o "$out/call-control"
"$out/call-control"
fixture="$(mktemp -d)"
trap 'rm -rf -- "$fixture"' EXIT
profile="$root/firmware/siedle-1n"
target="${2:-doorman.yaml}"
case "$target" in doorman.yaml|donor-bench.yaml) ;; *) exit 2 ;; esac
g++ -std=c++17 -Wall -Wextra -Werror "$root/engineering/tests/donor_ring.cpp" -o "$out/donor-ring"
"$out/donor-ring"
cp "$profile/"{doorman.yaml,donor-bench.yaml,donor_ring.h,call_control.h,provisioning.h,partitions.csv} "$fixture/"
cp -r "$profile/vendor" "$fixture/"
# ESPHome requires a build-time OTA Noise key. The device replaces it before
# enabling Wi-Fi. Unit Wi-Fi, target and actual Noise key come from door_cfg.
python3 - "$fixture/secrets.yaml" "$fixture/unit.yaml" <<'PY'
import base64, secrets, sys
from pathlib import Path
import yaml
def key():
    return base64.b64encode(secrets.token_bytes(32)).decode()
Path(sys.argv[1]).write_text(yaml.safe_dump({"api_encryption_key": key()}))
Path(sys.argv[2]).write_text(yaml.safe_dump({"wifi_ssid": "isolated-build-fixture",
    "wifi_password": secrets.token_urlsafe(24), "api_encryption_key": key(), "voip_target": "bench-phone"}))
PY
# Inspect the merged profile; ESPHome replaces mismatched mapping/list types.
esphome config "$fixture/$target" > "$fixture/expanded.yaml" 2> "$out/config.log"
python3 - "$fixture/expanded.yaml" "$target" <<'PYCONFIG'
from pathlib import Path
import sys
import yaml
config = yaml.load(Path(sys.argv[1]).read_text(), Loader=yaml.BaseLoader)
shutdown = [(action, args["id"]) for hook in config["esphome"]["on_shutdown"]
            for step in hook["then"] for action, args in step.items()]
assert ("script.execute", "disconnect_line") in shutdown
if sys.argv[2] == "donor-bench.yaml":
    assert ("switch.turn_off", "light_relay") in shutdown
PYCONFIG
build="$fixture/.esphome/build/doorman-siedle"
mkdir -p "$build"
cp "$profile/dependencies.lock" "$build/"
esphome compile "$fixture/$target" > "$out/compiler.log" 2>&1 || { tail -n 40 "$out/compiler.log"; exit 1; }
cmp "$profile/dependencies.lock" "$build/dependencies.lock"
mkdir -p "$out/firmware"
cp "$build/build/"{firmware.factory.bin,firmware.ota.bin} "$out/firmware/"
cp "$profile/"{provision.py,README.md} "$out/firmware/"
python3 "$root/engineering/tests/factory_input.py" "$out/firmware/firmware.factory.bin"
python3 "$profile/provision.py" "$out/firmware/firmware.factory.bin" "$fixture/unit.yaml" "$fixture/private.bin"
g++ -std=c++17 -Wall -Wextra -Werror "$root/engineering/tests/provisioning.cpp" -o "$fixture/check-record"
"$fixture/check-record" "$fixture/private.bin"
test "$(stat -c '%a' "$fixture/private.bin")" = 600
(cd "$out/firmware" && sha256sum firmware.factory.bin firmware.ota.bin) > "$out/firmware.sha256"
stat --format='%n %s bytes' "$out/firmware/firmware.ota.bin" | sed 's@.*/@@' > "$out/size.txt"
cat "$out/size.txt"
printf '%s\n' "$target" > "$out/profile.txt"
printf '%s\n' 'Controller and bench ring regressions passed.' 'Malformed factory images and route names rejected.' 'Per-unit settings accepted by compiled decoder; corruption rejected.' > "$out/tests.txt"
