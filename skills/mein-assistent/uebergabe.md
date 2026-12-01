# Übergabe an den nächsten Chat (Stand 2026-12-01, Meme-Videos)

## Auftrag des Nutzers (2026-11-30)
3 sehr lustige Videos aus aktuell viralen Memes: **Karate-Katze**, **Bizeps-Herz**, **Frutiger Aero**; human-speak erlaubt; Humor: viel. Nutzer war ein paar Stunden weg.

## Stand
- **meme1** „In Our Town, Every House Has a Karate Cat… Ours Is Orange“ (0:51) — FERTIG, im Branch `videos` (meme1.mp4, meme1_thumbnail.jpg, meme1_beschreibung.md). Kontrast 152 (vorher dragonegg1: 100).
- **meme2** „…You Never Say I Love You. You Flex It.“ (0:43) — rendert (Code fertig: `video-studio/episodes/meme2`).
- **meme3** „In Glossbrook, Everything Has to Shine. Even the Dog.“ (0:45) — wartet aufs Rendern (Code fertig: `episodes/meme3`).
- Cover + Beschreibungen für alle 3 liegen in `video-studio/out/` (nicht in git) → kommen mit den Videos in den Branch `videos`.
- Rendern: `./build.sh episodes/<ep>` im Hintergrund (ohne kurzes timeout!), ~45 min pro Video. Danach Kopie nach Branch `videos` (git worktree).

## Neu gebaut (alles im Repo, siehe Skills)
- Block-Figuren: Ellbogen + Bizeps + FLEX-Posen (`o.elbows`, `o.muscles`, `FLEX.bicepHeart/doubleBiceps/noodle`), Gesicht `'sleep'` (body-motion).
- Tiere: beast-Modi rear/punch/kick/loaf/lick (creature-craft); Karate-Posen für Block-Katzen in meme1.
- `gloss_kit.js` (Frutiger-Aero-Glanz), `contact_sheet.py`, frame_kit polstert Ein-Punkt-Rahmen, Cover-Tools nehmen Folge + Text.
- Look `looks/meme-town.json` für die Meme-Videos.

## Als Nächstes
- Wenn meme2/meme3 nicht im Branch `videos` sind: `./build.sh episodes/meme2` bzw. meme3 rendern, 1-fps-Kontaktbogen ansehen, dann mit `out/memeX_*` in den Branch `videos`.
- Rückmeldung des Nutzers zu den 3 Videos abwarten → Kritik in Skills, nicht neu rendern.
- Vor jedem neuen Skript nach Humor fragen. Nutzer erinnern: claude.ai Plugins „Synchronisieren“.
