# Gelernt (neueste oben)
Eine Zeile je Lehre: was, und wo sie jetzt von selbst wirkt. Regel dazu: `SKILL.md` 0c.

| Datum | Gelernt | Wirkt jetzt in |
|---|---|---|
| 30.12.2026 | Am Handy lag das Geschenk auf den Boosts, mit nur einem Boost sah man es nicht. Immer den vollsten Bildschirm prüfen. | Prüfer `Games/RainCatcher/tools/studio/hud_overlap.luau` im Vault, `play-like-a-player/references/found-bugs.md` |
| 30.12.2026 | Eine Freischaltung, die auf Münzen schaut, geht nach dem Kaufen wieder verloren. | Rain Catcher `Economy.menu` schaut auf Gekauftes, dazu ein Test in `Economy.spec.luau` |
| 30.12.2026 | Die Film-Befehle (`film.sh`, `final.sh`) lagen nur im Arbeitsordner und wären weg gewesen. | `roblox/vfx-kit/tools/preview/effect_film.sh` (sheet, phone, final, lupe), Suche mit `scripts/nichts_verloren.py` |
| 30.12.2026 | Jede neue Cloud-Sitzung holte die Luau-Programme, Aufnahmen und Bilder von Hand. | `roblox/vfx-kit/tools/setup_cloud.sh`, ein Befehl, etwa 45 s |
| 30.12.2026 | Zwei Körper steckten beim Karten-Hieb ein Bild lang ineinander. In der Übersicht sieht man das nicht. | `roblox/vfx-kit/tools/preview/bodies_check.py`; `effect_film.sh lupe` zeigt jedes Bild um den Treffer |
| 30.12.2026 | Mantelzipfel hing durch das Zugdach. | Voreinstellung in `figure.js`: Zipfel bleiben über dem Boden (`floor`) |
| 30.12.2026 | Große Figur aus Keilen am Handy: Flächen, die von der Kamera weg schauen, braucht niemand. Bär 399 -> 271 Teile, sieht gleich aus. | `VfxKit/Stars.luau`, Regel in `vfx-meister/references/roblox-messwerte.md` |
| 30.12.2026 | Roblox-Doku: gleiche Meshes werden zusammen gezeichnet, halb durchsichtige Schichten kosten am meisten. | `vfx-meister/references/roblox-messwerte.md` |
