#!/usr/bin/env bash
# The unit tests, then examples/demo.xl: a pipe gets no escape sequences, and FORCE_COLOR switches them back on.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

xl test
xl build examples/demo.xl -o "$work/demo.exe"
plain=$("$work/demo.exe"); forced=$(FORCE_COLOR=1 "$work/demo.exe")
if [[ "$plain" != *$'\x1b'* && "$plain" == *"24-bit orange"* && "$forced" == *$'\x1b[38;2;255;136;0m'* ]]; then
  echo "ok   [demo]"
else
  echo "FAIL [demo] plain: $plain / forced: $forced"
  exit 1
fi
