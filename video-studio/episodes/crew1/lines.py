# crew1 "Der Einzige, der nicht dazugehört" — German comedy (humor: strong, user 2026-12-02 "alle humorvoll"; human-speak allowed).
# Plan + the user's approval: no slur / disguised slur, no insult spam; everyday slang (Wallah, Digga, Bruder, Ehrenmann, Yalla) yes.
# Block "Lindenhof" (new), cast: Jonas (16, ironed shirt), Emre, Yusuf, Dilara, Onkel Hakan (barber). Voices = Chatterbox clones (german_voice.py):
# N = our narrator (narrator_ref.wav, user picked sample 1: exaggeration 0.5, cfg 0.5), the others = clones of Kokoro timbres (voices/refs).
# Spelling tweaks for the TTS: "Lahmadschun" (Lahmacun), "Bloque" never — "Block" is fine in a sentence.
REFS = {"N": "narrator_ref", "J": "refs/jonas", "E": "refs/emre", "Y": "refs/yusuf", "D": "refs/dilara", "H": "refs/hakan"}
EXAG = {"N": 0.5, "J": 0.55, "E": 0.65, "Y": 0.65, "D": 0.6, "H": 0.6}
SCENES = [
 (1, [(0.05, "N", "hook", "In unserem Block wird alles in der Gruppe geklärt. Wirklich alles.")], 0.3),
 (2, [(0.1, "N", "lahma", "Wer das letzte Lahmadschun kriegt? Acht Leute. Ein Kreis. Wird geklärt."),
      (0.2, "E", "meins", "Bruder, wallah, das war meins!"),
      (0.1, "Y", "zuerst", "Digga, ich hab's zuerst gesehen!")], 0.4),
 (3, [(0.1, "N", "jonas", "Dann zog Jonas ein."),
      (0.2, "J", "kuchen", "Guten Tag. Ich bin Jonas. Ich habe Kuchen mitgebracht. Mit Rosinen.")], 1.0),
 (4, [(0.1, "N", "hemd", "Jonas trägt ein gebügeltes Hemd. Seinen Rucksack mit beiden Gurten. Und er entschuldigt sich bei Türen."),
      (0.2, "J", "tuer", "Oh. Entschuldigung."),
      (0.3, "D", "werbist", "Bruder… wer bist du?")], 0.6),
 (5, [(0.1, "N", "geuebt", "Jonas wollte dazugehören. Also hat er geübt."),
      (0.2, "J", "wallah", "Wallah. Wal-lah. Bruder. Digga. Ehren… kartoffel?"),
      (0.2, "E", "nein", "Nein. Nein, nein, nein.")], 0.5),
 (6, [(0.1, "N", "kaufte", "Er kaufte eine Bauchtasche. Die gleichen Schuhe. Und dann ging er zu Onkel Hakan."),
      (0.2, "J", "schnitt", "Einmal genau den gleichen Schnitt wie Emre, bitte."),
      (0.2, "H", "freund", "Kein Problem, mein Freund."),
      (0.4, "N", "nicht", "Es war nicht der gleiche Schnitt.")], 0.9),
 (7, [(0.1, "N", "hand", "Dann der Handschlag."),
      (0.4, "J", "finger", "Au. Ich glaube, mein Finger ist ausgekugelt.")], 0.6),
 (8, [(0.1, "N", "kiosk", "Und dann kam der große Tag. Der Kiosk. Acht Leute. Ein letzter Döner."),
      (0.2, "Y", "klaeren", "Yalla. Wir klären das jetzt."),
      (0.3, "N", "bereit", "Alle waren bereit für die Klärung.")], 0.8),
 (9, [(0.1, "J", "excel", "Moment. Ich habe eine Excel-Tabelle gemacht."),
      (0.6, "N", "stille", "Und dann war es totenstill."),
      (0.3, "J", "prozent", "Wenn wir den Döner in elf Teile schneiden, kriegt jeder genau neun Komma null neun Prozent."),
      (0.5, "D", "genie", "Wallah… der Junge ist ein Genie.")], 0.8),
 (10, [(0.1, "N", "morgen", "Am nächsten Tag hatte der ganze Block gebügelte Hemden an."),
       (0.3, "E", "buegel", "Bruder, wo hast du das Bügeleisen her?"),
       (0.2, "J", "mama", "Von meiner Mama. Wallah.")], 1.0),
 (11, [(0.3, "N", "frage", "Wer ist in eurer Gruppe der Jonas?")], 1.8),
]
# pronunciation spellings for the TTS only (captions keep the real spelling from SCENES)
SAY = {"klaeren": "Jalla. Wir klären das jetzt.", "excel": "Moment. Ich habe eine Exzel-Tabelle gemacht.", "mama": "Von meiner Mama. Walla.",
       "genie": "Walla… der Junge ist ein Genie.", "meins": "Bruder, walla, das war meins!", "wallah": "Walla. Wal-la. Bruder. Digga. Ehren… kartoffel?"}
