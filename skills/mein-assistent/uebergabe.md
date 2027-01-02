# AKTUELL (2026-12-30, Cloud-Sitzung, neuste): alle vier Ideen sind gebaut (Spielzeug, Musik, Sterne, Karten)
- OK zum Bauen kam am 30.12.2026. Neu in `roblox/vfx-kit`: `ToyGlobe` (Modul `Toy`), `LastNote` (`Orchestra`), `GreatBear` (`Stars`, Bär-Daten `BearData`), `WildDeck` (`Cards`). Bewegungen für alle vier: `StageMoves.luau` (`tools/preview/bodies11.py`). Bilder: `tools/toy_/orchestra_/stars_textures.py`, Karten `cards_ideas.py`. Töne: `sfx_lib/toy.py`, `orchestra.py`, `stars.py`, `cards.py`. Orte: `directors/toy.js`, `music.js`, `stars.js`, `cards.js`. Vier Filme sind im Chat, **abgenommen („Ja passt“, 30.12.2026)**.
- Geprüft: `tools/check.sh` grün (102 Dateien), Blitz-Prüfung der vier Filme grün, Handy-Stufe als Bild angesehen. Teile höchstens am Handy: Spielzeug 279, Musik 252, Sterne 271 (war 399, nur noch sichtbare Flächen), Karten 169.
- Nicht geprüft: Studio, echtes Handy, Ton mit Ohren. Bilder und Töne nicht hochgeladen, in keinem Spiel. Das alles nur mit eigenem Ja und am Laptop.
- **Alte Sitzungen durchsucht (30.12.2026):** die drei großen Roblox-Cloud-Sitzungen 26. bis 30.12. ganz gelesen. 13 vergessene Werkzeuge sind zurück (Liste: `gelernt.md`), 14 weitere ungetestet im Vault `Tools/alte-werkzeuge/`. Kein Paket vom Nutzer fehlt ohne Grund (Vault `Tools und Assets.md`, letzter Abschnitt). Nicht durchsucht: Laptop-Sitzungen und ältere Video-Sitzungen (vor dem 26.12.); Weg: `scripts/alte_sitzung.py`.
- **Auch die 16 älteren Cloud-Sitzungen (27.11. bis 26.12.) sind ganz gelesen, nicht noch einmal suchen.** Deutsche Stimme lässt sich wieder in jeder Sitzung bauen (`video-studio/setup_german.sh`), neue Werkzeuge stehen in `gelernt.md`. `deliver.sh` (an einer Kopie) und `creator-pack/shots.mjs` sind getestet. **Deutsche Stimme: technisch da, klingt für den Nutzer aber nicht deutsch, „ne Sache für wann anders“.** Alte Werkzeuge getestet und stark verbessert (30.12.2026), Rest im Vault, Stand in deren `LIES MICH.md`. Vor dem Abgeben: `python3 skills/mein-assistent/scripts/tools_check.py . --luau <luau>`. Nicht durchsucht: Laptop-Sitzungen.
- Fragt der Nutzer nach alten ChatGPT-Dateien (`Bewegungsanalyse.md`, `motion-atelier-v2/SKILL.md`): Die kamen nie bei uns an, sie liegen höchstens auf seinem PC.
- Neu und ab jetzt immer benutzen: `tools/setup_cloud.sh`, `tools/preview/effect_film.sh`, `tools/preview/bodies_check.py`, `scripts/nichts_verloren.py`. Regel 0c in `SKILL.md`.
- Quellen von `setup_cloud.sh`: Releases von `JohnnyMorganz/luau-lsp` und `luau-lang/luau`, Typen `https://luau-lsp.pages.dev/type-definitions/globalTypes.None.d.luau`. Bewegungs-Aufnahmen: `github.com/una-dinosauria/cmu-mocap`. Die BigSoundBank-Aufnahmen fehlen in der Cloud und dürfen nicht von Programmen geholt werden: kein `mat(...)`, kein `bed(...)`.

# Davor (2026-12-30, Cloud-Sitzung): vier neue Effekt-Ideen als Bilder (OK bekommen)
- Ideen: 1 Spielzeug (Gegner tanzt klein in der Schneekugel auf einer Spieluhr), 2 Musik (Treffer sind Noten, am Ende das ganze Orchester mit zwei Becken), 3 Sterne (der Große Bär steigt vom Himmel), 4 Karten (jede Karte kann etwas anderes, die letzte bleibt verdeckt). Bilder sind im Chat und im Vault `Bilder/ideen_*.jpg`. **Noch nichts gebaut:** kein Luau, keine Bewegung, kein Ton. Erst nach dem OK.
- Zeichnen: `roblox/vfx-kit/tools/preview/ideas.sh toy_a|music_a|star_a|card_a ...`, Szenen `directors/ideas_toy.js`, `ideas_music.js`, `ideas_stars.js`, `ideas_cards.js`, Figuren `tilly`, `maestro`, `astra`, `ace` in `figure.js` (Ansicht: `look_a`). Vorher einmal: `bear_ideas.py <ordner>/bear.json` (Bär) und `cards_ideas.py <bilder-ordner>` (Karten).
- Vor dem Bauen lesen: `sfx-designer/SKILL.md` (in dieser Sitzung noch nicht gelesen). `tools/check.sh` lief hier nicht durch, weil die Luau-Programme fehlen; an Luau wurde nichts geändert.

# Davor (2026-12-30, Cloud-Sitzung): alle vier Ideen sind gebaut (Speed-Blitz, Fäden, Papier, Löschen)
- Neu: `PuppetThreads`, `PaperDragon`, `DeleteFile` in `roblox/vfx-kit` (Module `Puppet`, `Paper`, `Delete`), Bewegungen `bodies8.py` bis `bodies10.py`, Bilder `puppet_/paper_/delete_textures.py`, Töne `sfx_lib/puppet.py`, `paper.py`, `delete.py`, Orte `directors/puppet.js`, `paper.js`, `delete.js`. Vier Filme sind im Chat, **abgenommen ("Ja", 30.12.2026)**.
- Geprüft: `tools/check.sh` grün, Blitz-Prüfung der drei Filme grün, Handy-Stufe als Bild angesehen. Nicht geprüft: Studio, echtes Handy, Ton mit Ohren. Bilder und Töne nicht hochgeladen, in keinem Spiel.
- Löschen: Bäume, Haus und Himmel zerfallen nur im Film. Im Spiel zerfallen Gegner und Boden unter ihm, die echte Karte bleibt heil.

# Davor (2026-12-30, Cloud-Sitzung): er hat „Ja“ zu allen vier Ideen gesagt, Speed-Blitz ist gebaut
- Neu: `SpeedLightning` in `roblox/vfx-kit/src/VfxKit/Speed.luau`, Bewegung `SpeedMoves.luau` (`tools/preview/bodies7.py`), 11 Bilder `tools/speed_textures.py`, Ton `speed_run` (`sfx_lib/speed.py`), Ort `tools/preview/directors/speed.js`. Film `speed_lightning.mp4` und Bild sind im Chat, **wartet auf sein OK**.
- Als Nächstes ohne neue Frage bauen: Fäden, Papier, Löschen.
- Nicht geprüft: Studio, echtes Handy, Ton mit Ohren. Bilder und Ton sind nicht hochgeladen. In keinem Spiel.

# Davor (2026-12-30, Cloud-Sitzung): vier neue Effekt-Ideen als Bilder (OK bekommen)
- Ideen: 1 Speed-Blitz (sein Wunsch, vier Bilder: Start, Lauf, fünf Treffer, Blitz kommt zu spät), 2 Fäden (Puppentheater), 3 Papier (Drache aus Seiten), 4 Löschen (Welt zerfällt in Würfel). Bilder sind im Chat. **Noch nichts gebaut:** kein Luau, keine Bewegung, kein Ton. Erst nach dem OK.
- Zeichnen: `roblox/vfx-kit/tools/preview/ideas.sh <shot> ...`, Posen `bodies_ideas.py`, Figuren `volt`, `marion`, `folio`, `nil` in `figure.js`. Die fünf Bildchen für Papier und Fenster (`ui_*.png`, `paper_page.png`) lagen nur im Arbeitsordner und werden beim Bauen neu gemacht.

# Davor (2026-12-30, Cloud-Sitzung, noch später): Sand, Schwerkraft, heiliges Licht ganz neu
- Neu: `SandWave`, `GravityWell`, `DawnLight` in `roblox/vfx-kit/src/VfxKit/Forces.luau`, Bewegungen `ForceMoves.luau` (`tools/preview/bodies6.py`), 14 Bilder `tools/force_textures.py`, drei Töne `sfx_lib/forces.py`, Orte `tools/preview/directors/forces.js`. `Arts.luau` ist entfernt (steht im Git-Verlauf). Film (mit Vorher) und Bild sind im Chat, abgenommen ("Ja passt").
- Damit sind alle sechs älteren Arten neu gebaut. Rauch, Wind, Stoff sind abgenommen ("Ja passt mach weiter so").
- Offen, nur mit eigenem Ja und am Laptop: Bilder und Töne hochladen. In keinem Spiel. Nicht geprüft: Studio, echtes Handy, Töne mit Ohren.

# Davor (2026-12-30, Cloud-Sitzung, später): Rauch, Wind, Stoff ganz neu
- Neu: `SmokeVeil`, `GaleSpiral`, `ClothBind` in `roblox/vfx-kit/src/VfxKit/Veils.luau`, Bewegungen `VeilMoves.luau` (`tools/preview/bodies5.py`), Bilder `tools/veil_textures.py`, drei Töne `sfx_lib/veils.py`, Orte `tools/preview/directors/veils.js`. Film (mit Vorher) und Bild sind im Chat, abgenommen.
- Offen, nur mit eigenem Ja und am Laptop: Bilder und Töne hochladen (leere Einträge in `Textures.luau` und `Sounds.luau`). In keinem Spiel.
- Nicht geprüft: Studio, echtes Handy, Töne mit Ohren.

# Davor (2026-12-30, Cloud-Sitzung): drei Blitze ganz neu, seine eigenen Ton-Aufnahmen eingebaut
- Neu: `BoltSky` (Speer wird zum Blitzableiter), `BoltArc` (er leiht sich das Licht der Straßenlampen), `BoltBlack` (schwarze Blitze stehen als Dornen still, dann schließt sich die Faust). Code `roblox/vfx-kit/src/VfxKit/Bolts.luau`, Bewegungen `BoltMoves.luau`, 21 Bilder (`tools/bolt_textures.py`), drei Töne (`sfx_lib/bolts.py`). Film (mit Vorher) und Bild sind im Chat.
- Seine drei Ton-Videos (selbst aufgenommen, dürfen benutzt und verändert werden): 8 Knaller, 6 Knackser, 1 Nachhall, 1 Peitsche, geschnitten mit `video-studio/shared/own_cut.py`, benutzt über `sfx_lib/own.py`. Sie liegen im **privaten Vault** `Assets/Eigene Toene/` und werden von selbst gefunden, wenn der Vault neben diesem Repo liegt. Nie in dieses öffentliche Repo.
- Danach (sein Auftrag „in den SFX-Skill rein, daraus lernen“): Gruppe `bangs` mit 16 fertigen Tönen, `place` (echte Straße für jeden Ton), `thunder`, Regeln in `sfx-designer/references/echte-aufnahmen.md`. Filter-Fehler in `sfx_synth.flt` repariert, die drei Blitz-Töne neu gebaut, Film neu im Chat. Hör-Video `your_sounds.mp4` im Chat.
- **Als Nächstes:** die sechs aus `Arts.luau` mit gespielten Figuren (Rauch, Wind, Stoff, Sand, Schwerkraft, heiliges Licht).
- **Abgenommen (30.12.2026, „Ja passt“):** die drei Blitze und die 16 neuen Töne. Offen, nur mit eigenem Ja und am Laptop: Bilder und Töne hochladen. In keinem Spiel.
- Nicht geprüft: Studio, echtes Handy, Töne mit Ohren. Im Spiel fehlt noch die Stelle, die Bewegung, Effekt und Schaden zusammen startet (Zeiten stehen in `Bolts.TIMES`).

# Davor (2026-12-29, Cloud-Sitzung): drei Schwert-Hiebe ganz neu
- Auftrag: "verbesser alles was du verbessern kannst". Die ersten sechs Arten waren am schwächsten. Neu: `CutWater`, `CutInk`, `CutPrism` (`roblox/vfx-kit/src/VfxKit/Cuts.luau`), 15 neue Bilder (`tools/blade_textures.py`), drei neue Töne (`sfx_lib/cuts.py`), Bewegungen `CutMoves.luau`, Schwert-Wege `CutPaths.luau`. Film (mit Vorher) und Bild sind im Chat.
- **Abgenommen (30.12.2026).** Offen, nur mit eigenem Ja und am Laptop: Bilder und Töne hochladen. In keinem Spiel.
- Nicht geprüft: Studio, echtes Handy, Töne mit Ohren. Im Spiel fehlt noch die Stelle, die Bewegung, Effekt und Schaden zusammen startet (Zeiten stehen in `Cuts.TIMES`).

# Davor (2026-12-29, Cloud-Sitzung): Spiegel, Raben, große Welle, Schatten-Riese
- Gebaut: `GlassDouble`, `RavenCloak`, `TideBreaker`, `ShadowGiant` (`roblox/vfx-kit/src/VfxKit/Marvels.luau`, Bilder `tools/marvel_textures.py`, Bewegungen `MarvelMoves.luau`), vier eigene Töne (`sfx_lib/marvels.py`). Film und Bild sind im Chat.
- Die Vorschau (`tools/cine`) kann jetzt echte Spiegel und gebogene, freie Flächen.
- **Abgenommen** (29.12.2026). Später, nur mit eigenem Ja und am Laptop: 18 Bilder und 4 Töne hochladen (leere Einträge in `Textures.luau` und `Sounds.luau`). In keinem Spiel.
- Nicht geprüft: Studio, echtes Handy, Töne mit Ohren. Im Spiel zeigt der Spiegel ein `ViewportFrame` auf einem `SurfaceGui`, das ist noch nie gelaufen. Der Riese ist am schwersten: bis zu 182 Teile, am Handy bis zu 110.

# (2026-12-29, davor, Cloud-Sitzung): vier schwere Effekte mit echten Bewegungen
- Gebaut: Pflanzen, flüssiges Metall, Schall, Zeit (`roblox/vfx-kit/src/VfxKit/Wonders.luau`, Bilder `tools/wonder_textures.py`), vier eigene Töne (`sfx_lib/wonders.py`). Angreifer und Gegner bewegen sich nach echten Aufnahmen (`tools/preview/bodies.py`, `figure.js`, für Roblox `ArtMoves.luau`). Film und Bild sind im Chat.
- Fehler gefunden: Flache Bilder am Boden standen spiegelverkehrt (Uhr mit Zahlen). In der Vorschau und im Code dieser Runde repariert.
- **Abgenommen (29.12.2026).** Offen, nur mit eigenem Ja und am Laptop: 19 Bilder und 4 Töne hochladen (leere Einträge in `Textures.luau` und `Sounds.luau`). In keinem Spiel.
- Nicht geprüft: Studio, echtes Handy, Töne mit Ohren, die Bewegungen auf einer echten Roblox-Figur.

# (2026-12-29, davor, Cloud-Sitzung): sechs weitere Arten von Effekten
- Gebaut: Rauch, Wind, Stoff, Sand, Schwerkraft, heiliges Licht (`roblox/vfx-kit/src/VfxKit/Arts.luau`, Bilder `tools/art_textures.py`), sechs eigene Töne (`sfx_lib/arts.py`). Film und Bild sind im Chat.
- Fehler gefunden: Bilder auf Strahlen (Beams) stehen in Roblox hochkant. Unsere Vorschau zeigte sie quer. Vorschau und `soft_band` sind repariert.
- **Abgenommen (29.12.2026).** Offen, nur mit eigenem Ja und am Laptop: die neuen Bilder und Töne beider Runden hochladen (Liste: leere Einträge in `Textures.luau` und `Sounds.luau`). In keinem Spiel.
- Nicht geprüft: Studio, echtes Handy, Töne mit Ohren.

# (2026-12-29, davor, Cloud-Sitzung): jede Art von Effekt, drei Hiebe und drei Blitze
- Neue Regel vom Nutzer: kein festes Vorbild, immer die Art, die am besten passt. Tabelle: `vfx-meister/references/lernbuch.md`, "Every kind of effect".
- Gebaut: Wasser-, Tinten- und Kristall-Hieb (`Cuts.luau`), Himmels-Blitz, Ketten-Strom und schwarze Dornen (`Bolts.luau`), sechs eigene Töne (`sfx_lib/kinds.py`). Film und Bild sind im Chat.
- **Abgenommen ("Ja passt", 29.12.2026).** Offen, nur mit eigenem Ja und am Laptop: 17 Bilder und 6 Töne hochladen, Nummern in `Textures.luau` und `Sounds.luau` eintragen. In keinem Spiel.
- Nicht geprüft: Studio, echtes Handy, Töne mit Ohren.

# (2026-12-29, davor, Cloud-Sitzung): Explosionen im eigenen Stil
- Drei Explosionen (klein, Haus, riesig). Der Nutzer fand Aufbau und Ton gut, aber zu realistisch für unsere Spiele. Jetzt neu im eigenen Stil: `roblox/vfx-kit/src/VfxKit/BlastOwn.luau`, Bilder `tools/nova_textures.py`, sechs Farben. Realistisch nur noch mit `look = "real"`. Regeln: `vfx-meister/references/anime-explosionen.md`.
- Der Film ist im Chat. **Der Look ist abgenommen ("Ja", 29.12.2026).** Offen, nur mit eigenem Ja und am Laptop: 16 Bilder und 6 Töne hochladen, in Studio und auf dem Handy ansehen. Noch in keinem Spiel.
- Die 177 Töne fand er gut ("alles passt").
- Nicht geprüft: Studio, echtes Handy.

# (2026-12-29, davor, Cloud-Sitzung): alle Töne im Anime-Stil neu gebaut
- "ja bitte" zur Hörprobe: aus 170 wurden 177 neue Töne (429 Dateien). Code: `video-studio/shared/sfx_library.py` + `sfx_lib/`, Anleitung: `sfx-designer`, Abschnitt "Own library". Kampf-Film und Würfel-Aura haben den neuen Ton. `SoundKit.luau` im Vault ist neu.
- Im Chat: Hör-Film mit Nummern, Kampf-Film, Würfel-Aura (normal und ruhig), Zip. Die Ton-Dateien liegen NICHT im Repo.
- **Wartet auf ihn:** Nummern der Töne, die ihm nicht gefallen. Danach, nur mit Ja und am Laptop: hochladen (die 429 neuen, nicht die alten 378).
- Nicht geprüft: mit Ohren, Studio, echtes Handy. Das Feuer erkennt das Prüf-Modell noch nicht als Feuer.

# (2026-12-29, davor, Cloud-Sitzung): Anime-Recherche, neue Töne als Hörprobe
- Der Nutzer fand die 170 Töne "ehrlich nicht gut". Sechs Agenten haben Anime-Effekte und Anime-Töne untersucht. Regeln: `vfx-meister/references/anime-effekte.md`, `sfx-designer/references/anime-toene.md`. Berichte privat: Vault `Wissen/Anime-Recherche/`.
- Neu: `video-studio/shared/sfx_anime.py` (16 Rezepte) und `sfx_synth.py`. Hörprobe mit 15 Tönen, alt gegen neu, ist im Chat.
- **Wartet auf ihn:** sein Urteil. Danach alle 170 umbauen, dann Kampf-Film und Würfel-Aura neu vertonen. Vorher keine Töne hochladen.
- Nicht geprüft: mit Ohren, Studio, echtes Handy.

# (2026-12-29, Laptop-Sitzung): Rain Catcher Version 140, neuer Kampf-Look drin, Stern-Kräfte raus
- Gespeichert, nicht veröffentlicht. Alle Skripte in Studio gleich wie im Vault. Notiz: Vault `Rain Catcher/45 Kampf-Film und Verbesserungen.md`.
- Neuer Skill `play-like-a-player`: vor jedem "fertig" benutzen. Neue echte Fehler dort in `references/found-bugs.md` eintragen.
- **Wartet auf ihn:** Ja zur Idee "Den Boss nass machen" (Ersatz für die Kräfte, Bild `idee_soaked.jpg`). Noch nichts davon gebaut.
- Nicht geprüft: echtes Handy, echter Controller, zwei Spieler, "Reduce motion" im Spiel.

# (2026-12-29, Cloud-Sitzung): Auras, Kampf-Effekte und Töne sind jetzt unsere eigenen
- **Auras:** 106 Teile neu und nah am Original, eigene Bilder, PC- und Handy-Fassung. Es fehlen noch: eigener Drache mit Blitz-Atem, drei Szenen-Teile ohne Teilchen. Privat: Vault `Assets/VFX Vorlagen/Auren/`.
- **Kampf:** 96 Effekte und 19 Angriffe, eigene Bilder, höchstens etwa 80 Teilchen, jeder mit Ton. Regeln: `vfx-meister/references/kampf-effekte.md`. Fertiges Modul privat: Vault `Assets/VFX Vorlagen/Kampf/`.
- **Töne:** 170 eigene Spiel-Töne (378 Dateien) aus freien CC0-Aufnahmen: `sfx-designer`, Abschnitt "Own library". Die fremden Ton-Pakete waren nur die Liste der Aufgaben. Die Ton-Dateien selbst liegen NICHT im Repo (Zip ging in den Chat, `sfx_kit.py build` baut sie neu).
- Der Nutzer hat die Würfel-Aura gelobt ("hast du gut gemacht").
- **Wartet auf ihn:** Urteil zu Blättern, Film und Hörprobe. Danach, nur mit Ja und am Laptop: Bilder und Töne privat hochladen, Nummern in `Pictures.luau`, `CombatPack.luau`, `SoundKit.luau` eintragen, in Studio ansehen.
- Nicht geprüft: Studio, echtes Handy, Töne mit Ohren.

# (2026-12-29, davor, Cloud-Sitzung): große Würfel-Aura als Übung nachgebaut, neue Pakete geprüft
- Aura aus einem Bildschirm-Video des Nutzers Bild für Bild nachgebaut: eigene Bilder, eigener Code, eigene Töne (138 Schichten). Film, Vergleichsfilm und ruhige Fassung sind im Chat, **wartet auf sein Urteil**. Quelle privat: Vault `Assets/VFX Vorlagen/Cube Aura (Übung)`. Noch kein Roblox-Code, nicht in Studio.
- Neu im Skill: `vfx-meister/references/gross-aura.md` (so baut man große Auras mit Auftritt, Schleife, Ende und Ton).
- Geprüft, **nicht eingebaut** (wartet auf ein Ja): „100+ Combat VFX Pack“ (gut zum Lernen, viele zu hell) und fünf Ton-Pakete (gemischt, viele aus fremden Spielen). Zahlen: Vault `38 Offene Aufgaben`.
- **Danach:** Aura-Mischung nah am Original (er hat „ja mach“ gesagt), 31 Auras und mehr, Liste im Vault.

# (2026-12-29, davor, Cloud-Sitzung): Pakete privat eingebaut und gemischt
- „Alles privat einbauen“ ist erledigt. Vault: `Tools/folk-sfx-lite/`, `Tools/motion-checks/`, `Assets/VFX Vorlagen/Snapline/Ruhig/` (Orb Domain lag schon seit 24.12. dort, neu ist die Fassung ohne harte Blitze, auf Handys leichter).
- Öffentlich, eigener Code: `vfx-meister/scripts/flash_check.py` (Blitz-Zähler), `sfx-designer/scripts/takes.py` (wann trifft ein Ton, wie laut).
- Lehren: Blitze bei 60 Bildern/s messen; beim Prüfen von Füßen den Punkt nehmen, der den Boden berührt. **Vor dem Einbau immer erst im Vault suchen, ob das Paket schon da ist.**
- Offen für den Laptop: die zwei ruhigen Dateien und `StudioProbe.luau` in Studio ansehen, echtes Handy. Der Orb bleibt auch leicht schwer (530 Teilchen gleichzeitig).
- **Nächste große Aufgabe, wenn er es sagt:** Aura-Mischung nah am Original neu (Vault `38 Offene Aufgaben`).

# (2026-12-29, davor, Cloud-Sitzung): vier Pakete geprüft, Aura-Mischung wird später neu gemacht
- Geprüft, noch **nicht** eingebaut (wartet auf ein Ja): Orb Domain VFX (sehr gut), folk-sfx-lite (gut), roblox-animation-beast (mittel, nur die elf Prüfer lohnen sich). sqilh-voxel-model liegt schon gleich im Vault und ist jetzt getestet.
- **Nächste große Aufgabe, wenn er es sagt:** die Mischung von `vfx-builder` in `vfx-meister` noch einmal. Sein Urteil: „es sieht einfach nicht gut aus“, zu weit weg vom Original, viele Teile ausgelassen. Genaue Liste: Vault `38 Offene Aufgaben`.
- Lehre: „zu grell“ heißt nur heller Schein weg, nicht die Form ändern. Bei jeder Mischung zuerst alle Teile auflisten und abhaken, dann Bild für Bild neben das Original legen.
- Video-Nachbau: der Nutzer sagt „passt“.

# (2026-12-29, davor, Cloud-Sitzung): Video-Nachbau neu, jetzt fast deckungsgleich
- Der Nutzer fand die erste Fassung „nicht 1 zu 1“. Zweite Runde: Vault `Tools/recreate-shot-blender/scripts/exact/README.md` (Ablauf und Lehren). Film ging in den Chat, wartet auf sein Urteil.
- Gleich gemessen, alt gegen neu: im Schnitt 10,7 -> 2,8 von 255 daneben, deutlich falsche Stellen 5,6 % -> 0,4 % der Figur. Ein großer Teil davon war Farbe: die Bilder waren mit der falschen Farbtabelle ausgelesen.
- Lehre für jeden Nachbau: zuerst Farben (bt709), Kamera und Kanten prüfen, dann die Haltung. Nach jedem Render die schlechtesten Bilder ansehen (einmal war der Kopf in 108 Bildern rosa, ohne Fehlermeldung).
- Das Video und seine Bewegung bleiben Übung: nicht auf GitHub, nicht ins Spiel. Nicht geprüft: Studio, Laptop, Video mit normaler Figur.

# (2026-12-28, davor, Cloud-Sitzung, spät nachts): `vfx-builder` in `vfx-meister` gemischt
- Lesen: `skills/vfx-meister/references/aura-rezepte.md`. Neu: Baustein `rim` (sechs Arten, fünf Stufen, `"phone": true`), Atem-Angriffe (`roblox/vfx-kit/src/VfxKit/Breath.luau`), `studio=1` in der Vorschau, `aura_check.py`, `picture_check.py`. Original nur privat: Vault `Tools/vfx-builder/`.
- **Laptop-Sitzung, erst nach einem Ja:** fünf Bilder hochladen (`flip_puff_4x4`, `flip_arcs_4x4`, `flip_stardust_4x4`, `flip_mist_4x4`, `soft_band`), Nummern in `VfxKit/Textures.luau` eintragen, Auren und Atem in Studio ansehen. Bis dahin sind sie dort fast leer.
- Geprüft: Nachahmung und Vorschau. Nicht: Studio, Handy. Kein Ja für den Einbau in ein Spiel.

# (2026-12-28, davor, Cloud-Sitzung, nachts): neuer privater Skill `recreate-shot-blender`
- Ort: Vault `Tools/recreate-shot-blender/` (SKILL.md lesen). Baut eine Szene aus einem Video in Blender nach. Paket des Nutzers, gemischt mit unseren Werkzeugen. **Keine Lizenz, nie ins öffentliche Repo.**
- Geprüft: Selbsttest, eigener Test-Schlag (36 Bilder aus 6 Schlüsselbildern, deren Punkte berechnet und absichtlich ungenau waren; ein Bild echt von Hand abgelesen: im Schnitt 3,8 Grad daneben, schlechtestes Teil 14,7). Nicht: Studio, Blender auf dem Laptop.
- **Neu, erstes echtes Video** (vom Nutzer, bunte Test-Puppe, 432 verschiedene Bilder): komplett nachgebaut, Film ging in den Chat. Werkzeug dafür: `scripts/dummy/`, Ablauf in SKILL.md, Abschnitt "Marked dummy". Gut sichtbare Teile 3,4 Grad daneben (an bekannter Bewegung gemessen), verdeckte Teile sind geraten. Das Video ist nur zum Üben: nicht auf GitHub, nicht ins Spiel. Offen: Video mit normaler Figur ohne Farben.
- **Laptop-Sitzung, wenn es passt:** `scripts/selftest.py` und ein Bild mit `shot.py render` probieren (findet Blender selbst), eine `.rbxmx` aus `to_roblox.py` in einer Testwelt ansehen.
- Aura (unten): Die Laptop-Sitzung hat die fünf Bilder am 28.12.2026 schon hochgeladen und in Studio angesehen. Offen ist nur noch die Ton-Datei, sie wartet auf die Ordner-Freigabe.

