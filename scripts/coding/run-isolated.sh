#!/usr/bin/env bash
# No host evidence directory is mounted here. Only the supervisor publishes records.
set -u
output=$(mktemp -d) || exit 90
bash "$1" "$2" "$3" "$4" "$output" "$5" "$6"
status=$?
python3 -I -B /sandbox/run-output.py publish "$output" || exit 90
exit "$status"
