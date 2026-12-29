# gis-explainer-video

An agent skill for making short GIS explainer videos that don't feel like
someone reading slides at you.

Each episode takes one map misconception and dismantles it on screen:
the map layer peels, drags, shrinks, and gets stamped **LIE**, then
**BUSTED**. Hook in the first 3 seconds, one physical reveal, one mechanism,
one practitioner decision rule, one comment-bait question. 60-90 seconds,
vertical, captions burned in.

## Why

GIS education on social platforms is mostly screen recordings of ArcGIS
menus or narrated slide decks. The concepts themselves are visual —
projections distort, buffers lie across rivers, joins silently drop rows —
so the format should be visual too. This skill encodes that format as a
repeatable workflow an AI agent can run end to end: script, storyboard,
shot generation, narration timing, caption sync, and QA checks.

## What's inside

- `SKILL.md` — the workflow, style rules, and accuracy rules
- `references/style-guide.md` — palette, typography, motion, sound
- `references/episode-formula.md` — beat-by-beat timing template
- `references/topic-bank.md` — episode ideas that fit the formula
- `examples/ep01-greenland-africa.md` — a complete worked episode
- `scripts/check_script.py` — lint a script before production
- `scripts/render.py` — reference renderer: programmatic vector animation
  (real Natural Earth outlines as flat stickers, kinetic type, stamps,
  synced captions) so landmass shapes never morph
- `evals/test-prompts.md` — prompts to verify an agent follows the skill

## Install

Copy this folder into your agent's skills directory, or point your agent at
`SKILL.md`. Works with any agent that supports folder-based skills
(SKILL.md + references + scripts).

## Example

> Make a 75-second vertical video explaining why Greenland looks as big as
> Africa, MAP LIES style.

The agent should produce a hook-first script, a five-shot storyboard with
no repeated shots, stable landmass shapes, sourced numbers only, and
sentence-synced captions. See `examples/ep01-greenland-africa.md`.

## License

MIT