# (2026-12-28, davor, Cloud-Sitzung, spät): Aura Version 4, jede Verwandlung ist jetzt eine Cutscene
- Wunsch: „eine cutszene und richtig krass“, Bewegungen „viel ernster … wie so ein supervillain“, Feuer, Blitze, Ausbruch, Aufflammen größer, alle Stufen.
- Neu: `Scene.luau` (Kamera, schwarze Balken, Licht, SKIP-Knopf), neue Bewegungen (`tools/poses.py`, `VILLAIN`), Blitze vom Himmel, Feuersäule, Aufflammen beim Sammeln, neue Töne dazu. Die Szene sieht nur der Spieler selbst. Taste, Sprung, Knopf, Treffer oder Tod beenden sie sofort.
- **Achtung Laptop-Sitzung:** im Kampf steht man sonst mehrere Sekunden still. Dafür gibt es `Judge.skip` und `settings.scene` (README). `AuraKit.ogg` ist neu (71 s): nur diese Fassung hochladen, die alte passt nicht mehr.
- **OFFEN für die Laptop-Sitzung, Ja ist da („Ja, privat hochladen“, 28.12.2026):** fünf Bilder und `AuraKit.ogg` (Vault `Assets/AuraKit/`) privat und kostenlos hochladen, Nummern eintragen, Testwelt in Studio ansehen. Liste und genauer Umfang: `roblox/aura-kit/UPLOAD.md`.
- Geprüft: 80 Regeln und vier Abläufe in der Nachahmung. Nicht: Studio, Handy, zwei Spieler. Kein Ja für den Einbau in ein Spiel.

# (2026-12-28, davor, Cloud-Sitzung, nachts): Aura Stufe 3, die Galaxie steckt jetzt im Feuer
- Wunsch: keine Galaxie-Scheibe über dem Spieler, sondern „zusammen vermischen mit der aura“. Die Scheibe ist weg. Neu: Sternen-Feuer (`sim_starfire_8x8`), Sternenstaub (`sim_stardust_8x8`), zwei Spiralarme um den Körper (`Look.luau`: Zeilen `dust`, `arm1`, `arm2`, `stars`). Stufe 1 und 2 und alle Töne sind gleich geblieben.
- **Achtung Laptop-Sitzung:** bis die zwei neuen Bilder oben sind, brennt Stufe 3 in Studio absichtlich mit dem normalen blauen Feuer. Es fehlen jetzt fünf Bilder und die Ton-Datei (`roblox/aura-kit/UPLOAD.md`), **noch kein Ja**.
- Geprüft: 59 Regeln in der Nachahmung, auch mit der Bildgröße von Roblox (1024). Nicht: Studio, Handy, zwei Spieler. Kein Ja für den Einbau in ein Spiel.

# (2026-12-28, davor, Cloud-Sitzung): AuraKit Version 2, eigene Töne, stärkere Effekte
- Der Nutzer fand das Feuer-Geräusch unpassend und wollte alles „stärker und wilder“. Neu: `Ear.luau` (Ton-Spieler), `Tones.luau` (Liste), `tools/sounds.py` (baut die 21 Töne), `tools/ear.py` (Film-Ton wie im Spiel). MoveKit-Töne werden hier nicht mehr benutzt.
- Neue Effekte: Aufflammen alle 2 Sekunden, Blitze in den Boden, Feuersäule und Rundum-Blitze beim Ausbruch.
- **Achtung Laptop-Sitzung:** in Studio ist die Aura **stumm**, bis `AuraKit.ogg` hochgeladen ist und die Nummer in `Tones.luau` steht. Dafür fehlt das Ja (drei Bilder + eine Ton-Datei). Auf dem Handy die vielen Blitz-Bänder beim Ausbruch ansehen (264 Beams für ein Drittel einer Sekunde).
- Geprüft: 55 Regeln in der Nachahmung. Nicht: Studio, Handy, zwei Spieler. Kein Ja für den Einbau in ein Spiel.

# (2026-12-28, davor, Cloud-Sitzung): AuraKit, tragbare Aura in drei Stufen (Version 1.34.0)
- Ort: `roblox/aura-kit/` (README lesen). Fertige Dateien: `out/AuraKit_TestWorld.rbxlx` (öffnen, Play, Taste G) und `out/AuraKit.rbxmx`.
- Geprüft in der Nachahmung mit `tools/check.sh`: Typen, Übersetzen, 50 Regeln, drei Abläufe. **Nicht in Studio, nicht am Handy, nicht mit zwei echten Spielern.**
- **Laptop-Sitzung, nächster Schritt:** Testwelt öffnen und Play. Feuer, Rauch, Formen und Ton sind schon hochgeladen, drei neue Bilder fehlen (nur vorläufig mit `GetTemporaryId` ansehen). Worauf achten: `roblox/aura-kit/UPLOAD.md`, Punkt 3.
- **Kein Ja:** Hochladen der drei Bilder (`sim_wisp_8x8`, `sim_crack`, `sim_gaps`), Einbau in Rain Catcher, großer Star-Tide-Film mit neuer Figur.
- Im MoveKit geändert: `Aura.luau`, `Easel.luau`, `Pen.luau` (Blitz mit `z`), `Stage.luau`, `Pictures.luau`; `build_place.py` nimmt jetzt auch die Bilder vom AuraKit in die Liste.

# AKTUELL, zweite Sitzung (2026-12-28, Laptop, mittags): MoveKit ist privat hochgeladen, in keinem Spiel
- **92 Dateien** (28 Effekt-Bilder, 62 Oberflächen, 201 Formen in einer Datei, Ton), privat und kostenlos. Alle Nummern sind eingetragen, `out/` ist neu gebaut, `tools/check.sh` ohne Fehler, alle 39 Attacken in Studio mit den echten Dateien gespielt.
- **Formen ändern:** `tools/shapes.py` ruft am Ende `tools/shapes_glb.py` auf (nur numpy, schreibt alle 201 Formen, schon gegengedreht, weil Roblox beim Hochladen um 180 Grad dreht). **Eine geänderte Form zeigt in Studio weiter die alte Fassung, bis sie neu hochgeladen ist.** Zum Ansehen ihre Zeile in `Shapes.IDS` vorübergehend löschen.
- `Shapes.luau`: kommt eine Nummer nicht, wird die Form aus den Daten gebaut. `Kit.warm` lädt alle Formen gleichzeitig.
- **Noch kein Ja:** sechs Himmels-Bilder für Star Tide (`roblox/move-kit/UPLOAD.md`), Einbau in ein Spiel.

# (2026-12-28, davor, Laptop-Sitzung): MoveKit in Studio getestet, Baron im Spiel (Version 121)
- **MoveKit:** alle 39 Attacken in Studio mit echten Bildern und Ton gespielt (vorläufige Nummern, nichts hochgeladen). Viele Fehler behoben, Messwerte: `skills/vfx-meister/references/roblox-messwerte.md`. `tools/check.sh` ohne Fehler.
- **Beams stehen, sie liegen nicht:** obere Bildkante am ersten Punkt. `Easel.flat` und das Film-Werkzeug sind angepasst. Star Tide, `Aura.slash` und `Aura.blade` bitte damit neu ansehen, einzeln in Studio noch nicht geprüft.
- **Rain Catcher Version 121:** Baron Blackrain mit Dach-Arena ist eingebaut und getestet, gespeichert, nicht veröffentlicht.
- Hochladen vom MoveKit: erledigt, siehe oben.

# (2026-12-28, davor): Star Tide wird neu gebaut, eigener Blockheld und echte VFX
- Neu: Figur `h_*` (`roblox/move-kit/tools/shapes_hero.py`, Looks `storm`, `rainy`, `night` in `Doll.luau`), `Doll.power` (Augen, Strähne, Nähte leuchten), `MoveKit/Aura.luau` (body, eyes, crackle, burst, wave, blade, slash, galaxy), simulierte Bilder `vfx-kit/textures/sim_*.png`.
- Ansehen: Szenen `HeroSheet` (Figur) und `AuraLook` (Effekte, 9 s) in `roblox/cutscene-studio/scenes/`.
- **Wartet auf das OK des Nutzers.** Danach: beides in `StarTide.luau` einbauen (dort sind noch alte Figur und `Tide.*`), dann `Tide.luau`, `shapes_tide.py` und die `*_rim`-Formen entfernen.
- **In Studio ansehen:** Beams zeigen Bilder in der Vorschau liegend (links = erster Punkt, oben = -X). Stimmt das in Studio nicht, liegen `Aura.slash` und `Aura.blade` verdreht.
- Kein Ja: Hochladen der neuen Bilder und Formen, Einbau in ein Spiel.

# (2026-12-28, davor): eigener Cutscene-Skill und Aura „Star Tide“ (Version 1.33.0)
- **`cutscene-studio`** (Skill und Kit `roblox/cutscene-studio/`, README lesen): eine Datei pro Szene, Werkzeug `tools/studio.py` (new, check, test, still, board, film, place). Beispiele `MoonCatch` (32 s) und `StarTide` (16 s). Eigener Code, ohne Werbung. KomaCutscenes nur als Link im Vault, nie Code daraus nehmen.
- **`StarTideAura`** im `vfx-kit`: eigene Galaxie-Aura, von null entworfen (die Lizenz der Galactic Aura verbietet auch veränderte Kopien). Sechs neue Bilder.
- Im `move-kit` dazu: Mond, bessere Gesichter (Augenbraue, Lächeln, Grinsen), gebogene Bänder im Film-Werkzeug.
- Geprüft: alle drei `tools/check.sh` ohne Fehler (Typen, Übersetzen, Szenen bis zum Ende, übersprungen, gestoppt). **Nicht in Studio, nicht am Handy.**
- **Laptop-Sitzung, nächster Schritt:** `roblox/cutscene-studio/out/MoonCatch.rbxlx` und `StarTide.rbxlx` öffnen, Play, rote Zeilen melden. Danach weiter mit dem Hochladen des MoveKit (Ja ist da, siehe unten).
- **Noch kein Ja:** Hochladen von sechs Himmels-Bildern und vier neuen Formen (Liste in `roblox/move-kit/UPLOAD.md`), Einbau in Rain Catcher.
- Neue Regel: keine Werbung für andere, nirgends (`entscheidungen.md`).

# (2026-12-28, davor): MoveKit in hoher Qualität (Version 1.32.0)
- Ort: `roblox/move-kit/` (README lesen). Neu gegenüber 1.31.0: eigene Figuren mit Kleidern, Fingern und Gesicht (`Doll`), Bewegungen aus echten Aufnahmen (`Recorded`), 19 Oberflächen (`surfaces/`), Nacht-Marktplatz als Testwelt (`Square`), 95 Töne mit Regeln pro Baustein (`Voice`, `Sounds`, `tools/sounds.py`), 83 Formen, bessere Effekte, große Dinge vor der Kamera werden durchsichtig, Getroffene fallen und stehen echt auf.
- Film mit Kamerafahrten und Ton: `tools/cut.py` + `tools/film/trailer.json`.
- Geprüft mit `tools/check.sh`: Typen, Übersetzen, 129 Abläufe, 37 Server-Regeln, 83 Formen. **Nicht in Studio, nicht am Handy, Töne nie in Roblox gehört.**
- **Laptop-Sitzung, nächster Schritt: hochladen.** Der Nutzer hat am 28.12.2026 „Ja, privat hochladen“ gesagt, für **alles** in `roblox/move-kit/UPLOAD.md`: 21 Effekt-Bilder, 59 Oberflächen-Bilder, `out/shapes.glb` (neuer Stand, 83 Formen), `MoveKit.ogg` (Vault `Assets/MoveKit/`). Schritt für Schritt steht dort, `tools/put_ids.py` trägt die Nummern ein. Danach Testwelt öffnen und ansehen.
- **Kein Ja** für: Einbau in Rain Catcher, Veröffentlichen, alles, was Robux kostet.

# (2026-12-28, davor): MoveKit, eigener Baukasten für spielbare Attacken (Version 1.31.0)
- Ort: `roblox/move-kit/` (README lesen). 50 Bausteine, 39 eigene Attacken, 54 eigene Formen, Server, Handy-Liste, Testwelt `out/MoveKit_TestWorld.rbxlx`. Alles eigener Code, gegen das Paket des Kollegen verglichen (nur übliche Roblox-Zeilen gleich).
- Geprüft mit `tools/check.sh` (15 Sekunden): Typen, Übersetzen, 115 Abläufe, 37 Server-Regeln, 54 Formen. **Nicht in Studio geöffnet, nicht am Handy.** Das ist der nächste Schritt.
- **Laptop-Sitzung:** (1) Testwelt öffnen, Play, rote Zeilen im Output melden. Achtung: Farbe der EditableMesh-Formen und Größe der Partikel vergleichen. (2) **Ja zum privaten Hochladen ist da** (Antwort „ja passt“ auf genau diese Frage) für fünf Bilder in `roblox/vfx-kit/textures/`: `flip_blast_4x4`, `flip_billow_4x4`, `flip_rock_4x4`, `crack_floor`, `ring_wave`. Nummern in `roblox/vfx-kit/src/VfxKit/Textures.luau`, dann `python tools/build_place.py` im move-kit. Vorher prüfen, ob die Bilder schon oben sind.
- **Noch kein Ja:** die übrigen Bilder aus `src/MoveKit/PictureIds.luau` (alle mit leerer Nummer) und `out/shapes.glb`. Bis dahin zeigt das Spiel einfachere Ersatz-Bilder.
- Nichts davon ist im Rain Catcher. Einbau braucht ein eigenes Ja.

# (2026-12-28, davor): vfx-meister kann spielbare Angriffe (Version 1.30.0)
- Neu im Skill: `references/spielbare-moves.md` (14 Teile), Messgerät `move_check.py`, Baustein `blow` in `vfx_recipe.py`, `blast_textures.py` mit fünf eigenen Bildern. Für jeden Angriff und Boss-Treffer zuerst dort lesen. Vault-Notiz: `VFX/11 Spielbare Angriffe.md`.
- Quelle war ein privates Paket eines Kollegen. Lizenz verbietet Weitergabe: nie Code, Bilder oder Sätze daraus in ein Repo.
- **Laptop-Sitzung, wenn Zeit ist:** (1) Größen-Test für `Size` (Teil 10 der Anleitung, eine Minute). (2) Die fünf Bilder hochladen, aber **erst nach einem Ja des Nutzers**: `flip_blast_4x4`, `flip_billow_4x4`, `flip_rock_4x4`, `crack_floor`, `ring_wave` in `roblox/vfx-kit/textures/`. Nummern in `src/VfxKit/Textures.luau`.
- Nicht in Studio gesehen. Weiter offen: Baron-Arena hochladen (nächster Abschnitt).

# (2026-12-28, davor): Dach-Arena „Lantern Rooftops“, Ja zum privaten Hochladen ist da (Version 1.29.1)
- Bilder gesehen, Antwort in der Cloud-Sitzung: „Ja, privat hochladen“. **Nur Hochladen** (acht Dateien). Einbauen braucht ein eigenes Ja.
- Vault: `Games/RainCatcher/design/bosse_v3/baron_arena/` (Code, `EINBAU.md`), Modelle `Modelle/LanternRooftops/` (14 MB, 622 Teile, 199.628 Dreiecke). `pruefen.py` sauber, Barons echter Kampf in der Vorschau darin gezeigt. **Nicht** in Studio, nicht am Handy.
- **Laptop-Sitzung:** acht Dateien hochladen (Liste: `baron_arena/EINBAU.md`, Punkt 2), Nummern in `baron_arena/nummern.json`. Beim Einbau später: Leucht-Bilder setzen (gehen beim Import verloren). Offen: Welt, Eingangs-Szene, Schirm als Belohnung.
- Baron selbst ist hochgeladen (elf Dateien, privat).

# (2026-12-28, davor): Baron Blackrain, Ja zum privaten Hochladen ist da
- Der Nutzer sagte in der Cloud-Sitzung „Ja, privat hochladen“. **Nur Hochladen**, Einbauen braucht ein eigenes Ja. Die Cloud kann nicht hochladen, das macht die **Laptop-Sitzung** in Studio.
- Liste mit elf Dateien: Vault `Games/RainCatcher/design/bosse_v3/roblox/baron/EINBAU.md`, Punkt 2. Nummern danach in `baron/nummern.json`.
- Danach offen: Arena für Roblox, Eingangs-Szene, Welt, Schirm als Belohnung.

# (2026-12-27, davor): Baron Blackrain, zweite Runde mit den neuen Skills, wartet auf Ja zum Hochladen (Version 1.27.0)
- Der Nutzer wollte alles noch einmal mit `boss-monster-start` und `advanced-motion-reconstruction` prüfen lassen. Neu: `roblox/baron/streng.py` misst mit der echten Haut (rutschen, einsinken, zucken). Behoben: Füße beim Fallen, Schultern beim Auftritt, CLOUDBURST und TALON DIVE mit eigenem Umriss, Lichtblitz, Wolken.
- **Laptop-Sitzung:** Der Fuß-Fehler ist schon in den gemeinsamen Dateien, `geteilt.patch` gibt es nicht mehr. Baron ist auch mit dem Stand vom 27.12., 21:57 geprüft. `streng.py` passt auch für die anderen Bosse, nur `OFF` ändern.
- Neuer Film (87 s) geschickt. Bild: `Bilder/boss_v3_baron_blackrain_spiel.jpg`.

# (2026-12-27, davor): Baron Blackrain, SPIEL-VERSION am Rechner fertig (Version 1.26.0)
- Film ist OK, Ja zur Spiel-Version kam. Vorschau aus dem echten Spiel-Code geschickt. **Hochladen und Einbau brauchen je ein eigenes Ja.**
- Vault: Code und Töne `Games/RainCatcher/design/bosse_v3/roblox/baron/`, Modelle `Modelle/BaronBlackrainNeu/` (19,4 MB), Notiz `Monster/Baron Blackrain.md`.
- **Laptop-Sitzung:** zuerst `baron/EINBAU.md` lesen. Gemeinsame Dateien sind nicht geändert, alles Nötige liegt in `baron/geteilt.patch`. Darin steckt eine Reparatur für **alle** Bosse: Fuß springt beim Anhalten (`luau/ClipRig.luau`). Nur mit Baron und Rime Warden geprüft.
- Nur am Rechner geprüft, nicht in Studio, nicht am Handy. Offen: Arena für Roblox, Eingangs-Szene, Welt, Schirm als Belohnung.
- Neues Wissen steht im Skill `boss-motion`.

# (2026-12-27, davor): Start-Skill für Monster und Bosse, Bewegungs-Skill jetzt überall (Version 1.25.0)
- Neu: `boss-monster-start` (Startpunkt, zuerst Internet und eigene Sammlung, dann bauen, messen, vergleichen) und `advanced-motion-reconstruction` (Bewegung aus einem Video; öffentliche Fassung ohne fremde Messdaten). Quelle ist der Vault, Kopie mit `scripts/public_copy.py`.
- Neuer Hinweis-Satz am Anfang jeder Sitzung: `hooks/scripts/session-note.sh`.
- Kick Kick Slam und Bewegungs-Set (Version 4): Filme liegen im Vault (`Animationen/Bewegungen Nachbau Filme`). Noch nicht in Studio getestet, wartet auf das Ja des Nutzers.
- Der Nutzer hat am 27.12. auf claude.ai synchronisiert, geprüft: neue Sitzungen laden 1.25.0. Nach jeder neuen Version braucht es das wieder. Stand prüfen: `claude plugin list` nach einem frischen `claude -p`; die Liste in einer laufenden Sitzung bleibt alt.

# (2026-12-27, davor): Baron Blackrain, FILM fertig und geschickt, wartet auf OK
- Design Version 2 ist OK. Auf die Frage nach dem Film sagte der Nutzer „Ja, Film bauen“. Das Ja gilt nur für den Film.
- Film 59 s (Auftritt, Verbeugung, Laternen-Diebstahl, alle fünf Attacken, Treffer, Rage). Vault: `Games/RainCatcher/design/bosse_v3/film/baron_film.js`, Bewegungen `film/echt/baron_moves.py`, Töne `film/echt/ton_baron.py`, Titel `film/echt/baron_titles.json`. Raben-Modell neu (`baron_neu/rabe.py`).
- Nur am Rechner geprüft, nicht in Studio, nichts hochgeladen, nichts im Spiel geändert. Spiel-Version, Hochladen und Einbau brauchen je ein eigenes Ja. Offen: Eingangs-Szene, Welt, Schirm als Belohnung.
- Laptop-Sitzung muss noch nichts tun.

# (2026-12-27, davor): Baron Blackrain VERSION 2 geschickt, wartet auf OK
- Nutzer wollte ändern: schwarze Maske, Hut mit Bändern, fast alles schwarz, großer Federmantel, Nacht mit Mond, mehr schwarzer Rauch. Stil elegant und geheimnisvoll bleibt. Er will das Beste bis in kleine Details, alles mehrmals prüfen.
- Vault: neue Arena `film/baron_dach.js`, Rauch und Licht in `film/baron_bild.js`. Werkzeug im Skill-Repo: `roblox/vfx-kit/tools/film/tiefe.js` (Rauch, weiche Schatten, Unschärfe), `core.js` mit `bump`.
- Nur am Rechner geprüft, nicht in Studio, nichts hochgeladen. Film, Spiel-Version und Hochladen brauchen je ein eigenes Ja. Offen: Eingangs-Szene, Welt, Schirm.

# (2026-12-27, davor): neuer Boss Baron Blackrain, Referenz geschickt, Nutzer wollte Änderungen
- Nutzer schickte ein Bild (Mann im Anzug, Arm wird zu Raben) und will einen eigenen Boss mit Wasser für Rain Catcher. Gebaut: Entwurf mit Modell, drei Arena-Bildern und Referenzblatt.
- Vault: Notiz `Monster/Baron Blackrain.md`, Code `Games/RainCatcher/design/bosse_v3/baron_neu/`, `film/baron*.js`, `film/rabe*.js`, Federn und Flügel `bau/feder.py`, Modelle `Modelle/BaronBlackrain/`.
- Nur am Rechner geprüft. **Nicht** in Studio, nicht im Spiel, nichts hochgeladen. Film, Spiel-Version und Hochladen brauchen je ein eigenes Ja.
- Offen: Eingangs-Szene, Welt, Schirm als Belohnung. Moor Shadow (unten) ist seit Version 115 im Spiel.

# (2026-12-27, davor): Moor Shadow SPIEL-VERSION fertig, Ja zum Hochladen und Einbauen ist da, Laptop-Sitzung ist dran
- Nutzer sagte „Ja, Spiel-Version bauen“. Fertig im Vault: `Games/RainCatcher/design/bosse_v3/wolf_einbau/` (Anleitung `EINBAU.md`), Modell `Modelle/MoorShadowAlive/`.
- 58 Knochen, 11 Teile, Bewegung als Luau (`WolfMotion`), Knochen (`WolfRig`), 45 Töne in einer `.ogg` (`WolfSound`). Einbau mit `einbauen_leben.py`: 10 Stellen, 4 neue Dateien, ganz herausnehmbar.
- Geprüft nur am Rechner an einer Kopie vom Spiel. **Nicht** in Studio, nicht am Handy. `Games/RainCatcher/src` ist unverändert.
- **Ja ist da** („Ja, hochladen & einbauen“): Modell und Ton privat hochladen, nichts veröffentlichen, bei Kosten fragen. Die Laptop-Sitzung macht den Einbau. Zuerst Schritt 3 der Anleitung: Biegt sich das Fell, wenn man einen Knochen dreht?

# (2026-12-27, davor): Moor Shadow neue Bewegungen und Töne, Vorschau geschickt
- Nutzer schickte 3 Videos eines Werwolfs und will Moveset, Bewegungen, Töne und Stimme von Moor Shadow verbessern. Erst Referenzen zeigen, dann bauen. Aus den Videos nur gemessen, nichts übernommen.
- Vault: `Games/RainCatcher/design/bosse_v3/wolf_leben/` (58 Knochen, `haut.py`, Motor `wolf2.js`, Posen und Angriffe `posen2.js`, Filme `film.js` und `vergleich.js`, Töne `toene.py`, Mischung `mischen.py`). Notiz: `Rain Catcher/36 Neuer Moor Shadow.md`.
- Angriffe haben genau die Zeiten aus `Config.luau`, Schaden und Warnung bleiben gleich.
- Nur in der Cloud geprüft. **Nicht** in Studio, nicht am Handy. `Games/RainCatcher/src` ist unverändert. **Noch kein Ja zum Einbauen und keins zum Hochladen.**
- Nächster Schritt nach dem Ja: Spiel-Version mit Knochen (skinned MeshParts mit `Bone`), Bewegung als Luau, Töne als eine `.ogg` in den design-Ordner, Einbau-Paket für die Laptop-Sitzung. Upload zu Roblox braucht ein eigenes Ja.

# (2026-12-27, davor): Karten-Skill handcrafted-map eingebaut
- Privat im Vault: `Tools/handcrafted-map/` mit Zeiger in `.claude/skills/`. Baut aus einem Satz eine ganze Roblox-Karte in Blender und prüft sie selbst.
- **Entscheidung des Nutzers:** für andere und neue Spiele, nicht für Simulatoren. Der Nutzer will noch mehrere Spiele bauen.
- Getestet in der Cloud: zwei Beispiele, eine absichtlich kaputte Karte, eine eigene bunte Karte (`unsere-notizen/umbrella-meadow/`). Nicht getestet: Roblox Studio, Handy.
- Neu gelernt: Der schnelle Blender-Renderer EEVEE läuft jetzt auch in der Cloud, mit `VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json` vor dem Befehl. Bilder in 6 bis 30 Sekunden.
- Nächster Schritt: Wenn der Nutzer ein neues Spiel nennt, damit einen ersten Karten-Entwurf bauen und Bilder zeigen.

# (2026-12-27, davor): drei neue Töne (Boss besiegt, Belohnung, Minispiel), ERLEDIGT, im Spiel seit Version 112
- Nutzer: der jetzige Ton nach dem Sieg "geht mir auf die Nerven und ist nicht gut für die Ohren". Ursache: vier Töne gleichzeitig (`win`, `musik_gewonnen`, `treasure`, Platsch).
- Drei weiche Vorschläge A, B, C im Vault `Games/RainCatcher/design/musik_v1/toene/sieg_neu_*.ogg`. **Ja vom Nutzer ("Ja C"): Laptop-Sitzung darf genau `sieg_neu_c.ogg` hochladen und einbauen**, nicht veröffentlichen.
- Nächster Schritt am Laptop: hochladen, dann `python3 Games/RainCatcher/design/musik_v1/sieg_einbau.py <Nummer>`, dann in Studio einen Boss besiegen. Nur an einer Kopie des Codes geprüft, nicht in Studio.
- Nutzer will den alten `win`-Ton auch an den anderen Stellen ersetzen ("Ja, auch dort ersetzen"). **Gewählt: 1 (Harfe, `win`) für Pässe und Belohnungen, 2 (gezupft, `game_win`) für Minispiele.** Beide in einer Datei `toene/belohnungen.ogg`. **Ja vom Nutzer ("Ja, hochladen & einbauen"): genau diese Datei hochladen und einbauen**, nicht veröffentlichen. Einbau danach mit `sieg_einbau.py --belohnung <Nummer>`.
- `GameMusic.luau` liegt schon in `src/ui` mit allen 20 Nummern (von der Laptop-Sitzung eingebaut).

# (2026-12-27, davor): Musik entschieden, eine für alle Welten, jeder Boss eigene
- **Entscheidung des Nutzers:** die neuen Stücke passen alle, aber in ALLEN Welten läuft nur die Musik von Rainy Town (`musik_ruhig.ogg`). Grund: Lieder sollen sich beim Spielen nicht dauernd ändern. Die 5 Welten-Stücke in `toene/welten/` nicht einbauen, nicht hochladen.
- Bosse: jeder hat Kampf und Wut (`toene/bosse/`, 16 Dateien, freigegeben; Drencher benutzt `musik_boss` und `musik_boss_wut`).
- **Ja vom Nutzer am 27.12.2026: Laptop-Sitzung darf 20 Dateien hochladen und die Musik einbauen** (die ersten 4 und die 16 aus `toene/bosse/`). Nicht `probe_*`, nicht `toene/welten/`. Spiel veröffentlichen gehört nicht dazu.
- Nächster Schritt am Laptop, wenn der Nutzer „Bau die Musik ein“ schreibt: hochladen, Nummern eintragen, einbauen (5 Schritte in der README), in Studio testen.
- `Games/RainCatcher/design/musik_v1/roblox/GameMusic.luau` ist umgestellt: `calm` läuft beim Weltwechsel weiter, fehlt eine Boss-Nummer, spielt Drencher. Schritte in der README. Nur am Rechner geprüft (50 von 50), nicht in Studio, nichts in `src`.

