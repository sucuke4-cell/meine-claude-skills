# Gelernt (neueste oben)
Eine Zeile je Lehre: was, und wo sie jetzt von selbst wirkt. Regel dazu: `SKILL.md` 0c.

| Datum | Gelernt | Wirkt jetzt in |
|---|---|---|
| 30.12.2026 | Der Test-Klick von Studio landet auf Handys mit Kamera-Loch 47 bis 62 Punkte daneben. Erst nachsehen, wo er landet, dann „Knopf kaputt“ sagen. | `hud-lupe`, Regeln |
| 30.12.2026 | Der Prüfer maß vom sicheren Rand statt vom echten Glas und meldete „OK“, obwohl links ein leerer Streifen war. Ein Prüfer darf nie dasselbe falsche Maß nehmen wie der Code. | `hud-lupe`: misst vom echten Rand, siebter eingebauter Testfehler |
| 30.12.2026 | Ein genannter Platz („unten links“) wird genau so gebaut. Ich hatte die Boosts neben den Daumen gesetzt, weil ich es besser fand. Falsch. Kleiner machen oder fragen. | `hud-lupe` Schritt 1 und Prüfer: Ecke höchstens 4 % Abstand |
| 30.12.2026 | Zurückgeholte Werkzeuge erst mit einem Fall testen, dessen Antwort feststeht. Dabei fielen vier Fehler auf: Der Blender-Leser zeigte bei gepackten Dateien still „nichts“, zwei Programme stürzten ab, eins passte nicht mehr zur neuen Blitz-Prüfung. | `blend_inspect.py`, `picture_match.py`, `luau_data.py`, `preview/strips.sh`, `preview/aura_styles.sh` |
| 30.12.2026 | Hochladen gefahrlos testen: Kopie vom Repo mit einem eigenen Ziel-Ordner statt GitHub. So ist `deliver.sh` geprüft. | hier als Regel |
| 30.12.2026 | Deutsche Stimme: Das Prüf-Programm erkannte jedes Wort, für den Nutzer klingt sie trotzdem nicht deutsch. Wort-Erkennung sagt nichts über Akzent. Später neu machen, nicht jetzt. | `story-voice/SKILL.md` |
| 30.12.2026 | Alle 19 alten Cloud-Sitzungen sind ganz gelesen. Kein Paket vom Nutzer fehlt ohne Grund. Zwei Regeln standen nur als Satz im Skill, ohne Werkzeug (Treffer hörbar? Bild so dunkel wie die Vorlage?): jetzt gibt es dafür Programme. | `film_hits.py`, `vfx-meister/scripts/film_compare.py` |
| 30.12.2026 | Zwei Sitzungen luden gleichzeitig hoch, Windows schrieb die Werkzeug-Liste anders. Die Liste ist jetzt überall gleich; bei Konflikt beide Lehren behalten und die Liste neu machen. | `nichts_verloren.py` |
| 30.12.2026 | Code-Tests sehen kein Bild. Boosts lagen am Handy weit auseinander und auf dem kleinen iPhone unter dem Daumen, alle Tests waren grün. | Neuer Skill `hud-lupe` mit `scripts/hud_check.luau`: sechs Geräte, vollster Bildschirm, sechs eingebaute Fehler als Beweis |
| 30.12.2026 | Gefahren-Karte für alle neun Bosse: fragt das echte Spiel-Programm, wo man getroffen wird. Ein Werkzeug, das nur für einen Fall gebaut war, wird besser, wenn es die Regeln vom Spiel selbst fragt, statt sie nachzuzeichnen. | Vault `bosse_v3/roblox/pruefen/karte.py` |
| 30.12.2026 | Löcher im Ton finden, Töne gleich laut im Handy-Video vergleichen, Stimme passend zur Vorlage suchen. | `film_silence.py`, `ab_listen.py`, `voice_match.py` |
| 30.12.2026 | Prüfer für alle 180 Skills. Er fand sofort einen Fehler: Beschreibung von vfx-meister war zu lang (1114 statt höchstens 1024 Zeichen). Vor jedem Hochladen eines Skills laufen lassen. | `mein-assistent/scripts/skill_check.py` |
| 30.12.2026 | Die Stimm-Proben des deutschen Sprechers lagen in einem Ordner, den git ignoriert: Keine neue Sitzung hätte die Stimme bauen können. Neu gebaut, Test-Satz: jedes Wort erkannt. | `video-studio/voice_refs/`, `setup_german.sh`, `shared/voice_refs.py` |
| 30.12.2026 | Was `.gitignore` ausschließt, muss ein Skript neu bauen können, sonst ist es verloren. | hier als Regel; vor dem Ende `git status --ignored` ansehen |
| 30.12.2026 | Aus den Video-Sitzungen zurückgeholt und getestet: Lippen-Daten aus Vorlagen, beste Aufnahme finden, Stimme über Musik messen, Stimm-Auswahl, Szenen-Fehler und Lichter finden, Webseiten-Prüfung. Ausliefern (`deliver.sh`) ist noch nicht getestet. | `ref_voice.py`, `best_take.py`, `voice_above_mix.py`, `voice_audition.py`, `scene_probe.mjs`, `page_check.cjs` |
| 30.12.2026 | Gleiches Paket, zwei Namen (`lihfolk-vfx` = `fwjelaa-vfx`): sah verloren aus, war da. Vor „fehlt“ immer nach Inhalt suchen, nicht nach Namen. | `scripts/pack_compare.py`, Vault `Tools und Assets.md` |
| 30.12.2026 | Modelle amtlich prüfen, bevor sie zu Roblox gehen. | `roblox/vfx-kit/tools/glb_validate.sh` |
| 30.12.2026 | Aus den Aura- und Rain-Catcher-Sitzungen (27. bis 30.12.) zurückgeholt, umgebaut und getestet: Bewegungen aus Roblox-Dateien lesen, GLB ansehen, Ton-Ordner durchmessen, Ton unter Film, Schläge finden, Zeichen-Takt messen, Zeitlupe, Abschreib-Prüfung. | `kfseq.py`, `glb_look.py`, `sound_scan.py`, `film_sound.py`, `schlag.py`, `clip_timing.py`, `film_slow.py`, `copy_check.py` (Ort: `werkzeuge.md`) |
| 30.12.2026 | Alte Sitzungen sind noch lesbar: Programme, die dort nur getippt und nie gespeichert wurden, kann man zurückholen. | `scripts/alte_sitzung.py`, Regel 0c |
| 30.12.2026 | Aus der Boss-Sitzung (26.12.) zurückgeholt und zu echten Werkzeugen gemacht: Sicherheits-Prüfung für Pakete, Vergleich „was haben wir schon“, Suche nach Bildern, die für einen Moment springen. | `scripts/pack_scan.py`, `scripts/pack_compare.py`, `vfx-meister/scripts/frame_spikes.py` |
| 30.12.2026 | Fremde .blend-Dateien können Programme enthalten. | `roblox/blender/cloud_blender.py` öffnet sie jetzt mit ausgeschalteten Skripten |
| 30.12.2026 | Am Handy lag das Geschenk auf den Boosts, mit nur einem Boost sah man es nicht. Immer den vollsten Bildschirm prüfen. | Skill `hud-lupe`, `play-like-a-player/references/found-bugs.md` |
| 30.12.2026 | Eine Freischaltung, die auf Münzen schaut, geht nach dem Kaufen wieder verloren. | Rain Catcher `Economy.menu` schaut auf Gekauftes, dazu ein Test in `Economy.spec.luau` |
| 30.12.2026 | Die Film-Befehle (`film.sh`, `final.sh`) lagen nur im Arbeitsordner und wären weg gewesen. | `roblox/vfx-kit/tools/preview/effect_film.sh` (sheet, phone, final, lupe), Suche mit `scripts/nichts_verloren.py` |
| 30.12.2026 | Jede neue Cloud-Sitzung holte die Luau-Programme, Aufnahmen und Bilder von Hand. | `roblox/vfx-kit/tools/setup_cloud.sh`, ein Befehl, etwa 45 s |
| 30.12.2026 | Zwei Körper steckten beim Karten-Hieb ein Bild lang ineinander. In der Übersicht sieht man das nicht. | `roblox/vfx-kit/tools/preview/bodies_check.py`; `effect_film.sh lupe` zeigt jedes Bild um den Treffer |
| 30.12.2026 | Mantelzipfel hing durch das Zugdach. | Voreinstellung in `figure.js`: Zipfel bleiben über dem Boden (`floor`) |
| 30.12.2026 | Große Figur aus Keilen am Handy: Flächen, die von der Kamera weg schauen, braucht niemand. Bär 399 -> 271 Teile, sieht gleich aus. | `VfxKit/Stars.luau`, Regel in `vfx-meister/references/roblox-messwerte.md` |
| 30.12.2026 | Roblox-Doku: gleiche Meshes werden zusammen gezeichnet, halb durchsichtige Schichten kosten am meisten. | `vfx-meister/references/roblox-messwerte.md` |
