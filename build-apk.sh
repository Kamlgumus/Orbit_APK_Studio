#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 1 ]]; then echo 'Kullanim: ./build-apk.sh proje.zip' >&2; exit 2; fi
python3 "$(dirname "$0")/build_android.py" "$1"
