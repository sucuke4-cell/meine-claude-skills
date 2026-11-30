---
name: upload-launch
description: "Uploads the user's story videos to YouTube the way small channels get found: free keyword research from real search suggestions, a search-optimised description and tag list built by seo_pack.py (keyword in the first line, summary, series line, question, hashtags, tags under 500 characters), one playlist per series, the YouTube Studio settings that matter (category, language, made-for-kids answered truthfully, altered-content label, channel keywords), uploading unlisted and publishing only after HD processing, and the first 48 hours. Use before every upload, when setting up a new channel, or when the user asks about tags, keywords, description, SEO, playlists or 'why does nobody find my video'."
---

# Upload & Launch — so the right people find the video

Tool: `video-studio/shared/seo_pack.py` → `out/<ep>_upload.md` (title, description, tags, checklist).

## Why (tutorial from a faceless-AI channel, watched in full 2026-11-29; principles only)
- A new channel gets its first viewers from **search**: "If you get views from search early, you are more likely to get views from browse." He shows his traffic sources: a big share came from YouTube search because of good keywords.
- He looks keywords up in a **keyword tool, not by asking AI**, because AI guesses, while tools and search suggestions show what people really type.
- The description comes from three things: **keywords + title + script**.
- One **playlist per topic/series**. Every next episode goes into it.
- He uploads **unlisted**, waits until processing has finished (otherwise the video starts in low quality and early viewers leave), and then publishes.
- **Language settings** (video language English). YouTube can then offer automatic dubbing/subtitles and reach more countries.
- His title promise ("monetize in 7 days") is marketing. Real monetisation needs YPP thresholds (check the current numbers on YouTube's help page). We take the method, not the promise.

## Keyword research (free, on the phone)
1. In the YouTube app's search bar, type the topic slowly ("scary story ani…", "fairy tale ret…") and write down the suggestions. They are real searches. Also try "how", "why" and "what if" in front.
2. Optional free tools: vidIQ or TubeBuddy free tier (look up the price first, see the cost rule in mein-assistent). Pick terms with high search interest and not only giant channels in the results.
3. Choose 1 **main keyword** (goes into the title or the first description line) + 5–12 supporting ones.

## Build the pack
```bash
python3 shared/seo_pack.py <ep> --title "…" --keywords "main keyword,second,third,…" \
  --script episodes/<ep>/script.txt --series "Series name" --part 3 --next "Part 4 on Friday"
```
- It warns if the main keyword is not in the title and if the title is longer than 70 characters.
- `packaging-lab` stays responsible for the title formula and the thumbnail. This skill is the search and settings side.

## YouTube Studio, once per channel
- Channel name, handle and description contain what the channel is about (e.g. "animated fairy tales retold").
- Settings → Channel → **Channel keywords**: 5–10 niche terms. Country set.
- Verify the account (phone), so custom thumbnails and longer videos work.

## Every upload
0. Run `ship-gate` first: only a SHIP verdict gets uploaded.
1. Upload as **Unlisted**. Paste title, description and tags from `<ep>_upload.md`. Add the thumbnail.
2. Playlist: the series playlist. For episode 1, create it with the same title and description.
3. **Made for kids:** answer truthfully. It is a legal question (COPPA), not a trick. If the video is mainly aimed at children (fairy tales told for kids), say yes. This switches off comments and some features. Our stories aim at a general/teen audience; if unsure, tell the user.
4. Show more → **Altered or synthetic content**: answer truthfully (realistic-looking AI content needs the label; clearly animated stories usually don't, check YouTube's current wording). Category **Entertainment** or **Film & Animation**. Video language **English**.
5. Wait until **HD processing is done**, then set Public or schedule it for a fixed time (the same time every posting day helps returning viewers).
6. After publishing: pin a comment with the end question, answer the first comments, and after 48 h log the stats in performance-loop.

## Shorts vs long-form
- Shorts: title + 3–5 hashtags. Search matters less, the first second matters more (story-shorts-playbook).
- Long-form (compilations, series finales): full SEO pack plus chapters (compilation-maker writes them). This is where search traffic adds up.

Related: `packaging-lab`, `series-engine`, `compilation-maker`, `performance-loop`, `mein-assistent` (cost rule).

## Wording
Before pasting, run the title, description and pinned comment through `human-speak` (no AI phrasing like "Here's the kicker", "unlock", "It's not X, it's Y"). Hashtags and the hook question stay.