# (2026-12-27, davor): Musik für Rain Catcher fertig und freigegeben ("Musik passt")
- Auftrag des Nutzers: ruhige Hintergrundmusik, bei der man den Regen noch hört, und Boss-Musik.
- Fertig im Vault: `Games/RainCatcher/design/musik_v1/` (README zuerst lesen): ruhige Musik 90 s, Boss, Boss-Wut, gewonnen, dazu `roblox/GameMusic.luau`. Notiz `Rain Catcher/40 Musik.md`.
- **Vom Nutzer freigegeben am 27.12.2026. Nicht in `src`, nicht hochgeladen, nicht in Studio getestet.** Skript nur mit nachgebautem Roblox geprüft (23 von 23).
- **Ja vom Nutzer am 27.12.2026: Laptop-Sitzung darf genau diese 4 Dateien zu Roblox hochladen und die Musik einbauen. Spiel veröffentlichen gehört nicht dazu.**
- Nächster Schritt am Laptop, wenn der Nutzer „Bau die Musik ein“ schreibt: die 4 Dateien hochladen, danach baut die Laptop-Sitzung ein (5 Schritte in der README, eigener Schalter „Music“).
- Mögliche Erweiterung, nur wenn er will: eigene Stücke pro Welt oder pro Boss. Film "DO NOT FEED" bleibt liegen.

# (2026-12-26, davor): Roblox-Skripte für Moonmoth, Koi-Blaster schwimmt, neue Sounds
- Auftrag des Nutzers: so viel wie möglich weiterarbeiten, immer wieder testen, alle Skills verbessern, auch SFX, alles schicken.
- **Roblox-Version Moonmoth** (`weapon-craft/roblox/`, zuerst README lesen): allgemeines Knochen-Modul `LivingRig`, Schwert, Server, Client, Einbau-Hilfe, eine Datei für Studio (`pack.py`). 22 von 22 Prüfungen bestanden, aber **nur am Rechner mit Ersatz-Objekten, NICHT in Roblox Studio, nichts hochgeladen, in keinem Spiel.**
- **Härtetest Koi-Blaster:** 24 Knochen, Schwimmbewegung, Wasserstrahl, Lotus, Film 13 s mit Ton (`examples/koi_live/`). Neu im Bausatz: `spine()` für Körper, die keine Flügel sind.
- **Ton:** Feuer geübt, neun Einzel-Sounds, Koi-Film. `sfx_designer.py` kann `compare`, und `hear` meldet Fehler. Der Nutzer hat sie gehört: "Sounds passen" (26.12.2026). Hochladen zu Roblox trotzdem erst nach einem eigenen Ja.
- Vault: `Modelle/Moonmoth/` (Effekt-Modell, Einbau-Datei), `Modelle/KoiBlaster/` (neue GLB mit Knochen). Filme liegen nur im Chat.
- Nächster Schritt am Laptop, wenn der Nutzer will: in einer KOPIE eines Spiels importieren und nach der README testen. Film "DO NOT FEED" bleibt liegen, bis er es sagt.

# (2026-12-26, davor): Moonmoth hat Flügelschlag, Effekte, Film und Seite zum Ausprobieren
- Auftrag des Nutzers: "Flügelschlag und Effekte" für das Falter-Schwert.
- Fertig: 53 Gelenke (Flügel, Schwänze, Fühler), Flügelschlag nach echten Messwerten vom Mondfalter, Effekte (Flügelstaub, Lichtlinien, Mondring, Hieb als Falterflügel, kleine Falter), Film 15,6 s mit eigenem Ton, 3D-Seite mit Knöpfen.
- Wo: `weapon-craft` (Kit: `region`, `rig`, `turntable.py --page`; Beispiel `examples/moonmoth_live/`, alles bauen mit `build.sh`), Tonrezept `video-studio/shared/sfx_recipes/moonmoth.json`, Vault `Modelle/Moonmoth/` (neue GLB, Texturen, Seite). Der Film liegt nur im Chat, nicht im Repo.
- **Nicht in Roblox Studio getestet, nichts hochgeladen, in keinem Spiel. Kein echtes Handy getestet.** Der Ton ist nur gemessen, der Nutzer hat ihn noch nicht beurteilt.
- Offen: Roblox-Version (Luau) erst nach dem OK des Nutzers. Film "DO NOT FEED" bleibt liegen, bis er es sagt.

# (2026-12-26, davor): Eigenes Schwert "Moonmoth" gebaut, Film "DO NOT FEED" auf Wunsch noch nicht
- Auftrag des Nutzers: Film noch **nicht** machen, stattdessen zeigen, wie jetzt eine Waffe entsteht.
- Fertig: Moonmoth, ein Mondfalter als Großschwert (9 Teile, 46.052 Dreiecke, 7,1 Studs, vier Texturen). Vault `Modelle/Moonmoth/`, Bilder `Bilder/moonmoth*.jpg`, 3D-Ansicht zum Drehen `Moonmoth_3D.html`.
- `weapon-craft` kann neu: Flügel, Bänder, Klingen, Fell, leuchtende Zeichnung, Zwillingsteile, Dreh-Seite.
- **Nicht in Roblox Studio getestet, nichts hochgeladen, in keinem Spiel.** Für den Einbau braucht es ein Ja vom Nutzer. Offen: Effekte und Flügelschlag.

# (2026-12-26, davor): Skills auch für Videos ohne Roblox, Bilder zu "DO NOT FEED" warten auf das OK
- Auftrag des Nutzers: an Matrix Breach orientieren, aber Skills so ausbauen, dass sie auch außerhalb von Roblox gehen, für die Videos auf seinem Kanal.
- Neu und öffentlich, selbst geschrieben: `film-scene-kit` (`video-studio/scene_kit`): eine Uhr für Bild, Kamera, Licht und Ton in JavaScript und Python, Prüfer, Glas, schwarzes Loch. `weapon-craft` kann jetzt eigene Zeichnungen auf Modelle legen.
- Eigene kurze Szene "DO NOT FEED" (Junge hält ein winziges schwarzes Loch im Marmeladenglas): **nur sechs Standbilder und ein Zeitplan (17,5 s).** Film erst bauen, wenn der Nutzer Ja sagt, und vorher die Humor-Frage stellen. Bilder: Vault `Bilder/do_not_feed_*.jpg`.
- Void Eclipse liegt privat im Vault (`Modelle/VoidEclipse/`), keine Lizenz, nie kopieren.
- Nicht getestet: fertiger bewegter Film mit dem Kit, three.js-Szene mit dem Kit, Roblox Studio.

# (2026-12-26, davor): Zwei eigene Skills für alle Spiele, zwei fremde Pakete privat abgelegt
- Auftrag des Nutzers: aus Matrix Breach und Solar Rifle viel lernen und eigene Skills machen, auch für weitere Spiele.
- Neu und öffentlich, komplett selbst geschrieben: `roblox-scene-kit` (Kit `roblox/scene-kit`, 45 Tests am Rechner bestanden) und `weapon-craft` (Bausatz, Prüfer, Beispiel Koi-Blaster).
- Privat im Vault, ohne Lizenz, nie kopieren: `Tools/matrix-breach/` (ohne die 59 Sounds), `Modelle/SolarRifle/`.
- **Nichts in Roblox Studio getestet, nichts hochgeladen, an keinem Spiel etwas geändert.** Der Koi-Blaster ist nur ein Beispiel, kein Auftrag zum Einbau.
- Erledigt: „Void Eclipse Sniper“ ist inzwischen vollständig da (Eintrag oben).

# (2026-12-26, davor): Offene Aufgaben gemerkt, noch nichts angefangen
- Der Nutzer will, dass alle Sitzungen diese Liste sehen: Vault `Rain Catcher/38 Offene Aufgaben.md`. **Kein Auftrag zum Bauen**, erst auf sein Wort warten.
- Ideen: 1. Glacier Brute, drei kleine Sprünge im Körper beim Anrennen und Reiten. 2. Bosse flüssiger machen (Rime Warden, Gulpmaw, Monsoon Queen). 3. Etwas Neues, zuerst Bilder zeigen.
- Nicht getestet: echtes Handy, zwei Spieler und echte Freunde, Controller, Töne anhören.

# (2026-12-26, danach): Skill-Film "New Skills" fertig, im Chat geschickt
- Auftrag des Nutzers: gelernte Skills in einem kurzen Video zeigen, mit Tönen und Effekten, und dabei die Skills verbessern. 22,6 s, 16:9, in Blender gerechnet. Notiz: Vault `Videos/Skill-Film.md`, Bau-Dateien: Vault `Tools/skill-film/`.
- Neu und öffentlich: `video-studio/blender_film/` (Effekte, Nachbearbeitung, `pair_check.py`). Lehren in `wordless-action-film`, `fight-choreo`, `sfx-designer`, `detail-lupe`.
- **Nicht veröffentlichen ohne Ja:** Burg-Teile und Drachen-Grundlage stammen aus dem Paket ohne Lizenz. Rückmeldung des Nutzers zum Film: „das passt“.

# (2026-12-26, zuletzt): Drei neue Skill-Pakete im privaten Vault
- `roblox-hq-skills` (11), `exq-animation-skills` (26), `r6-full-kit` (117 Bewegungen). Beschreibung und Testergebnis: Vault `Tools und Assets.md`. Keine Lizenz: nie in dieses Repo kopieren. Nicht in Studio getestet.
- Erledigt: `check_model.py` aus roblox-hq-skills meldet am neuen Moor Shadow 12 falsch gedrehte Kanten in `Head_Fur`. **Nicht reparieren:** Der Nutzer sagt am 26.12.2026, der neue Wolf ist jetzt im Spiel und bleibt so.

# AKTUELL (2026-12-26, nach der Werwolf-Studie): Neuer Moor Shadow ist fertig zum Einbauen
- Auftrag des Nutzers: „der gefällt mir so gut das ich ihn in mein game jetzt haben will“. Er gibt den Text selbst an die Laptop-Sitzung weiter: Vault `Rain Catcher/36 Neuer Moor Shadow.md`. Anleitung: `Games/RainCatcher/design/bosse_v3/wolf_spiel/EINBAU.md`.
- Fertig: `Modelle/MoorShadowNew/MoorShadowNew.glb` (gleiche Gelenke wie der alte Wolf, alte Attacken), `aufbauen.luau` (prüft den Import), `einbauen_wolf.py` (Kette schwingt, rote Wut; `--out` nimmt alles zurück).
- **Nur am Rechner geprüft, nicht in Studio, nichts hochgeladen, `src` unverändert.** Fehler am Modell repariert die Cloud-Sitzung in `wolf_studie/spiel_wolf.py`.

# (2026-12-26, nachts): Werwolf-Studie fertig, nur zum Anschauen
- Auftrag des Nutzers: Werwolf komplett neu aussehen lassen, „ich will nur sehen“. Bilder im Vault `Monster/Werwolf.md`, Bauprogramm `Games/RainCatcher/design/bosse_v3/wolf_studie/` (README dort).
- **Nicht ins Spiel einbauen.** Der Moor Shadow im Spiel ist unverändert. Nur am Rechner gerendert, kein Roblox-Modell (echtes Haar). Der Nutzer sagt: „Werwolf gefällt mir“ (kein Auftrag zum Einbau).
- Der Einbau der acht neuen Bosse läuft weiter in der Laptop-Sitzung (nächster Abschnitt).

# AKTUELL (2026-12-26, abends): Einbau-Paket der acht neuen Bosse ist fertig, die Laptop-Sitzung baut ein
- Auftrag des Nutzers: Die Sitzung „Rain Catcher Roblox-Simulator“ soll alles bekommen und selbst einbauen. Text zum Einfügen: Vault `Rain Catcher/34 Bosse Einbau.md`. Anleitung: `Games/RainCatcher/design/bosse_v3/roblox/EINBAU.md`, Liste der Uploads: `einbau/HOCHLADEN.md`.
- Fertig: Töne (`toene/`, 8 Dateien), Verbindung zu `BossService` (`einbau/`, Schalter `Config.BOSS_V3`, alle aus), Code-Modell `RainCatcherBossesV3.rbxm`, Prüf-Programm `ImportCheck`. 48 Läufe mit dem echten Spiel-Code am Rechner ohne Fehler. **Nicht in Studio getestet, nichts hochgeladen, `src` unverändert.**
- Reihenfolge am Laptop: Test-Dateien ansehen, Boss-Tore, Pass-Shop, Titel, Ladebild, dann die Bosse, einer nach dem anderen (Drencher zuerst). Nicht veröffentlichen.
- Diese Sitzung ändert am Spiel weiter nichts selbst.

# (2026-12-26, später): Studio-Test der acht neuen Bosse ist vorbereitet
- Auftrag des Nutzers: „Studio-Test vorbereiten“. Ergebnis: acht lokale Test-Dateien im Vault `Modelle/Studio-Test/<Boss> TEST.rbxl`, Anleitung `Ablauf/Boss-Test in Studio.md`, Technik `Games/RainCatcher/design/bosse_v3/roblox/studio_test/README.md`. Nichts hochgeladen, Spiel unverändert.
- Am Rechner geprüft (Mini-Roblox öffnet die echte Datei und spielt ganze Kämpfe). **Noch nicht in Studio getestet.** Der Nutzer oder die Laptop-Sitzung öffnet zuerst „Captain Gumball TEST“, drückt ZUSCHAUEN und schickt den BERICHT.
- Danach, nur mit dem Ja des Nutzers: Modelle, kleine Bilder und Töne hochladen und auf einem echten Handy testen. Die Test-Dateien nie veröffentlichen.

# (2026-12-26): Alle acht Roblox-Proben der Bosse sind fertig (nur am Rechner)
- Drencher, Wreckwalker, Rime Warden, Glacier Brute, Voltara, Gulpmaw, Monsoon Queen und jetzt auch Captain Gumball: je leichtes Modell mit Knochen, echte Bewegungen, Kampf-Logik, Effekte, Cutszenen, Wut-Phase, Tests, Ton und ein Vorschau-Video (einzeln geschickt). Der Werwolf (Moor Shadow) gehört nicht dazu.
- Alles liegt im Vault: `Games/RainCatcher/design/bosse_v3/roblox/<boss>/` (README dort, Abschnitt "Weitere Bosse"), Modelle in `Modelle/<Name>Neu/`. Lehren: `skills/vfx-meister/references/boss-roblox.md` Abschnitt 7 bis 12.
- **Nicht in Studio getestet, nichts hochgeladen, nichts im Spiel.** Der nächste Schritt (Studio-Test am Laptop oder Einbau) braucht das OK des Nutzers. Captain Gumball ist mit 155.363 Dreiecken der schwerste: zuerst auf einem Handy prüfen. Gulpmaw trifft auch gute Ausweicher etwa 1,3-mal je Kampf.

# (2026-12-25, abends): Roblox-Proben der anderen Bosse, einer nach dem anderen
- Der Nutzer hat die Drencher-Probe gut gefunden: "Ja passt dan mach die anderen genauso". Reihenfolge: Wreckwalker (fertig, Video geschickt), Rime Warden (fertig, Video geschickt), Glacier Brute (fertig, Video geschickt), Voltara (fertig, Video geschickt), Gulpmaw (fertig, Video geschickt), Monsoon Queen (fertig, Video geschickt), Captain Gumball (fertig, Video geschickt). Der Werwolf gehört nicht dazu.
- Alles liegt im Vault: `Games/RainCatcher/design/bosse_v3/roblox/<boss>/` (README dort, Abschnitt "Weitere Bosse"). Lehren: `skills/vfx-meister/references/boss-roblox.md` Abschnitt 7 bis 11.
- Regeln bleiben: nichts am laufenden Spiel, nichts hochladen, kein Geld. **Nicht in Studio getestet.**

# AKTUELL (2026-12-25, morgens): alle acht Boss-Filme fertig, Roblox-Probe Drencher fertig (nur am Rechner)
- Filme: Vault `Games/RainCatcher/design/bosse_v3/film/<name>_film.js`, Bewegungen `echt/<name>_moves.py`, Ton `echt/ton_<name>.py`, Notiz „Rain Catcher/27 Bosse neu“. Videos nur im Chat, nicht im Repo. Antwort des Nutzers steht aus. **Nicht im Spiel, nicht in Studio getestet.**
- So entsteht ein Boss-Film: `skills/vfx-meister/references/boss-film.md` und `roblox/vfx-kit/tools/film/boss/boss.sh`.
- Roblox-Probe Drencher **fertig am Rechner** (nur eigene Dateien, das laufende Spiel bleibt unverändert): Vault `Games/RainCatcher/design/bosse_v3/roblox/README.md` (Teile, Einbau, Tests, was nur in Studio geht). Modelle `Modelle/DrencherNeu/{Drencher,Schirm,Riese,DrencherFx}.glb`. Lehren: `skills/vfx-meister/references/boss-roblox.md`. Vorschau-Video verschickt, Antwort steht aus. **Nichts hochgeladen, nicht in Studio getestet.** Nächster Boss: gleiche Werkzeuge, neu sind nur World, Fight, Show.

# AKTUELL (2026-12-25, tiefe Nacht): alle Bosse neu gebaut, jetzt kommen die Filme
- Neue Modelle im Vault: `Modelle/{WreckwalkerNeu,GlacierBruteNeu,VoltaraNeu,GulpmawNeu,MonsoonQueenNeu,CaptainGumballNeu}/`, Bau `Games/RainCatcher/design/bosse_v3/*_neu/` mit `bau/kit.py` (harte Teile) und `bau/ton.py` (Ton-Methode), Figuren `film/<name>.js`, Bilder `film/<name>_bild.js` (`BOSS=arena|studio|lupe|fx`). Je sechs Bilder verschickt, Antwort steht aus. **Nicht im Spiel, nicht in Studio getestet, alte Modelle unverändert.**
- Lehren: `skills/vfx-meister/references/boss-models.md`. `koerper_check.py` kann jetzt auch Bosse ohne Beine.
- Danach: acht Boss-Filme mit echter Bewegung und Ton, einzeln schicken. Der Nutzer hat vor dem Schlafen erlaubt, ohne Zwischenfragen weiterzubauen (kein Geld, keine Uploads, nichts am laufenden Spiel).

# AKTUELL (2026-12-25, nachts): Echte Bewegungen (Skill real-motion)
- Neuer Skill `real-motion`: Aufnahmen laden (`laden.sh`), auf den Boss übertragen (`retarget.py`), Waffenweg berechnen (`waffe.py`), jedes Bild prüfen (`koerper_check.py`).
- Vault `Games/RainCatcher/design/bosse_v3/film/`: `echt/warden_moves.py` (Bewegung), `echt/bewegung.js` (spielt sie ab), `echt/spieler.js` (Spieler), `warden_szene.js` (Arena, Effekte, Kameras; `BOSS=bild` = Standbilder), `echt/ton_warden.py` (Ton). `mensch.js` hat jetzt natürliche Ellbogen (`natur`), Drencher und Warden nutzen sie. Knochen ohne Bild: `BONES=datei node render.mjs …`.
- Warden-Bewegungsfilm (15 s) verschickt, Antwort steht aus. Danach: die acht Boss-Filme auf diese Art, einer nach dem anderen.

# AKTUELL (2026-12-25, abends): Skill detail-lupe, Rime Warden umgebaut
- Neuer Skill `detail-lupe` (Lupe für jedes Teil, `teile_check.py` misst fehlende Arme, leere Griffe, schwebende Teile). Vor jedem Verschicken benutzen.
- Rime Warden: `warden_neu/warden.py` nutzt jetzt `bau/kit.py` (neu: `lock`, `braid`, `fur`, `hand`), Film `film/warden.js` nutzt `film/mensch.js`. Griffe immer mit `now(pose)` rechnen, wenn Ort und Drehung feststehen. Bilder: `BOSS=arena|studio|lupe|fx node render.mjs warden_bild.js out.jpg 0,1,2`. Bilder verschickt, Antwort steht aus. **Nicht im Spiel, nicht in Studio getestet.**
- Danach: Filme für alle acht Bosse, zuerst Drencher.

# AKTUELL (2026-12-25, allerneuestes): Drencher neu, Rime Warden freigegeben
- Neuer Drencher und Flutriese: Vault `Modelle/DrencherNeu/`, Bau `Games/RainCatcher/design/bosse_v3/drencher_neu/` mit Baukasten `bau/kit.py`, Film `film/mensch.js` (Gelenke für jeden Zweibeiner), `film/drencher.js`, Bilder `film/drencher_bild.js`. Bilder verschickt, Antwort steht aus. **Nicht im Spiel, nicht in Studio getestet, altes Modell unverändert.**
- Danach: Filme für alle acht Bosse, zuerst Drencher, dann Wreckwalker und Rime Warden.

# AKTUELL (2026-12-25, neuestes): Rime Warden neu, danach acht Boss-Filme
- Moor Shadow Fassung 2 ist freigegeben. Neuer Rime Warden: Vault `Modelle/RimeWardenNeu/RimeWardenNeu.glb`, Bauprogramm `Games/RainCatcher/design/bosse_v3/warden_neu/warden.py` (bpy), Gelenke, IK und Stoff `film/warden.js`, Bilder `film/warden_bild.js` (`BOSS=arena node render.mjs warden_bild.js out.jpg 0,1,2`). Bilder verschickt, Antwort steht aus. **Nicht im Spiel, nicht in Studio getestet, altes Modell unverändert.**
- Danach: Filme mit Skelett und Ton für Drencher, Wreckwalker, Rime Warden, Glacier Brute, Voltara, Gulpmaw, Monsoon Queen, Captain Gumball, jeden einzeln schicken. Für das Spiel braucht der Warden eine leichtere Fassung (jetzt etwa 83.000 Dreiecke).

# AKTUELL (2026-12-25, später): Moor Shadow Fassung 2 mit echtem Skelett
- Wolf im Film hat jetzt Knochen, weiche Haut und feste Pfoten. Vault `Games/RainCatcher/design/bosse_v3/film`: `wolf.js` (Skelett), `wolf_poses.js` (Posen), `wolf_test.js` (Test), `moor.js` (Film). Antwort steht aus. **Nicht im Spiel, Modell-Datei unverändert, nicht in Studio getestet.**
- Gefällt es: die anderen acht Bosse genauso, einer nach dem anderen.

# AKTUELL (2026-12-25): alle neun Bosse neu, Vorschau
- Entwurf im privaten Vault „Rain Catcher/27 Bosse neu“ (65 Attacken, Eingang, Rage). Moor Shadow als Film mit Ton (66 s), die anderen acht mit je drei Bildern. Antwort steht aus. **Nicht im Spiel, nicht in Studio getestet.**
- Programm im Vault: `Games/RainCatcher/design/bosse_v3/film` (`moor.js` Film, `szenen.js` + `bilder.js` Bilder, `ton_moor.py` Ton, `render.mjs`). Nächster Schritt nach OK: Filme der anderen Bosse, dann ein Boss als Test im Spiel.
- Die 186 Spiel-Töne sind freigegeben, aber noch nicht hochgeladen (vorher fragen).

# AKTUELL (2026-12-24, neuestes): alle Spiel-SFX neu und Paper-Tide-Bilder
- 186 neue Töne für Rain Catcher (9 Bosse mit jeder Attacke, Spieler, Menü, Welt; Regen bleibt) liegen im privaten Vault: `Games/RainCatcher/design/spiel_sfx_v2` (README mit Einbau, `GameSfx.luau`, 12 Ton-Blätter). Hörvideos geschickt, Antwort des Nutzers steht aus. **Nicht hochgeladen, nicht im Spiel, nicht in Studio getestet.** Hochladen nur nach seinem Ja.
- Paper Tide: sechs Vorschau-Bilder (`roblox/vfx-kit/tools/film/paper_tide/stills.js`), Antwort steht aus. Film erst nach OK.

# AKTUELL (2026-12-24, ganz neu): Film The Lamplighter (Lantern Bubble) und vier Sounds
- Film 29 s mit eigenem Ton und vier SFX (dash, landing, water_wave, level_up) geschickt, Nutzer: "Alles passt". Rezepte: `video-studio/shared/sfx_recipes`. Programm: `roblox/vfx-kit/tools/film/lantern_bubble` (`film.js` Film, `stills.js` Bilder, `sfx_moves.js` vier Bewegungen). Nicht für Rain Catcher.

# AKTUELL (2026-12-24, neueste): Skill sfx-designer
- Eigene Sounds aus vielen freien Aufnahmen: `skills/sfx-designer`, Werkzeug `video-studio/shared/sfx_designer.py`, drei Baupläne in `sfx_recipes/`. Hörprobe angehört: „Alle drei passen“.
- Neue Bild-Tricks in `vfx-meister/references/kino-sequenz.md` 2b, noch nicht geübt. Nicht für Rain Catcher.

# AKTUELL (2026-12-24, später): get-references und vibecheck eingebaut
- Beide öffentlich (MIT). Monster-Regeln auch in `roblox-creatures` 1b.
- Rainy Town neu ist als Vorschau fertig (Vault „16 Rainy Town neu“). Die leichte Fassung fürs Spiel baut eine andere Sitzung, hier nicht anfassen.
- Rain-Catcher-Töne: 8 Stück entschieden, Einbau-Werte in der Vault-Notiz „17 Ton-Liste“, noch nicht im Spiel. Für sechs davon fehlen die Originale von Sonniss.
- Boss-Klänge für alle neun Bosse entschieden, frei für Roblox, Einbau-Hinweise in „17 Ton-Liste“, noch nicht im Spiel.
- Offen: Film „Don't Drop The Cake“ (zuerst Humor klären und Vorschau-Bilder).

# AKTUELL (2026-12-24, nachts): Fünf neue Skills eingebaut
- Öffentlich: `art-to-3d-1to1` (GPL). Privat im Vault: `stylized-3d-models`, `rbx-video-reference-match`, `roblox-character-modeling`, `4ghouls-prompter`. Von Sol-loop nur Ideen, jetzt in `bild-zu-3d` Abschnitt 4b.
- Blender in der Cloud: `roblox/blender/cloud_blender.py` ersetzt das Programm `blender` (nur Cycles).
- Noch nicht getestet: Import in Roblox Studio, Haare und Gesicht bei Figuren.

