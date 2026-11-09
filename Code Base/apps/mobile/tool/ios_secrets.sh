#!/usr/bin/env bash
# Writes ios/Flutter/Secrets.xcconfig from secrets.json, so the keys live in one file.
# Run before building for iOS: bash tool/ios_secrets.sh
set -euo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
import json
import pathlib

source = pathlib.Path("secrets.json")
secrets = json.loads(source.read_text()) if source.exists() else {}
client_id = secrets.get("GOOGLE_IOS_CLIENT_ID", "")
# 123-abc.apps.googleusercontent.com -> com.googleusercontent.apps.123-abc
reversed_id = ".".join(reversed(client_id.split("."))) if client_id else ""
lines = [
    f"GOOGLE_MAPS_API_KEY = {secrets.get('GOOGLE_MAPS_API_KEY', '')}",
    f"GOOGLE_IOS_CLIENT_ID = {client_id}",
    f"GOOGLE_REVERSED_CLIENT_ID = {reversed_id}",
]
pathlib.Path("ios/Flutter/Secrets.xcconfig").write_text("\n".join(lines) + "\n")
print("Wrote ios/Flutter/Secrets.xcconfig")
PY
