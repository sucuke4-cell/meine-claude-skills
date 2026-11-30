---
name: packaging-lab
description: "Titles, thumbnails and posting for the user's story videos, from a measured study of a successful faceless-AI channel (E'Calm, 36 videos: concrete numbers, a time frame and a 'full system' promise in titles; one recognisable thumbnail template with face, proof and 2–3 huge words; long formats far above short ones). Turns it into rules for story Shorts and compilations: specific title formulas, a series thumbnail template, A/B testing, and posting each video to YouTube, TikTok, Instagram Reels and Facebook Reels with platform-specific text. Use when writing titles, thumbnails or descriptions, and before uploading (search/SEO side: upload-launch)."
---

# Packaging Lab — the title and thumbnail decide if anyone watches

## What the study showed (E'Calm, measured 2026-11-29 from the public video list; used as a benchmark, never copied)
| In the title | median views with | median views without |
|---|---|---|
| a concrete $ number | 119 500 | 19 500 |
| "Full System / Full Course" | 220 500 | 17 500 |
| a time frame (7 days, 19 minutes) | 75 000 | 22 500 |
| "Copy" (my strategy) | 70 000 | 31 000 |
| "Niche" | 21 000 | 62 000 |
| "Hidden / Secret / Nobody" | 24 000 | 57 000 |

- **Video length:** videos longer than 15 min reached a median of 145 000 views, shorter ones 15 000. His newest 18 videos reached 130 500, the oldest 18 10 300.
- **Thumbnails:** he always uses the same template. His face is on one side, pointing at "proof" (a dashboard, a number, a subscriber card). Around it sit 2–3 huge words with a yellow/white contrast, plus a red arrow or a circle. Recognisable from across the room.
- **Read with care:** this is correlation, not proof. The channel also grew over time, and the money numbers are his own claims. What transfers is the principle: **concrete beats vague, and proof/promise beats mystery words.**

## Rules for the user's story videos
1. **Titles are concrete, not mysterious.**
   - Bad: "A Hidden Secret…".
   - Good: a specific strange fact plus a time or number: "He Slept for 20 Years… His Daughter Kept His Chair", "Every Wish Made the Sea Angrier", "She Fell Down a Well and Came Home Covered in Gold".
2. **The title formula:** [concrete strange event] + [cost/twist hint] ≤ 60 characters, plus 1 emoji at the end. Numbers help (20 years, 100th birthday, 3 wishes, 30 m braid).
3. **One thumbnail template for the whole series** (recognition = clicks on the next video):
   - same font (thumbnail.mjs);
   - TOP line white, BIG line 1–3 words in the series colour, small line ≤ 22 characters;
   - the strongest emotion face or the magical object, large;
   - one bright accent (glow, arrow or circle) pointing at the key thing.
4. **Proof / payoff in the thumbnail:** show the result, not the setup (the gold, the giant, the walking hut).
5. **A/B test:** on YouTube use "Test & Compare" with 2–3 thumbnails per video. Log the winner in performance-loop.
6. **Series signals:** "Part 2", "Fairy Tales Retold #7" and a playlist per series. End every video with the question and point to the next story.

## Thumbnail modelling (from the full tutorial watched 2026-11-29)
1. Search the niche on YouTube. Pick **3 channels with a similar style** and look at their best-performing thumbnails (sort by Popular).
2. Write down only the **layout**: where the face/character sits, how many words, colours, what the "proof"/payoff object is, arrow or no arrow.
3. Rebuild that layout with **our own character, our own scene and our own words** (thumbnail.mjs). Never trace, re-colour or reuse someone else's image; never put another creator's character or face in it.
4. Make 2–3 variants and A/B test them (rule 5).

## Posting to every platform (same video, own text)
| Platform | Title / first line | Hashtags | Note |
|---|---|---|---|
| YouTube Shorts | the concrete title (≤ 60 chars) | 3–5 (#shorts #story #animation + topic) | add to a playlist; pinned comment = the end question |
| TikTok | hook sentence + emoji | 4–6 incl. #fyp optional | reply to the first comments with a video when possible |
| Instagram Reels | hook + 1 line of story + question | 5–8 | cover image = the thumbnail |
| Facebook Reels | same as Instagram, a little longer | 3–5 | a separate audience = extra reach for free |

`out/<ep>_beschreibung.md` gets all four blocks from now on.

## Long-form (bigger money per view)
Long videos made far more views on the studied channel, and long-form YouTube pays more per view than Shorts. Use **compilation-maker** to turn 8–15 finished Shorts into one 8–12 min video with chapters, and give it its own thumbnail in the same template.

## Wording
Titles and platform texts go through `human-speak` before upload. Keep the concrete hook and the number; remove AI phrasing (secret-insight framing, "Here's where it gets crazy", emoji on every line).

## Cover lesson (dragonegg1, 2026-11-30)
- A plain frame from the video made a weak cover. Better: a **cover-only layout** in scene.js (`if (window.COVER) { … }`) that stages the contrast of the story in ONE image (hero + small thing in front, the giant payoff behind, low wide angle, eyes glowing), rendered with `shared/tools_cover/cover_shot.mjs` (custom camera, no captions).
- Text with `shared/tools_cover/thumbnail_free.mjs`: setup line at the top, payoff line at the very bottom, never over the face; one small joke tag (e.g. ← "lizard" pointing at the dragon).
