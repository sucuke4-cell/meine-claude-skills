# From vfxmith / KyronixStudiosVFX (MIT, (c) 2026 Frxctured, see LICENSE)
Source: https://github.com/SnowSable/Roblox-VFX-Skill (2026-12-21). Four unchanged scripts, no network access, nothing inside a Roblox file is run.

- `refcompare.py`: reference (video, stills or sheet) over our effect at the same times + measured differences.
  `python3 -I refcompare.py --ref ref.mp4 --ref-at 0.4 --ours out/ --ours-at 0.2 --times 0.03,0.1,0.2,0.35,0.55,0.8 --region burst=.4,.35,.2,.3 --out cmp`
  Still folders need the time in the name (`t0.10.png`) and `base.png` (empty stage). Look at `sheet.png`, then `detail.png`. Numbers are hints, not a score.
- `vfx_catalog.py <folder> <out>`: reads every .rbxm/.rbxl/.rbxmx; `files.json` -> `suspicious` lists scripts with require(id), getfenv, loadstring, webhooks, escaped blobs.
  It does NOT know HttpService, InsertService or TeleportService: also read the scripts (`rbxdump.py <file> --scripts <dir>`) or use `../learn.sh`.
- `rbxdump.py`: tree, properties and script text of one file. `rbxpatch.py`: blanks one bad script in a binary file.
