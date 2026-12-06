#!/bin/bash
# Video tools for every session (user request 2026-12-06): earshot (sound effects) + Lemo-Opuscar (orchestra samples, film styles).
# Never fails the session start: every step is optional.
H="${HOME:-/root}"
if [ ! -x "$H/earshot-venv/bin/earshot" ]; then
  python3 -m venv "$H/earshot-venv" && "$H/earshot-venv/bin/pip" install -q --disable-pip-version-check git+https://github.com/Leonxlnx/earshot.git || echo "earshot install failed"
fi
L="$H/lemo-opuscar"
if [ ! -d "$L/core/audio" ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/lemomo-ai/lemo-opuscar.git "$L" \
    && git -C "$L" sparse-checkout set --no-cone '/*' '!/styles/*/demo/' '!/styleboard/' '!/docs/readme/' || echo "lemo-opuscar clone failed"
fi
if [ -d "$L/core/audio" ]; then
  ( cd "$L" && { [ -x .venv/bin/python ] || python3 -m venv .venv; } && .venv/bin/pip install -q --disable-pip-version-check -r requirements.txt \
    && { [ -d core/audio/instruments/vsco2ce ] || sh tools/fetch.sh instruments vsco2ce > /dev/null 2>&1; } ) || echo "lemo-opuscar setup failed"
fi
exit 0