# AKTUELL (2026-12-24, spät): Alle 8 Action-Übungen komplett überarbeitet
- Neu und für jeden Action-Film Pflicht: `film_rt/finish.js` (Bildausschnitt, Bewegungsunschärfe, Treffer mit echten Feuer-Bildern) und der neue Mischer `shared/action_sfx.py` (echte Aufnahmen als Schichten). Skill `wordless-action-film` hat alles.
- Private Ton-Bank bauen: Vault `Tools/jelly-recreations/film_sound_bank.py` (nur lokal, Töne nie ins öffentliche Repo).
- Ablauf: Entwurf in einer Minute mit `BLUR=0`, Streifen ansehen, messen, dann erst 720x1280.
- Nächster Schritt: Nutzer entscheidet über den ersten Film (Idee „Don't Drop The Cake“). Vorher Humor fragen und Vorschau-Bilder zeigen.

# AKTUELL (2026-12-24): Vorschau Schirm-Shop für Rain Catcher
- Fertig: Film (6 s, mit Ton, nur an den Nutzer geschickt) und Bilder für PC und Handy. Vault „Rain Catcher/13 Schirm-Shop“, Dateien in `Games/RainCatcher/design/schirm_shop/`. Im Spiel nichts geändert.
- Stand: EINGEBAUT in Rain Catcher Version 55 (gespeichert, nicht veröffentlicht), Datei `src/ui/UmbrellaFrame.luau` im Vault. Alter Shop = Version 54. Offen: echtes Handy, Controller.
- Lehre für Menü-Vorschauen: das ganze Fenster als `pose(t)` in einer HTML-Seite. Eine Zeit steuert alles, so gibt es Bilder, Film und Handy-Ansicht aus derselben Datei, und die Zeiten lassen sich direkt nach Roblox übernehmen. Kleine Texte im Handy-Bild umrechnen: mindestens etwa 12 Pixel auf dem echten Bildschirm.

# AKTUELL (2026-12-23, ganz neu): Neue Orte mit Menschen geübt
- Drei Orte fertig: drill_market (Nachtmarkt), drill_harbour (Hafen am Morgen), drill_snow (Schneedorf am Abend). Baukästen: `film_rt/places.js`, `places_sea.js`, `crowd.js`. Prüfer: `crowd_check.mjs`, `ray_probe.mjs`.
- Nächster Schritt: Nutzer entscheidet, ob daraus der erste Film wird (Idee und Humor fragen, dann Vorschau-Bilder, OK abwarten).

# AKTUELL (2026-12-23, spät): Üben für den Action-Film ohne Worte
- Fünf Übungen fertig: drill_combo, drill_power, drill_prop, drill_staff, drill_calm (alle 0 Fuß-Rutscher). Neu: `film_rt/anime_look.js` (gezeichnetes Gesicht, Haare, Kleidung), `fight_moves.js`, `shared/action_sfx.py`.
- Reparatur-Runde: neues Prüfwerkzeug `film_rt/motion_check.mjs` misst jedes Bild (Durchdringen, Sprünge, verdecktes Gesicht). Helfer `spread`, `clear`, `smooth` in `action_kit.js`.
- Nächster Schritt: Nutzer sagt, ob weiter geübt wird oder welche Idee (Torte, Drachen, Teddy) ein Film wird. Vor dem Film Humor fragen und Vorschau-Bilder zeigen.

# AKTUELL (2026-12-23, nachts, neu): Action-Filme ohne Worte
- Drei Vorbilder ausgemessen, Skill `wordless-action-film` + `film_rt/action_kit.js` + `shared/action_check.py`, eigene Übung `episodes/practice1` (7 s, Füße geprüft).
- Nächster Schritt: Nutzer wählt eine der drei Ideen (Vault „Videos/Action-Film ohne Worte“). Dann Humor fragen, Ablauf mit Sekunden, 6-8 Vorschau-Bilder, OK abwarten.

# AKTUELL (2026-12-23, nachts): drei Wasser-Bosse für Rain Catcher
- Voltara, Gulpmaw, Monsoon Queen („Tide Lords“): Modelle, Bewegung, Effekte, Kampf-Code, Arenen, Tests und Notizen liegen im Vault (Games/RainCatcher, Monster/, Modelle/). Einbau-Anleitung: Vault „Tide Lords einbauen“. NICHT in Studio getestet, geht nur am Laptop.
- So prüft man ohne Studio: Games/RainCatcher/tools/bosses/run.py spielt die echten Luau-Module (fair = ausweichbar?, motion, setup = Import, arena = Arenen, film = Bilder für den Vorschau-Film), tools/smoke = Server.
- Offen: Töne, Schirm-Bilder, Werte im echten Spiel einstellen.

# AKTUELL (2026-12-23): VFX-Vorlagen gelernt (vor dem ganzen fog1-Film)
- Der Nutzer schickt fertige Roblox-Effekte (.rbxm) und will, dass wir so etwas auf Zuruf 1:1 nachbauen können. 9 Stück gelesen, abgespielt, als Luau nachgebaut und Zahl für Zahl geprüft (nicht in Studio getestet, das geht nur am Laptop). Er schickt vielleicht noch mehr.
- Daraus ist der Skill `vfx-meister` geworden (lernen, nachbauen, selbst entwerfen, üben). Lernbuch mit offenen Punkten: skills/vfx-meister/references/lernbuch.md. 22 neue eigene Bilder in roblox/vfx-kit/textures sind noch NICHT zu Roblox hochgeladen (Laptop).
- Werkzeuge: roblox/vfx-kit/tools/README.md. Originale + Bauteile: Vault Assets/VFX Vorlagen (privat, Rechte unklar).
- fog1: kurze Vorschau ist geschickt, das ganze Video erst nach seinem OK. Vorschau war etwas ruhig: im Film mehr schnelle Momente.

# AKTUELL (2026-12-23): fog1 FERTIG
- „Every Night, The Fog Takes One House“, 1:58, 24 fps, 1080x1920, Video + Cover + Texte an den Nutzer geschickt, wartet auf Feedback. Texte: video-studio/episodes/fog1/beschreibung.md. Cover: still.mjs scene_fog1.html cover 1080 1920 + thumbnail_free.mjs.
- Endschnitt: 2827 Bilder, curves 0/0 0.12/0.15 0.3/0.36 0.6/0.65 1/1, saturation 1.15, Ton alimiter 0.72 bei 192 kHz. Ergebnis -16 LUFS, keine Standbilder.
- film_gate: Tempo weiter ROT (0.00-0.01), der Film ist bewusst ruhig. Falls der Nutzer ihn zu langsam findet: nächste Story mit mehr schnellen Momenten planen, nicht nur schneiden.
- Gelernt: Bilder vor dem Endschnitt groß ansehen (Dosenrand kam durch die Hand, 269 Bilder neu). Zahl in cam() der Standbilder ist eine Brennweite: größer = näher.

# AKTUELL (2026-12-23): neue Roblox-Story fog1
- Plan: video-studio/episodes/fog1/STORY.json (Nora 11, Teddy 6, Tallow Hill). Schritt 1 (Story) OK, Schritt 2 (6 Vorschau-Bilder, episodes/fog1/preview) an den Nutzer geschickt, OK bekommen. Schritt 3 (kurze Vorschau, 44 s: Haken, Dosentelefon, Baumhaus im Nebel, Leiter, vergessene Straße, 'Say my name') gebaut: make_vo.py, gen_sfx.sh, make_audio.py, film.js. Am 2026-12-23 geschickt, wartet auf OK. film_gate meldet Tempo ROT (sehr ruhig): im ganzen Film mehr schnelle Momente (Flucht aus dem Fenster, Namen-Finale). Danach Schritt 4: ganzer Film (Szenen in film.js/make_vo.py/make_audio.py ergänzen), Cover, Titel, Texte.
- Neu bauen (in video-studio): make_vo.py ../../voices -> shared/visemes.py -> shared/caption_align.py -> film_rt/caps_group.py -> gen_sfx.sh -> make_audio.py -> film_rt/foot_check.mjs -> film_rt/render_film.mjs episodes/fog1 24 864 1536 3 (1.3-1.6 s pro Bild), Endschnitt wie phone1.
- Figur `nora_home` = Nora mit Hausschuhen (char_sdf.py nora_home), room() schaltet um. Augen ganz zu: face mit lid 0 UND low 1.
- Technik: film_rt/set_fog1.py (Set + Licht Nacht/Tag), props_fog1.js (Bär, Dosen, roter Faden), scene_fog1.html (Bilder), stage.js mit `dry: true` = echter Nebel (S.fog). Backen ca. 19 Min. (README). Die Schnur ist ROT, damit man sie überall sieht.
- Noch offen für den Film: Mom + Postbote bauen, Schulheft, Namen an den Türen, leeres Grundstück ('vc:lot') bei Tag prüfen.
- phone1 (unten) ist fertig und kam gut an.

# AKTUELL (2026-12-22): Roblox-Story phone1
- Plan: video-studio/episodes/phone1/STORY.json (Ada 12, Finn 7, Stadt Harrow Bend). Baukasten: video-studio/film_rt (README lesen).
- Alle 4 Schritte FERTIG (2026-12-23): Video 1:48 (24 fps, 1080x1920), Cover, Titel und Texte an den Nutzer geschickt. Texte: episodes/phone1/beschreibung.md. Warten auf sein Feedback.
- Neu rendern: README in film_rt; Bilder liegen NICHT in Git (ca. 70 Min. mit 3 Workern). Endschnitt mit Aufhellung: ffmpeg curves 0/0 0.12/0.16 0.3/0.385 0.6/0.68 1/1 + saturation 1.22, Ton mit alimiter 0.72 bei 192 kHz, letzte 3 schwarze Bilder weglassen (2598 Bilder).
- Gelernt: fall() braucht `lie` (Höhe im Liegen), sonst versinken Figuren im Boden; Kamera bei Landungen nicht auf Bodenhöhe. film_gate.py bei langen Videos in 36-s-Teilen laufen lassen (Speicher).
- voice1 und film3d nicht ändern (andere Sitzung).

# Übergabe an den nächsten Chat (Stand 2026-12-01, alle 3 Meme-Videos fertig)


**Feuer und Gletscher (02.01.2027): FERTIG im Baukasten.** `rim` mit `style` fire und frost sieht jetzt so aus, `"look": "puff"` = altes Aussehen. Fertige Luau-Dateien im Vault (`rim_Flame_*`, `rim_Glacier_*`, PC und Handy). Offen, nur am Laptop und mit Ja: 7 neue Bilder hochladen, in Studio und auf echtem Handy ansehen. **Treffer (02.01.2027): FERTIG im Baukasten**, Baustein `hit` (Magie, Feuer, Eis; PC und `"phone": true`), vom Nutzer abgenommen („Passt“). Der alte `burst` bleibt liegen, für Neues nicht mehr nehmen. Luau im Vault: `Auren/PC` und `Auren/Handy`, `hit_*`. Offen, nur am Laptop und mit Ja: Bilder hochladen, Studio, echtes Handy. **Ton dazu (02.01.2027): gebaut**, `hit_magic/fire/ice`, je 3 Fassungen, Rezept `sfx_lib/hits.py`, fertige OGG im Vault `Assets/Eigene Toene/fertig/`, vom Nutzer abgenommen („Passt“). Ton zusammen mit `fx:Emit()` starten. Hochladen nur am Laptop und mit Ja.
**Schatten-Auren (02.01.2027): beide gewählt („Beide aber mach A bisschen kleiner“) und eingebaut:** Tinte = Stil `shadow`, Ranken = Stil `tendrils`, fünf Stufen, PC und Handy, 20 Luau-Dateien `rim_Ink_*`, `rim_Tendrils_*` im Vault, Wert für Wert geprüft. Alles in `roblox/vfx-kit/ideas/shadow/README.md`. Fünf Bilder noch nicht hochgeladen, nicht in Studio getestet. Feuer-Aura: von hinten repariert. Nächster offener Punkt: Sturm, Stern und Heilig haben noch den alten Look (erst Bilder zeigen).
## Auftrag des Nutzers (2026-11-30)
3 sehr lustige Videos aus aktuell viralen Memes: **Karate-Katze**, **Bizeps-Herz**, **Frutiger Aero**; human-speak erlaubt; Humor: viel. Nutzer war ein paar Stunden weg.

## Stand
- **meme1** „In Our Town, Every House Has a Karate Cat… Ours Is Orange“ (0:51) — FERTIG, im Branch `videos` (meme1.mp4, meme1_thumbnail.jpg, meme1_beschreibung.md). Kontrast 152 (vorher dragonegg1: 100).
- **meme2** „In Our Town, You Never Say I Love You. You Flex It.“ (0:43) — FERTIG, im Branch `videos`. Schwächen (Lektion im Skill): Kalender-Szene Leo von hinten, Sticker über Untertitel.
- **meme3** „In Glossbrook, Everything Has to Shine. Even the Dog.“ (0:45) — FERTIG, im Branch `videos`. Hook-Check 10/10.
- Cover + Beschreibungen (Titel, YouTube-Text, TikTok-Text, Kommentar zum Anpinnen) für alle 3 sind im Branch `videos`.
- Rendern: `./build.sh episodes/<ep>` im Hintergrund (ohne kurzes timeout!), ~45 min pro Video. Danach Kopie nach Branch `videos` (git worktree).

## Neu gebaut (alles im Repo, siehe Skills)
- Block-Figuren: Ellbogen + Bizeps + FLEX-Posen (`o.elbows`, `o.muscles`, `FLEX.bicepHeart/doubleBiceps/noodle`), Gesicht `'sleep'` (body-motion).
- Tiere: beast-Modi rear/punch/kick/loaf/lick (creature-craft); Karate-Posen für Block-Katzen in meme1.
- `gloss_kit.js` (Frutiger-Aero-Glanz), `contact_sheet.py`, frame_kit polstert Ein-Punkt-Rahmen, Cover-Tools nehmen Folge + Text.
- Look `looks/meme-town.json` für die Meme-Videos.
- NEU 2026-12-01: Skill **motion-presets** (`shared/motion_presets.js`): 10 Auftritts-Arten für Sticker (`anim: 'auto'`), Federn, `land()`, `decay()`. Beim nächsten Video benutzen!
- NEU 2026-12-01: Skill **impact-fx** (`shared/impact_fx.js`): Anime-Treffer, Hit-Stop, Combo, Schreibmaschine, Glitch, Spotlight, Blitze, Standbild. Beim nächsten Video passende Momente damit machen.
- NEU 2026-12-01: Skill **storytime-comedy**: Witz-Timing (Reaktions-Nahaufnahme + 0,8–1,5 s Stille), `film_gate.py` (Diashow-Check, läuft in build.sh), `breakdown.py` (Vorbild-Videos messen), Maler-Looks oil/pointillism/impression/fresco.
- NEU 2026-12-01: **Stimm-Check** `shared/voice_check.py` (librosa): meldet, wenn der Erzähler anders klingt. Vor dem Bauen einmal `pip install librosa`.
- NEU 2026-12-01: **genaue Untertitel** `shared/caption_align.py` (faster-whisper), läuft automatisch in build.sh.
- NEU 2026-12-01: **Hook edit-check** prüft jede Code-Änderung sofort (Plugin 1.11.0 + .claude/settings.json).
- Higgsfield: nur für Thumbnails neuer Videos, solange die Gratis-Credits reichen (8,5 übrig). Kein Abo.

## Neuer Kanal: Tech-News-Dokus (StickStory-Pack, 2026-12-01)
- Nutzer will einen Tech-News-Kanal (lange 16:9-Videos) mit dem hochgeladenen Paket StickStory-Pack.zip. Eingerichtet in /home/user/stickstory/StickStory-Pack (nur in dieser Cloud-Sitzung! Die ZIP ist nicht im Repo – Skill-Repo ist öffentlich, Paket ohne Lizenz). Stufe 1 (Kategorien) gezeigt, Status in 02-videos/STATUS.md des Pakets.
- GESICHERT im PRIVATEN Repo **sucuke4-cell/tech-kanal** (2026-12-01). Neue Sitzung: Repo tech-kanal anhängen, `bash 00-setup/setup.sh`, dann MASTER-PROMPT.md ab der Stufe in 02-videos/STATUS.md. Fertige Videos dieses Kanals dort speichern (nicht im öffentlichen Skill-Repo).

## Als Nächstes
- Nutzer erinnern: Memes schnell posten (Trends verfliegen), KI-Label einschalten.
- Rückmeldung des Nutzers zu den 3 Videos abwarten → Kritik in Skills, nicht neu rendern.
- Vor jedem neuen Skript nach Humor fragen. Nutzer erinnern: claude.ai Plugins „Synchronisieren“.

## Stand 2026-12-01 (Branding)
- Tech-Kanal Branding fertig: tech-kanal/branding (Profilbild, Banner, Wasserzeichen, kanal-texte.md). Wartet darauf, dass der Nutzer die Accounts anlegt.
- Danach weiter: Stage 4 (Länge + Render-Schätzung) für "The End of Free AI" — vorher fragen: neuer Blickwinkel ok? echte Gesichter erlaubt? Humor-Frage stellen.
- TAGEBUCH-REGEL (Nutzer 2026-12-01): Jede Sitzung liest am Anfang Memory + uebergabe.md + entscheidungen.md (+ tech-kanal/02-videos/STATUS.md) und schreibt nach jedem größeren Schritt einen datierten Eintrag hier rein, dann commit + push.

## 2026-12-01 (neue Sitzung, Tech-Kanal)
- Repos meine-claude-skills + tech-kanal angehängt, alles gelesen, setup.sh neu gestartet.
- "The End of Free AI": Stage 4 gezeigt (Längen-Menü, Empfehlung 8 min, Rendern ca. 40–100 min) — tech-kanal/02-videos/end-of-free-ai/length.md.
- Gefragt: Blickwinkel ok? echte Gesichter? Humor (nein / ein bisschen / viel)? → Antworten abwarten, dann Stage 5 (Skript).
- 2026-12-01: Antworten: 8 min, Blickwinkel ok, keine echten Gesichter, Humor ein bisschen. Nutzer will vorher 4 weitere Themen wählen (insgesamt 5 Videos), geht gleich schlafen. Themenliste gezeigt.
- 2026-12-01: Nutzer wählt nur 2 weitere Themen: 5 (Abo-Preistreppe) und 7 (Chips/Strom/RAM) → 3 Videos. 4 Stimmproben geschickt (tech-kanal/stimmproben/); offene Fragen: Länge + Humor Video 2/3, Stimme, Logos.
- 2026-12-01: Nutzer gefallen die 4 Standard-Stimmen nicht → 8 andere Kokoro-Stimmen als Proben geschickt.
- 2026-12-01: Stimme gewählt: am_onyx. Noch offen: Länge/Humor Video 2+3, Logos ja/nein.
- 2026-12-01: Alles geklärt: 3 Videos à 8 min, Humor ein bisschen, Stimme am_onyx, echte Logos (Wikimedia). Nutzer schläft → Claude baut durch (1 → 2 → 3).
- 2026-12-01 Nacht: Recherche Video 2+3 fertig, Skripte für alle 3 geschrieben, Stimme Video 1 läuft (am_onyx, Tempo 0.9). Neuer Baukasten im tech-kanal-Repo (Rex-Studio, Kassenbon, Handy, Diagramme). Logos von Wikimedia.
- 2026-12-01 ~06:00: VIDEO 1 „The End of Free AI“ FERTIG (7:38) + 3 Thumbnails + Upload-Texte + Quellen → tech-kanal Branch `videos`, Ordner end-of-free-ai/. Video 2 rendert, Video 3 Stimme läuft. Lektion: während eines Renders nie Root/Kit ändern (render_long bündelt pro Abschnitt neu) → render_bundle.sh.
- 2026-12-01: VIDEO 2 „$8, $20, $200“ FERTIG (7:40) → tech-kanal Branch videos/ai-subscriptions. Video 3 rendert.

## Stand 2026-12-01 ~07:00 (Tech-Kanal Byte Receipts) — ALLE 3 VIDEOS FERTIG
- 1) "The End of Free AI" (7:38) · 2) "$8, $20, $200: What Do AI Subscriptions Really Buy?" (7:40) · 3) "Why AI Can't Stay Cheap: Chips, Power and Memory" (7:50).
- Abgelegt im privaten Repo tech-kanal, Branch `videos`, je Ordner: mp4, thumb1-3.jpg, upload-texte.md (Titel, Beschreibung mit Kapiteln, TikTok-Text, Kommentar), Quellen, Stimme.
- Stimme am_onyx, echte Logos (Wikimedia), keine echten Gesichter, Rex als Moderator, Humor ein bisschen.
- Bekannte Schwächen (nicht neu gerendert, im Skill story-pipeline als Lektion): manche Szenen 1-2 s leer am Anfang, einzelne lange Szenen.
- Als Nächstes: Rückmeldung des Nutzers abwarten (Änderungen nach Minute:Sekunde, Stage 10). Nutzer erinnern: KI-Stimme/KI-Inhalt beim Hochladen kennzeichnen, Quellen in die Beschreibung.
- 2026-12-01: Nutzer: Stimme am_onyx zu entspannt → alle 3 Videos neu mit energischerer Stimme. 6 Proben geschickt (tech-kanal/stimmproben2), Wahl offen.
- 2026-12-01: Nutzer: nur die Stimme ändern, Skript bleibt. 12 weitere Proben geschickt (tech-kanal/stimmproben3, Nr. 7–18).
- 2026-12-01: Nutzer: Stimme NICHT schneller, nur eine andere Stimme (Tempo bleibt 0.9). 14 Proben im gleichen Tempo geschickt (tech-kanal/stimmproben4).
- 2026-12-01: Nutzer will gleiche Geschwindigkeit wie in den Videos, nur eine menschlichere Stimme. Volles Kokoro-Modell (natürlicher als int8) geladen, 8 Proben im Video-Tempo geschickt (tech-kanal/stimmproben5). Wahl offen.
- 2026-12-01: Nutzer mag fenrir, aber mit weniger Akzent → 5 Varianten (Mischungen) geschickt (tech-kanal/stimmproben6).
- 2026-12-01: Stimme gewählt: fenrir original (A). Alle 3 Videos werden mit fenrir neu vertont und neu gerendert (sonst alles gleich).
- 2026-12-01: ALLE 3 Videos mit Stimme fenrir neu gerendert (7:14 / 7:25 / 7:52), sonst gleich; Kapitelzeiten in upload-texte.md angepasst; Branch videos aktualisiert. Wartet auf Rückmeldung.
- 2026-12-01: Komplettes Paket zum Posten an Nutzer geschickt (3 Videos + Thumbnails + Upload-Texte). Nächstes: Nutzer postet; danach Statistik/Rückmeldung abwarten.
- 2026-12-01: TikTok-Clips (Hochformat, 51–60 s) aus allen 3 Videos gemacht und geschickt; Werkzeug make_vertical.py im tech-kanal-Repo; auch im Branch videos.
- 2026-12-01: Nutzer will die ganzen Videos auf TikTok → jedes Video in 3 Teile (Hochformat, 2–3 min, 'PART 1/3') geschnitten, 9 Clips + TikTok-Texte geschickt; Branch videos/tiktok-parts.
- 2026-12-01: Nutzer: TikTok bleibt bei 3 Teilen (4-Teile-Schnitt abgebrochen).
- 2026-12-01: TikTok-Cover (Hochformat) für alle 9 Teile gemacht und geschickt.


## 2026-12-01 – Kanal „Rook Survives“ (2D-Survival, Sitzung vom 29.11.–01.12.)
- Kanal angelegt vom Nutzer: Name **Rook Survives**, Profilbild, Banner, Bio, Playlist „60 Days Survival Stories – Rook Survives“. Brand-Dateien: `video-studio/rook2d/brand/`.
- Folge 1 **„60 Days Trapped in an Abandoned Subway Station“** v2 FERTIG (9:01, 16:9) und vom Nutzer auf YouTube hochgeladen (öffentlich, keine Premiere; Beschreibung mit Kapiteln, max. 5 Hashtags, Rest in Tags). Dazu TikTok **Part 1/3, 2/3, 3/3** (ganze Geschichte in Teilen) + 3 Highlight-Clips.
- Code + Regeln: Skill `rook-2d-studio`, Ordner `video-studio/rook2d/` (engine.js, rigs2.js, audio_kit.py, story_check.py, tts.py, render.cjs, parts.py, clips.py; Folge in `episodes/rook01_subway/`). Fertige MP4s sind NICHT im Repo (zu groß, gitignored) – der Nutzer hat sie auf dem Handy.
- Feedback des Nutzers zu v1 (alles im Skill umgesetzt): Rook muss beim Laufen seitlich / beim Klettern von hinten zu sehen sein; Wasser-Geräusche zu laut; Tage dürfen nie ohne Grund springen (Montagen, Countdown, Pebble rennt → Rook folgt sofort).
- Als Nächstes: Folge 2 planen (neuer Ort, z. B. Bunker / eingefrorenes Einkaufszentrum; Rook + Pebble bleiben). Vorher: Humor-Frage stellen, Plan vorstellen, Stimme bleibt bm_lewis 0.88.

## 2026-12-01 – Rook Survives, Folge 2 (neue Sitzung)
- Repo angehängt, Memory + Tagebuch + Entscheidungen + Skill rook-2d-studio gelesen, Kokoro-Modell neu geladen.
- 3 Ort-Ideen für Folge 2 gezeigt (1. eingefrorenes Einkaufszentrum im Schneesturm, 2. versiegelter Bunker mit Luftfilter-Countdown, 3. Hochhaus in einer überfluteten Stadt). Serienfaden: der unbekannte Zettel-Schreiber aus Folge 1 hinterlässt auch hier Spuren.
- Gefragt: welcher Ort, Humor (nein / ein bisschen / viel), Plan ok? → Antwort abwarten, erst dann bauen.
- 2026-12-01: Nutzer: NOCH NICHT bauen, erst wenn er es sagt. Wunsch: mehr Details, WIE Rook überlebt (echte Aufgaben), plus Allgemeinwissen zum Lernen → Regel „Real survival + learning“ im Skill rook-2d-studio. Kokoro-Modell liegt in .models/. Offen: Ort + Humor.
- 2026-12-01: Nutzer wählt Ort 1 (eingefrorenes Einkaufszentrum) + Humor „ein bisschen“. Szenen-Plan mit Überlebens-Aufgaben + Tipp-Karten: video-studio/rook2d/episodes/rook02_mall/PLAN.md. Warte auf „Ja“ zum Bauen.
- 2026-12-01: Nutzer sagt „fang an“. Folge 2 gebaut bis zum Rendern: Skript (22 Szenen, 14 SURVIVAL-TIPP-Karten, 10:33 min, Stimme bm_lewis 0.88), 9 neue Hintergründe (bg.js), scenes.js, Ton (sound.py), Thumbnail, Titel/Beschreibung. Kontrollbilder geprüft und Fehler sofort behoben (Taschenlampe nach Tag 35 → Knicklicht, schwarze Kamera-Ränder, liegender Rook schwebte, lange Untertitel). Rendern läuft parallel in 4 Teilen (neu: shared/render_par.sh). TikTok-Schnitte: nach „Would you have turned it on?“ (4:12) und „Nobody comes… What would you do?“ (8:27).
- 2026-12-01: Erstes Rendern: ein Teil stürzte ab (Kamera-Fehler an einem Satzübergang) → Video war 1 min zu kurz; gefunden durch Längen-/Bildzahl-Check, Ursache behoben + Absicherungen. Hintergrund-Check: dunkle Kino-Szenen wirkten leer → Kino + Campingladen detailreicher und heller, Ton-Wächter strenger (Stimme ≥ 8 dB über Musik bei 95 %). Komplettes Neu-Rendern läuft. Danach: Ton drauf, Endkontrolle, TikTok-Teile, Dateien an Nutzer.
- 2026-12-01: FOLGE 2 „60 Days Trapped in a Frozen Shopping Mall“ FERTIG: 10:35, 16:9, -14,8 LUFS, 14 Survival-Tipps, Hintergrund-Check 7 % (ok), Stimme ≥ 8 dB über Musik. TikTok Part 1/3 (4:12), 2/3 (4:15), 3/3 (2:08). Thumbnail + Titel_und_Beschreibung.txt. Alles an den Nutzer geschickt. MP4s liegen nur in der Cloud-Sitzung (zu groß für GitHub, > 100 MB) – Nutzer muss sie herunterladen.
- Als Nächstes: Rückmeldung des Nutzers abwarten → Kritik in den Skill, nicht neu rendern (außer er will es). Idee für Folge 3: der Zettel-Schreiber („See you at the next one“) – vorher wieder 3 Orte + Humor-Frage.
- 2026-12-01: Nutzer wollte noch TikTok-Cover → 3 Cover (1080×1920) gemacht und geschickt (episodes/rook02_mall/covers.html, TikTok_Cover_Part_1-3_von_3.jpg). Regel im Skill: Cover künftig immer gleich mit den Teilen liefern.

## 2026-12-01 – Neue Sitzung: Mogging-Video (mog1)
- Memory + Tagebuch + Entscheidungen gelesen, offene Serien gezeigt (Rook 3, Shadow Shift 4, blaue Tür, 41 Aboard, Drachen Teil 2, Memes).
- Nutzer will stattdessen ein sehr lustiges Video über den TikTok-Trend Mogging / Mog-Battles (human-speak erlaubt, Humor viel). Plan geschrieben: `video-studio/episodes/mog1/PLAN.md`. Warte auf OK, dann bauen.
- 2026-12-01: Nutzer: „es passt, fang an“. mog1 gebaut: Skript (17 Szenen, 94 s, Stimmen Wes/Thorne/Nana/Greg + Erzähler am_adam), Stadt Chiselton (Platz mit Kinn-Statue, Mog-Off-Bühne), Wes' Zimmer mit Spiegel, eigener Phonk-Beat (`foley.phonk`), AURA-Anzeige, Anime-Treffer bei „DOUBLE MOG“, Sepia-Rückblick „1974“. 3 Runden Kontrollbilder → Fehler behoben (Publikum vor der Bühne, Pfosten vor Gesichtern, Kamera im Spiegel, gesenkte Köpfe). Lektionen im Skill story-video-studio + music-library. Cover `mog1_thumbnail.jpg`, Texte `beschreibung.md`. Komplett-Rendern läuft.
- 2026-12-01: **mog1 FERTIG** „In Chiselton, Every Argument Is Settled With a Mog Battle…“ (1:34, -14,2 LUFS, Hook-Check 10/10). Im Branch `videos`: mog1.mp4, mog1_thumbnail.jpg („HE TRAINED FOR THE MOG BATTLE… / MOGGED BY GRANDMA“), mog1_beschreibung.md. An den Nutzer geschickt. Bekannte kleine Schwächen (nicht neu rendern): Spracherkennung versteht 3 kurze Wörter schlecht (Akzent), Film-Gate gelb wegen viel Lila (Bühne), Flimmern am Bücherregal (room_kit).
- Als Nächstes: Rückmeldung des Nutzers abwarten → Kritik in Skills. Erinnern: Trend schnell posten, KI-Label einschalten.

