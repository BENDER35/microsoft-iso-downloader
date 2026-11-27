#!/usr/bin/env bash
# Comprobación opcional contra los servidores de Microsoft (no descarga ISOs).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python3 microsoft_iso_downloader.py --check win11-x64 --ui-lang en
python3 microsoft_iso_downloader.py --check win11-arm64 --ui-lang en
python3 microsoft_iso_downloader.py --check w11-iot-ltsc-eval --ui-lang en
python3 microsoft_iso_downloader.py --check server2025-eval --ui-lang en
