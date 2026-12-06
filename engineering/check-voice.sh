#!/usr/bin/env bash
set -euo pipefail
out="${1:?supply a new evidence directory}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
root="$(cd "$(dirname "$0")/.." && pwd)"
test "$(esphome version)" = 'Version: 2026.11.2'
g++ -std=c++17 -Wall -Wextra -Werror "$root/engineering/tests/call_control.cpp" -o "$out/call-control"
"$out/call-control"
fixture="$(mktemp -d)"
trap 'rm -rf -- "$fixture"' EXIT
cp "$root/firmware/siedle-1n/"{doorman.yaml,call_control.h} "$fixture/"
cp -r "$root/firmware/siedle-1n/vendor" "$fixture/"
python3 - "$fixture/secrets.yaml" <<'PY'
import base64, secrets, sys
from pathlib import Path
p = Path(sys.argv[1])
p.touch(mode=0o600)
p.write_text('wifi_ssid: "isolated-build-fixture"\nwifi_password: "' + secrets.token_urlsafe(24)
             + '"\napi_encryption_key: "' + base64.b64encode(secrets.token_bytes(32)).decode()
             + '"\nvoip_target: "bench-phone"\n')
PY
build="$fixture/.esphome/build/doorman-siedle"
mkdir -p "$build"
cp "$root/firmware/siedle-1n/dependencies.lock" "$build/"
esphome compile "$fixture/doorman.yaml" > "$out/compiler.log" 2>&1 || { tail -n 40 "$out/compiler.log"; exit 1; }
cmp "$root/firmware/siedle-1n/dependencies.lock" "$build/dependencies.lock"
(cd "$build/build" && sha256sum firmware.factory.bin firmware.ota.bin) > "$out/firmware.sha256"
stat --format='%n %s bytes' "$build/build/firmware.ota.bin" | sed 's@.*/@@' > "$out/size.txt"
cat "$out/size.txt"
