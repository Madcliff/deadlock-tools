#!/usr/bin/env bash
# Shortcut for:  python -m deadlock_tools dllbuild modules ...   (deadlock_tools/dll_build.py)
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHONPATH="$root${PYTHONPATH:+:$PYTHONPATH}" exec "${PYTHON:-python3}" -m deadlock_tools dllbuild modules "$@"
