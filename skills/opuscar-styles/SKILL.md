---
name: opuscar-styles
description: "Knows when and how to use the Lemo-Opuscar library (99 film styles made in code: watercolor, ukiyo-e, neon tubes, blueprint, brick toy, rubber hose, backrooms, stick explainer, news caption, oscilloscope, LiDAR, stained glass, paper lantern …, each with a STYLE.md and a demo film; installed at ~/lemo-opuscar) for NEW projects that are not our block-avatar story Shorts: the tech channel (Byte Receipts), explainers, the sleep/ambience channel, brand or launch films, music videos, a fresh look for a series. Covers install, which styles fit which project, vertical 1080x1920, cost (30–60 min and many tokens per film), licence limits (docs CC BY-NC: follow them for our films, never copy them into the public repo or the Creator Pack) and the 'make a style your own' method for a channel look. Use when the user starts a new channel/project, wants a new visual style, or asks for a film in a named art style."
---

# Opuscar Styles

## What it is
A library of 99 film styles for Claude (github.com/lemomo-ai/lemo-opuscar). Each style has `styles/<slug>/STYLE.md` (look, motion, sound palette, native moves, engine) and a demo film; shared tools render canvas/WebGL/three.js pages frame by frame with Playwright, Kokoro voice, sample-based music. Same technology as our video-studio, different focus (stylised 16:9 films, explainers, brand films).

## Install (automatic: Default environment setup script / tools/setup_video_tools.sh; manual steps below)
```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/lemomo-ai/lemo-opuscar.git ~/lemo-opuscar
cd ~/lemo-opuscar && git sparse-checkout set --no-cone '/*' '!/styles/*/demo/' '!/styleboard/' '!/docs/readme/'
python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt     # + requirements-voice.txt for their TTS tools
npm install --no-audit --no-fund                                             # playwright-core + three; use OUR chromium (/opt/pw-browsers/chromium), don't install another
```
Demo source of one style: `git sparse-checkout add /styles/<slug>/demo/`. ffmpeg 7+ is recommended by them (container has 6.x: fine for our use, their mux.sh may complain). Three styles need a paid image generator (Manga Panels, Text Flash Cuts, Comic History) — ask before using those.

## Which styles for which project
- **Byte Receipts / tech explainers:** blueprint, iso-infographic, flat-space-explainer, stick-explainer, caption-news, spreadsheet, oscilloscope-math, living-screencast, swiss-motion, text-flash-cuts (✦ needs image gen).
- **Sleep / ambience loops:** paper-lantern, firefly-pointillism, watercolor, colored-pencil, lowpoly-island, tilt-shift, stained-glass.
- **Story with a special look (an episode or a series):** brick-toy, rubber-hose, papercut-red, engraving, kino-montage, scratch-film, backrooms (horror!), ukiyo-e, one-bit-dither.
- Browse all: `~/lemo-opuscar/styles/README.md` or the gallery lemomo-ai.github.io/lemo-opuscar.

## How to use it for a film
1. story-architect + genre skill + film-director first (our story rules still apply).
2. Read the chosen `STYLE.md` fully; follow their AGENTS.md workflow: treatment BEFORE opening the style's DEMO.md, then learn only techniques from the demo, never its story or shots.
3. Vertical for our channels: pass `--size 1080x1920` to their render tools and lay out from innerWidth/innerHeight.
4. Our gates still run: captions, loudness −14, speech check, cover rules, branch videos.
5. Budget: tell the user it takes 30–60 min and a lot of tokens per film.

## Make a style our own (channel look)
Sort a base style's parts into **safe to change** (palette, type, pace, sound palette, one signature move), **changes its character** (materials/rendering, colour logic, camera grammar) and **can't change** (its essence and engine — change those and pick another base). Ask the user one question at a time (≤ ~10), show one style frame side by side with the base, then a 15–30 s demo. Save a kept style under `~/lemo-my-styles/<slug>/` AND record it in our channel-look skill (looks/NAME.json) so it survives new containers (copy our own files into the repo, not their docs).

## Licence (important)
- Films we make are the user's, commercial use included, no credit needed (third-party samples keep their terms: VSCO 2 CE is CC0).
- Code (core/, tools/): MIT. Docs (every .md incl. STYLE.md): CC BY-NC 4.0 with an extra permission to follow and adapt them for our own films. **Never copy their docs into the public skills repo, the Creator Pack or a course** — that needs a commercial licence from LemoLab. Our skills contain only ideas in our own words.
- Don't reuse Clawd (Anthropic's mascot) or third-party marks from their demos. Skip their map/border rules unless a film shows maps.
