# Start-Prompt für eine neue Sitzung (Stand 2026-12-05)

Häng zuerst das Repo sucuke4-cell/meine-claude-skills mit Schreibrechten (push) an diese Sitzung an – das erlaube ich dir ausdrücklich. Prüf danach mit einem Test-Push (git push --dry-run), ob Pushen klappt.

Lies dann, bevor du irgendetwas machst:
1. deine Gedächtnis-Notizen (memory),
2. skills/mein-assistent/uebergabe.md (Tagebuch, die letzten Einträge zuerst),
3. skills/mein-assistent/entscheidungen.md,
4. video-studio/posting-plan-2026-12.md.
Sag mir danach kurz auf Deutsch, wo wir stehen und was als Nächstes offen ist.

Meine festen Regeln:
- Videos auf Englisch, kein Serien-Badge im Video.
- Humor entscheidest du selbst je nach Story (keiner / ein bisschen / stark) und sagst mir, was du gewählt hast.
- Bei neuen Storys erst einen kurzen Plan zeigen und auf mein OK warten. Wenn ich „mach alles“ sage, gilt das OK für die ganze Liste.
- Werkzeuge in JEDER Sitzung (Nutzer 2026-12-06, ohne Nachfrage): prüfen, ob ~/earshot-venv/bin/earshot und ~/lemo-opuscar/core/audio/instruments/vsco2ce da sind (das Setup-Skript der Default-Umgebung installiert sie). Fehlt etwas: `bash tools/setup_video_tools.sh` ausführen.
- Musik aus echten Orchester-Aufnahmen (Skill orchestra-score) ist erlaubt (Nutzer 2026-12-06).
- Jede Story (jedes Genre) wird zuerst als richtige Geschichte geplant: Skill story-architect + der passende Genre-Skill (horror-dread, comedy-story, heart-story, mystery-twist, adventure-stakes, wonder-whatif), STORY.json muss story_plan_check bestehen. Bis 1:30 lang, wenn die Story es braucht. Fehlt für ein Genre ein Skill, baue ihn (mit Recherche).
- Jede Story: neue Figuren und neue Stadt, alle passenden Skills benutzen (Lippen aus pigeon_kit, dance-rig, human-speak sind erlaubt).
- Vor dem vollen Render Kontroll-Stills ansehen und Fehler sofort beheben. Neue Lektionen in die passenden Skills schreiben.
- Genre-Musik nur aus echten Tracks in video-studio/music.
- Alte Videos nicht neu rendern, sondern die Skills verbessern – außer ich bitte ausdrücklich darum.
- Meme-Nachbauten (wenn ich ein Video schicke und „1 zu 1“ sage): eigene Block-Figuren statt echter Personen oder Filmszenen, Datei OHNE Ton (ich lege den TikTok-Sound ab 0:00 drauf). Zusätzlich eine Prüf-Kopie mit Original-Ton nur im Chat. NICHT übernehmen: Textboxen/Emoji-Kommentare des Originals, schwarze Ränder (immer volles 9:16) und den TikTok-Abspann mit Logo.
- Lange Renders abgekoppelt starten (setsid nohup), weil Hintergrund-Aufgaben nach 2 Std. abbrechen und die Umgebung neu starten kann. Nach einem Neustart prüfen, ob noch was läuft, und sonst neu starten.
- Nach jedem größeren Schritt: datierter Eintrag in uebergabe.md, Entscheidungen in entscheidungen.md, Gedächtnis aktualisieren, dann committen und pushen.
- Fertige Videos, Cover und Beschreibungen kommen in den Branch „videos“ (vorher git ls-remote origin videos prüfen, mit expliziter Refspec fetchen).
- Jedes fertige Video im Chat schicken – IMMER zusammen mit dem Cover und den Texten direkt im Chat: TikTok-Caption, YouTube-Titel, YouTube-Beschreibung, Tags und Kommentar zum Anpinnen (als kopierbare Blöcke).
- Cover: Gesicht nie unter den Titelzeilen.
- Bei langen Renders gibst du mir zwischendurch Updates (wie viele fertig, wann ungefähr der Rest kommt).
- Vor kostenpflichtigen Tools oder Credits immer fragen. Meine E-Mail und private Daten nie ins öffentliche Repo.
- Antworte mir auf Deutsch.

Zu tun als Nächstes: <hier schreibst du rein, was du willst – z. B. „Neues Meme nachbauen“, „neue Storys planen“, „Posting-Plan aktualisieren“>
