# Gelernt (neueste oben)
Eine Zeile je Lehre: was, und wo sie jetzt von selbst wirkt. Regel dazu: `SKILL.md` 0c.

| Datum | Gelernt | Wirkt jetzt in |
|---|---|---|
| 02.01.2027 | Neuer Treffer `hit` ist im Baukasten. Beim Einbauen Schichten zählen und mit dem genehmigten Entwurf vergleichen: Ein doppelt vergebener Name (`ph`) hatte am PC still vier Wolken gestrichen, im Bild kaum zu sehen. Handy: weniger, aber die großen Teile behalten, dann bleibt der Umriss. | `vfx_recipe.py` (`hit`) |
| 02.01.2027 | „Nicht grell“ heißt nicht „weniger“. Der ruhige Treffer wurde abgelehnt: viel zu wenig VFX, viel zu einfach. Ein Treffer braucht mehrere Akte (einsaugen, Einschlag, Knall, zweiter größerer Knall, Nachbeben), etwa 30 verschiedene Bilder und eigene Formen je Element. Nie einen schlichten Entwurf zeigen. Immer auch bei Tag ansehen, dort sieht man Comic-Ränder. | `roblox/vfx-kit/ideas/hit/` |
| 02.01.2027 | Treffer zu weiß: viele leuchtende Schichten übereinander werden immer weiß, auch wenn jede einzelne farbig ist. Nur der erste kurze Lichtpunkt darf leuchten, danach normale Materie (Rauch, Feuer, Eis). Wolken ganz hinter oder ganz vor die Figur, sonst schneiden sie Kopf und Schulter an. | `roblox/vfx-kit/ideas/hit/README.md` |
| 02.01.2027 | Feuer- und Gletscher-Aura sind im Baukasten (5 Stufen, PC und Handy). Ein Messwert ist nicht das Ziel: Für „bei Tag 50 %“ bekam das Eis einen schwarzen Rand und sah wieder nach Cartoon aus. Lieber 35 % und echtes Eis; erst ansehen, dann der Zahl glauben. | `vfx_recipe.py` (`rim_fire`, `rim_ice`), `flame_textures.py`, `ice_textures.py` |
| 02.01.2027 | Feuer in 3D: „passt“. Eis noch nicht: viele gleiche Zacken im Kreis wirken wie ein Igel. Besser wenige große, ungleiche Blöcke, tiefblau wo dick, weiße Bruchkanten, Risse und Bläschen, Nebel unten. Erst ein Vorbild ansehen (eigene Sammlung), dann bauen. | `vfx-kit/ideas/fire_frost/README.md`, `ice4.py` |
| 02.01.2027 | Feuer-Aura abgelehnt: „viel zu sehr Cartoon“. Gezeichnete Flammen mit harten Farbstufen wirken immer wie Comic. Echtes Feuer wird in 3D ausgerechnet (weich, durchsichtig, Farbe aus Hitze), echtes Eis in Blender gerendert (Licht bricht darin). | `vfx-kit/ideas/fire_frost/` (`flame3d.py`, `ice3d.py`) |
| 02.01.2027 | Zwei Auren sahen gleich aus, weil beide dasselbe Wolkenbild benutzen. Eine andere Farbe ist keine andere Form: Jedes Element braucht ein eigenes Bild und eine eigene Richtung (Feuer hoch und spitz, Eis gerade nach außen, Kälte sinkt). | `vfx-kit/ideas/fire_frost/README.md` |
| 30.12.2026 | Ich habe nur die reparierte Stelle angesehen, und ich kannte die Ausrede für die schiefe Leiste. Ein frischer Prüfer ohne Vorwissen fand auf alten Bildern alle drei Fehler des Nutzers und dazu neue. | Skill `eigene-augen`, `augen.py` |
| 30.12.2026 | Eine Reparatur an einer Ecke verschob etwas anderes. Alle Geräte nebeneinander vergleichen. | `hud-lupe/scripts/compare_devices.py` |
| 30.12.2026 | Ein Prüfer-Beweis zählt nur, wenn vorher alles sauber ist, sonst findet er den echten Fehler statt des eingebauten. | `hud_check.luau`, `hudProof` |
| 30.12.2026 | Der Test-Klick von Studio landet auf Handys mit Kamera-Loch 47 bis 62 Punkte daneben. Erst nachsehen, wo er landet, dann „Knopf kaputt“ sagen. | `hud-lupe`, Regeln |
| 30.12.2026 | Der Prüfer maß vom sicheren Rand statt vom echten Glas und meldete „OK“, obwohl links ein leerer Streifen war. Ein Prüfer darf nie dasselbe falsche Maß nehmen wie der Code. | `hud-lupe`: misst vom echten Rand, siebter eingebauter Testfehler |
| 30.12.2026 | Ein genannter Platz („unten links“) wird genau so gebaut. Ich hatte die Boosts neben den Daumen gesetzt, weil ich es besser fand. Falsch. Kleiner machen oder fragen. | `hud-lupe` Schritt 1 und Prüfer: Ecke höchstens 4 % Abstand |
| 30.12.2026 | Ein neues Werkzeug immer am selben Test gegen das alte messen. Der neue Beulen-Zähler war erst schlechter (36 statt 49 von 60), nur dadurch fiel der Rechenfehler auf. Nach dem Einstellen mit frischen Bildern nachprüfen. | `blast_lobes.py --test`, `picture_match.py --test` |
| 30.12.2026 | Alle Werkzeuge auf einmal prüfen: kaputte Schreibweise, tote Pfade aus alten Sitzungen, fehlende Module. Vor jedem großen Abgeben laufen lassen, dauert 7 Sekunden. | `mein-assistent/scripts/tools_check.py` |
| 30.12.2026 | Blender in der Cloud: `python3 -m venv v && v/bin/pip install bpy` dauert unter zwei Minuten. Fremde .blend zuerst mit `blend_inspect.py` ansehen: In einem fremden Figuren-Gerüst starten Skripte von selbst. | `blend_inspect.py`, `blend_inspect_test.py` |
| 30.12.2026 | Eine Folge rendert langsam: `scene_probe.mjs <folge> <sekunde> --cost` nennt den Schuldigen. In `strings1` kostet der Schatten der Sonne 27 % der Zeit. | `shared/scene_probe.mjs` |
| 30.12.2026 | Zurückgeholte Werkzeuge erst mit einem Fall testen, dessen Antwort feststeht. Dabei fielen vier Fehler auf: Der Blender-Leser zeigte bei gepackten Dateien still „nichts“, zwei Programme stürzten ab, eins passte nicht mehr zur neuen Blitz-Prüfung. | `blend_inspect.py`, `picture_match.py`, `luau_data.py`, `preview/strips.py`, `preview/aura_styles.py` |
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
| 30.12.2026 | Ein Test mit `require` von außen bekommt eine eigene Kopie der Anzeige: Der Prüfer sagte „OK“, auf dem Bild war nichts zu sehen. Immer das Bild dazu ansehen. | Skill `hud-lupe` Schritt 2 |
| 30.12.2026 | Zwei-Spieler-Test stand vier Minuten still, ohne Meldung. | `two_players_guard.ps1` beendet ihn jetzt nach 75 s und sagt „nothing was tested“ |
| 30.12.2026 | Eine Reparatur (mehr Abstand am PC) machte die Zahlen zu klein. Nach jeder Änderung wieder messen. | `hud_check.luau` meldete es sofort |
| 30.12.2026 | Spiel-Regeln müssen schlechtes Netz aushalten: Tempo-Schutz mit Spielraum, Schild-Wunsch merken, Rückkehr in den Kampf merken. Schummler nutzen dieselben Lücken (Schweben, Weggehen, Doppel-Tipp). | Server-Tests in `tools/smoke/harness.luau`; elf davon fallen beim alten Server durch |
| 31.12.2026 | Das Spiel fängt Fehler der Bosse ab und schreibt nur eine Warnung. Der Server-Test sah sie nicht und sagte „ALL PASS“. | `tools/smoke/harness.luau` sammelt jede `[Boss]`-Warnung und fällt durch |
| 31.12.2026 | Eine Ware sofort beim Betreten abbuchen stoppt den Trick, trifft aber Ehrliche, die nur vorbeilaufen. Erst abbuchen, wenn der Spieler wirklich etwas tut. | Tests „hero soup“ in `harness.luau` |
| 31.12.2026 | Big Brolly war im Bericht zu 159 der „Schirm starker Spieler“, kostet aber nur 25 Münzen. Erst Preis und Rang nachsehen, dann „stark“ sagen. | Merksatz |
| 31.12.2026 | Die Test-Figur bewegte sich nie: Position setzen änderte ihr CFrame nicht. Darum konnte ein neuer Test nicht durchfallen. Jeder neue Test muss zuerst an der alten Version durchfallen. | `roblox/vfx-kit/tools/smoke/mock.luau` repariert |
| 31.12.2026 | Fenster ohne runde Knöpfe benutzten den Platz für die Knöpfe mit und standen zu weit rechts. Den Prüfer für das HUD störte das nicht, er maß keine Fenster. | `hud_check.luau`: `_G.hudWindows()` misst zwölf Fenster |
| 31.12.2026 | Ein Test mit Zufall verlangte zwei große Tropfen und fiel einmal grundlos durch. Bei Zufall nur prüfen, was immer gelten muss. | `tools/smoke/harness.luau` |
| 31.12.2026 | Ein Bot, der ehrlich spielt, fand einen Fehler, den kein Leser sah: Die Sperre gegen Schummler war strenger als ein schneller Spieler. Grenzen immer am schnellsten ehrlichen Spieler messen. | `climb_bot.luau`, Skill `spiel-waechter` |
| 31.12.2026 | Ein Test fiel zwei von fünf Mal durch. Nicht neu starten, bis er grün ist: mitschreiben, wer warum gezählt wurde. Grund war ein verlorener Kampf im Test. | `tools/smoke/harness.luau`, Skill `spiel-waechter` |
| 31.12.2026 | Dreimal gestoppt, ohne den Spielstand zurückzuholen. Die Sicherung hat ihn gerettet. Immer erst `_G.hudHome()`, dann stoppen. | Skill `spiel-waechter` |
| 31.12.2026 | Ruckeln prüft man mit Zahlen und einer Tabelle vom letzten Mal, nicht mit Gefühl. | `lag_check.luau`, `lag_numbers.md` |
| 31.12.2026 | Hinter einer Karte, die nicht den ganzen Schirm füllt, schauen halbe Knöpfe heraus. Der HUD-Prüfer sieht das nicht, weil er ohne Karte misst. Bei jeder neuen Karte: was liegt dahinter? | `Moments.luau` (WinCard), frischer Prüfer |
| 31.12.2026 | Teilchen mit dem Funkel-Bild sind am Tag unsichtbar, obwohl sie an sind. Immer im Bild prüfen, nicht nur `Enabled` lesen. Kleine Bilder mit dunklem Rand sieht man. | `Feel.client.luau` (Magic) |
| 31.12.2026 | Ein Fenster über dem Lauf-Stick sperrt das Laufen. Der Knopf zum Schließen lässt jetzt den Platz des Sticks frei. | `Moments.luau` (stickArea) |
| 31.12.2026 | `user_mouse_input` zählt ab der Unterkante der Roblox-Leiste, das Bild ab ganz oben (iPhone 7: 58 weniger). Erst umrechnen, dann „geht nicht“ sagen. | Merksatz |
| 31.12.2026 | Flache Bildchen als Teilchen sehen billig aus. Schön wird es mit echten Tropfen-Modellen und je einem gebogenen `Beam`, drei Farben eng nebeneinander, zwei Gruppen gegenüber (so ist immer eine vorne). | `Waters.client.luau` (Magic Drops) |
| 31.12.2026 | Bänder um eine Figur nie mit `Trail`: der bleibt in der Welt liegen und zerfällt beim Laufen. Besser ein gebogener `Beam`, beide Attachments jedes Bild auf die Bahn setzen, `CurveSize` = 4/3·tan(Winkel/4)·Radius. | `Waters.client.luau` (ribbon, fly) |
| 31.12.2026 | Ein Ring auf Augenhöhe der Kamera sieht aus wie gerade Balken. Neigung aus der Kamerahöhe berechnen, nicht raten. | `Waters.client.luau` (tilt) |
| 31.12.2026 | Ruckeln nie nur einmal gleich nach dem Start messen (49 langsame Bilder waren nur Laden). Abwechselnd ohne/mit, dreimal. | Merksatz |
| 31.12.2026 | Teilchen, die in der Welt liegen bleiben, fliegen einem Läufer riesig in die Kamera: `LockedToPart = true`. Effekt immer auch beim Laufen und mit einem flachen Schirm ansehen. | `Waters.client.luau` |
| 31.12.2026 | `RC_HudCheck` stellt Münzen zurück, aber nicht den Schirm in der Hand. Nach einem Schirm-Test selbst wieder anziehen (Remote `Equip`). | Merksatz |
| 31.12.2026 | Vor jedem Vorschlag prüfen: Passt er zum Prinzip im ganzen Spiel? Ist es eine Ausnahme für nur ein Ding (ein Schirm, eine Welt)? Dann nicht vorschlagen. | spiel-waechter, Punkt „Was ich ändern würde“ |
| 31.12.2026 | `workspace` klein geschrieben gibt es in der Fenster-Prüfung (`ui_look`) nicht: in Fenstern immer `game:GetService("Workspace")`. | `PotionWindow.luau` |
| 31.12.2026 | `app_batch` erst senden, wenn das Bild des Fensters in einer früheren Antwort da war, sonst wird es abgelehnt. | Merksatz |
- 31.12.2026 (Zauber-Ente): `screen_capture` in Studio zeigt keine Schilder mit AlwaysOnTop (Sprechblasen, Knopf-Schilder). Dafür `app_screenshot` vom Studio-Fenster nehmen und den Ausschnitt mit `zoom`.
- 31.12.2026: `user_mouse_input` rechnet wie `AbsolutePosition` (ohne die obere Leiste, in ViewportSize), nicht in Pixeln des Bildes. Erst die Lage des Knopfs auslesen, dann klicken.
- 31.12.2026: Ein neues Skript im Spiel legt der Code-Import nicht selbst an ("MISSING"): erst ein leeres LocalScript mit dem Namen anlegen, dann `_G.RcAll()` noch einmal.
- 31.12.2026: Bei jedem Tausch zuerst den Gegenwert rechnen. Zwei besondere Wasser sind mehr wert als ein Münz-Trank, deshalb gibt die Ente nur Kessel-Tränke.
- 31.12.2026 (Enten-Tour): Leuchtende Beams sieht man auf hellen Straßen nicht. Besser flache gelbe Steine mit dunklem Rand (`WayLight.luau`).
- 31.12.2026: Immer nur ein Weg, ein Sprecher zugleich: Die Tour wartet, solange Ziel-Weg, Karte oder Wetter-Schild zu sehen ist. Was die Figur sagt, kommt nicht noch einmal als Meldung.
- 31.12.2026: Eine Figur, die vorausfliegt, verschwindet hinter großen Schirmen. Seitlich neben den Weg setzen, und tiefer, solange sie spricht (sonst liegt ihre Sprechblase auf ihr).
- 31.12.2026: Genau sagen, wer gemeint ist: „wizard duck“ statt „duck“, wenn auch andere Enten schwimmen. Erledigte Schritte mit grünem Haken, nicht mit Stern.
- 31.12.2026: `bundle_now.py` vergleicht mit dem letzten Commit „Rain Catcher Version N“. Mit HEAD fehlten Dateien, weil „vault backup“ von selbst speichert.
- 31.12.2026: Wackelt ein Test, nie der ersten Erklärung glauben. Hier war es nicht die Grenze: die Test-Uhr steht bis zu 125 s, der Trank war noch voll.
- 31.12.2026: Bauten ohne Kollision schiebt die Roblox-Kamera nicht weg: Ihr Dach verdeckt die Sicht. `SeeThrough.luau` macht sie nur auf dem eigenen Bildschirm durchsichtig (`LocalTransparencyModifier`).
- 31.12.2026: Ruckeln nur mit derselben Kamera vergleichen. Zwei Blickrichtungen gaben 45 gegen 52, derselbe Blick 53 gegen 55.
- 31.12.2026: Beim Klicken in Studio (`user_mouse_input`) wartet `wait_time_ms` nicht sicher ab. Zwischen zwei Klicks ein eigenes `task.wait` senden. `instance_path` findet Knöpfe auf jedem Gerät.
- 31.12.2026: Neue Schilder auf dem Spielbild immer klein anfangen: eine kurze Zeile, etwa 32 Einheiten hoch. Weglassen, was daneben schon steht (Bild, Name, Zeit). Der Nutzer hat große Anzeigen mehrmals abgelehnt.
- 31.12.2026: Erklärungen im Spiel als Weg zeigen: was tun > was passiert > was bekomme ich, je ein Bild und zwei Wörter. Keine Tabellen, keine Rechnung mit Tropfen.
- 31.12.2026: Ob man etwas versteht, prüft ein frischer Helfer als "10 Jahre alter neuer Spieler": erst sagen, was man tun soll, wie sicher (0-10), dann Fehler. Er hielt den Lotus-Schirm für eine Blume.
- 31.12.2026: Sagt ein Text "gib es mir", muss der Knopf aus derselben Entfernung da sein: Reichweite der ProximityPrompt mit der Entfernung im Text vergleichen (die Prompt misst auch die Höhe).
- 31.12.2026: Luau erlaubt 200 lokale Namen je Datei. In großen Dateien (RainUI) Neues in einen eigenen do-Block setzen.
- 31.12.2026: Bevor etwas Neues die Durchsichtigkeit (LocalTransparencyModifier) setzt, mit grep suchen, wer sie schon setzt. Beim eigenen Schirm macht das Feel.client (`see`), dort nur die Bedingung ergänzen.
- 31.12.2026: Reicht der Speicher nicht für zwei Studio-Spieler, zwei Spieler mit dem echten Server-Code in `tools/smoke/harness.luau` prüfen (`join(id)`). Den zweiten Bildschirm ersetzt das nicht: ehrlich sagen.
- 31.12.2026: Einen leuchtenden Weg immer selbst zu Fuß bis zum Ziel ablaufen, nicht nur zählen, ob Punkte da sind. PathfindingService nimmt sonst Sprünge über Mauern: erst `AgentCanJump = false` fragen, Springen nur als Notlösung, und die Punkte mit einem Raycast auf den Boden legen.
- 31.12.2026: Admin „restore“ nie am Wasserturm: Das Wasser aus dem gesicherten Stand wird dort sofort verkauft. Und auch bei kurzen Messläufen zuerst „backup“.
- 31.12.2026: Ein An/Aus-Vergleich beim Ruckeln gilt nur, wenn vorher gemessen ist, dass „aus“ wirklich aus ist (Module aus execute_luau sind nicht immer dieselben wie im Spiel).
- 01.01.2027: `screen_capture` zeigt ProximityPrompt-Knöpfe nicht an. Fehlt ein Knopf im Bild, mit `app_screenshot` vom Studio-Fenster gegenprüfen, bevor man einen Fehler meldet.
- 01.01.2027: Ruckeln nie messen, während nebenbei Prüfungen laufen: Zacken von 60 bis 70 ms in drei Boss-Kämpfen waren überwiegend meine eigene Last. Ohne Last wiederholt: 34 bis 36 ms (Drencher, Monsoon Queen).
- 01.01.2027: Bilder pro Sekunde in jeder Welt vergleichen und `Stats.SceneDrawcallCount` dazu lesen: das zeigt schnell, ob die Kulisse oder der Code bremst.
- 01.01.2027: Steht eine Welt weiter draußen als die anderen, stimmt „Mitte + halbe Länge + Abstand“ nicht. Grenze immer aus beiden Nachbarn rechnen (`Economy.zoneAt`).
- 01.01.2027: Neue kleine Gefahren (Streutropfen) laufen durch alle alten Regeln: Zählen sie als Block, Titel oder Nässe? Haben alle Stellen, die nach der Nummer des Angriffs fragen, einen Wert? Beides war falsch (Server-Fehler und Schlupfloch).
- 01.01.2027: „Nichts zum Ausweichen“ erst deuten, wenn die Zeit abgezogen ist, in der der Boss nass und offen ist (`gameplay_film.luau`: „and not soaked“).
- 01.01.2027: Kostet ein Kampf viel, zuerst schauen, was DRAUSSEN weiterläuft. Im Zelt von Captain Gumball waren es die Fahrgeschäfte, nicht der Boss (2,9 auf 0,9 ms).
- 01.01.2027: `execute_luau` stellt nach jedem Aufruf die Kamera-Art vom Anfang wieder her. Beginnt ein Aufruf in einer Boss-Szene, bleibt die Kamera stehen und Messungen sind falsch (22 Zeichenbefehle). Danach mit `task.delay(1, …)` auf Custom setzen und Entfernung Kamera zu Figur mitmessen.
- 01.01.2027: `pruefen/regeln.sh` braucht mindestens 6 Durchläufe, sonst ist „beginnt immer gleich“ nur Zufall. `pruefen/bild_kosten.luau` misst die Kosten eines Boss-Bildes ohne Studio.
- 01.01.2027: Eigene Effekte immer filmen, bevor sie fertig heißen: Die Streutropfen waren laut allen Zahlen da, im Film aber grau und kaum zu sehen.
- 01.01.2027: Eine fremde Blase (Ente) lag in jedem Boss-Kampf, und keine Zahl sagte es. `gameplay_film.luau` meldet jetzt jedes fremde Schild im Kampf als FAULT.
- 01.01.2027: Ein falscher Name im Boss-Code fällt erst im Kampf auf (Rime Warden, 128 Fehler). `check_fast.sh` prüft jetzt alle Boss-Ordner auf unbekannte Namen (Zeile „bossnames“). Nach einer Änderung an allen Bossen jeden einmal spielen.
- 01.01.2027: Nach „restore“ ist die Sicherung weg, weitere Testkämpfe zahlen echt aus. `play_all.luau` sichert jetzt vor jeder Runde selbst.
- 01.01.2027: Alte Spielstände lassen sich in Studio lesen (`ListVersionsAsync`, `GetVersionAsync`), Schreiben ist für das Werkzeug gesperrt.
- 01.01.2027: Große flache Neon-Flächen am Himmel wirken von der Seite wie abgeschnittene Dreiecke. Nordlicht = viele Beams mit rundem Lichtschein (weich an allen Seiten), breit und schmal im Wechsel (`src/client/Aurora.client.luau` im Vault).
- 01.01.2027: Mehrere Beams hintereinander mit FaceCamera geben an jeder Naht eine dunkle Kerbe, auch weich gemacht. Ein Beam je Strahl statt einer Kette.
- 01.01.2027: `SetTextureOffset` geht verloren, wenn ein Beam aus- und wieder eingeschaltet wird.
- 01.01.2027: Nach eigenen Bildern mit fester Kamera zuerst `CameraType = Custom`, sonst meldet der Zufallsspieler einen falschen Kamera-Fehler.
- 01.01.2027: Boss-Tempo immer mit Siegquote messen: 1,3 auf Stufe 2 war zu schwer, 1,22 ist fair. `design/bosse_v3/roblox/pruefen/leerlauf.sh` zeigt Siege und Warten in unter einer Minute.
- 01.01.2027: Die Studio-Aufnahme (`video_capture`) kann die Kamera auf Scriptable stellen: sie steht dann still und verdeckt den Spieler. `tools/studio/play_all.luau` im Vault gibt sie jetzt im Kampf sofort frei. Nach dem ERSTEN Film ansehen, nicht erst nach zehn.
- 01.01.2027: „So schnell wie X“ nur sagen, wenn beide gleich gezählt sind (Angriffe pro Minute, nicht nur Pausen). `pruefen/spieler.sh` zeigt jetzt „starts … attacks in a minute“.
- 01.01.2027: Vorher/Nachher-Film fürs Handy: übereinander statt nebeneinander, gleiche Zufallszahl auf beiden Seiten, Zahl in die Titelzeile. Alten Code nur aus git in eine eigene json-Datei, nie in den Arbeitsordner, und danach Prüfsummen vergleichen.
- 01.01.2027: Ob eine Waffe in der Hand liegt, wird gemessen (Abstand Griff zu Faust in jedem Bild, `pruefen/griff_alle.sh` im Vault) UND im Film vergrößert angesehen. Ganze Kampf-Bilder reichen nicht: dort fiel es dem Nutzer auf, mir nicht.
- 01.01.2027: Sieht ein Boss glasig oder weiß aus, zuerst seine Lampen abschalten und vergleichen, nicht die Durchsichtigkeit ändern. Prüfer: `film_augen.py … pale`.
- 01.01.2027: Gefahr auf dem Boden ist immer rot (`ClipRig.reds`, Teile mit „!“). Weiß bleibt für Wellen und gute Stellen.
- 01.01.2027: Vorher/Jetzt-Film fürs Handy: `tools/studio/vorher_jetzt.py` im Vault (übereinander, Titel, Zeitlupe).
- 01.01.2027: Verliert der Übungsspieler ungewöhnlich oft, erst seinen Weg ansehen: er zitterte auf einer Stelle und der Angriff war gar nicht unfair.
- 02.01.2027: Windows unterscheidet keine großen und kleinen Buchstaben in Dateinamen: `q0.png` und `Q0.png` sind EINE Datei, im VORHER-Feld stand das neue Bild. Vorher/Nachher-Bilder nur mit `tools/studio/vorher_blatt.py` im Vault bauen (bricht ab, wenn zwei Felder gleich sind) und das fertige Blatt ansehen.
- 02.01.2027: Einen bestimmten Angriff filmen: in der Probe die Liste `order` im `…Fight`-Skript kurz machen (Zwischenordner, nie im Vault), danach die echten Skripte zurückholen und die Längen vergleichen.
- 02.01.2027: Ein Boss aus mehreren Hüllen (Gulpmaw: Haut, Augen, Maul, Bauch) darf nicht halb durchsichtig werden: schon 30 % lassen die inneren Teile nach vorn springen. Besser fest lassen und die Spielfigur als Umriss zeigen (`firm` in `FightCamera`).
- 02.01.2027: Nach einer Reparatur sofort fragen: Wo gibt es dasselbe noch? Voltaras Mast bekam ein Zeichen, Rime Wardens Spiegel („Soak the last mirror!“) hatte genau dasselbe Problem und fiel erst dem frischen Prüfer auf.
- 02.01.2027: „Enabled = true“ heißt nicht „zu sehen“: Ein BillboardGui war an und im Film nicht da. Jedes neue Zeichen im Film suchen, sonst als Frame auf dem Bildschirm zeichnen.
- 02.01.2027: Ein Messgerät muss beweisen, dass die Bewegung wirklich passiert ist. Die Probe der Spielfigur sagte „glatt“, obwohl der Schirm nie zuging; `glatt.py` maß beim Drencher null Bilder. Nichts gemessen zählt jetzt als Fehler.
- 02.01.2027: Werden Bosse schneller gemacht, danach ganze Kämpfe auf Sprünge messen: Gulpmaws Hüpfer wurde mitten in der Luft abgeschnitten.
- 02.01.2027: Bringt eine weiche Bremse messbar nichts (190 auf 187 Stellen), wieder herausnehmen.
- 02.01.2027: Ein Ziel, das leuchtet, muss man auch treffen. Voltaras Mast war markiert, aber wer direkt daneben stand, schoss auf sie, weil das Zielen nur nach der Kamera ging. Nach jedem „hier hin!“-Zeichen es als Spieler wirklich tun und messen, ob das Wasser dort ankommt und ob Körper und Schirm auch dorthin zeigen.
- 02.01.2027: Erst messen, dann bauen: Der Mast stand nur 4 von 100 Mal hinter Voltara, öfter (7) außerhalb vom Bild. Ein kluges Platz-Aussuchen brachte nichts, nur der Abstand zählte (`pruefen/mastsicht.luau`).
- 02.01.2027: Vorher/Jetzt nur vom selben Platz und im selben Moment. Verschiedene Spielerplätze beweisen nichts.
- 02.01.2027: Fällt ein Boss um, schauen, was dort steht. Zahlen vom Fuß des Masts sagten „passt“, der Film zeigte den Kopf mitten im Mast.
- 02.01.2027: „Liegt gerade davor“ ist etwas anderes als „ist noch durchsichtig“. Die Figur blieb bis zu 2 Sekunden blau, obwohl nichts mehr davor war. Immer den echten Zustand fragen, nicht den Rest eines Effekts.
- 02.01.2027: Nach jeder Reparatur an der Sicht neu filmen: Mein erster Wert ließ sie zu oft blau, der zweite ließ sie 0,2 Sekunden ganz verschwinden. Nur ein frischer Prüfer mit 15 Bildern pro Sekunde fand die Lücke.
- 02.01.2027: `bundle_now.py` nahm einen Ordner nicht mit (`einbau/code/Ziele`). Jetzt nimmt es alle. Nach dem Einspielen die Liste der geänderten Skripte lesen: Fehlt eins, ist es nicht im Spiel.
- 02.01.2027: Helfer `_G.soakIt(boss, Sekunden)` in `tools/studio/play_all.luau`: stellt sich zum markierten Mast oder Spiegel, macht ihn nass und misst Tropfen, Figur und ms.
- 02.01.2027: Zwei Skripte am selben Objekt mit demselben Feldnamen (`self.soaked`: einmal Tabelle, einmal Zahl) hielten beim Baron Kamera und Anzeigen an. `check_fast.sh` sucht jetzt danach („NAME CLASH“).
- 02.01.2027: Nach jeder Änderung an gemeinsamem Kampf-Code ALLE zehn Bosse spielen (`_G.runAll`), nicht nur die geänderten. Der Fehler beim Baron war nur so zu finden.
- 02.01.2027: Ein flacher Ring sieht von der Seite wie ein Strich aus. Etwas zur Kamera neigen, je nach Blickhöhe.
- 02.01.2027: Was durchsichtig wird, wenn es vor der Figur steht, braucht eine kurze Haltezeit (0,9 s). Sonst flackert es beim Vorbeilaufen.
- 02.01.2027: „Steckt drin“ (messbar) und „liegt davor“ (Kamera) sind zwei Fehler. Die Messung war bei 0, zwei Prüfer sahen trotzdem nur den Umriss. Beides prüfen.
- 02.01.2027: `netz.luau` endet ohne „ok“, wenn die Rechenzeit (4. Zahl) zu kurz ist. Das ist kein Fehler: Voltara braucht etwa 240 s, im Hintergrund laufen lassen.
