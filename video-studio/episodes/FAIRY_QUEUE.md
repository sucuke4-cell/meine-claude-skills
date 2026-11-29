# Fairy-tale production queue (user asked 2026-11-29: make ALL, one after another, learn from every mistake)
Order (variety): each line = idea id · episode dir · status
1. F1  Red Riding Hood reversed (wolves afraid of the forest) · wolf1 · DONE (videos branch)
2. F16 Headless rider returns lost things · rider1 · DONE (videos branch)
3. F26 Elves and the shoemaker · elves1 · DONE (videos branch)
4. F7  Pied Piper, 100 years · piper1 · DONE (videos branch)
5. F25 Rip Van Winkle, daughter kept his chair · ripvan1 · DONE (videos branch)
6. F22 Monkey's paw (child-safe) · paw1 · DONE (videos branch)
7. F24 Emperor's new clothes · emperor1 · DONE (videos branch)
8. F14 Baba Yaga tests kindness · yaga1 · DONE (videos branch)
9. F19 Giant in the clouds (beanstalk) · giant1 · DONE (videos branch)
10. F20 Fisherman's wife, every wish costs the sea · fish1 · DONE (videos branch)
11. F18 Wooden puppet becomes real · puppet1 · DONE (videos branch)
12. F17 Ali Baba, magic words · sesame1 · DONE (videos branch)
13. F23 Tower without a door (Rapunzel) · tower1 · DONE (videos branch)
14. F21 Down the well, seasons are made (Frau Holle) · holle1 · DONE (videos branch)
15. F27 Selfish giant's winter garden · garden1 · DONE (videos branch)

Per episode deliver: out/<ep>.mp4, out/<ep>_thumbnail.jpg, out/<ep>_beschreibung.md → pushed to branch `videos`.
Checklist: glitch_check.mjs before render · 1-fps review · qa.py + pace_check.py after encode · fix → re-render range.
Lessons learned go into skills/glitch-guard/SKILL.md ("Lessons") and skills/pace-and-polish/SKILL.md.
