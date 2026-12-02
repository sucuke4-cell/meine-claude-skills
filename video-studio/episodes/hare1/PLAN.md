# hare1 — Nachbau des Hasen-Memes „Patrick“ (Plan, 2026-12-02)

Auftrag des Nutzers: das bekannte Meme-Video (Junge ruft seinen Feldhasen „Patrick“ und füttert ihn mit Kohl) **genauso nachbauen**, aber in unserem 3D-Stil, mit eigenen Figuren, **ohne Ton** – der Nutzer legt in TikTok den Original-Sound drunter. Darum muss alles **auf die Zehntelsekunde** zum Sound passen.
Vorbild-Video: nur im Scratchpad der Sitzung, NICHT im Repo (fremdes Video, Repo ist öffentlich). Fremdes Wasserzeichen und TikTok-Abspann werden nicht nachgebaut.

## Analyse des Vorbilds (34,9 s; echtes Bild bis 30,9 s, danach TikTok-Abspann)
Ein einziger Handy-Shot, Hochformat, leicht wackelig, Tageslicht vom Fenster.
Set: Sofa mit gemusterter Decke (Blumen + Karo, beige/braun), Gardine + Fenster hinten, grüne Schüssel mit Kohlblättern.
Figuren: großer Feldhase (aufrecht auf den Hinterbeinen, sehr lange Ohren mit schwarzen Spitzen, große Augen), kleiner Junge im weißen T-Shirt + blauer Hose sitzt rechts daneben.

Ton = nur die Stimme des Jungen (Russisch/Ukrainisch). Rufe (aus Pausen-Messung):
| Zeit | Ruf |
|---|---|
| 0,0–1,1 s | „Patrik!“ |
| 5,5–6,2 s | „Patrik!“ |
| 8,7–9,9 s | „Kapustotschka“ (Kohlchen) |
| 15,0–16,3 s | „Patrik!“ |
| 19,3–20,3 s | „Patrik!“ |
| 22,1–23,7 s | „Wot, kapustotschka“ |
| 25,8–27,4 s | „Patrik!“ |
| 30,0–31,9 s | „Patrik!“ |

Bildablauf:
| Zeit | Was passiert |
|---|---|
| 0–9 s | Hase steht steif aufrecht in der Mitte, schaut in die Kamera, Ohren zucken. Junge rechts hält ihm ein Kohlblatt hin, lacht. |
| 9–11 s | Hase hebt die Vorderpfoten (putzt sich kurz). |
| 11–17 s | Hase steht wieder still, kaut; Junge lacht, wedelt mit dem Blatt. |
| ~17 s | Hase dreht den Kopf zur Seite → Profil, großes Auge zur Kamera. |
| 17–22 s | Profil-Hase; Junge füttert/zeigt Kohl. |
| 22–24 s | Kamera geht näher ran, Hase dreht sich zur Kamera. |
| 24–27 s | Hase kommt ganz nah, schnuppert an der Linse → Fell/Nase füllt das Bild, unscharf. |
| 27–29 s | Riesiges Ohr + Auge ganz nah, Hase läuft an der Kamera vorbei. |
| 29–31,9 s | Hase hoppelt übers Sofa weg, Junge streckt lachend das Kohlblatt hinterher. Ende. |

## Umsetzung (unser Stil)
- Eigener Junge (Block-Figur, neues Gesicht/Haar, weißes T-Shirt), Mund öffnet sich genau bei den Ruf-Zeiten (lip-sync auf die Tabelle).
- Neuer Hase „Patrick“ in creature-craft (fehlt bisher: Fell, lange Ohren mit schwarzen Spitzen, Schnurrhaare, aufrechte Pose, Kauen, Ohr-Zucken, Pfoten putzen, Hoppeln). Wird als Skill-Erweiterung gespeichert.
- Zimmer mit interiors/room_kit: Sofa, gemusterte Decke, Gardine, Fensterlicht; cinematic-lens für Handy-Look (Wackeln, Unschärfe bei Nah-Schnuppern).
- Keine Untertitel, kein Text, kein Serien-Badge, KEIN Ton in der Datei. Länge 31,9 s.
- Extra zur Kontrolle (nicht zum Hochladen): Vorschau mit Original-Ton, damit der Nutzer prüfen kann, ob es synchron ist.
