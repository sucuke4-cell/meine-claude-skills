# Übergabe an den nächsten Chat (Stand 2026-11-30, nach dragonegg1)

## Fertig
- **dragonegg1** „In This Town, Every Kid Gets a Dragon… Except Me“ (1:02, viel Humor) — im Branch `videos` (dragonegg1.mp4, dragonegg1_thumbnail.jpg, dragonegg1_beschreibung.md). Code: `video-studio/episodes/dragonegg1`.
- Neue Skills heute: dragon-motion, auto-frame, hook-lab, comeback-engine, cinematic-lens, body-motion (+ Drachen-Bausteine in creature_kit, Welt Emberfall).
- Regeln: KEIN Serien-Abzeichen im Video; Videos bleiben Englisch (deutsche Version nur Idee).

## Bekannte Schwächen (beim nächsten Video verbessern)
- qa.py meldet flachen Kontrast (101 < 110) bei dragonegg1; eq/curves-Versuche machten den Messwert schlechter → beim nächsten Mal im Szenen-Licht (dunklere Schatten, light_kit) lösen, nicht im Encode.
- Hook-Check: kein Schnitt in den ersten 2 s; Schlussbild (Hügel) nicht wie geplant.
- Drachen über dp() (Füße/Körper/Kopf) rahmen, nicht über das ganze Modell (Flügel+Schwanz ~18 m).

## Als Nächstes
- Rückmeldung des Nutzers zu dragonegg1 abwarten; Kritik → Skills verbessern, nicht neu rendern.
- Vor jedem neuen Skript nach Humor fragen. Nutzer erinnern: claude.ai Plugins „Synchronisieren“.
