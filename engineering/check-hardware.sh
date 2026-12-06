#!/usr/bin/env bash
set -euo pipefail
out="${1:?Usage: check-hardware.sh ABSOLUTE_REPORT_DIRECTORY}"
[[ "$out" = /* ]] || { echo "Use an absolute report path" >&2; exit 2; }
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$out"
config="${XDG_CONFIG_HOME:-$HOME/.config}/kicad/9.0"
mkdir -p "$config"
for lib in sym-lib-table fp-lib-table; do
  [[ -f "$config/$lib" ]] || cp "/usr/share/kicad/template/$lib" "$config/$lib"
done
kicad-cli version
rc=0
for board in core_board extension_audio; do
  mkdir -p "$out/$board"
  kicad-cli sch erc --format json --severity-error --severity-warning --exit-code-violations -o "$out/$board/erc.json" "$root/hardware/$board/doorman_$board.kicad_sch" || rc=1
  kicad-cli pcb drc --format json --schematic-parity --severity-error --severity-warning --exit-code-violations -o "$out/$board/drc.json" "$root/hardware/$board/doorman_$board.kicad_pcb" || rc=1
done
exit "$rc"
