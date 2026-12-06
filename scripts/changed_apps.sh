#!/usr/bin/env bash
# Prints a JSON array of app folders changed between two commits, e.g. ["test_app"].
# Empty/zero BASE (first push or manual "all") -> every app folder.
set -euo pipefail
BASE="${1:-}"; HEAD="${2:-HEAD}"
if [[ -z "$BASE" || "$BASE" =~ ^0+$ ]] || ! git cat-file -e "$BASE" 2>/dev/null; then
  ls -d apps/*/ 2>/dev/null | xargs -r -n1 basename | jq -R . | jq -cs .
  exit 0
fi
git diff --name-only "$BASE" "$HEAD" \
  | awk -F/ '$1=="apps" && NF>2 {print $2}' | sort -u \
  | while read -r a; do [[ -d "apps/$a" ]] && echo "$a"; done \
  | jq -R . | jq -cs .
