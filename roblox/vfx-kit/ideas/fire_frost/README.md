# Draft: fire and frost aura with their own shapes (2027-01-02)
Waits for the user's choice: fire A (licks) or B (mane), frost A (needles) or B (hoar frost). Picture: `ideen.jpg`. Nothing is built into the kit yet.
Why: today both use the same round cloud picture, outlines 0.95 alike. Drafts: 0.56 to 0.71.
Run in this folder: `mkdir -p tex m && python3 draw.py && python3 licks.py && python3 show.py` (first look `a.jpg`), `python3 board.py` (board and film). `tex/` and `m/` stay out of git.
After the choice: pictures into `tools/aura_textures.py`, the chosen branch into `rim()` of `tools/vfx_recipe.py` and the Luau side, all five levels, phone, `aura_check.py`, `aura_styles.py all`. Frost B is weak by day (33 %), needs a darker layer.
Rules: flame = stretched noise that runs up and tears the top; drawn drops look like a cartoon, a small 2D fluid looks like worms. Ice = straight needles outwards, `Orientation=VelocityParallel` on attachments turned outwards, so it is right from every side. Cold mist sinks.
