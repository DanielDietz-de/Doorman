#!/usr/bin/env bash
set -euo pipefail
upstream="$(cd "${1:?supply pinned integration checkout}" && pwd)"
out="${2:?supply new evidence directory}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
for scenario in ha-softphone-answer ha-softphone-card-contract ha-softphone-remote-cancel; do
  PYTHON_BIN="${PYTHON_BIN:-/usr/bin/python3}" bash "$upstream/scripts/run_virtual_device_tests.sh" \
    --scenario "$scenario" --repeat 3 --seed 711 --trace-dir "$out/traces/$scenario"
done | tee "$out/model.log"