## 2026-12-01 – Neues Video: Scam-Anruf-Komödie (scam1)
- Nutzer schickte ein Vorbild-Video (deutsch, KI, indische Scammer-Familie, Geldzähler auf der Stirn, „Scam-Bootcamp“) und will eine eigene, sehr lustige Story über indische Scammer mit indischem Akzent + viel Recherche für Witze.
- Analyse gemacht (Bilder 1/s + Transkript mit faster-whisper). 6 Stimmproben mit indischem Englisch (Kokoro hm_omega/hm_psi/hf_alpha/hf_beta, auch britisch) geschickt: video-studio/out/stimmproben_scam/ (nicht in git).
- Plan: `video-studio/episodes/scam1/PLAN.md` — Scammer „Steve“ (Raju) ruft die falsche Oma an und verliert; Witz über die Masche, nicht über Inder; echter Schutz-Tipp am Ende. Wartet auf OK + Stimmwahl.
- 2026-12-01: Nutzer: Akzent in den 6 Proben zu schwach („viel mehr“). Neue Proben (Englisch): „Stark“ = englische Laute mit indischen Lauten getauscht (t/d → ʈ/ɖ, r → ɾ, v/w → ʋ, ð → d, əʊ → oː, eɪ → eː; Kokoro is_phonemes), „Sehr stark“ = englischer Text in Hindi-Schrift (Devanagari), gelesen von der Hindi-Stimme (lang 'hi'). Proben: hm_omega, hm_psi, hf_alpha. Wahl offen.
- 2026-12-01: Stimme gewählt: Stark 1 (hm_omega). human-speak erlaubt. Plan v2 mit mehr indischem Flair geschrieben (PLAN.md), zeigt dem Nutzer, wartet auf OK.
- 2026-12-01: Nutzer: Phonk in mog1 war kein echter Phonk → Regel im Skill music-library. Musik für scam1: Vorschlag echte freie Tracks (Nutzer lädt bei Pixabay Music herunter) statt Code-Musik. Wartet auf Antwort.
- 2026-12-01: Nutzer schickte 3 Pixabay-Tracks (Phonk sub_clair, Bollywood + Comedy ikoliks_aj) → video-studio/music/ mit LIZENZEN.md, Werkzeug foley.music_track(). mog1 v2: nur der Ton neu (echter Phonk + Comedy-Track), Bild unverändert (kein Neu-Rendern nötig). Dabei Fehler gefunden + behoben: Sprechzeile 'final' wurde von der Master-Tonspur final.wav überschrieben → build.sh stoppt jetzt bei solchen Namen. mog1 v2 an Nutzer geschickt, Branch videos aktualisiert.
- 2026-12-01 (Nacht): Nutzer: scam1 „passt, fang an“, geht schlafen. scam1 gebaut (15 Szenen, 1:52, Stimme Stark 1 für Raju/Chef/Mama/Chai-Verkäufer, Mabel bf_lily, Papagei af_sky; echte Tracks Comedy/Bollywood/Phonk). 4 Runden Kontrollbilder: Monitor vor Rajus Gesicht → Monitore zur Seite + feste Frontkamera rajuCam; Dampf-Wolken raus; Telefonhörer verdeckte Gesichter → nur Hand am Ohr; lange Schilder abgeschnitten → eigenes bigSign. Komplett-Rendern läuft (Log im Scratchpad).
- Neue Wünsche des Nutzers (erst PLÄNE zeigen, nicht bauen): meta1 (Figuren wissen, dass sie in einer Story sind), crew1 (deutsches Video über Straßen-Slang-Clique, Held passt nicht rein – Claude-Änderungen: kein Schimpfwort/verstecktes Schimpfwort, kein „amına koyayım“, Xatar-Song nicht im Video wegen Urheberrecht), tome1 (von Black Clover inspiriert, eigene Welt). Pläne: episodes/meta1|crew1|tome1/PLAN.md. Offen: OK + Humor-Frage für alle drei, deutsche Stimme (Piper) für crew1.
- 2026-12-01: Nutzer schickte 'C1_klar_resample.mp3' (8 s) – das ist KEIN Beat, sondern unser eigener Erzähler aus temple1 (am_adam +6 Halbtöne). Gedeutet als: deutsche Stimme soll so ähnlich klingen, männlich. Piper TTS installiert, 4 deutsche Modelle in video-studio/voices/piper/ (nicht in git), 6 Männer-Proben geschickt (thorsten normal / +4 / +6 Halbtöne, thorsten_emotional amused +3, karlsson +2, pavoque +3): video-studio/out/stimmproben_deutsch/. Wahl offen; Deutschrap-Beat fehlt noch.
- 2026-12-02: Nutzer: deutsche Stimme soll GENAU unser Erzähler sein (am_adam 0.82 +6 st), nur auf Deutsch. Geht: Kokoro liest deutsche Lautschrift (tokenizer.phonemize(text,'de'), is_phonemes=True), alle Laute im Modell vorhanden. 3 Proben geschickt (1 = genau wie immer, 2 = Tempo 0.9, 3 = deutsches R ʁ statt ɾ). Wahl offen. Piper-Proben damit überholt.
- 2026-12-02: Nutzer: deutsche Stimme darf NICHT amerikanisch klingen. Lösung: Chatterbox Multilingual (MIT, kostenlos, CPU) klont den Erzähler aus voices/narrator_ref.wav (14 s am_adam-Zeilen aus mog1) und spricht echtes Deutsch. Werkzeug shared/german_voice.py, eigene Python-Umgebung /home/user/venv_cb (torch 2.6 CPU, ~3 GB, muss in neuer Sitzung neu installiert werden; Befehl steht im Skript). Gemessen: Tonhöhe 184 Hz (Erzähler 179 Hz), Spracherkennung sagt 'Deutsch'. ~10 min pro Satz auf CPU (während eines Renders). 3 Proben geschickt (normal / lebhafter / ruhiger). Wahl offen.
- 2026-12-02 (Nacht): Container-Neustart hat alle Hintergrund-Arbeiten abgebrochen (scam1 bei Bild 3077/3353, deutsche Stimmen bei Satz 2). Neu: RESUME=1 ./build.sh … rendert nur fehlende Bilder (render.mjs überspringt fertige). Alles neu gestartet: Warteschlange scam1 → meta1 → tome1, parallel crew1-Stimmen (Piper + Chatterbox VC). Deutsche Stimme v2: Piper spricht Deutsch, Chatterbox VC macht daraus unseren Erzähler (v1 Klon-TTS brauchte ~1 h pro Satz).
- 2026-12-02: Fehler im Werkzeug gefunden: Effekt-Einblendungen (freezeFrame, typewriter, glitch) blieben nach ihrer Szene bis zum Videoende stehen (scam1: 'STEVE #14'-Rahmen ab 0:10). Fix: storyTools.begin() setzt alle impact_fx-Ebenen in jedem Bild zurück. scam1 wird ab 0:10 neu gerendert (nach meta1 + tome1 in der Warteschlange). Lektion im Skill impact-fx.
- 2026-12-02: **meta1 FERTIG** (1:05, Englisch). Im Branch `videos` (meta1.mp4, Cover, Beschreibung) und an den Nutzer geschickt. Kleine Schwäche (nicht neu rendern): Spracherkennung hört „Juno! The sky has a button!“ als „this guy has a button“.
- 2026-12-02: crew1: deutscher Erzähler fertig (Chatterbox-Klon). Hörprüfung: „Stille.“ war Kauderwelsch, „Alle waren bereit.“ unverständlich → Text verlängert („Und dann war es totenstill.“, „Alle waren bereit für die Klärung.“), je 3 Versuche (SEED) und der klarste wird genommen. Kontrollbilder: im Kreis der „Klärung“ sah man 4× nur Rücken → neues Werkzeug frame_kit.clearView (Skill auto-frame); Schuh-Einstellung zeigte nur Hose → behoben. tome1 rendert (~55 %), danach scam1 ab 0:10.
- 2026-12-02: **tome1 FERTIG** „The Book That Chose Nobody“ (1:17). Im Branch `videos` + an den Nutzer geschickt. Hinweis: Branch videos war lokal veraltet (origin/videos-Ref alt) → vor dem Ausliefern immer `git ls-remote origin videos` prüfen. crew1: „bereit“/„stille“ ersetzt (beste von 3 Versuchen), „morgen“ neu formuliert („hatte … gebügelte Hemden an“), Cover out/crew1_thumbnail.jpg („HIER WIRD ALLES IN DER GRUPPE GEKLÄRT… / DANN KAM JONAS 😭“). scam1 wird ab 0:10 neu gerendert.

## 2026-12-02 — scam1 geliefert
- scam1 fertig gerendert und in Branch videos (8a5da7a). QA-Hinweise geprüft: 60 s = Bildschirm-Insert (Raju spricht aus dem Off, gewollt), 81 s = kurzer Dip beim Türknall (gewollt), "twenty thousand"/"No, Mummy" = Akzent-Fehlhörer von Whisper, klingt richtig.
- Lektion: Warteschleife `while pgrep -f 'build.sh episodes/scam1'` findet sich selbst (der Suchtext steht in ihrer eigenen Kommandozeile) → hängt ewig. Stattdessen `pgrep -f '[b]uild.sh episodes/scam1'` oder auf eine .done-Datei warten.
- crew1 läuft jetzt (Log im Scratchpad crew_build.log).
- crew1 Render brach bei ~82 s ab: Schnitt-Zyklus-Index wurde negativ (Schnitt 0,06 s vor der Zeile). Mit Math.max(0, …) behoben, Lektion in cuts-and-camera/SKILL.md, Render mit RESUME=1 neu gestartet.

## 2026-12-02 (morgens) — Batch komplett: meta1, tome1, scam1, crew1 geliefert
- crew1 fertig (1:51, deutsch), in Branch videos (66613e2) und an den User geschickt. Alle 4 Videos des Batches sind damit geliefert.
- Offene Punkte für Feedback: crew1-Erzähler „bereit…Klärung“ und „gebügelte“ leicht undeutlich; Einstellung bei 0:14 etwas voll (Emre halb verdeckt); Xatar-Song nicht drin (User kann ihn als TikTok-Sound selbst drunterlegen); ASR-Fehlhörer in meta1/tome1/scam1 klingen beim Hören richtig.
- Nächster Schritt: auf Feedback des Users warten; alte Videos nicht neu rendern, sondern Skills verbessern.

