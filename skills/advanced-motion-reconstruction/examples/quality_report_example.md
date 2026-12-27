# Qualitätsbericht (Stand 25.12.2026)
Alles hier ist gemessen. Was nicht gemessen ist, steht unter „Offen“.

## Gesamt
| Prüfung | Ziel | R6 | R15 |
|---|---|---|---|
| Bilder rekonstruiert | alle 5.687 | 5.687 | 5.687 |
| Fuß rutscht am Boden (tragende Kante), Gesamtspur | unter 1 % der Körperhöhe | 0,0 % | höchstens 0,09 % |
| Fuß rutscht am Boden, alle Geh-, Lauf- und Duck-Loops | unter 1 % | 0,0 % | 0,0 % |
| Füße unter dem Boden | 0 | 0 | 0 |
| Arm oder Bein mehr als 15 % im Oberkörper | 0 Bilder | 0 (vorher 355) | 0 (vorher 141) |
| Hände und Füße in der Kletterwand | 0 | höchstens 0,04 Stud | höchstens 0,04 Stud |
| Griff rutscht beim Klettern | – | 0 | höchstens 0,043 Stud |
| Abstand zum Originalbild, Mitte (Median) | so klein wie möglich | 4,1 Pixel = 1,8 % der Körperhöhe | 5,0 Pixel = 2,2 % |
| Abstand zum Originalbild, schlechteste 10 % ab | – | 5,3 % | 5,8 % |
| Roblox-Datei gegen Berechnung | gleich | unter 0,000001 | unter 0,000001 |

Der Bildabstand gilt für die sichtbaren Körperteile (R6 89 %, R15 95 % aller Teile). Verdeckte Teile kann niemand messen.
Das ist **keine** Genauigkeit in Prozent, sondern ein Abstand: kleiner ist besser.

## Nach Bewegung (Median, % der Körperhöhe)
| | Idle | Walk | Run | Sprint | Jump | Land | Dash | Crouch | Climb | Fall | Fly |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R6 | 1,6 | 1,8 | 2,1 | 2,4 | 1,4 | 1,9 | 2,2 | 2,2 | 1,6 | 1,6 | 1,2 |
| R15 | 2,3 | 1,8 | 2,0 | 1,9 | 2,0 | 2,8 | 2,2 | **3,3** | 1,8 | 2,0 | 2,7 |

## Kick Kick Slam
Bildabstand 1,6 % (Median). Fuß rutscht bei R15 höchstens 0,02 %, bei R6 0 % (ein Kontakt 0,38 %).

## Schwächere Stellen (ehrlich)
1. **Kopfdrehung:** Der Kopf ist fast rund und einfarbig. Nur etwa 40 % der Kopfbilder sind messbar. Neigung und Drehung sind begrenzt und teilweise geschätzt.
2. **R15 Ducken:** größter Abstand (3,3 %). Im Pfosten-Tunnel (Bilder 3240 bis 3480) steht die Figur im Hauptbild noch etwas zu groß.
3. **Duck-Richtungen:** Das Video zeigt pro Richtung nur 33 von rund 45 Bildern. Der Rest kommt aus der gespiegelten Gegenrichtung.
4. **Gespiegelte Richtungen:** stehen in `roblox/clips.csv` in der letzten Spalte (zum Beispiel R6 Run_A aus Run_D, R15 Run_D aus Run_A).
5. **Rückwärtsflug R6** (Bilder 4820 bis 4840), **Hochziehen an der Kante** (4430 bis 4510) und der **Laufweg oben auf dem Turm** (4549 bis 4612) sind teilweise geschätzt.
6. **Kick Kick Slam, Bilder 106 bis 108:** Das Bein ist vom Lichtblitz verdeckt. Der Rückstoß der Puppe ist teilweise geschätzt.
7. **R15 Fall_Up** hat eine sehr schnelle Kniebewegung.

## Offen
- **Nicht in Roblox Studio abgespielt.** Der Laptop war nicht verbunden. Die Dateien sind gültig und zurückgelesen, mehr ist nicht bewiesen.
- Der Zeitversatz bei Treffern ist im Moveset nicht einzeln gemessen. Jedes Bild wurde auf genau dasselbe Bild im Original angepasst.
- Ob es sich „gut anfühlt“, entscheidest du.
