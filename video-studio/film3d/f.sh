cd "${FILM3D_WORK:-/home/user/v1work}"; bv/bin/python /home/user/meine-claude-skills/video-studio/film3d/film_voice1.py "$@" 2>&1 | grep -v "opening\|Saved\|WARN\|Read blend\|^$\|Fra:"
