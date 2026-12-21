#!/bin/bash
# Wrapper: lets kits that call "blender -b --python X -- args" or "--python-expr CODE" use the pip bpy module.
if [[ " $* " == *" --version "* ]]; then echo "Blender 5.3.1"; exit 0; fi
script=""; rest=()
while [ $# -gt 0 ]; do
  case "$1" in
    --python|-P) script="$2"; shift 2;;
    --python-expr) script=$(mktemp --suffix=.py); printf '%s' "$2" > "$script"; shift 2;;
    --) shift; rest=("$@"); break;;
    *) shift;;
  esac
done
exec ${BPY_PYTHON:-python3} "$script" -- "${rest[@]}"