## 2026-12-02 (neue Sitzung) — Beschreibungen + Repo-Zugriff
- Nutzer bat um die Beschreibungen für meta1, tome1, scam1, crew1 → aus Branch `videos` (`*_beschreibung.md`) gezeigt, nichts geändert.
- Technik-Lektion: Sitzung war ohne dieses Repo gestartet → Lesen per git clone ging, push gab 403 („not in this session's authorized repository set“). add_repo ohne ausdrückliche Erlaubnis des Nutzers wird blockiert; nach „Ja, häng das Repo an“ klappte add_repo (access: push) + register_repo_root. Tipp an den Nutzer: neue Sitzungen am besten direkt mit diesem Repo starten.
- Offen: Humor-Frage fürs nächste Video; Vorschlag: neues „In This Town…“-Video + Zusammenschnitt (compilation-maker).

## 2026-12-02 — hare1: Hasen-Meme „Patrick“ nachgebaut (stumm)
- Nutzer schickte das bekannte Meme (Junge ruft „Patrik!“, Feldhase steht aufrecht auf dem Sofa, bekommt Kohl) und wollte es GENAU so, aber in unserem Stil, OHNE Ton (er legt in TikTok den Original-Sound drunter). Humor: nein.
- Analyse: Bild 2/s + Ton (Pausen-Messung): 8 Rufe bei 0,0 / 5,5 / 8,7 / 15,0 / 19,3 / 22,1 / 25,8 / 30,0 s; echtes Bild bis 30,9 s. Plan: episodes/hare1/PLAN.md. Vorbild-Video NICHT im Repo (fremd, Repo öffentlich).
- Neu: shared/hare_kit.js (Feldhase, Prüfstand episodes/_haretest), Lektionen im Skill creature-craft. Szene ohne build.sh (kein Ton → kein VO-Ablauf): render.mjs direkt + ffmpeg `-an`.
- 5 Runden Kontrollbilder: Hase orange/„Schoko-Osterhase“ → graubraun + feines Sprenkelfell + vibrance 0.12; Glupschaugen + weißes „Lächeln“ raus; Kamera landete im Hasen → Kamera hängt am Kopf; Junge zu groß; Kohl-Arm zeigte vom Hasen weg (armL statt armR).
- FERTIG: hare1.mp4 (32 s, ohne Tonspur), Cover, Beschreibung im Branch `videos` (3a25065). Kontroll-Version mit Original-Ton (hare1_sync_check.mp4) nur an den Nutzer geschickt, nicht im Repo.
- Offen: Rückmeldung des Nutzers (passt der Mund zu „Patrik!“?). Wichtig beim Posten: Sound ab 0:00.

## 2026-12-02 (abends) — Neuer Kanal geplant: Schlaf-Videos → 2 neue Skills
- Nutzer will einen eigenen Kanal mit KI-Schlaf-Videos (wie im Tutorial „Sleeping Videos Made Me Generational Profit ($250/Day)“, Sanji Nai-Chien). YouTube blockt Downloads → Nutzer schickte 17 Bildschirmaufnahmen (4 doppelt), alle transkribiert (faster-whisper) + Bilder ausgewertet. Video ist auch Werbung für Higgsfield (kostet Credits).
- Inhalt: 3-Signal-Regel für Nischen (viele Suchen + wenig Konkurrenz + Wachstum) → Rain+Fireplace, Cozy Jazz, Fantasy Worlds; 3 goldene Bild-Regeln (Fenster-Regel, ein Story-Anker, keine Menschen); nahtlose Schleife mit fester Kamera; Ton = Ambience + Klavier; Cover 2–4 Wörter; 1,5–3 h; Titel = Versprechen + (No Mid-Roll Ads) + Szene + Zweck; Mid-Rolls AUS, Pre-Roll AN, KI-Label JA.
- NEU: Skills **sleep-channel** (Strategie, Risiken: YouTube-Regel gegen Massen-KI-Inhalte) und **sleep-loop-studio** (Produktion). Werkzeuge: shared/loop_kit.js (alles periodisch → nahtlos, getestet), shared/ambience.py (Regen/Feuer/Wind loop-sicher), shared/sleep_assemble.sh (Naht-Check, Stunden-Länge ohne Neu-Kodieren, −24 LUFS). Querformat: setupStage({W:1920,H:1080}) + LANDSCAPE=1 für render.mjs. Plugin-Version 1.12.0.
- Offen: Nutzer entscheidet: kostenlos (unser 3D-Code) oder Higgsfield (Credits); Nische + erste Szene; Klavier-/Jazz-Tracks muss der Nutzer bei Pixabay laden; Kanalname. Wie liefern wir mehrere GB große Dateien (nicht in git)?

## 2026-12-02 (abends) — Schlaf-Kanal „Cozy Nights Ambience“: Video 1 (sleep1) FERTIG
- Nutzer: kostenlose Variante, Nische Regen + Kamin, 1,5 h, Lieferung per Google Drive; dann „ein Kanal für alle Nischen“ → Name Nr. 3 **Cozy Nights Ambience** (erst 5–8× Regen + Kamin, dann Jazz/Fantasy …). Klavier-Track vom Nutzer: „Dreaming of Sun“ (leberch, Pixabay) → music/ + LIZENZEN.md.
- sleep1: A-Frame-Dachzimmer, dreieckiges Fenster mit Regen + nebligem Wald, Kamin links, Bett mit schlafender Katze (atmet), Nachttischlampe. 24-s-Loop (loop_kit), Naht-Check 0,95. Ton: ambience.py (Regen am Fenster + Kamin) + Klavier mit 45 s Regen-Pausen, −24 LUFS.
- Fehler unterwegs: (1) MEIN sed-Kommentar hat in story_kit.js `const renderer/scene` verschluckt (alle Videos kaputt!) → sofort behoben + gepusht; gleiches Muster nochmal in sleep1 → code_guard.py hat es gefunden. Lektion: Kommentare nie per sed ans Zeilenende hängen. (2) Dach-Flächen falsch gedreht → als Quads aus Eckpunkten gebaut. (3) Leuchtender Punkt im Fenster = Spiegelung des Feuers im glänzenden Glas → MeshBasicMaterial. (4) Cover-Text verdeckte den Kamin → Text oben links (shared/sleep_cover.py).
- Lieferung: Chat-Upload max 400 MiB, Drive-Connector kann keine großen Videos → sleep1_1_5h_xs.mp4 (350 MiB, 470k Video + 64k Audio) an den Nutzer geschickt; 3 Cover (a/b/c) geschickt; Titel + Beschreibung als Google Doc im Drive-Ordner „Cozy Nights Ambience“ + episodes/sleep1/beschreibung.md. HQ-Version (1,3 GB) nur im Container (out/, geht beim Neustart verloren).
- Offen: Feedback des Nutzers zu sleep1 + welches Cover; nächstes Video (neue Szene, z. B. Holzhütte im Schnee mit Kamin oder Regen auf Glasdach).
- 2026-12-02: Nutzer wollte das Video in Google Drive. Drive-Connector nimmt Datei-Referenzen (sha256:…:Pfad), aber max. 10 MB → Logo, Banner, 3 Cover + Beschreibung liegen im Drive-Ordner „Cozy Nights Ambience“, das Video (350 MiB) nur per Chat-Datei (Nutzer: herunterladen → Teilen → Drive, oder direkt zu YouTube).
- 2026-12-02: Profilbild + Kanal-Banner gebaut (shared/sleep_brand.py): Mond-Logo (wie auf den Covern), Banner mit Titel im sicheren Bereich. Offen: Feedback zu Logo/Banner/Video 1, Cover-Wahl.
- 2026-12-02 (spät): Ton von Video 1 neu. Nutzer: Code-Regen unrealistisch, Regen zu laut, Feuer nicht hörbar. Nutzer schickte Pixabay-Sounds mit Musik drin (Kamin+Klavier von juliush, Regen von turning_pages). Erst Spektral-Trennung (HPSS) → Nutzer: klingt wie „Handy mit Wasser drin“. Dann neue Methode shared/clean_ambience.py (echtes Hochband über ~2,6 kHz unverändert + weicher Rausch-Körper) → Hörprobe 7 „war gut“ = freigegebener Mix. 45-s-Pausen waren 18 dB zu leise → Pausen auf 8 s. Video 1 v2 (371 MiB, Naht 1,10, −24 LUFS) an den Nutzer geschickt. Offen: Feedback zu v2; Video 2 (neue Szene).
- 2026-12-02: Nutzer: Regen „ganz wenig“ lauter → Regen 0.6 → 0.75 (+2 dB), Video 1 v3 geschickt.

## 2026-12-02 (Nacht) — spin1: Spinning-Rad-Tanz-Meme nachgebaut (stumm) + neuer Skill dance-rig
- Nutzer schickte ein 9,5-s-Meme (Typ im Neon-Tanktop tanzt stehend auf dem Spinning-Rad, Edit-Look mit Farbsprüngen + Glitzer), wollte es 1:1, ohne Ton (TikTok-Sound), und einen neuen Skill für Bewegungen. Humor: nicht gefragt (1:1-Nachbau, wie hare1).
- Analyse: 5,45 s echtes Bild, 125 BPM (erster Schlag 0,19 s), Blöcke: tief gebeugt / aufrecht / tiefer / aufrecht mit Drehung / tief.
- NEU: Skill **dance-rig** + shared/rig_kit.js (Skelett mit Knien/Ellbogen, 2-Knochen-IK: Füße auf Pedalen, Hände am Lenker; beat/pump/phases; spinBike). Szene episodes/spin1. Fehler unterwegs: alles weiß überstrahlt (Licht/Bloom/DOF zu stark), Oberkörper zu flach, Farbwechsel färbte Shirt pink → behoben, Lektionen im Skill.
- FERTIG: spin1.mp4 (6 s, ohne Ton), Cover, Beschreibung → Branch videos; spin1_sync_check.mp4 nur an den Nutzer. Offen: Feedback.
- 2026-12-02: Nutzer wollte Po-Wackeln 1:1 → twerk() + Pobacken mit Nachwackeln in rig_kit, Kamera mehr von hinten; spin1 v2 + Cover in videos, geschickt. code_guard prüft jetzt auch die geteilten Kits (Kommentar-Falle 3× heute).
- 2026-12-02: Nutzer: TikTok-Abspann-Ton am Ende weg → spin1 auf 5,45 s gekürzt (Ende des Original-Bilds), Version mit Sound (Ton bis 5,45 s, ausgeblendet) + stumm geschickt; videos aktualisiert.

## 2026-12-02 (Nacht) — pigeon1: „Mommy“-Tauben-Meme nachgebaut (stumm)
- Nutzer schickte 36-s-Meme (Taube mit Menschenlippen singt „Mommy … it's permission to go poop“, rosa Herzen/Glitzer, Wort-Untertitel; am Ende Werbung für die KI-App „Cantina“ + TikTok-Abspann). 1:1 gewünscht, ohne Ton.
- Analyse: Wortzeiten (faster-whisper) + Lautstärke pro Bild → Lippen bewegen sich zum echten Gesang; Herz alle 5 s (1,25/6,25/…), rosa Blitz danach (3,2/8,2/…), Kamera rückt näher. Werbung + Abspann NICHT übernommen, Video endet bei 30,0 s.
- NEU: shared/pigeon_kit.js (Taube + wiederverwendbare Menschenlippen lips()), Effekte als 2D-Canvas über dem 3D-Bild; Lektionen in creature-craft. Kommentar-Falle zum 4. Mal → Hook hat sie diesmal sofort gemeldet.
- FERTIG: pigeon1.mp4 (30 s, stumm) + Cover + Beschreibung → Branch videos; pigeon1_sync_check.mp4 nur an den Nutzer. Offen: Feedback.

## 2026-12-03 — Nächster Batch gewählt (für eine NEUE Sitzung)
- Nutzer wählte 4 Story-Ideen: (1) Haustiere sprechen an Heiligabend, (2) Geschenke zeigen die Liebe, (3) eine Minute Gedanken hörbar, (4) Schneemänner werden nachts lebendig. Details: video-studio/ideas/batch-2026-12-03.md.
- Humor-Frage für alle 4 noch OFFEN → in der neuen Sitzung zuerst fragen, dann Pläne zeigen, dann bauen.
- Noch offenes Feedback: hare1, spin1 (v2 + gekürzt), pigeon1, Schlaf-Video 1 v3, Kanal-Logo/Banner.

## 2026-12-03 — Neue Sitzung: Weihnachts-Batch (4 Story-Videos) — Pläne fertig, warten auf OK
- Repo mit Schreibrechten angehängt, Test-Push (dry-run) ok. Memory, uebergabe.md, entscheidungen.md, ideas/batch-2026-12-03.md gelesen.
- Humor gewählt: 1 Pets viel · 2 Gifts nein · 3 Thoughts viel · 4 Snowmen ein bisschen.
- Pläne geschrieben (neue Städte + Figuren, Namen gegen alte Videos geprüft): episodes/pets1 (Bellmere, Toby + alter Hund Barnaby), gifts1 (Lanternby, Sadie + Preston), thoughts1 (Quillford, Dev + Otis), snow1 (Frostbury, Gus + schiefer Schneemann Wobbles) — je PLAN.md.
- Musik: nur echte Tracks aus video-studio/music (Comedy, Dreaming of Sun, Fireplace piano). Echter Weihnachts-Track fehlt (optional: Nutzer lädt einen bei Pixabay).
- Nutzer schläft ein paar Stunden. Bauen ERST nach seinem OK zu den Plänen. Danach Reihenfolge 1 → 2 → 3 → 4, Kontrollbilder vor jedem Komplett-Rendern, Lieferung in Branch videos (vorher git ls-remote origin videos + Fetch mit explizitem Refspec), jedes Video im Chat schicken.
- 2026-12-03: Nutzer: „du kannst ruhig anfangen mit alles zu erstellen“ (geht schlafen) → Bau-Freigabe für alle 4, Reihenfolge 1→2→3→4.
- 2026-12-03: pets1 gebaut: Skript (14 Szenen, 74 s, 11 Stimmen inkl. am_santa für Opa), NEU shared/pet_kit.js (sprechende Block-Haustiere mit Menschenlippen aus visemes.json: Hund/Katze mit Brauen + Lidern, Papagei, Goldfisch im Glas, Hamster im Rad), city_kit makeWorld({snow}). 3 Runden Kontrollbilder → behoben: Tiere zu klein (frameOn polstert kleine Köpfe → eigene petCam/cuCam), Brauen verkehrt (alter Hund sah böse aus), Couchtisch vor Toby, Arme vor Gesichtern, blaue Fliesen statt Schnee, gespiegelter Zettel. Komplett-Rendern läuft.
- 2026-12-03: gifts1 gebaut (Skript 11 Szenen, 68 s, ohne Humor; Laternen-Stadt Lanternby, Schulsaal, Sadies Küche, Prestons Villa; Liebes-Zahl als goldene Sticker, Zähler 1 → 9.999; gestrickte, schiefe Mütze als eigenes Modell). 3 Runden Kontrollbilder → behoben: Nell von hinten, Kind verschwand hinter dem Erwachsenen-Küchentisch (→ Hocker + Sessel, Lektion im Skill interiors), Mütze schwebte, Zahl über Sadies Gesicht, gespiegelter Zettel. Uhrzeiger in pets1 lagen in einer Ebene (Flimmern um Mitternacht) → behoben. Warteschlange: pets1 → gifts1 rendern.
- Neue Lektionen: creature-craft (sprechende Haustiere, Brauen, petCam), interiors (Kinder + Möbel).
- 2026-12-03: thoughts1 gebaut (69 s, Humor viel; Quillford: Hochzeit + Bürgermeister auf dem Platz, Diner, Klassenzimmer mit Kinder-Tischen, Flur, Musikraum, Mensa; Gedankenblase als Sprite + roter Minuten-Timer, Gedanken-Stimmen mit Echo). Kontrollbilder → behoben: Blase zu groß, Statisten vor Gesichtern, Ramona von hinten, dunkler Musikraum, Köpfe von hinten auf der Fensterbank.
- 2026-12-03: snow1 gebaut (68 s, Humor bisschen; Frostbury/Pinecone Lane, Tag + Nacht, Veranden mit Lichterketten, Feuerwache mit Glocke). NEU shared/snow_kit.js (lebende Schneemänner: Stock-Arme mit IK aus dance-rig, schief, umfallen, hüpfen, schmelzen + Pfütze), city_kit Schnee. Kontrollbilder → behoben: Schneemänner leuchteten, Kopf abgeschnitten, Kinder verdeckt, Feuer/Truck nicht im Bild.
- Rendern: Wächter-Skript (Scratchpad runner.sh, setsid) rendert pets1 → gifts1 → thoughts1 → snow1 nacheinander, macht nach Abbruch mit RESUME=1 weiter (Hintergrund-Aufgaben werden nach 2 h beendet). Lektion: pkill -f mit einem Suchtext, der auch in anderen Befehlen steht, beendet die falschen Prozesse.
- 2026-12-03: **pets1 FERTIG** (1:14, -14,3 LUFS, Hook 9/10, Film-Gate grün) → Branch videos (240cab4: pets1.mp4, Cover, Beschreibung) und an den Nutzer geschickt. Kleine Schwächen (nicht neu rendern): 0,25-s-Reaktionseinblendungen von Toby (Lektion in cuts-and-camera), Whisper hört „dies“ statt „dyes“, ein geschriener „DUCHESS!“. gifts1 rendert.
- 2026-12-03: Lektion: Satzanfänge wurden abgeschnitten (leise „Sh“/„J“ unter der Schnitt-Schwelle) → make_vo in gifts1/thoughts1/snow1 korrigiert (Schwelle 0,004, 100 ms Vorlauf), Lektion im Skill voice-emotion. gifts1-Rendern dafür neu gestartet (am Ende der Warteschlange, runner2.sh). code_guard erkennt jetzt auch „// … const x =“. Reihenfolge jetzt: thoughts1 → snow1 → gifts1.
- 2026-12-03: **thoughts1 FERTIG** (1:10, -14,6 LUFS, Hook 9/10) → Branch videos (374cd2a) + an den Nutzer geschickt. Film-Gate rot wegen wenig schneller Bewegung (ruhige Otis-Szene, kein Bildfehler) → Lektion in storytime-comedy. snow1 rendert, danach gifts1.
- 2026-12-03: **snow1 FERTIG** (1:08, -14,3 LUFS, Film-Gate grün) → Branch videos (ac3a347) + an den Nutzer geschickt. Hook war 4/10 → nur die ersten 4,5 s neu gerendert (Text ab Bild 0, sofortige Kopfdrehung, Zoom-Schnitt) und 0,35 s vorne abgeschnitten (Stimme sofort) — Lektion im Skill hook-lab. gifts1 rendert als letztes.
- 2026-12-03: **gifts1 FERTIG** (1:09, -14,3 LUFS, Hook 9/10) → Branch videos (5f59735) + an den Nutzer geschickt. „She started“-Meldung war Fehlalarm (Einzelzeile + Ausschnitt aus final.wav werden richtig erkannt) → Korrektur im Skill voice-emotion. Film-Gate rot = ruhige, emotionale Geschichte (gewollt).

## Stand 2026-12-03 (morgens) — Weihnachts-Batch KOMPLETT
- Alle 4 Videos fertig, im Branch `videos` (mp4 + Cover + Beschreibung) und im Chat geschickt: pets1 (Haustiere sprechen an Heiligabend, 1:14), thoughts1 (Gedanken 1 Minute laut, 1:10), snow1 (Schneemänner, 1:08), gifts1 (Geschenke zeigen Liebe, 1:09).
- Neue Werkzeuge: shared/pet_kit.js, shared/snow_kit.js, makeWorld({snow}), code_guard erkennt mehr Kommentar-Fallen.
- Neue Lektionen in: creature-craft, interiors, dance-rig, cuts-and-camera, voice-emotion, storytime-comedy, hook-lab.
- Als Nächstes: Feedback des Nutzers abwarten → Kritik in die Skills, alte Videos NICHT neu rendern. Erinnern: vor Weihnachten posten, KI-Label einschalten, claude.ai Plugins „Synchronisieren“.
- Offen von früher: Feedback zu hare1, spin1, pigeon1, Schlaf-Video 1 v3, Kanal-Logo/Banner.

## 2026-12-03 (nachmittags) — side1: „From side ta side“-Duo-Meme nachgebaut (stumm)
- Nutzer schickte ein 13,5-s-TikTok (zwei Leute Schulter an Schulter, Selfie, singen „From side to side … they make me wanna shake my body side to side“, Nagel-Gesten, LED-Decke lila/grün) und wollte es 1:1, notfalls mit TikTok-Sound.
- Analyse: Liedzeilen aus den TikTok-Untertiteln (0–3,2 / 3,4–4,3 „Wait, hold on“ / 4,4–6 „He is real fine“ / 6–6,8 „She fine“ / 7,4–9,7 / 10–13,3), 125 BPM (erster Schlag 0,13 s), Gesangs-Lautstärke pro Bild → voice.json. Vorbild-Video NICHT im Repo.
- Gebaut: episodes/side1 (zwei eigene Block-Figuren mit Caps, Brillen, Zöpfen, Goldketten, langen Nägeln; Wippen auf den Takt, Gesten nach den Zeilen, Mund aus der Lautstärke, Text oben „From side ta side“; keine TikTok-Oberfläche kopiert). Fehler unterwegs: Kamera zu nah, Arme links/rechts vertauscht, Nägel zeigten nach unten → Lektion in dance-rig.
- FERTIG: side1.mp4 (13,5 s, ohne Ton) + Cover + Beschreibung → Branch videos (63d8a20); side1_sync_check.mp4 (mit Original-Ton) nur an den Nutzer. Beim Posten: Sound ab 0:00. Offen: Feedback.

## 2026-12-03 (Abend) — Cozy Nights Ambience: Video 2 (sleep2, Regen-Hütte) FERTIG + neuer Skill real-rain
- Szene: Blockhütte mit Leseecke (Sprossenfenster 3×2, Kamin rechts, Ohrensessel, Bücherregale, Lampe), alter BLOCK-Hund schläft auf dem Teppich (Nutzer: „mach den Hund eckig“ → pet_kit talkingDog old, Lippen aus). Ton: juliush „Fireplace + Soft Piano“ als Hauptebene + echter Regen (turning_pages, bereinigt) leise.
- Nutzer: Regen „so echt wie möglich, eigene Skills dafür“ → NEU Skill **real-rain** + shared/rain_kit.js: Tropfen auf Glas als Linsen (Post-Pass, Pixelgrößen), rutschende Tropfen mit Spuren durch beschlagenes Glas, beleuchtete Regenfäden in 3 Ebenen, Laterne im Nebel, Spritzer. Lektionen: Hintergrund hinter dem Fenster muss hell/beleuchtet sein; viele 1-px-Fäden zerfallen bei der Kompression → weniger, klarere, beleuchtete Fäden; Lieferung HEVC 24 fps 530k.
- Fixes: creature_kit beast 'loaf' (Beine blieben in der Luft), code_guard prüft jetzt auch Shader-Zeilen (Kommentar-Falle in GLSL → schwarzes Bild).
- Geliefert: Video 2 (383 MiB) + 3 Cover + Hörprobe im Chat; Cover + Beschreibung im Drive-Ordner. Angebot: HQ-Version in 4 Teilen, falls Regen schärfer gewünscht. Offen: Feedback.
- 2026-12-04: Nutzer: Regen-Ton klang „übertönt“/künstlich → Recherche (NASA-Regenakustik, Minnaert-Blasen) → NEU shared/rain_synth.py (körnige Tropfen statt Rauschen, Scheiben-Ticks, Pfützen-Plinks, Rinnen-Tropfen, Böen, Raumklang). Nutzer: „wow, gefällt mir wirklich sehr“ → Video 2 v2 mit neuem Regen (AMB 0.8 unter juliush-Klavier) geschickt. Ab jetzt Standard-Regen-Ton für alle Schlaf-Videos.

## 2026-12-04 — Cozy Nights Ambience: Video 3 (sleep3, „Rainy Christmas Eve“) FERTIG
- Wohnzimmer (warmer Putz), Weihnachtsbaum mit funkelnden Lichtern (loop-sicher), Geschenke, Strümpfe + Girlande am Kamin, Block-Katze schläft auf dem Teppich, Regen + Laterne draußen (real-rain). Ton: rain_synth.py (seed 11) + „Dreaming of Sun“ (leberch) mit 8-s-Pausen.
- Geliefert: Video (382 MiB) + 3 Cover im Chat; Cover + Titel/Beschreibung/Tags/Kommentar im Drive-Ordner. Playlist „Rain & Fireplace“.
- Lektion: beim Ersetzen mehrzeiliger Ausdrücke (Textur über 2 Zeilen) die Folgezeile mit ersetzen; code_guard fand den Syntaxfehler.

## 2026-12-04 — Video 3 v2: mehr Weihnachtsstimmung (Nutzer: „da fehlt noch die Weihnachtsstimmung, da muss viel mehr rein“)
- Neu in sleep3/scene.js: Lichterketten (4× unter den Deckenbalken, um das Fenster, Kaminsims, Bücherregal; jede Birne funkelt loop-sicher), Türkranz mit roter Schleife über dem Kamin, Kerzen + 2 Laternen auf dem Fensterbrett, Weihnachtsstern-Pflanze, Couchtisch mit Adventskranz (4 brennende Kerzen), Plätzchenteller, rote Tasse Kakao mit Dampf, Weihnachtsmütze für die Katze, wärmeres Licht.
- Ton: rain_synth + leises Kaminknistern (fire_clean 0.4) im Bed, Musik wie v1.
- Neue Cover a/b/c aus dem v2-Bild.
- Musik v2: Weihnachts-Piano von atlasaudio (Pixabay #636516, vom Nutzer geschickt) → music_xmas.wav = Xmas-Piano 2× + Dreaming of Sun 1× (je 4 s Fade-in, 7 s Fade-out, 8 s Pause). Mix AMB_VOL 0.8, MUSIC_VOL 1.0, −24,3 LUFS, Naht 1,55.
- Geliefert 2026-12-04: out/Cozy_Nights_Ambience_Video3_Rainy_Christmas_Eve_v2.mp4 (384 MiB) + 3 Cover im Chat; im Drive „Video 3 v2 – Cover A/B/C“ + „Video 3 v2 – Titel & Beschreibung“ (neuer Musik-Credit). Text auch in video-studio/episodes/sleep3/beschreibung.md.
- 2026-12-04 v3 (Nutzer: „Musik leiser, damit der Regen besser raussticht“): nur neu zusammengebaut, Bild gleich. Mix AMB_VOL 1.0 (vorher 0.8), MUSIC_VOL 0.55 (vorher 1.0) → Musik ca. 7 dB leiser im Verhältnis zum Regen, −24,2 LUFS. Datei out/Cozy_Nights_Ambience_Video3_Rainy_Christmas_Eve_v3.mp4 + Hörprobe im Chat.
## 2026-12-04 — chad1: Schwarz-Weiß-„Gigachad“-Edit nachgebaut (stumm)
- Nutzer schickte einen 8-s-Edit (fotorealistische S/W-Bilder eines Muskel-Bart-Manns, harte Schnitte auf den Beat, Wisch-Blur, Blitze, ab 6,2 s rosa getönt) und wollte ihn 1:1 „genauso gut“. Claude: echter Foto-Look nur mit KI-Bildern (Credits) → Nutzer wählte **kostenlos 3D-Stil**.
- NEU shared/chad_kit.js: eigener Bodybuilder aus Marching-Cubes-Metaballs (glatte Haut, Brust/Sixpack/V-Form, Bart/Haare als eigene Hüllen). Schnittliste per Szenen-Erkennung (16 Schnitte), Edit mit CSS-S/W, rosa Duoton, Blitzen, Bewegungsunschärfe. Lektionen in creature-craft.
- Ehrliche Grenze: Gesichter wirken wie Knete/Skulptur, nicht wie Foto. Angebot an den Nutzer: KI-Fotos-Version, wenn gewünscht.
- FERTIG: chad1.mp4 (8 s, ohne Ton) + Beschreibung → Branch videos; chad1_sync_check.mp4 (mit Original-Ton) nur an den Nutzer.
- 2026-12-04: Nutzer: „mach es nochmal aber einfach wie immer in unseren Style“ → **chad2** im Block-Stil: neues Shirt `bare` in avatars_block (oben ohne, Brust/Sixpack gezeichnet), 3D-Brust-/Schulterplatten, 3D-Block-Bart, gleicher S/W-Edit mit allen 16 Schnitten + rosa Ende. FERTIG: chad2.mp4 (8 s, stumm) + Beschreibung → Branch videos, Sync-Check nur im Chat. Lektion in fine-details.
- 2026-12-04: Nutzer fragte nach der besten TikTok-Uhrzeit → Studien 2026 verglichen (werktags 18–21 Uhr, Fr 18 Uhr, So vormittags; eigene Daten in TikTok Studio wichtiger). Posting-Plan bis 23.12. erstellt: video-studio/posting-plan-2026-12.md (Memes zuerst, Weihnachts-Videos 15.–23.12., pets1 am 23.12.).
- 2026-12-04: Nutzer hat alle älteren Videos schon gepostet, offen nur chad2 + pets1/gifts1/thoughts1/snow1 → Plan: chad2 04.12. 18:00, thoughts1 08.12., snow1 11.12., gifts1 17.12., pets1 23.12. (posting-plan-2026-12.md). Angebot: Lücken mit neuen Videos füllen.
- 2026-12-04: Trend-Recherche (Memes der letzten Monate) → video-studio/ideas/trends-2026-12.md, 7 Vorschläge an den Nutzer (Top: Huss Huss Huss / „In this town everybody goes out partying except me“). Auswahl offen; vor Story-Skripten Humor-Frage.
- 2026-12-04: Nutzer will alle Trends. Claude: 4 Meme-Nachbauten (Huss Huss Huss, Black Cat Clapping, Snow Leopard, Du bist gut genug → Original-Videos nötig) + 6 Storys (Nihilist Penguin, Punch Monkey, Kiss-Cam, Agenten-Casting, Mars Incident, Pinksmas). Echte-Personen-Memes nur als eigene Figuren-Version (Entscheidung). Wartet auf Videos + Humor-Antworten.

## 2026-12-04 — Trend-Batch: cat1 („Black Cat Clapping“) FERTIG
- Nutzer schickte Original-Videos (Katze Green-Screen, „Gut genug“-Musikvideo); Schneeleopard raus; Huss Huss Huss = eigene Story; Humor entscheidet Claude; human-speak erlaubt.
- cat1: stehende Block-Katze (animal:'cat'), Menschenhände mit Fingern/Daumen, Grinse-Lippen (pigeon_kit), große gelbe Augen, Küche mit Futternapf. Fehler unterwegs: Katze zu dunkel/zu nah, Deko-Augen unsichtbar auf dunklem Fell, Klatsch-Hände vor dem Gesicht, Schnürsenkel an den Beinen. FERTIG: cat1.mp4 (6,4 s, stumm) + Cover + Beschreibung → Branch videos.
- Als Nächstes: „Gut genug“-Nachbau (eigene Block-Figur statt Sänger), dann Pläne für 7 Storys (Huss-Story, Pinguin, Affe, Kiss-Cam, Agenten-Casting, Mars Incident, Pinksmas).
- 2026-12-04: **gut1 FERTIG** („Gut genug“-Musikvideo nachgebaut, eigene Block-Figur, S/W, Bühnen-Studio mit 3 Lichtkegeln, Bildschirmen, Tänzern, Mund aus der Gesangs-Lautstärke). 13,6 s stumm + Cover + Beschreibung → Branch videos. Als Nächstes: Pläne für 7 Storys.
- 2026-12-04: Pläne für 7 Trend-Storys geschrieben (episodes/party1, penguin1, punch1, kisscam1, agent1, mars1, pink1 → PLAN.md; Humor von Claude gewählt). Wartet auf OK des Nutzers.
- 2026-12-04: Nutzer: Katze „mehr Details, nicht komplett 1 zu 1“ → cat1 v2: kurze Beine, Fell-Bauch, Fell-Textur, Schnurrhaare, Schwanz, asymmetrische Gesten wie im Original (Arm weit auf + anderer angewinkelt, Winken, nach vorne gebeugt mit Pfote am Mund, Drehung mit Arm raus). Ersetzt im Branch videos. Lektion in creature-craft. Nutzer hat OK für alle 7 Storys gegeben → Reihenfolge party1, pink1, dann Rest.
- 2026-12-04: Nutzer-OK für alle 7 Storys. **party1** (Huss-Huss-Story, Glowmont) gebaut: Party-Straße mit Lasern/Schaum/Oma-DJ/Polizeihund, leerer Platz bei Nacht, Arena mit Anzeigetafel; Kontroll-Stills geprüft. Gefundene Fehler: Arena überstrahlt (Licht runter), schwarzes Rechteck für 2 Frames = NaN-Pixel im Haar-Material, vom Bloom aufgeblasen → **NaN-Schutz-Pass in world_kit.setupComposer** (gilt jetzt für alle Videos) + Lektion in glitch-guard. Wort-Check (final_check) kennt jetzt Zahlen bis 999 und klangähnliche Schreibungen (huss/huzz). Voll-Render läuft.
- 2026-12-04: **pink1** (Pinksmas, Lumenbrook) gebaut: Häuser mit Erkerfenstern + Stimmungs-Baum (gold/blau/rot/pink, leuchtet heller je mehr Lia ihn versteckt: Decke, grün sprühen, Schrank mit Lichtspalten), Noahs Haus genau gegenüber. Fehler unterwegs: Glasscheibe (Physical) spiegelte den Himmel → alles weiß (Scheibe weg), Fenstersprossen vor Gesichtern, Lia sah wie ein Junge aus (jetzt lange Haare + Wimpern + Rouge), Kamera im Kopf beim Über-die-Schulter-Shot. Render wartet hinter party1.
- 2026-12-04: **party1 FERTIG** → Branch videos (Video, Cover, Beschreibung) + im Chat geschickt.
- 2026-12-04: Alle übrigen Storys gebaut + Kontroll-Stills geprüft: **penguin1** (neues penguin_kit, Nordlichter aurora() in sky_kit), **punch1** (Affen: animal kind 'monkey', SHIRTS.fur), **kisscam1** (Jumbotron zeigt live eine 2. Kamera per Render-Target, Kiss-Cam-Rahmen als Overlay), **agent1** (Casting-Halle, Laser, Tresor, Mrs. Tilda), **mars1** (Livestream-Overlay, Mars = Sandkasten, Zoom-raus-Enthüllung). Lektionen in creature-craft, mood-skies, interiors, storytime-comedy, auto-frame.
- Render-Kette (abgekoppelt, nacheinander): pink1 → penguin1 → punch1 → kisscam1 → agent1 → mars1 (je Folge wartet auf "QUEUE DONE <vorherige>" in render.log). Danach je: fertiges MP4 prüfen, Cover (NOHUD-Still + thumbnail.mjs), Branch videos, im Chat schicken.
- 2026-12-04: Nutzer: Katze soll den Zuschauern die Hand geben, nicht nach links → cat1 v3: Katze bleibt frontal, rechte Pfote nach vorne in die Kamera (Handschlag-Bewegung). Neu gerendert (stumm), Branch videos ersetzt, Sync-Kopie nur im Chat. Lektion in dance-rig.
- 2026-12-04: **pink1 FERTIG** → Branch videos + Chat.
- 2026-12-04 ~20:50 UTC: Container-Neustart hat die Render-Kette abgebrochen → neu gestartet als ein Skript (chain_all.sh im Scratchpad: penguin1 → punch1 → kisscam1 → agent1 → mars1, überspringt fertige). Falls wieder abgebrochen: Skript neu anlegen und starten.
- 2026-12-04: **penguin1 FERTIG** → Branch videos + Chat.
- 2026-12-04: **punch1 FERTIG** → Branch videos + Chat (Cover-Lektion: Gesicht nie unter den Titel-Zeilen — Still mit Gesicht in der Bildmitte wählen).
- 2026-12-04: **kisscam1 FERTIG** → Branch videos + Chat.
- 2026-12-04: **agent1 FERTIG** → Branch videos + Chat.
- 2026-12-04: **mars1 FERTIG** → Branch videos + Chat. **Alle 7 Trend-Storys geliefert** (party1, pink1, penguin1, punch1, kisscam1, agent1, mars1). Offen: Posting-Plan um die 7 neuen Videos ergänzen (auf Wunsch).
- 2026-12-05: Posting-Plan um die 7 Trend-Storys + cat1 + gut1 ergänzt (05.–23.12.). Nutzer-Wunsch: Beschreibungen (TikTok + YouTube) + Cover IMMER im Chat anzeigen.
- 2026-12-05: **bru1 FERTIG** („ay bru“-Campus-Debatte nachgebaut, eigene Block-Figuren, 16,8 s stumm, ohne Textbox auf Nutzer-Wunsch, ohne TikTok-Endscreen) → Branch videos + Chat + Sync-Kopie. Lektion: Text-Overlays des Originals nicht übernehmen (dance-rig).
- 2026-12-05: bru1 v2: schwarze Ränder weg (Nutzer-Wunsch), volles 9:16, engere Kamera + erhöhte hintere Zuschauerreihe. Branch videos ersetzt.
- 2026-12-05: **dove1 FERTIG** („300 view jail“-Edit: 6 Schock-Reaktionen mit eigenen Block-Figuren statt Filmszenen, dann Taube aus pigeon1 als Foto mit allen Effekten: Überbelichtung, Zoom-Blur, Kontrast-Stöße, blaue Energie, Rahmen, Endlos-Tunnel; 17,7 s stumm, ohne Balken/TikTok-Endscreen) → Branch videos + Chat + Sync-Kopie. Lektion: kein Inline-Kommentar mitten in eine Code-Zeile (code_guard fing es).
- 2026-12-05: Start-Prompt für neue Sitzungen gespeichert: skills/mein-assistent/start-prompt.md.

## 2026-12-05 — Posting-Plan komplett + Rook Survives Folge 3 gestartet
- Posting-Plan: bru1 (Mi 16.12. 18:30) und dove1 (Fr 18.12. 18:00) eingetragen; frei: 19.12. (Pause), 21./22.12.
- Rook Folge 3: Nutzer wählt Ort 1 „60 Days Stranded on a Lighthouse Island“ (Gullrock Island), Humor ein bisschen (Claude). Plan: video-studio/rook2d/episodes/rook03_island/PLAN.md. Bau gestartet.
- 2026-12-05 (später): Rook Folge 3 gebaut: Stills geprüft (Blitz-Flash zu lang → kurzes Flackern; Label unter Tipp-Karte), sound.py mit neuen Meer-Sounds (audio_kit v4: surf, splash, gull, horn, thunder, cough; Donner synchron zu den Blitzen), 3 TikTok-Cover + Thumbnail (neues Werkzeug shared/covers.cjs), Titel_und_Beschreibung.txt, parts.json (Schnitte 277,2 s / 403,0 s).
- Erster Voll-Render: Hintergrund-Check 43 % „leer“ (Himmel + Meer glatt) → Wolken mit Umriss/Schatten, ferne Inseln, Sonnenstrahlen, Sterne, Wellen-Kräusel, Fensterhimmel im Lampenraum. Zweiter Voll-Render läuft. render_par.sh-Fehler (Log-Name) behoben. Lektionen in rook-2d-studio.
- 2026-12-05: **Rook Folge 3 FERTIG** (9:15, Hintergrund-Check 13 % ohne Day-Cards, 0 Render-Fehler). TikTok Part 1–3 (4:37 / 2:06 / 2:32), 3 Cover, Thumbnail, Texte → Branch videos (`rook03_*`) + Chat; Hauptvideo nur im Chat (166 MB). parts.py: alle Textzeilen passen jetzt (Titel + Endtext waren abgeschnitten). Termine im Posting-Plan (Vorschlag So 06.12. YouTube, Mo–Mi TikTok). Nächstes: Feedback des Nutzers; für Folge 4 wieder 3 Orte anbieten.
- 2026-12-05: Nutzer-Feedback Folge 3: gut geworden; nächstes Mal tiefer erklären WIE (z. B. Feuer: Material, Aufbau, Techniken) und Vorräte nur realistisch (keine 20 Jahre alten Dosen). Umgesetzt: Skill-Regel, story_check-Prüfung (realism + steps), engine `howTo()`-Panel.
- 2026-12-05: Nutzer: Folge 3 neu machen → **Rook 03 v2** (Plan bestätigt „paast dan fang an“). Neues Skript (19 Szenen, 7 How-To-Szenen mit Schritt-Panels: Kaltwasser, Regen sammeln, Feuer in 2 Teilen, Muscheln, Angeln, Signalfeuer, Wunde, SOS mit Licht; Dosen werden als verdorben weggeworfen). 11:53 lang. Stills geprüft: Tipp-Karte über Rooks Gesicht, Label hinter Panel, Tageskarte über Panel → behoben + Regeln in rook-2d-studio. audio_kit v5: crackle (Feuer), boil. Neue Schnitte 246,1 s / 406,0 s, Texte neu. Voll-Render läuft.
- 2026-12-05: **Rook 03 v2 FERTIG** (11:55, 0 Render-Fehler, Hintergrund 12 % ohne Day-Cards). TikTok 4:06 / 2:40 / 5:09, Cover 2+3 an neue Schnitte angepasst (Cans / Lampe), Texte neu (16 Skills mit Schritten). Branch videos rook03_* ersetzt, alles im Chat. Hauptvideo nur im Chat (213 MB).
- 2026-12-05: Nutzer: Regen/Wasser klingt komisch → audio_kit v6: rain/water/surf/splash/drip neu aus Einzeltropfen + Blasen-Plinks (kein gefiltertes Rauschen/Kammfilter, kein Laser-Tropfen), foley.py rain_loop/water_lap nutzen dasselbe. Hörvergleich alt/neu im Chat. Regel in sound-design + rook-2d-studio. Alte Videos nicht neu gerendert.
- 2026-12-05: Nutzer: neue Wassersounds „passt perfekt“ → Rook 03 v2 mit audio_kit v6 neu abgemischt (nur Ton, Bild unverändert, -14,8 LUFS), TikTok-Teile neu, Branch videos rook03_part1–3 ersetzt, alles im Chat.

## 2026-12-06 — Horror-Story scare1 (Wickerby, "you never count the scarecrows")
- Nutzer will eine Horror-Story im „In This Town“-Format (kein Humor, kein Blut, Twist + Frage). 3 Ideen gezeigt; Nutzer wählte Nr. 3 (Vogelscheuchen).
- Kein Grusel-Track in video-studio/music → Nutzer gefragt: ohne Musik oder Track schicken (offen).
- NEU shared/scarecrow_kit.js (scarecrow: Sackkopf mit Knopf-/X-Augen + genähtem Mund, Strohhut, Flicken-Hemd oder Mantel, Stroh, leerer Pfahl mit Mütze; cornfield: instanziertes Maisfeld). Referenzbild aller Figuren + Modelle: episodes/scare1_ref/scare1_reference.jpg. Szenenplan: episodes/scare1/PLAN.md → wartet auf OK.
- 2026-12-06: Nutzer-OK für den scare1-Plan, OHNE Musik. make_vo.py geschrieben (Erzähler + Jonah/Ruth/Amos/Mrs. Pell, Flüster-Zeilen gelevelt). Nutzer hat den Bau angehalten und gefragt, wie man earshot aktiviert. Stand: Auto-Modus blockiert die Installation → Modus „Accept edits“ und dann installieren, oder Plugin über claude.ai-Marketplace. scare1 geht weiter, sobald der Nutzer das sagt.
- 2026-12-06: ammo.js und earshot geprüft: ammo.js gut, aber für uns nicht nötig (für Physik eher Rapier); earshot gut und passend (922 Sounds, CC0-gelernt, MIT), aber erst testen.
- 2026-12-06: Nutzer: „earshot überall, du kannst anfangen“. earshot im venv installiert (Scratchpad, nicht dauerhaft), episodes/scare1/gen_sfx.sh erzeugt alle Geräusche (Krähe, Wind, Grillen, Herzschlag, Uhr, Schritte, Tür, Eule, Drone, Boom); sfx/ ist gitignored und wird neu erzeugt. make_audio.py ohne Musik, mit 2 s Totenstille vor dem letzten Schreck.
- Kontroll-Stills in 7 Runden geprüft (Veranda-Pfosten verdeckten Figuren, Vogelscheuchen außerhalb des 9:16-Blickwinkels, Kamera IN der Vogelscheuche, Mütze verschwand nicht, Morgen zu dunkel, Ruth von hinten …) → alles behoben, Lektionen in shot-guard, creature-craft, sound-design.
- Voll-Render 1+2 abgebrochen: Wortprüfung. Teppich war −11 dB → −18 dB; geflüsterte Einzelwörter gingen unter („Eight.“ → „Thanks“) → „That makes eight.“ ängstlich, „Nine.“ ängstlich, Ruths „Eight. Nine. Ten.“ geheimnisvoll statt geflüstert. Restliche Warnungen = Zeit-Drift der Prüfung nach langen Pausen (jede Zeile einzeln aus final.wav geprüft: alle verstanden). Lektionen in voice-emotion + glitch-guard.
- 2026-12-06: **scare1 FERTIG** (57 s, −15 LUFS, Hook 7,5/10, Film-Gate gelb wegen Nacht-Blau). Cover „NEVER COUNT THE SCARECROWS / HE COUNTED 9 …there were 10“ (Gesicht zwischen den Zeilen). Branch videos: scare1.mp4, scare1_thumbnail.jpg, scare1_beschreibung.md. Im Chat mit allen Textblöcken. Nächstes: Feedback des Nutzers.
- 2026-12-06 (spät): Nutzer-Feedback scare1: keine Spannung, keine richtige Geschichte, zu viel auf einmal, Stimme macht an Stellen komische Geräusche; er hat nicht weitergeschaut. Darf bis 1:30 lang sein; soll so viele Skills bauen wie nötig und viel recherchieren.
- Recherche (Kurzform-Horror-Guides, Golden/Dread, King-Suspense, Story Spine, Rule of Three, Hitchcock-Bombe, Stille im Sounddesign). Neue Skills: **story-architect** (Story VOR dem Skript: Prämisse, Wunsch+Wunde, Bindung, but/therefore, Beat-Sheet mit Sekunden, Spannungskurve, Plants/Payoffs, Ein-Satz-Twist) mit shared/story_plan_check.py (build.sh bricht bei Fehlern ab; alte scare1 hätte 17 Fehler gehabt) und **horror-dread**. voice_fx ohne künstliches Rauschen/Zittern/Zischen (hushed statt Flüster-Rauschen). Hörvergleich out/stimme_alt_neu.m4a.
- Neuer Plan **scare1b** (gleiche Stadt, Jonah/Opa/Mama, ~90 s, 11 Beats, Taschenuhr + drei Klopfer + gelber Schal als Plants), STORY.json besteht die Prüfung. Wartet auf OK des Nutzers.
- 2026-12-06 (spät): Nutzer: dieselbe Story-Tiefe für ALLE Genres, passende Skills bauen. Recherche pro Genre; neue Skills **comedy-story**, **heart-story**, **mystery-twist**, **adventure-stakes**, **wonder-whatif** (+ horror-dread). story_plan_check.py prüft jetzt pro Genre (STORY.json "genre", Mischungen wie ["wonder","heart"] möglich). Regel im start-prompt.md ergänzt. scare1b-Plan (horror+wonder) besteht weiter; wartet auf OK des Nutzers.
- 2026-12-06 (nachts): Lemo-Opuscar geprüft (gut, MIT-Code, Docs CC BY-NC → nur in eigenen Worten übernehmen). Installiert in ~/lemo-opuscar (nur Container, nicht dauerhaft) + Orchester-Samples VSCO 2 CE (CC0, 396 MB). Hörtest out/hoertest_orchester.m4a (Horror / Gefühl / Abenteuer, von mir mit echten Aufnahmen komponiert) im Chat → wartet auf Urteil des Nutzers (bisherige Regel: Genre-Musik nur echte Tracks).
- Neue Skills: **film-director** (Treatment mit 3 Strukturen, Vorbild, Shotliste mit Grund, Sound-Tabelle, ≥2 Stillen, ≥2 Ton-Brücken, Lesezeiten, ≥4 Kamerabewegungen, Signature-Shot, Review + EIN Fix-Durchgang, „nicht wie die letzte Folge“), **orchestra-score** (shared/orchestra.py, Rezepte), **opuscar-styles** (99 Stile für neue Projekte: Tech-Kanal, Schlaf-Kanal, Erklärvideos; Lizenzgrenzen). Danach: scare1b bauen (Nutzer-OK „passt alles“).
- 2026-12-06 (nachts): Nutzer: Musik erlaubt (Orchester-Hörtest bestanden) und die Werkzeuge sollen in JEDER neuen Sitzung von selbst installiert werden. Setup-Skript in der Default-Umgebung eingetragen (installiert ~/earshot-venv + ~/lemo-opuscar mit VSCO 2 CE, ~25 s, bricht den Start nie ab); dieselben Befehle als tools/setup_video_tools.sh im Repo (Ersatz). Hier in der Sitzung getestet (leerer HOME-Ordner: beides läuft). In einer frischen Sitzung noch unbewiesen → beim nächsten Start prüfen. Nächstes: scare1b mit Orchester-Musik bauen.
- 2026-12-07 (nachts): Marketplace-Warnung „1 mit Warnungen“ behoben: Versionsnummer in marketplace.json angeglichen, Plugin-Icon (.claude-plugin/icon.png), und die eigentliche Ursache: story-architect hatte `<ep>` in der Beschreibung (claude.ai: „description cannot contain XML tags“). Neuer Schutz: hooks/scripts/edit-check.py meldet spitze Klammern in SKILL.md-Beschreibungen. Nutzer bestätigt: Warnung weg.
- 2026-12-07: **scare1b gebaut** (Nutzer schläft, Auftrag: fertig machen, Fehler selbst beheben). TREATMENT.md (Fenster-Signature ×3, Insert-Bühne für die Uhr, Strohhand am Glas, Opas Thema 4× verwandelt), Stimmen (Stimme nur 32 % der Laufzeit), Orchester-Score aus VSCO 2 CE + earshot-Geräusche, Totenstille vor den drei Klopfern. Twist-Zeile geändert zu „I already did.“ (klarer als „…seven.“). Stills in 5 Runden geprüft: Uhr war 10× zu groß (hand_kit-Props sind in echten Metern!), Inserts überstrahlt (camFill/Bloom aus), Mama von hinten, Vorhang vor Jonahs Gesicht, Veranda-Pfosten mitten im Two-Shot, Hook-Kamera im Mais → alles behoben. skill_gate akzeptiert jetzt interior_kit-Möbel (bed, nightLamp, desk, shelf).
- 2026-12-07: **scare1b FERTIG** (90,8 s, −15,3 LUFS, Spitze −1,9 dB, Hook-Check 9/10 nach Fix: Sprecher ab 0,15 s, Text ab Bild 0, Kran-Fahrt von oben, hellerer Start; Hintergrund-Check 7 % leer; Film-Gate gelb = wenig schnelle Bewegung, für Horror gewollt). Ton mit Kompressor + loudnorm (−17 → −15 LUFS, viele Stillen). Wort-Warnungen einzeln geprüft: alles verstanden (Zeit-Drift der Prüfung). Branch videos: scare1b.mp4 (89 MB), scare1b_thumbnail.jpg („NEVER COUNT THE SCARECROWS / HE COUNTED 7 / …then it knocked“), scare1b_beschreibung.md. Render dauerte 85 min (1,9 s/Bild). Nächstes: Feedback des Nutzers.

## 2026-12-08 — Rook Survives Folge 4: „60 Days Stranded in a Desert Ghost Town“
- Nutzer wollte eine neue Folge mit den neuen Skills; 3 Orte angeboten, gewählt: Nr. 2 (Wüsten-Geisterstadt Copperbell) mit etwas Humor. Plan: video-studio/rook2d/episodes/rook04_desert/PLAN.md, Nutzer-OK, dann schlafen gegangen (Auftrag: alles speichern, Fehler selbst beheben, Skills verbessern).
- Gebaut: script.py (23 Szenen, 13 Tipps, 7 How-To-Panels), 15:02 lang (geplant waren 11–12 min; nach Kürzen von 17 min auf 15 min gelassen). bg.js mit 14 Wüsten-Hintergründen + Himmel mit Stimmungen, scenes.js, STORY.json (story_plan_check OK: adventure + mystery), gen_sfx.sh (32 earshot-Sounds), sound.py (Orchester: Rook-Thema auf Gitarre/Harfe, Moll im Countdown, Stille beim SOS-Zählen, groß mit Streichern + Horn bei „we see you“; Pebble-Motiv auf Fagott), covers.html/thumb.html, parts.json (Schnitte 328,3 s / 664,1 s), Titel_und_Beschreibung.txt.
- Neue Werkzeuge: tts.py „Text||1.8“ = gehaltene Stille; shared/sync_meta.py (Tipps/Panels ohne neue TTS übernehmen); shared/life.js (Vögel, Rauch, Feuer … aus Folge 3 ausgelagert); **engine frameQA**: render.cjs meldet jetzt automatisch „TIP CARD over the head“ und „HEAD out of frame“ (die Fehler, die ich bisher nur von Hand in den Stills fand); Engine-Fix für li = −1 (0,4 s falsche Szene vor der ersten Zeile); story_plan_check: mehrere Rollen pro Szene ("also").
- Stills in 4 Runden geprüft und behoben: Tipp-Karte über Rooks Kopf (map, arrive, countdown), Schal aufrecht auf liegendem Rook, liegender Rook am Bildrand abgeschnitten, Kopf bei Fußspuren-Insert abgeschnitten, Rook im Splint-Bild am rechten Rand, Notizzettel-Text zu klein, Staubwand zu schwach, Umschlag unsichtbar, Mini-Rook auf dem Jeepdach → Fahrerkopf im Fenster. Am Ende: 0 Seitenfehler, 0 QA-Warnungen, Gate 23/23.
- Ton: Musik anfangs viel zu laut (567 Korrekturen des Pegel-Schutzes) → Musik ×0,35, SFX ×0,55, BED ×0,4 → 120 Korrekturen. FreePats-Samples (416 MB) wurden dabei automatisch geladen (kostenlos, CC0).
- Container-Neustart hat den ersten Voll-Render abgebrochen → neu gestartet. Lektionen in rook-2d-studio.
- 2026-12-08 (nachts, später): Erster Voll-Render: Hintergrund-Check 45 % „leer“ (glatter Wüstenhimmel) → Himmel-Texturen je Stimmung (Zirren mit Umriss, Wolkenbank am Horizont, mehr Wolken, Vögel; Nacht: Milchstraße + größere Sterne; Sturm: Staubschlieren) → 11 %. background_check.py prüft jetzt auch den Stills-Ordner (vor dem Render!). Der Container hat 2× neu gestartet und zwei Renders gekillt → neu **shared/render_resume.sh** (16 Stücke, fertige bleiben erhalten, nach Neustart einfach erneut starten).
- 2026-12-08: **Rook Folge 4 FERTIG** (15:04, −14,7 LUFS, 0 Render-Fehler, 0 QA-Warnungen, Hintergrund 10 % ohne Day-Cards). TikTok 5:28 / 5:36 / 4:00 (Schnitte nach „nur die Kirchenglocke“ und nach der SOS-Auflösung), 3 Cover, Thumbnail, Texte (17 Skills mit Schritten, Kapitel, FreePats/VSCO-Credits) → Branch videos (`rook04_*`) + Chat; Hauptvideo (318 MB) nur im Chat. Nächstes: Feedback des Nutzers (Länge 15 min statt 11–12 erwähnen).
- 2026-12-08: Nutzer-Feedback Folge 4: Wind-Geräusch nervt über das ganze Video → Wind nur noch im Staubsturm und bei der Glocke „im Wind“, ruhige Szenen ohne Atmo. Neu abgemischt, Video + TikTok-Teile neu, Branch videos rook04_part1–3 ersetzt, im Chat. Regel in sound-design + rook-2d-studio.

## 2026-12-08 (abends) — Feedback zu scare1b + Skills verbessert
- Neue Sitzung: Repo angehängt, Push-Test ok, earshot + VSCO 2 CE da (Setup-Skript der Default-Umgebung läuft jetzt in frischen Sitzungen).
- Nutzer-Feedback scare1b: (1) Wind die ganze Zeit im Hintergrund (Ursache: Wind-Teppich unter allen Nacht-/Morgen-Szenen), (2) Opas Stimme ändert sich jedes Mal (Ursache: Emotionen verschoben die Tonhöhe −1,5/+1 Halbton + „thin“-Filter), (3) musste mehrmals schauen, um die Story zu verstehen, (4) keine Spannung, nichts, wo man rätselt, was als Nächstes passiert. Wunsch: wie ein Kurzfilm, bis 2 min erlaubt, meist ~1:30.
- Umgesetzt: voice_fx.perform() hat jetzt VOICE LOCK (same_voice=True: max ±0,3 Halbtöne, kein thin); neu shared/character_voice_check.py; mixdown.ambience_check() bricht ab, wenn eine Atmo > 35 % der Laufzeit hörbar ist; story_plan_check verlangt jetzt retell (≤ 3 Sätze), rule_shown (bis ~30 s), pro Beat question + answered_in, act 1/2/3 (Akt 1 ≤ 30 %), Horror: anticipation; Länge 45–125 s, Ziel ~90 s. Alte scare1b-Planung fällt mit 6 Fehlern durch (= genau das Feedback). Lektionen in voice-emotion, horror-dread, story-architect, sound-design.
- Nächstes: 3 neue Horror-Ideen (neue Stadt, neue Figuren) → Nutzer wählt.

## 2026-12-08/09 (nachts) — Horror lights1 „The Porch Lights Go Out One House at a Time“
- Nutzer wählte Idee 1 „Verandalichter“ (Stadt Larkmoor, Larkin Circle: 9 Häuser im Kreis; Nell, Dad, Mrs. Ober, zwei alte Nachbarn). Plan OK, dann schlafen („alles wie immer speichern“). Kein Humor. ~96 s, 11 Beats, story_plan_check OK.
- Brummen von Dad klang synthetisch („error buzz“ laut earshot describe) → Dad PFEIFT jetzt sein Lied (echte VSCO-Okarina). Atmo nur 24 % (Grillen) / 11 % (Regen) → ambience_check ok. Stimmen mit Voice Lock, character_voice_check ok.
- scene.js gebaut (Kreis von oben als Signature ×4, Nells Haus innen + Treppe, Spiegelbild-Dad, Insert mit Hand an der Glühbirne). Stills in 6 Runden: Kamera in Nells Haaren (→ echter POV), zwei Figuren nebeneinander passen nicht ins Hochformat (→ Winkel rechnen, Tiefe statt nebeneinander), Insert zeigte nur Birne (→ Hand-Prop), Kamera im Eichbaum, Nachbarlicht Nr. 15 im Morgen aus (→ Logik), Z-Fighting-Fehlalarm bei gedrehten Häusern. Am Ende: Shot-Guard 0, Audit OK, Hintergrund-Check auf Stills 7–14 %. Lektionen in auto-frame + hand-props.
- Voll-Render gestartet: `RESUME=1 setsid nohup ./build.sh episodes/lights1 > out/lights1_build.log` (nach Container-Neustart einfach gleich wieder starten). Nächstes: Checks, Cover, Texte, Branch videos, Chat.
- 2026-12-09: **lights1 FERTIG** (96,2 s, −14,5 LUFS, Spitze −1,9 dBTP, Film-Gate GRÜN, Hintergrund 4 % leer, Hook 7/10, Wörter OK). Voll-Render 76 min (1,6 s/Bild). Nach dem ersten Render behoben: 2,6 s Schwarzbild nach dem Klick → Kreis von oben mit dunkler Nr. 13 (Film-Gate war ROT); Abblenden kürzer/nicht ganz schwarz (cut_kit dip {max}); Start: Fall aus dem Himmel + Text „EVERY NIGHT, / ONE HOUSE GOES DARK“; Sättigung 1,32 (look.json); zwei zu breite Texttafeln auf zwei Zeilen; AAC hob die Spitze um 2 dB → Limiter in build.sh nach loudnorm (gilt für alle Folgen). final_check hört nicht verstandene Zeilen jetzt ein zweites Mal einzeln (ganze Datei verschluckte erste Wörter) + bug/buck, morning/mourning als gleich. Rest: 5 fast schwarze Bilder bei 89,1 s (gewollte Abblende Nacht→Morgen). Branch videos: lights1.mp4 (99 MB), lights1_thumbnail.jpg („ONE LIGHT GOES OUT EACH NIGHT / OURS IS NEXT / Dad: “Nothing's wrong.”“), lights1_beschreibung.md. Nächstes: Feedback des Nutzers.

## 2026-12-09 — Traurig: dog1 „Der Hund am Schultor“ (Biscuit)
- Nutzer wollte eine traurige Geschichte, wählte Idee 3. Neue Stadt Willowmere (Schule mit Torpfosten-Uhr, Bäckerei, Ententeich mit Brücke, Opas Haus, Haus der Freundin). Figuren: Mira (12), alter Hund Biscuit, Opa Hal, Freundin, Mom. Kein Humor (traurig). ~97 s, 11 Beats, Signature = Gate-Shot jeden Tag um 4:00.
- Hund: shared/dog_kit.js makeDog (alter Golden-Mix). Nutzer wollte erst „blockig“, dann zurück, dann doch blockig → **blockig ist jetzt Standard** (round:true = weich).
- Ton: earshot hat keine Schulglocke (→ Röhrenglocken aus VSCO) und kein Hecheln (gab Bellen → menschliches Keuchen hochgepitcht). Atmo nur, solange die Quelle im Bild ist (Kinder, Vögel, Enten, Wind).
- Stills in ~8 Runden: Hund zu groß (0,82), alles orange (Stimmung bright, Himmel heller, Sättigung 1,1), Hügel einer zweiten makeWorld-Stadt hinter dem Teich (→ 3 km Abstand), Kameras blockiert von Armen/Pfosten/Hund im Vordergrund (Klopf-Insert, Pfote, Samstags-Tap, Party). shared/pick.mjs hängt (Math.random nicht gesät) → eigenes Debug-Skript mit gesätem Zufall.
- Voll-Render gestartet: `setsid nohup ./build.sh episodes/dog1 > out/dog1_build.log` (nach Neustart mit RESUME=1 erneut). Nächstes: Checks, Cover, Texte, Branch videos, Chat.

## 2026-12-09 — dog1 FERTIG
- Zweiter Voll-Render mit FLOAT-Drift (jede feste Kamera schwenkt langsam um ihren Blickpunkt): Film-Gate von ROT 0,006 auf **GRÜN 0,129** (geschätzt hatte ich nur ×1,3 → 0,058; die Drift bringt mehr als gedacht).
- Checks: QA OK (97,0 s), Hintergrund 2 % leer, Hook 7,5/10 (Stimme ab 0,9 s, kein Text bei 0,2 s), −14,2 LUFS / −1,8 dBTP, WORDS OK (23 Zeilen), Schnittstreifen sauber. Render 4555 s für 2909 Frames.
- Branch videos: dog1.mp4, dog1_thumbnail.jpg, dog1_beschreibung.md (Commit d8613de). Im Chat mit Cover und Texten geschickt.
- Offen/merken: z-fighting in der fernen Stadt (makeWorld x≈2988) meldet der Audit jedes Mal; unsichtbar, ignoriert.

## 2026-12-10 — Lern-Website „Herz, Gefäße und Lunge“ (für die MFA-Klasse)
- Neue Sitzung: Repo angehängt, Push-Test ok, earshot + VSCO 2 CE da. Posting-Plan: scare1b, lights1, dog1, Rook 4 fehlen noch im Plan (offen).
- Nutzer wollte statt Video eine Website, die nichts mit den Videos zu tun hat: Lernseite für die Lehrerin/Klasse (Klassenarbeit) zu KHK, Herzinfarkt, Herzinsuffizienz, Varikosis, Thrombose/Embolie, Lunge-Anatomie, Lungenfunktion. Plan gezeigt → „mach alles“, keine Unterrichtsunterlagen (Lehrbuchwissen MFA-Niveau).
- Gebaut: websites/lernseite-herz-lunge/index.html (eine Datei, Deutsch): Schautafel-Grafik mit nummerierten Themen, pro Thema Erklärung, Schaubild (Arterien-Querschnitt, EKG mit ST-Hebung, Links/Rechts-Tabelle + NYHA, Venenklappen, Virchow-Trias, Lungenlappen, Spirogramm), Kästen, Notfall-Kästen (Infarkt, Lungenembolie), Merke, 5 Quizfragen + 5–6 Karteikarten je Thema, Probetest mit 12 Zufallsfragen. Mit Playwright geprüft (0 Fehler, kein seitliches Scrollen bei 390 px).
- Online als Claude-Artifact (privat, Nutzer kann es über „Teilen“ öffentlich machen): https://claude.ai/artifact/GBkJ85Y7Mjs8YLg7CFVkx4. Alternative: GitHub Pages / Netlify Drop (Skill webseite-online).
- Nächstes: Feedback des Nutzers/der Lehrerin; bei Fotos der Unterrichtsunterlagen Inhalte anpassen.

## 2026-12-11 — Tech-Folge 4 "AI Found a Crack in the Internet's Lock" FERTIG
- Stufen 1–10 durch (Thema KI gegen Verschlüsselung, 8 min, Stimme am_fenrir 0,9). Video 8:22, 3 Thumbnails, Upload-Texte, Quellen, TikTok-Clip (55 s) und 3 TikTok-Teile, alles im privaten Repo im Branch für fertige Videos.
- Gelernt: Nahaufnahme mit starkem Zoom schneidet Text auf dem Bildschirm ab → normale Nahaufnahme nehmen. Szenen, die mit leeren Icons starten, zeigen die Icons besser von Anfang an gedimmt und lassen sie beim Wort aufleuchten.
- Behauptungen nur mit Quelle; Unbestätigtes steht im Video ausdrücklich als "reported / not confirmed".

## 2026-12-12 — Roblox-Story fries1 "Fry Friday in Saltwick" FERTIG
- Trend "Viernes de papa frita" (nur das Format, eigene Story/Figuren): In Saltwick muss jeder tanzen, wenn das Lied läuft – außer Milo (Kühlschrank, Statue, Teppich). Twist: Oma Rosa saß die ganze Zeit im Kühlschrank. Englisch, viel Humor, 1:46.
- Originalsound des Nutzers liegt NUR außerhalb des Repos (/home/user/song-privat, env FRY_SONG). Video mit dem Lied deshalb NICHT auf den öffentlichen Branch videos gepusht, nur im Chat geschickt. Nutzer-Hinweis: Auf TikTok ggf. Originalsound in der App wählen, YouTube kann stummschalten/claimen.
- Gelernt: Lied-Slots in make_vo ohne Datei → 5 Shared-Tools überspringen jetzt Einträge ohne 'file'. Das Lied clippte (True Peak +1,1 dB) → nachträglich Limiter + loudnorm und Ton neu gemuxt (kein Neu-Render). Cover besser mit cover_shot.mjs (ohne Untertitel) als mit Video-Frame.

## 2026-12-13 – fries2 "Now Milo Can't STOP Dancing" (Teil 2 von fries1) fertig
- Teil 1 ging viral → Teil 2 mit gleichem Sound: Milo muss jetzt bei JEDEM Abspielen tanzen (Mathetest, Zahnarzt, Hochzeit der Bürgermeisterin), Twist: Oma Rosa spielt es heimlich ab ("MILO DANCE MIX ♥" im Kühlschrank).
- 103 s, 3097 Frames in 68 min. QA: −14,2 LUFS, True Peak −2,5 dB (kein Limiter nötig). 27 fast schwarze Frames = gewollte Abblenden (Nacht → Veranda, dunkle Küche vor dem Kühlschrank). film_gate wieder OOM gekillt.
- Cover: cover_shot.mjs (Klassenzimmer-Tisch-Tanz) + thumbnail_free "HE DANCED ONCE…" / "NOW HE CAN'T STOP 🕺" (bottomSize 96, bottomTop 1560 – sonst abgeschnitten).
- Video + Cover nur im Chat geschickt (Lied nicht im Repo / nicht auf Branch videos).

## 2026-12-14 – fries3 "The Mayor Who Banned the Song… Secretly Dances to It" fertig
- 3. Saltwick-Story, gleicher Sound: Bürgermeisterin Bea verbietet das Lied, Milo erwischt sie um 3 Uhr beim Moonwalk im Bademantel; Verkleidung mit Schnurrbart, Rückblende Schulfest (Sepia), Tanzbattle "Milo LOST. Badly.", Fry Friday is BACK.
- 106 s, 3188 Frames in 57 min. −14,1 LUFS, True Peak −2,1 dB. 31 fast schwarze Frames = gewollte Abblenden an Szenenwechseln.
- 1-fps-Kontrolle fand 2 Fehler: Szene 1 Kamera zu tief/nah (nur Beine) und Milos Nahaufnahme in Szene 3 mit weißem Pfosten/Schild davor (dir 0 → −0.5). Nur 3–7 s und 22,5–26,5 s per RANGE neu gerendert + neu kodiert.
- Video + Cover nur im Chat (Lied nicht im Repo).

## 2026-12-14 – fries3 v2 (Neufassung nach Feedback) fertig
- Feedback: Bea flüsterte (af_nicole), Figuren rutschten, zu wenige Kamerawinkel, Themenwechsel zu schnell / Figuren nicht verständlich.
- Stimme: 6 Proben geschickt, Nutzer wählte Nr. 3 = af_sarah (Tempo 1.12). Skript klarer: jede Figur wird vorgestellt ("This is Mayor Bea. She made the rule." / "This is Milo."), jede Szene hat einen Übergangssatz (next morning, that evening, on Friday).
- Laufen mit GO() (Schritte nach zurückgelegter Strecke, kein Rutschen), 5–9 Einstellungen pro Szene. 114 s, 3430 Frames in 58 min.
- 1-fps-Kontrolle: Beas Gesicht 3× verdeckt (hinter dem Pommesberg beim "Keep my secret", Seitenansicht dir 0.9 = nur Haare, Kopf zu Milo gedreht + nach unten = nur Pony). Lösung: Nahaufnahmen ±0.2–0.3 und Kamera auf Augenhöhe (h −0.05), kein lookAt während eigener Nahaufnahme. RANGE-Neurender + True Peak per loudnorm TP −1.8.
- Video + Cover nur im Chat (Lied nicht im Repo).

## 2026-12-14 memes1 "In This Town, EVERYONE Is a Meme… Except Me" fertig
- Lolbury: Benny (keine Stimme, Erzähler = Benny in Ich-Form, am_adam), 8 Meme-Figuren (this is fine, stonks, NPC, sigma, side eye, mewing, galaxy brain, wholesome), Ende: Benny wird PAPA FRITA.
- Echte Meme-Sounds + Song liegen nur in /home/user/meme-sounds-privat bzw. außerhalb des Repos; mp4 nur im Chat.
- 1-fps-Review fand: Radio-Nahaufnahme zu nah, Fuß-Insert zeigte nur einen Hocker, Arm vor Kai, 404-Schild abgeschnitten (Text zu breit für die Textur) → tagTex passt Schriftgröße jetzt automatisch an. Voll neu gerendert.
- cover_shot.mjs: COVER_RAW=1 rendert die normale Timeline (ohne window.COVER-Layout) mit eigener Kamera, gut für scharfe Cover ohne DOF.

## 2026-12-16 baddays1 "In This Town, You Can SELL Your Bad Days…" fertig
- Herz-Story, wenig Humor: Mia verkauft jeden schlechten Tag (Regenwolke) an Mr. Grimsby, verliert dadurch auch die guten Gefühle (Bild wird grau), will sie zurück; Twist: Grimsbys eigenes Glas „GRIMSBY, 12“. Ende: verbrannte Pfannkuchen mit Opa, Farbe kommt zurück.
- Erzähler am_adam (+6 Halbtöne), eigene Orchester-Musik, earshot-SFX. 89 s, −14.2 LUFS. mp4 nur im Chat.
- Graustufen über ein div um das Canvas (CSS saturate), weil cut_kit canvas.style.filter benutzt.
- Lehren: label() kürzt den Text jetzt auf die Breite (fillText maxWidth), sonst war das Ladenschild abgeschnitten; lookAt drehte Opas Kopf weg von Mia → in Nahaufnahmen den Körper zur Zielperson drehen statt lookAt; Etikett-Insert so framen, dass die Untertitel (y ≈ 1150) nicht über dem Etikett liegen.

## 2026-12-17 lies1 "In This Town, Every Lie Leaves a Glowing Footprint…" fertig
- Neue Kategorie Krimi/Rätsel, kein Humor: Ashbrook, jede Lüge hinterlässt eine leuchtende Fußspur. Die Glocke ist weg, keiner leuchtet. Falsche Spur: Bürgermeister Pells Spur (andere Lüge, ELECTRO-BELL 3000). 3 Hinweise: Abels Antwort, verbundene Hände, Rost. Abel hat seine eigene Glocke geholt; Nico sagt „No.“ → seine erste Fußspur.
- 93.5 s, −14.4 LUFS, am_adam +6, Orchester-Musik, earshot-SFX. mp4 nur im Chat.
- Lehren: Fußspur-Textur als zusammenhängende Sohle mit Profil (zwei Ellipsen wirkten wie Kleckse); Inserts (Abzeichen, Poster) → Leute, die davor stehen, im Shot ausblenden; Endkarte deckt den unteren Bildteil (≈ y 1150–1350) ab → wichtiges Bild am Ende darüber platzieren. build.sh nie zweimal starten: `( … &)` + `nohup setsid` lieferte "Done", der Build lief aber weiter → zwei Builds parallel.

## 2026-12-17 Analyse virales Referenzvideo (Anime-Roblox-Monster-Story, 3 min)
- Ergebnis in video-studio/creator-pack/06-reference-anime-monster-story.md: 100 Shots, Ø 1.8 s, 69 % ruhige Bilder, Ich-Erzähler, 1 weißes Wort als Untertitel, rot/blau-Palette, Anime-Gesichter mit Tränen, 25 s Verwandlung ohne Worte, Cliffhanger (Serie).
- Nächster Schritt: Nutzer wählt eines von 3 eigenen Konzepten; dafür braucht das Avatar-Kit ein Anime-Gesichts-Set (große Augen, Glanzpunkte, Tränen, leuchtende Augenfarbe).

## 2026-12-17 Anime-Realismus: Figuren + Welten (Vorschau, noch NICHT in Videos benutzt)
- Nutzer-Wunsch: Figuren mit mehr Realität wie im Referenzvideo, Geschichten max. 2 min, Skill für World Building, und IMMER zuerst Bilder schicken, bevor es eingesetzt wird.
- Neu: shared/anime_face.js (Anime-Augen, 29 Ausdrücke, Tränen, Leuchtaugen, Falten, Wimpern, Bart), shared/avatars_anime.js (makeAnimeAvatar + abgenutzte Kleidung), Weste in avatars_block.js, Moods duskred + void in light_kit.js.
- Neu: shared/realism_kit.js (Wolkenhimmel-Shader, Bergketten mit Luftperspektive, Hügel-Gelände, Gras mit Wind, Felsen, Nebelschwaden, Glut, brennende Stadt, Spiegelboden, Leuchtaugen; Presets duskHill / nightVillage / void) + Skill skills/world-realism.
- Testszenen: episodes/_animetest (Figurenblatt), episodes/_worldtest (3 Welten × 4 Shots). Bilder an den Nutzer geschickt, warte auf Feedback + Wahl Konzept A/B/C.
- Lehren: orange Haut kam vom roten Kamera-Fülllicht (edge) → neutral weiß + hellere Hauttöne; Rauch als flache Flächen = dunkle Flecken im Himmel → Rauchsäulen über Feuern.

## 2026-12-17 Solo-Leveling-Genre: Analyse + eigener Power-Look (Vorschau)
- Nutzer will Ideen/Skills aus dem Manhwa-Genre (Solo Leveling als Vorbild), eigene Rüstung im Stil seines Fotos, und immer zuerst Vorschau sehen.
- Keine Piraterie-Seiten gelesen (kostenlos nur erste Kapitel bei Tappytoon/Kakao); Analyse aus öffentlichen Infos → creator-pack/07-reference-dark-hunter-manhwa.md (Techniken, 3 eigene Ideen: Level ZERO, Gate nur für Schwache, Monster kniet nicht).
- Neu: shared/armor_kit.js (shadowArmor mit leuchtenden Rissen + eigenem Emblem, powerAura, gate, shadowSoldier, spikyHair), Skill skills/power-rise, Testszene episodes/_powertest (inkl. SYSTEM-Fenster #sys).
- Gewählt vorher: Strahlen-Aura + blaue Gruselaugen = Standard. Fix: Code hinter // in glowEyes (code_guard fand es).
- Warte auf Feedback zu Rüstung/Effekten + Wahl der Idee.

## 2026-12-17 — level0 „Level ZERO“: Karte + Szenen-Vorschauen (ohne Humor)
- episodes/level0: 4 Orte (Stadt Graymarsh, Jägerhalle, Waschsalon, Dungeon) als Kameraflüge (0–20 s) + 6 Story-Szenen in beats.js (ab 20 s): LV-0-Kugel, Portal aus Maschine 9, Dungeon mit Rotem Ritter, Rüstung wächst, 12-s-Kampf, Weg raus.
- Nutzer-Wahl: Käfig = Runen-Kugel (shadowCage style 'runes'); Gegner = ROTER RITTER statt Tier (armor_kit.redKnight), epischer Kampf; Portal v3 (Tunnel-Shader mit Details, Lia bleibt sichtbar im Portal) = „viel besser“.
- Bugs gefixt: Boden-Flackern = Unterseite der Raum-Box lag auf dem Boden (z-fighting) → material[3] unsichtbar; Rowan ohne Haare beim Verwandeln = geteilte Materialien beim Clipping → alle klonen; Spiegel-Boden im Dungeon → Steinplatten; render.mjs macht jetzt einen Aufwärm-Frame.
- Offen: Feedback zum Kampf/Ritter, dann echtes Video (STORY.json, Stimme am_adam +6, earshot-SFX, Musik, Kampf heller).
- 2026-12-17 abends: Nutzer-OK zum Kampf → echtes Video gebaut: STORY.json (wonder+heart, OK), make_vo (10 Szenen, 97,5 s), earshot-SFX (30), Orchester-Musik, Cover, beschreibung.md. Dungeon-Szenen nachträglich heller gerendert (lift). Lektionen in skills/power-rise/SKILL.md §5.
- 2026-12-18: Kampf mehrfach neu gemacht nach Nutzer-Feedback + 4 Referenz-Videos (R6-Cutscene, Dolch-Anime, Energie-Kampf). Endstand = fight6.js: v5-Anfang (Dolche landen sichtbar in den Händen) + v4-Mitte (Farb-Wischer, Schlag-Hagel, verzögerter Schnitt, 3 Ausweicher, Drehschnitt) + v5-Finisher (Luft-X-Schnitt, Schwert bricht, Krater). Danach Knien → SYSTEM „Take him as your shadow?“ → YES → lila → Schatten-Fluss (shadowAbsorb 'dissolve'). Keine Krallen, keine Aura im Kampf, Runen-Bänder an den Schultern. Neuer Skill fight-choreo + shared/fight_kit.js. Video jetzt 1:49, Nutzer hat „Ins Video einbauen“ gesagt, fertig gerendert + geschickt.

## 2026-12-18 – Umzug auf den Windows-PC (Claude-Desktop-App, kein Cloud-Container mehr)
- Nutzer will lokal arbeiten (damit Roblox Studio + Videos zusammen gehen). Remote Control ist an → Steuerung vom Handy möglich, PC muss dafür an sein.
- Repo liegt in `C:\Users\sucuk\Documents\meine-claude-skills`. `START-PROMPT.md`/`start-prompt.md` kollidieren auf Windows (Groß/Klein) → lokal `git update-index --assume-unchanged skills/mein-assistent/START-PROMPT.md`, nie committen.
- Installiert (alles nur für den Benutzer, ohne Admin): Git für Windows (bash), Node v26.15.1 portabel in `%LOCALAPPDATA%\Programs\node-v26.15.1-win-x64`, Python 3.12.10 (NuGet-Paket) in `%LOCALAPPDATA%\Programs\python312`, ffmpeg (winget Gyan.FFmpeg), Playwright + Chromium (lokal in video-studio, `--no-save`).
- `video-studio/setup.sh` gelaufen (three.js, Kokoro-Modell in voices/). earshot in `~/earshot-venv`, Lemo-Opuscar in `~/lemo-opuscar` mit VSCO 2 CE (414 MB).
- Windows-Anpassungen außerhalb des Repos: `~/bin/pip` + `~/bin/python3` (Shims auf python312), `~/earshot-venv/bin/earshot` und `~/lemo-opuscar/.venv/bin/python` (Shims auf `Scripts\*.exe`), damit die Linux-Pfade in gen_sfx.sh usw. funktionieren. In Git Bash Node vorne in PATH setzen, falls `node` fehlt.
- Hängende Node-MSI-Installation (wartete auf eine Windows-Freigabe, die nie kam) blockiert evtl. weitere MSI-Installationen bis zum Neustart.
- Offen: Wunsch des Nutzers für heute (Vorlage war leer). Achtung: Rendern läuft jetzt auf dem PC des Nutzers.

## 2026-12-18 – Erster Kampf-Test in Roblox Studio (15,7 s)
- Nutzer-Wunsch: kurze Kampfszene mit Roblox Studio (zusätzlich zu three.js/Blender), 15 s, zeigen. Kein Erzähler, keine Story → keine Humor-Frage.
- Gebaut in Roblox Studio (Place1, Arena bei z = −100): Nacht-Arena mit Fackeln + rotem Mond, Held (schwarzer Hoodie, blauer Schal, blaue Augen) vs. Rivale (rote Jacke, Schulterpanzer, Stirnband, rote Augen).
  Ablauf: Block → Ausweichen → Konter → Drehkick wirft Held weg → Grinsen → Sprint → 3er-Combo → Uppercut (roter Impact) → Salto (Zeitlupe) → Axtkick → Aufschlag mit Druckwelle → Held steht, Rivale sitzt geschlagen.
- Skripte im Repo: video-studio/roblox/build_fight_scene.lua + FightDirector.lua; Lektionen in skills/fight-choreo §9.
- 3 Runden Standbilder: zu dunkel → Key/Rim/Kamera-Licht; Gesichter überstrahlt → Licht nach Abstand gedimmt, Standard-Bloom aus; Figuren ineinander → Abstand +1,2; Spagat-Knien → Sitzen.
- Aufnahme mit video_capture, Geräusche mit earshot (12 Stück inkl. Fackel-Knistern), −15,3 LUFS, Spitze −1,6 dB. Datei video-studio/out/roblox_fight_test.mp4 (nicht in git), im Chat geschickt.
- Studio-Place ist noch nicht gespeichert (Place1, nicht in der Cloud). Offen: Feedback des Nutzers.

## 2026-12-18 – Neuer Ablauf: Roblox Studio + Blender → three.js (erste Testszene `_rbxtest`)
- Nutzer-Entscheidung (entscheidungen.md): Roblox Studio und Blender zusammen, Animation in three.js.
- Blender: `video-studio/roblox/blender/make_fight_props.py` (headless: `blender -b -P … -- <out>`) → 6 GLBs in Stud-Maßen (HeroHood, HeroScarf, RivalPad, RivalHeadGear, ArenaPillar, ImpactCrater) + Vorschaubilder an R6-Blockfiguren.
- Roblox: Teile bekommen das Attribut `Blender` (Name des GLB, "-" = ausblenden); `video-studio/roblox/export_layout.lua` gibt das Layout als JSON aus → `episodes/_rbxtest/layout.json`.
- three.js: neues `shared/roblox_kit.js` (buildRobloxLayout: Teile/Lichter/Fackeln aus dem Layout, GLBs an markierten Stellen; dressR6: Blender-Ausrüstung an avatars_block-Figuren — gleiche Maße wie Roblox R6). Testszene `episodes/_rbxtest` (6 Standbilder) an den Nutzer geschickt.
- Windows-Fix: `shared/render.mjs` nutzt `fileURLToPath` (vorher 404 unter Windows). Lehren: GLB nur mit der Gier-Drehung des Roblox-Teils setzen (Zylinder-Platzhalter stellte den Krater senkrecht); liegende Figur nicht mit Rücken-Neigung (bx) posen, sonst steckt der Oberkörper im Boden.
- Offen: OK des Nutzers zu den Bildern → dann echte Kampfanimation (fight_kit, ~15 s) in dieser Szene + earshot.

## 2026-12-18 – rbxfight1: erster Kampf im neuen Ablauf (Roblox + Blender → three.js) fertig
- Nutzer: „Ja, bau den Kampf“. Folge `video-studio/episodes/rbxfight1` (Layout + GLBs aus _rbxtest, scene.js mit fight_kit track2/placeG, hitTime-Hit-Stop, Zeitlupe 9,55–10,6 s, Funken/Staub/Druckringe, speedTunnel, roter Impact beim Uppercut, Krater erscheint erst beim Aufschlag).
- Ablauf: Block → Ausweichen → Konter → Sprungkick wirft Held weg → Grinsen → Sprint → 3er-Combo → Uppercut (rot) → Salto-Axtkick in Zeitlupe → Aufschlag im Krater → Held steht, Rivale sitzt geschlagen.
- 17 Kontrollbilder: Gesichter nah überstrahlt → camFill nach Abstand (fight-choreo §4); Held-von-hinten + Schluss-Einstellung weiter weg. Danach 450 Bilder (16,6 min auf dem PC, 4 Worker), Ton: earshot (gen_sfx.sh, make_audio.py mit derselben Zeitlupen-Umrechnung), −15,0 LUFS, Spitze −3,4 dB.
- 2-fps-Durchsicht ok. Schwächen (nicht neu gerendert): die ersten 1,6 s sind eine ruhige Totale (schwacher Hook); in der Über-die-Schulter-Einstellung (3,6–4,4 s) füllt der Arm des Helden viel Bild.
- out/rbxfight1.mp4 (nicht in git) im Chat geschickt. Offen: Rückmeldung des Nutzers.

## 2026-12-19 – Analyse „studded-animals“ + neuer Skill roblox-creatures (Cloud-Sitzung)
- Cloud-Sitzung: NICHT mit Roblox Studio/Blender verbunden (das geht nur am Laptop). Nutzer hat den `claude mcp add … Roblox_Studio`-Befehl geschickt → erklärt, dass er auf dem Windows-Laptop laufen muss.
- Repo DM02Rbx/studded-animals analysiert: nur README + Release-ZIP (Kitsune + Stein-Nashorn als .blend, PROMPTS.txt). .blend geprüft: keine Skripte/Links/Bilder → sicher. ~8.900 Dreiecke, 20–22 Knochen, gute Qualität. KEINE Lizenz → nur die Methode übernehmen, Modelle nicht ins Spiel.
- Neu: Skill `skills/roblox-creatures` (Design → Referenzblatt → 3D → Aufräumen → Rig → Roblox Studio), `video-studio/roblox/blender/creature_cleanup.py` (5 Schritte + Stud-Größe, Test: 53.190 → 5.468 Dreiecke, genau die 6 Farben wiedergefunden) und `creature_preview.py` (Vorschaubilder, Cycles auf CPU).
- Lehre: In der Cloud geht Blender als `pip install bpy` (5.3.1, Python 3.13); kein GPU → Workbench/Eevee gehen nicht, Cycles-CPU schon.
- Offen: Nutzer will ein eigenes Roblox-Spiel bauen (Art des Spiels noch offen).

## 2026-12-19 – antialgorithm geprüft + eingebaut (nur auf Abruf)
- Repo mankidev/antialgorithm geprüft: Skill gegen Durchschnitts-Ideen (Namen, Storys, Spielideen, Poster, UI) + 4 Python-Skripte; kein Netz, nur lokale Verlaufsdatei; MIT; aktiv gepflegt.
- Eingebaut als skills/antialgorithm (SKILL.md, visuals.md, scripts/) mit Opt-in-Beschreibung; Lizenz in licenses/; Router-Zeile in mein-assistent. Bilder/Übersetzungen/Plugin-Ordner weggelassen.
- Merken: Seine Klischee-Liste („kleine Stadt, Handwerker, leise magische Regel, komischer Gegenstand am Ende“) trifft unser „In This Town“-Muster → gut als Warnung, wenn Ideen sich wiederholen.
- Skripte ohne `python3 -I` starten (sie importieren history.py aus ihrem Ordner).

## 2026-12-19 – roblox-cinematic-director geprüft + privat eingebaut
- Hochgeladene ZIP: Regie-Skill für Roblox/Blender-Cutscenes (Story → Staging → Schnitt → Ton → spielbare Szene mit Skip/Übergabe ins Spiel), 4 Skripte + Beispiel-.blend. Sicher (kein Netz, .blend ohne Skripte), Tests 8/8 ok (Nutzer hat den Testlauf freigegeben).
- Kein Autor/Lizenz → nur im PRIVATEN Repo tech-kanal unter `.claude/skills/roblox-cinematic-director` (mit Hinweis: earshot statt ElevenLabs, erst Vorschau zeigen). Router-Zeile in mein-assistent.
- Offen: welches Roblox-Spiel der Nutzer bauen will.

## 2026-12-20 – Frost-Monster aus TikTok analysiert → Skill shard-beasts + 5 eigene Modelle (Vorschau)
- Video (21 s, @floatingguyss): 5 KI-gemachte Roblox-Monster (Kapuzen-Schamane mit Geweih, weißer Geisterhirsch, Schädel-Geweih-Bestie, Frost-Koloss mit Hörnern, Stachel-Knochen-Echse). Nur Look/Technik übernommen.
- Neu: `video-studio/roblox/blender/shard_kit.py` (Metaball-Körper → Low-Poly, Splitter-Fell, Geweih, Hörner, Röhren, Stacheln, Ringe, Vorschau auf Roblox-Baseplate) + `frost_pack.py` mit 5 eigenen Varianten: rime_warden, dawn_elk, hollow_stag, glacier_brute, shard_crawler (je ≥ 3 Änderungen, 2,6k–13,3k Dreiecke). Skill `skills/shard-beasts`.
- Läuft in der Cloud mit pip bpy (Blender 5.3), ~1 min für alle 5 inkl. Vorschau. GLBs/Bilder nicht im Repo (neu erzeugen mit frost_pack.py).
- Lehren im Skill §4 (Kopf im Fell versteckt, Glieder verschmolzen, Haar-Look, Geweih zu steil, Schwanz im Boden, Kamera-Framing, materials.clear()).
- Offen: Nutzer-OK zu den Vorschaubildern → dann Rig + Idle + Import in Roblox Studio.
- 2026-12-20 abends: Nutzer: v1 „low Qualität“, will Details wie im Video. → v2: Kit erweitert (crystal_fur = dicke Kristall-Pyramiden in Reihen, eye_on, surface_line-Runen, leaf-Ohren/Stoffstreifen, strap_wrap + buckle, chain, torus, skull, Noppen-Vorschau apply_studs), alle 5 Modelle neu mit Anatomie (Brust/Bauch/Finger/Zehen/Hufe), Gesichtern (Stirn, Augen, Nase, Zähne), Ausrüstung. 7,6k–19,2k Dreiecke, je 3 MeshParts (Body/Fur/Gear). Vergleichsbild mit dem Original geschickt. Nicht 1:1 kopiert (eigene Änderungen je Modell), ehrlicher Abstand zu KI-Modellen im Skill §4b.
- 2026-12-20 später: Nutzer: nur das Koloss-Gesicht (v2) ist gut, die anderen hässlich; Modelle wirken wie „komische Blöcke“, im Video sehen sie aus wie echte Tiere. → Koloss-Gesicht v2 bewusst behalten. Neu im Kit: loft()-Köpfe, almond_eye, wedge, Option `--organic` (glatte Körper, keine Kanten). Elch/Hirsch/Echse mit neuen Gesichtern (Augenschlitze in versenkten Höhlen, Stirn auf der Haut, Fell rahmt das Gesicht). Ehrlich: KI-Modelle bleiben organischer; Preisprüfung (nur Abfrage, nichts ausgegeben): Rodin Fast Text-zu-3D 3 Credits, Meshy 20–25; Guthaben 8,5. Offen: Nutzer entscheidet, ob 1 Test mit Credits.
- 2026-12-20 ~21:40: Nutzer: „Ja mach den Test“ → 3 Credits ausgegeben (Rodin Gen-2.5 Fast Text-zu-3D, Stufe Low, eigener Dawn-Elk-Prompt). Ergebnis deutlich besser (echte Tierform, schönes Gesicht). Mit creature_cleanup.py (neu: `--glow`) Roblox-fertig gemacht: 14,6k Dreiecke, 17 Studs, Runen leuchten. Dateien: video-studio/roblox/models/dawn_elk_ai.glb (+ _raw). Guthaben danach ca. 5,5 Credits. Offen: Nutzer-Feedback, ggf. weitere Monster so bauen (je 3 Credits, vorher fragen).
- 2026-12-20 ~22 Uhr: Nutzer: „bleib bei den anderen Modellen (nicht KI), viel mehr Details im Gesicht, immer wieder neu bis perfekt“. → Kit v4 (decal, blade_mark, eye_detail, --faceonly). Mehrere Runden: Elch (Lider, Eyeliner, Bernstein-Klingen-Markierungen, Nase mit Nasenlöchern, Ohren), Schädel-Hirsch (schmale Schnauze, wütende Höhlen, offenes Maul mit Reißzähnen, lila Schlitzaugen, Risse), Echse (Panzerschädel, Schlitzaugen mit Lidern, Nasen-Stachelreihe, Schuppen, Zähne). Noppen feiner (7/Stud). Koloss-Gesicht unverändert. Lehren in shard-beasts §4e.
- 2026-12-20 ~23:30: Nutzer: nur der Koloss gefällt, Schnauzen-Gesichter nicht → im Internet gelernt (Wolf-/Werwolf-Kopfaufbau: Schädel + kastige Schnauze mit Flächen, Stopp, Stirnwulst über den Augen, Augen am Stopp, eigener Unterkiefer, Lefzen, Nasenblock, Wangen; bedrohlich = Brauen runter, Lefze hoch mit Zahnfleisch, Falten, Ohren zurück). Neu: K.loft_profile, K.transform, `head_bench.py` (Kopf allein testen: wolf, deer, spirit). Wolfskopf nach 5 Runden gut. Hirschkopf wirkte wie Maus → „spirit“ = ruhige Fuchs-Variante für den Elch. Noch NICHT in frost_pack eingebaut. Danach neuer Wunsch: Werwolf nach Designblatt des Nutzers als 3D-Modell.
- 2026-12-21 ~00:30: Werwolf nach dem Designblatt des Nutzers gebaut: `video-studio/roblox/blender/werewolf.py` (Kopf = head_bench.wolf_head, Körper organisch mit Brust/Bauch/Rücken-Muskeln, lange Arme mit Krallenhänden, Hundebeine mit hohem Sprunggelenk, buschiger Schwanz; Fell in Zonen). 4 Runden: Heuhaufen → Muskeln sichtbar → Arme sichtbar → flaches dichtes Kurzfell. 34,5k Dreiecke (Body/Fur/Gear je < 20k). Neuer Skill `werewolf-build`. Designblatt-Bild an Nutzer. Offen: Feedback, Rig + Animation + Studio-Import.
- 2026-12-21 ~01:30: Nutzer-Feedback Werwolf: Augen wie angemalt, Schnauze zu lang, Fell zu spitz, will es 1:1 wie sein Blatt (sein eigenes Design). → weiße Leucht-Schlitzaugen ohne Pupille + dunkle Augenpartie + helle Brauenflecken, Schnauze ×0,5 (squash_y), Gesichtsfarben per paint_faces, weiches Fell (soft_fur), Brust eingefärbt, schlankere Proportionen. Lehren in werewolf-build „v2“. Designblatt mit 3 Ausdrücken gerendert.
- 2026-12-21 ~02:30: Nutzer: Ohren sehen aus wie Blätter, sonst passt es. → K.cup_ear (gewölbte Tütenohren mit dunkler Höhlung + hellem Innenfell) im Werwolf-Kopf; werewolf.py `--headonly` für schnelle Kopf-Renders.
- 2026-12-21 ~03:30: Nutzer: „verbessere die anderen jetzt, wo du weißt wie“. → Neue Bench-Köpfe elk_face, skull_head, reptile_head (je 2–3 Runden), in frost_pack eingebaut (Elch, Schädel-Hirsch, Echse). Koloss-Gesicht und Schamane unverändert. Lehren in shard-beasts §4f.
- 2026-12-21 ~04:00: Nutzer behält nur Werwolf, Koloss (glacier_brute) und Schamanen (rime_warden). Elch/Schädel-Hirsch/Echse aus frost_pack entfernt, KI-Elch-GLBs gelöscht. Nächster sinnvoller Schritt: Knochen + Animation + Roblox-Import für die drei.
- 2026-12-21 ~12:00: Obsidian-Vault eingerichtet: privates Repo **sucuke4-cell/AI-Roblox-Games** (Branch main). Inhalt: 00 Start, Monster-Notizen (Werwolf, Glacier Brute, Rime Warden) mit JPG-Vorschauen + GLB-Modellen, Ablauf, Roblox-Import, Regeln, Spielideen, Tagebuch, CLAUDE.md. Nutzer öffnet es mit dem Plugin Obsidian Git. Neue Roblox-Ergebnisse ab jetzt auch dort eintragen.
- 2026-12-21 ~12:30: Nutzer hat „fwjelaa vault 0.1.0“ (Roblox-Studio: 1.400+ Notizen + Claude-Plugin mit Skills make-map/make-anim/make-model/fwjelaa-*, CC BY 4.0) hochgeladen. Geprüft (Hook = lokaler Luau-Check, Obsidian-Plugin nur Graph-Farben, kein Netz). Auf Wunsch in den Vault **AI-Roblox-Games/fwjelaa/** gelegt (≈ 350 MB, in 15 Pushes), Übersichtsnotiz „fwjelaa Studio“, CLAUDE.md sagt Claude, die fwjelaa-Skills für Roblox-Arbeit zu lesen.

## 2026-12-21 ~13:00 Rain Catcher Simulator – Vorschau
- Neue Spielideen im Vault: One Umbrella, dann (Nutzerwunsch Simulator) Rain Catcher Simulator.
- Neues Skript `video-studio/roblox/blender/rain_sim_preview.py`: Stadtplatz (Wasserturm, Häuser, Tore, Regen, Spieler mit Schirm), 5 Schirm-Stufen, 3 Puddle Pets. Bilder im Vault unter Bilder/rainsim_*.jpg.
- Wartet auf OK des Nutzers, danach Karte (fwjelaa make-map) und Luau-Systeme.

## 2026-12-21 ~13:30 Drei Pakete geprüft und eingebaut
- art-pipeline + UI Icon Pack privat in AI-Roblox-Games (Tools/, Assets/), Test-Build Lamp_Post + Icon_Coin mit bpy 5.3 ok. Router-Zeile ergänzt.
- Rain Catcher Simulator: Vorschau gezeigt, nächster Schritt nach OK: Karte + Luau-Systeme (Icons/UI aus den neuen Paketen).

## 2026-12-21 ~14:00 Weitere Pakete eingebaut
- Vault Tools/: fwjelaa-cutscene, SkitKit (ohne Videos/Stimmen), voxel-pet-design-prompts. Router ergänzt.
- Offen: OK des Nutzers zum Rain-Catcher-Look → dann Karte + Luau-Systeme (+ Werwolf-Boss-Cutscene).

## 2026-12-21 ~14:30 make-ragdoll, claude-eyes, Porcelain Line eingebaut (privat im Vault)
- Offen weiter: OK zum Rain-Catcher-Look → dann Design-Dokument + Phasen-Pläne (Porcelain-Line-Ablauf), Karte, Luau.

## 2026-12-21 ~14:50 Skill-Tests
- Getestet in der Cloud: art-pipeline (Regen-Set + Icons), HUD-Entwurf (UI-Kit + Icon Pack), make-model (Boot Frog, 16k Dreiecke, ROBLOX READY), make-anim (Run/GroundSlam/SpinKick), claude-eyes, Luau-Compile aller Studio-Kits (0 Fehler). Ergebnisse: Vault-Notiz „Test - neue Skills“.
- Neu: `video-studio/roblox/blender/bpy_blender_wrapper.sh` (als `blender` in PATH legen, BPY_PYTHON=<bpyenv python>), fwjelaa-Kits in einer Kopie mit CLOUD_CYCLES=1 auf Cycles umstellen.

## 2026-12-21 ~15:30 Roblox-VFX-Auftrag (Prompt „ROBLOX VFX MASTER“)
- Stufen 1-7 erledigt bis auf den Studio-Test: Werkzeug-Check, geprüfte Fakten (Creator Hub), Guide (11 Lektionen, Vault `VFX/Guide`), VfxKit (`roblox/vfx-kit`), 13 eigene Texturen, 5 Demos + StormAura, Test-Panel, Installer, Skill `roblox-vfx`.
- Prüfungen hier: luau-lsp Typen (Roblox-Defs), check_props (214 Props), Mock-Smoke-Test (alle PASS). Werkzeuge luau/luau-lsp/globalTypes in der Scratchpad – bei neuer Sitzung neu laden (GitHub Releases luau-lang/luau, JohnnyMorganz/luau-lsp).
- Offen (Laptop): Installer in Studio, visueller Test, ARC_ROTATION prüfen, Texturen hochladen, VFX Forge mit ForgeAudit prüfen.

## 2026-12-21 ~16:45 Oddblock Skills
- 19 Skills aus ralstonraphael/oddblock-skills + White-Layer-Zip eingebaut (Liste: licenses/oddblock-skills-NOTICE.md). Noch NICHT ausgeführt/getestet (Auto-Mode blockierte das Ausführen fremder Skripte ungeprüft). Rest-Liste im Vault.
- Laptop-Sitzung hat parallel VfxKit in Studio getestet, Texturen hochgeladen und Animationen ergänzt (Commits b5f27c8..56825b7).

## 2026-12-21 ~17:10 Rain Catcher M1
- Gebaut im Vault unter Games/RainCatcher (Economy, PlayerData mit Lease, Server, Client, Test-Platz, Installer). Checks: tools/check.sh (Unit, luau-lsp, Server-Smoke mit Roblox-Imitation). Studio-Test auf dem Laptop offen (Anleitung: Vault „Rain Catcher/03 M1 Stand“).

## 2026-12-22 voice1 – Schritt 1 (Vorschau-Bilder)
- Neuer Baukasten `video-studio/film3d` (Blender/Cycles, kostenlos, CC0-Grundformen): echte Gesichter mit Mimik, Strähnen-Haare, Kleidung, echtes Licht. Einrichten: `bash video-studio/film3d/setup.sh`.
- Gebaut: Eli, Mama, Flur mit Treppe + Lamellen-Schrank, Veranda, Straße, Nachbarhaus, Regen. Vorschau-Bilder: Eli, Mama, Haus außen, Flur, Türspion, letztes Bild (`shots_voice1.py`).
- **PAUSIERT auf Wunsch des Nutzers** (Rendern dauert zu lange). Skill `horror-film-studio` gespeichert, Horror-Kanal ist eine Idee. Nur weitermachen, wenn der Nutzer es sagt. Dann Schritt 2: Stimmen, Geräusche, kurze Vorschau (Kopien der Stimme = immer dieselbe Audiodatei), dann Schritt 3: fertiges Video + Cover + Texte.

## 2026-12-23 voice1 – Schritt 2 (Vorschau 0–16 s)
- Nutzer hat voice1 wieder freigegeben. Fertig: alle Stimmen + Ton für das ganze Video (102 s), Szenen a1–b3 animiert (0–16 s), Schnitt-Werkzeug `film_cut.py`.
- Beim Prüfen behoben: Augenrollen, weißes Haar von hinten, zu kleiner Mund, weißer Rand beim Blinzeln.
- Danach: OK des Nutzers zur Vorschau abwarten, dann Beats 2–9 nach TREATMENT.md bauen (`film_voice1.py`), in Stücken rendern, Zwischenstände auf Branch `videos` sichern. Arbeitsordner `/home/user/v1work` ist NICHT im Repo.
- 2026-12-23 01:30: Vorschau (16,4 s) fertig, geprüft, an den Nutzer geschickt. Gemessen: ca. 6–7 Minuten Rendern pro Sekunde Film mit Figuren → Rest (86 s) ca. 7–9 h. Der Container startet manchmal neu (Bilder blieben erhalten): `q4.sh`-Art benutzen, fertige Bilder werden übersprungen.

## 2026-12-23 voice1 – Schritt 3 (FERTIG)
- Nutzer: „Ganzes Video bauen“. Ganzer Film gerendert (102 s, 1080x1920, ca. 7,5 h), geprüft, mit Titelbild und Texten geliefert. MP4, Cover und Texte auf Branch `videos`, Texte auch in `episodes/voice1/beschreibung.txt`.
- Beim Prüfen behoben: Lippen schauten durch die Hand (k2), verwischte Arme (Zwischenbilder), Bild zu dunkel fürs Handy, Tonspitzen.
- Bekannte Schwächen: Kleidung wirkt etwas wie Knete, wenig schnelle Bewegung (film_gate-Wert 0, bei diesem ruhigen Grusel gewollt), beim Blinzeln für 1–2 Bilder dunkler Lidrand.
- Offen: Rückmeldung des Nutzers; Horror-Kanal ja/nein.

## 2026-12-23 vfx-meister Runde 7 (8 Referenz-Videos)
- Neu: `roblox/vfx-kit/tools/cine` (Player, 16 Bilder, 8 Szenen als Vorschau-Film). Anleitung: Skill vfx-meister, Job 4. Filme liegen NICHT im Repo (neu rendern: `render.mjs`).
- Offen: eine Szene in echten Roblox-Code umsetzen (Luau-Export fehlt), Bilder am Laptop hochladen, Studio-Vergleich. fog1 Schritt 4 (ganzes Video) wartet weiter auf das OK des Nutzers.

## 2026-12-23 vfx-meister Runde 8 (Tricks vom Schwarzen Loch)
- `tools/cine` kann jetzt Kern-Schutz (`K.post({core})`), Nebel (`K.mist`) und Lichtspur vorne/hinten (`K.orbit`). star_hole und blue_hole neu. Offen: Goldstaub wolkiger, dichtere Treffer-Strahlen, Nebel als Bildfolge für Roblox speichern.

## 2026-12-23 vfx-meister Runde 9 (die anderen 6 Szenen)
- planet_cut, gold_circle, sea_dragon, storm_sword, fire_sword, cloth_fire überarbeitet; neue Bilder in `cine_textures.py` (puff, tongue, paint), `K.bolt` kann `kink`. Offen: Gischt wirkt noch etwas wie Eis, Drachenkopf einfach, kein Roblox-Code, kein Ton. fog1 Schritt 4 wartet weiter auf das OK.

## 2026-12-29 Explosionen (vfx-meister, sfx-designer)
- Neu: `skills/vfx-meister/references/anime-explosionen.md`, `roblox/vfx-kit/src/VfxKit/Blast.luau` mit `BlastSmall`, `FireBlast`, `GiantBlast`, Bilder aus `tools/blast3d.py`, Töne `video-studio/shared/sfx_lib/blasts.py`. Film zeigt die sechs Schichten einzeln, dann drei Größen (liegt nicht im Repo).
- Offen: Urteil des Nutzers; danach 8 Bilder und 6 Töne hochladen (Laptop, Ja nötig), Studio und Handy: laufen `body` und `heat` genau übereinander? Alte `explosion_big` und `explosion_far` klingen zu kurz und zu hell, erst nach dem OK umbauen.
