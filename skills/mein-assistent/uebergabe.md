# Übergabe an den nächsten Chat (Stand 2026-11-30, nach dem Werkzeug-Update)

## Fertig
- **dragonegg1** „In This Town, Every Kid Gets a Dragon… Except Me“ (1:02, viel Humor) — im Branch `videos` (dragonegg1.mp4, dragonegg1_thumbnail.jpg, dragonegg1_beschreibung.md). Code: `video-studio/episodes/dragonegg1`.
- **Die 3 bekannten Schwächen von dragonegg1 sind jetzt in den Werkzeugen behoben** (Video nicht neu gerendert):
  - Kontrast: `setupStage` baut das Licht mit `punch: 0.45` (light_kit `rig.punch`), Tag-Himmel oben heller (≥ #6aa6ee, Regel in mood-skies). Gemessen an dragonegg1-Standbildern: +12 bis +27 Spannweite. Grund war: Schatten schon dunkel, aber **keine hellen Stellen** (dunkelblauer Himmel = 40 % vom Hochformat).
  - `./build.sh <ep> --preview` führt jetzt `hook_check.py` + neues `contrast_check.py` (pro Szene, mit Ursache) aus → vor dem langen Rendern beheben.
  - `frameOn` rahmt Drachen/Flügelwesen automatisch nach Füßen/Körper/Kopf (`corePoints`; `core:false` für Flügel-Totale).
  - Hook-Regel: Schnitt oder Crash-Zoom bei ≤ 1,8 s, auch wenn Szene 1 länger ist.
- Regeln: KEIN Serien-Abzeichen im Video; Videos bleiben Englisch (deutsche Version nur Idee).

## Offen / beim nächsten Video prüfen
- Nachtszenen bleiben unter 110 Kontrast, wenn nichts Helles im Bild ist → Mond, beleuchtete Fenster, Laternen ins Bild (contrast_check sagt „no highlights“).
- Schlussbild (Hügel) von dragonegg1 war nicht wie geplant — beim nächsten Ende mit Standbild in der Vorschau prüfen.
- Repo-Hinweis: Zum Testen im Browser `NOHUD=1 node shared/render.mjs <ep> 30 8,20,36` (Standbilder in `<ep>/stills/`, danach löschen). `npm install` in video-studio nötig.

## Als Nächstes
- dragonegg1: Nutzer fand es „echt gut“ (abgeschlossen). Selbst-Verbesserung + eigene Skills ausdrücklich erwünscht.
- Nächstes Video: Idee vom Nutzer holen (z. B. Drachen-Fortsetzung mit Otto + Nugget oder neue Geschichte).
- Vor jedem neuen Skript nach Humor fragen (nein / ein bisschen / viel). Nutzer erinnern: claude.ai Plugins „Synchronisieren“.
