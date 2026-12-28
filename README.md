# Meine Claude-Skills

Dein persönliches Skill-Paket: **175 Skills** in einem Ordner.

## Was drin ist

| Bereich | Skills | Woher |
|---|---|---|
| **Chef-Regeln** | `mein-assistent`: wählt den passenden Skill, erklärt auf einfachem Deutsch, fragt vor Kosten | neu, für dich |
| **Videos** | `social-video`: Ideen, Hooks, Skripte, KI-Prompts, Hashtags (Englisch, 9:16) | neu, für dich |
| | `story-video-studio`: macht fertige animierte Folgen (Ordner `video-studio/`) | neu, für dich |
| | `rook-2d-studio`: lange 2D-Survival-Videos für den Kanal „Rook Survives“ (Rook + Pebble, Tageszähler, Taschenlampen-Licht, Sprecher Lewis, automatische Ton- und Logik-Kontrolle) | neu, für dich |
| | `watch`: sieht Videos an und analysiert sie (nur Claude Code) | claude-video |
| **Roblox: Monster & Bosse** | `boss-monster-start`: Startpunkt, sieht zuerst im Internet nach und wählt die Bau-Skills. `advanced-motion-reconstruction`: Bewegung aus einem Video für R6 und R15 nachbauen, mit Messung | neu, für dich |
| **Webseiten & Design** | `ui-ux-pro-max`, `ui-styling`, `design-system`, `design`, `brand`, `banner-design`, `slides` | UI/UX Pro Max |
| | `webseite-online`: kostenlos online stellen, Impressum, Link-in-Bio | neu, für dich |
| **Code** | `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`: Claude schreibt den einfachsten Code, der funktioniert | Ponytail |
| **Profi-Werkzeuge** | `debugging-and-error-recovery` (Fehler systematisch finden), `frontend-ui-engineering` (saubere Webseiten), `performance-optimization` (schnelle Webseiten), `shipping-and-launch` (Check vor dem Veröffentlichen) | Agent Skills von Addy Osmani |
| **Video-Profi (kostenlos)** | `video-reference-analyst` (Vorbild-Videos analysieren), `short-form` (TikTok-Regeln, Safe Zones), `voice-performance-director` (Erzählerstimme), `sound-design` (Abmischung), `threejs-lighting`, `threejs-materials`, `threejs-textures`, `threejs-postprocessing` (bessere 3D-Grafik) | OpenMontage (angepasst, AGPL) |
| **Planen & Ideen** | 32 BMAD-Method-Skills (`bmad`, `bmad-brainstorming`, `bmad-founder-agent-advisor`, `bmad-agent-*` …): Brainstorming, Geschäftsberater, Projektplanung mit Rollen. Start: „bmad, hilf mir“ | BMAD Method |
| **Investieren** | `depot-check`, `sparplan-optimierer`, `aktien-check`, `insider-radar`, `politiker-tracker`, `earnings-analyst`, `klumpen-finder`, `copy-trader-check`, `wochen-ritual` | Depot-Skills von Lenny Investiert |

Du musst die Namen nicht kennen. Sag einfach, was du willst, z. B. „Mach mir 5 Story-Ideen“.

## Installieren

### Am Handy (Claude-App / claude.ai)
So hat es bei dir geklappt (die Handy-App selbst hat keinen Upload, deshalb über Chrome):
1. In der Claude-App: **Einstellungen → Funktionen**: **Codeausführung und Dateierstellung** einschalten.
2. In Chrome auf **claude.ai** → **Einstellungen → Plugins → Hinzufügen → Marketplace hinzufügen** → `https://github.com/sucuke4-cell/meine-claude-skills`.
3. Plugin **meine-skills** installieren.
4. **Nach jeder Änderung am Repo:** Plugins → Marketplaces verwalten → „…“ beim Eintrag → **Synchronisieren**.

Einzelne Skills als ZIP liegen zusätzlich in [`download/`](download/). `watch` läuft nur in Claude Code (siehe Laptop).

### Am Laptop (Claude Desktop, Code-Bereich, oder Terminal)
Im Terminal:
```
claude plugin marketplace add sucuke4-cell/meine-claude-skills
claude plugin install meine-skills@meine-claude-skills
```
Oder in Claude Desktop: **Customize → Plugins → Add → aus Repository** und `sucuke4-cell/meine-claude-skills` eintragen. Danach **meine-skills** installieren.

Für `watch` braucht der Laptop Python 3.10+, ffmpeg und yt-dlp. Sag Claude: „Richte watch ein“, dann hilft es dir dabei.

## Neue Skills hinzufügen
Neuen Skill-Ordner nach `skills/` legen und `python3 tools/make_zips.py` ausführen (geht auch unter Windows; ein einzelner Skill: `python3 tools/make_zips.py <Skill-Ordner> <Ziel-Ordner>`) (erzeugt die ZIPs neu). Oder sag einfach Claude: „Füg diesen Skill zu meinem Skill-Repo hinzu“ und gib den Link oder die ZIP.

## Wichtig
- Die Depot-Skills sind **keine Anlageberatung**. Investieren kann zum Totalverlust führen.
- Viral-Erfolg und Umsatz kann niemand garantieren: testen, messen, verbessern.

## Quellen & Lizenzen
Alle übernommenen Skills stehen unter der MIT-Lizenz, siehe [`licenses/`](licenses/):
- UI/UX Pro Max: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill (Stand: Commit `11ca2b3`)
- claude-video (`watch`) von Bradley Bonanno: https://github.com/bradautomates/claude-video (v0.3.2)
- Depot-Skills von Lenny Investiert: https://github.com/finanzlenny-ui/claude-depot-skills
- Ponytail von Dietrich Gebert: https://github.com/DietrichGebert/ponytail (v5.3.3, nur die Skills, ohne Hooks)
- antialgorithm von mankidev: https://github.com/mankidev/antialgorithm (v1.1.0, MIT, nur auf Abruf / opt-in)
- Xyzin's R6 Animation von Xyzin: https://github.com/XyzinNyan/Xyzins-R6-Animation-skill (MIT, `skills/xyzin-r6-animation`)
- Art to 3D, 1:1 (Autor im Paket nicht genannt): GPL-3.0-or-later, Lizenz in `skills/art-to-3d-1to1/LICENSE.txt`. Geändert: Abschnitt „Our test results“.
- get-references und vibecheck (flabagizza): MIT, Lizenz in `skills/get-references/LICENSE` und `skills/vibecheck/LICENSE`. Geändert: Abschnitt „House rules“, in get-references auch `mesh_report`.
- sound-effects von den sfx-skill-Mitwirkenden: https://github.com/owoevan-dev/sfx-skill (MIT, Lizenzen in `skills/sound-effects/`)
- roblox-look von den Roblox-Look-Kit-Mitwirkenden: MIT, Lizenz in `skills/roblox-look/LICENSE`
- building-expert von 1rct3ryx PRODUCTIONS: MIT, Lizenz in `skills/building-expert/LICENSE`. Geändert: zwei Beispielbilder weggelassen.
- BMAD Method von BMad Code, LLC: https://github.com/bmad-code-org/BMAD-METHOD (6.13.0-next; Module core-tools, method, founder, toolsmith). „BMad“ ist eine Marke von BMad Code, LLC, siehe `licenses/bmad-method-TRADEMARK.md`; dieses Paket ist kein offizielles BMad-Produkt.
