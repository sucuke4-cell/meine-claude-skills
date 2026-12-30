#!/usr/bin/env bash
# deliver.sh <episode> <second of the cover picture> "<TOP<br>LINE>" "<BIG>" "<small>" [colour of BIG]
# Makes the cover from a still, then puts video, cover and description on the branch `videos` of the skills repo. It PUSHES: only for a video the user has seen and wants delivered.
set -euo pipefail
EP=$1; V=$(cd "$(dirname "$0")/.." && pwd); R=$(git -C "$V" rev-parse --show-toplevel); [ -f "$V/out/$EP.mp4" ] || { echo "out/$EP.mp4 is missing"; exit 1; }; [ -f "$V/episodes/$EP/beschreibung.md" ] || { echo "beschreibung.md is missing"; exit 1; }
cd "$V"; NOHUD=1 SKIP_GATE=1 WORKERS=1 timeout 300 node shared/render.mjs episodes/$EP 30 "$2" 2>&1 | grep -v 404 | tail -1
node shared/thumbnail.mjs episodes/$EP/stills/still_${2/./_}.jpg out/${EP}_thumbnail.jpg "$3" "$4" "$5" "${6:-#ffd23a}" | tail -1
[ -z "${DRY:-}" ] || { echo "DRY: cover only, nothing pushed"; exit 0; }
W=$(mktemp -d); trap 'cd "$R"; git worktree remove --force "$W/w" 2>/dev/null; rm -rf "$W"' EXIT
cd "$R"; git fetch -q --depth=1 origin +refs/heads/videos:refs/remotes/origin/videos; git worktree add -q --detach "$W/w" origin/videos; cd "$W/w"
cp "$V/out/$EP.mp4" "$V/out/${EP}_thumbnail.jpg" .; cp "$V/episodes/$EP/beschreibung.md" ${EP}_beschreibung.md; git add $EP.mp4 ${EP}_thumbnail.jpg ${EP}_beschreibung.md; git commit -qm "$EP: video, cover, description"
for i in 1 2 3 4; do git push -q origin HEAD:refs/heads/videos && { git log --oneline -1; exit 0; }; sleep $((i * 3)); done; echo "push failed"; exit 1
