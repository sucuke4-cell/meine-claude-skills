# Übergabe an den nächsten Chat (Stand 2026-11-30)

## Fertig
- Rook Survives (2D) hat jetzt ein Skill-Gate: `video-studio/rook2d/shared/rook_gate.py`; `render.cjs full` bricht ab, wenn eine Szene Hintergrund / Leben / Mimik / Schnitte / Licht vergisst. Schritt 8 im Skill rook-2d-studio: background_check auf dem fertigen Video.
- 3D-Pipeline: skill_gate.py + background_check.py laufen in build.sh.

## Als Nächstes
NEUE Geschichte mit **viel Humor** (der Nutzer hat schon geantwortet, nicht nochmal fragen). Keine alten Videos neu machen.
- Neue Figuren, neuer Ort. 3D-Pipeline (video-studio/build.sh), Vorlage für Dateien: episodes/kappa1 (make_vo.py, make_audio.py, scene.js, index.html, look.json).
- Vorschlag (noch nicht gebaut, Nutzer kurz fragen ob ok): „Der Drache, der sich in der Bäckerei bewirbt“ – Städtchen Crumbleford, grummeliger Bäcker, Tochter, Drache „Gerald“ (creature_kit Drache), Bäckerei-Innenraum (room_kit), Gesundheitsinspektor kommt, Drache tarnt sich als Ofen, Schild am Ende: „Help wanted: must be fireproof“.
- PFLICHT: Skill-Durchgang aus skills/story-video-studio/SKILL.md (Abschnitt MANDATORY) vor scene.js; story_check, ship-gate, Cover + Beschreibung (human-speak), Lieferung in den Branch `videos`, Eintrag in entscheidungen.md.
