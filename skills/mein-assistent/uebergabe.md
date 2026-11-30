# Übergabe an den nächsten Chat (Stand 2026-11-30, Drachen-Video in Arbeit)

## In Arbeit: `episodes/dragonegg1` „In Emberfall, every kid gets a dragon… except Otto“ (viel Humor)
- Skript + Stimmen fertig (make_vo.py, timeline.json, 1:02). Story vom Nutzer freigegeben.
- scene.js geschrieben (alle 11 Abschnitte: Hook mit schlüpfenden Eiern, Eidechse im Glas, Lucius + Nightfang, Vulkanwald + Ei, Schlüpfen + Socken-Feuer, Wachstums-Montage Tag 3/10/30 mit Dach-Crash, Drachenrennen, Schatten + Riesen-Nugget landet, Lucius sprachlos, Sieg + Pokal gefressen, Frage + End-Karte).
- ERLEDIGT: make_audio.py, Probebilder geprüft + korrigiert (Drachen über dp() rahmen). Voller Build gestartet.
- NOCH OFFEN (falls Build abbrach: `./build.sh episodes/dragonegg1` neu starten, dauert ~45 Min): Cover (thumbnail.mjs), Upload-Text (dragonegg1_beschreibung.md), Lieferung in Branch `videos` (dragonegg1.mp4, dragonegg1_thumbnail.jpg, dragonegg1_beschreibung.md), Eintrag in entscheidungen.md.
- REGELN: KEIN Serien-Abzeichen oben links (Nutzer). Videos bleiben Englisch. End-Karte unten ja.

## Neue Skills heute (alle im Repo, Pflicht-Liste in story-video-studio)
dragon-motion (dragonMove), auto-frame (frameOn, model_check.mjs, code_guard.py), hook-lab (hook_check.py), comeback-engine (endCard; seriesBadge NICHT benutzen), cinematic-lens (addLens, godRays, dustBurst), body-motion (bodyLife, talkBeats, gazeLead, reactTo).
Drachen-Bausteine: creature_kit westernDragon (age, saddle/seat, wyvern, crystals), DRAGON_TYPES, lungDragon, dragonKin, dragonEgg, cuteDragon. Welt-Vorschau: episodes/_emberfall.

## Danach
- Nutzer wollte nach dem Video evtl. weitere Verbesserungen; Statistik-Auswertung steht in entscheidungen.md.
- Nutzer erinnern: in claude.ai bei Plugins „Synchronisieren“.
