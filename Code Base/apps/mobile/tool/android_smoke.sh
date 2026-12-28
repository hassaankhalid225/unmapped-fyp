#!/usr/bin/env bash
# Installs the release APK on the running emulator, starts it, and fails if it crashes.
set -euo pipefail
app=pk.unmapped.unmapped
mkdir -p build/smoke
adb install -r build/app/outputs/flutter-apk/app-release.apk
adb logcat -c
adb shell monkey -p "$app" -c android.intent.category.LAUNCHER 1
for i in 1 2 3; do
  sleep 12
  adb exec-out screencap -p > "build/smoke/start-$i.png"
done
adb logcat -d > build/smoke/logcat.txt
if ! adb shell pidof "$app" || grep -A20 "FATAL EXCEPTION" build/smoke/logcat.txt; then
  echo "The app crashed on start" >&2
  exit 1
fi
grep -E " flutter *:" build/smoke/logcat.txt | tail -20 || true
