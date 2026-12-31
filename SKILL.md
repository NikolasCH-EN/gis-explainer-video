---
name: gis-explainer-video
version: 1.1.0
description: Produce short vertical GIS/geospatial explainer videos with a hook-first, map-as-prop style instead of slide-reading. Use when the user wants a GIS concept explained as a 60-90 second social video (TikTok/Reels/Shorts/Threads/X), a script for one, or a repeatable series format for map misconceptions, projections, buffers, spatial joins, remote sensing, or similar topics.
---

# GIS Explainer Video

Turn one GIS misconception into a 60-90 second vertical video where the map
itself is the prop: layers peel, drag, shrink, stretch, and get stamped.
Never a slide deck with narration.

## Core formula (every episode)

1. **Hook frame (0-3s).** First frame must work muted: one giant claim in
   bold type plus the visual contradiction on screen. Example:
   "GREENLAND IS LYING TO YOU" over Greenland and Africa drawn the same size.
2. **The reveal.** One clean physical action proves the point: drag the
   landmass to the equator and it shrinks; peel the globe like an orange;
   slide the buffer ring across a river. One action, no morphing shapes.
3. **The mechanism.** Show *why* in one visual metaphor, not a definition.
   Flattening a sphere, stretching a rubber sheet, stacking transparent
   layers. Keep it under 20 seconds.
4. **The GIS decision.** Land on the practitioner takeaway as a choice:
   "Measuring area? Equal-area. Navigating? Mercator. Building locally? UTM."
   The viewer should leave with a rule they can apply, not a fact to memorize.
5. **The stamp + question.** A recurring series stamp flips from the lie to
   the verdict (e.g. LIE -> BUSTED), then one question that invites comments:
   "What did your map sacrifice?"

## Style rules

- Vertical 1080x1920, 60-90 seconds, narration in short spoken sentences.
- High-saturation pop palette, thick outlines, sticker-style landmasses,
  kinetic typography. A visual change every 2-3 seconds: hard cut,
  punch-in zoom, layer peel, stamp slam.
- Landmass shapes must stay geographically recognizable and stable. Only
  translate, scale, rotate, or peel flat vector shapes. Never let coastlines
  melt or morph between frames; that reads as AI slop and kills trust in a
  video about map accuracy.
- Each shot is used once. Never pad runtime by repeating a clip under
  different narration. Fewer clean shots beat more repeated ones.
- No title cards, no bullet points, no static infographic pages.
- Captions: large, sentence-synced, keyword highlighted. Generate narration
  sentence by sentence, measure real durations, and drive caption timing
  from measured audio, not character counts.
- Overlay all text in post-production. Do not rely on a video model to
  render correct text in any language.

## Accuracy rules

- Every number in the script needs a source the creator can name. If a
  figure cannot be verified, cut it or say it qualitatively
  ("many times bigger") instead of inventing precision.
- State the tradeoff, not just the winner. Most GIS concepts are choices
  between distortions, resolutions, or assumptions; presenting one option
  as simply "correct" is itself a misconception.
- Metric units by default; add imperial in parentheses only if the audience
  needs it.

## Workflow

1. Pick one misconception (see `references/topic-bank.md`). One episode,
   one idea. If the topic needs two ideas, split it into two episodes.
2. Write the script as five beats above, hook first. Read it aloud;
   cut anything that sounds like a textbook.
3. Run `scripts/check_script.py` on the script to catch missing hooks,
   overlong runtime, and unverified numbers.
4. Storyboard one shot per beat. Check each shot is visually distinct.
5. Generate or animate shots; keep shapes stable and actions clean.
6. Record/generate narration per sentence, measure durations, sync captions.
7. Assemble, then frame-check: first frame muted test, caption spelling,
   stamp legibility, no repeated shots.
8. Export vertical master plus a muted-autoplay-safe version (captions
   burned in) for feeds.

## Configuration

Adapt these per creator; nothing here is tied to one account or brand:

- `series_name` and stamp words (default: MAP LIES, LIE -> BUSTED)
- `language` for narration and captions (script structure is language-neutral)
- `palette` (default: bright yellow/electric blue, black outlines, red stamp)
- `voice` (any energetic short-form narration voice)
- `cta` (optional; keep it out of the educational beats)

See `references/style-guide.md` for the full visual system,
`references/episode-formula.md` for beat timing, and
`examples/ep01-greenland-africa.md` for a complete worked episode.
