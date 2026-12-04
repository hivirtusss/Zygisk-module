#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
MOD="$ROOT/module"
OUT="$ROOT/dist"
PROP="$MOD/module.prop"

id=$(grep '^id=' "$PROP" | cut -d= -f2)
ver=$(grep '^version=' "$PROP" | cut -d= -f2)
mkdir -p "$OUT"
name="${id}-${ver}.zip"
rm -f "$OUT/$name"

if [ -d "$ROOT/dex-work/smali-build" ]; then
  SMALI_JAR="${SMALI_JAR:-/tmp/smali.jar}"
  if [ ! -f "$SMALI_JAR" ]; then
    curl -fsSL -o "$SMALI_JAR" "https://bitbucket.org/JesusFreke/smali/downloads/smali-2.5.2.jar"
  fi
  java -jar "$SMALI_JAR" assemble "$ROOT/dex-work/smali-build" -o "$MOD/classes.dex"
fi

VP_COUNT=$(strings "$MOD/classes.dex" 2>/dev/null | grep -cF 'com/floatingmenu/VercelPoller' || true)
if [ "${VP_COUNT:-0}" -lt 1 ]; then
  echo "ERROR: classes.dex missing com.floatingmenu.VercelPoller — aborting build." >&2
  exit 1
fi

(cd "$MOD" && zip -r9 "$OUT/$name" . -x '*.DS_Store')
echo "Built: $OUT/$name"