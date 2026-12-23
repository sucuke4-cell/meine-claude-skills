#!/bin/bash
# learn.sh <file.rbxm> <work folder> <luau binary folder>: everything for one new effect file in one go (about 1 minute). Reads bytes only, runs nothing from the file.
# Result in the work folder: <Name>.json .txt (tree) .dig (one line per layer) .scripts.txt (READ THEM) .luau (+_Anim) and out/<Name>/f*.jpg, sheet <Name>.jpg
set -e; T="$(cd "$(dirname "$0")" && pwd)"; F="$(realpath "$1")"; mkdir -p "$2"; cd "$2"; L="$3"; N=$(basename "$F" .rbxm | sed -E 's/^[0-9a-f]{8}-//; s/[^A-Za-z0-9_]/_/g'); Q="${4:-}"
python3 -I -c 'import lz4.block, zstandard' 2>/dev/null || pip install -q lz4 zstandard
python3 -I "$T/rbxm_read.py" "$F" --json $N.json --tree > $N.txt
python3 - $N <<'P'
import json, sys, re
n = sys.argv[1]; I = json.load(open(n + '.json'))['inst'].values(); S = [v for v in I if 'Script' in v['cls']]; src = '\n\n'.join(f"-- {v['cls']} {v['props'].get('Name')}\n{v['props'].get('Source', '')}" for v in S); open(n + '.scripts.txt', 'w').write(src)
bad = sorted(set(re.findall(r'require\s*\(\s*\d+|loadstring|getfenv|setfenv|HttpService|PostAsync|GetAsync|TeleportService|MarketplaceService|InsertService|LoadAsset|\\x[0-9a-f]{2}|string\.reverse', src))); print(n, len(S), 'scripts,', 'SUSPICIOUS: ' + ', '.join(bad) if bad else 'no suspicious words (still read them)')
P
python3 "$T/fetch_textures.py" tex $N.json; python3 "$T/vfx_digest.py" $N > $N.dig; tail -1 $N.dig
python3 "$T/vfx_to_luau.py" $N.json $N.luau --name "$N"; [ -n "$L" ] && { python3 "$T/verify_luau.py" $N.json $N.luau "$L/luau" --name "$N" || true; }
python3 "$T/vfx_score.py" $N.json; rm -rf "out/$N"; timeout 100 node "$T/preview/play.mjs" $N.json tex "out/$N" "$Q" .4,.8,1.3,1.9
python3 - $N <<'P'
from PIL import Image; import sys, glob
f = sorted(glob.glob(f'out/{sys.argv[1]}/f*.jpg')); s = Image.new('RGB', (640 * 2, 640 * ((len(f) + 1) // 2)))
for k, p in enumerate(f): s.paste(Image.open(p).resize((640, 640)), (k % 2 * 640, k // 2 * 640))
s.save(sys.argv[1] + '.jpg', quality=88); print('pictures:', sys.argv[1] + '.jpg')
P
