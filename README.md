<p align="center">
  <img src="assets/banner.svg" alt="MAP LIES — your map is lying to you, here's the proof" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
  <img src="https://img.shields.io/badge/version-1.1.0-green" alt="version 1.1.0">
  <img src="https://img.shields.io/badge/format-1080%C3%971920%20vertical-yellow" alt="1080x1920 vertical">
  <img src="https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex%20%7C%20Cursor-purple" alt="works with Claude Code, Codex, Cursor">
</p>

# gis-explainer-video

**An Agent Skill for short vertical GIS explainer videos — hook-first, map-as-prop, no slide-reading.**

Most GIS education on social media is a slide deck with narration: title card, bullet points, a static map nobody looks at. This skill does the opposite. The map itself is the prop — landmasses peel off the globe, drag across the screen, shrink, stretch, and get stamped **LIE**, then **BUSTED**. One misconception per episode, 60–90 seconds, built to work muted in a feed.

> **Episode 1:** *"GREENLAND IS LYING TO YOU"* — Greenland and Africa drawn the same size, the way Mercator taught you. Drag Greenland to the equator and it shrinks to its real size: Africa is **14×** bigger. Then the part most explainers skip — which projection you should actually use, and when.

---

## The format

<p align="center">
  <img src="assets/formula.svg" alt="The five-beat episode formula: hook, reveal, mechanism, decision, verdict" width="92%">
</p>

| Beat | What happens | Rule |
|---|---|---|
| **1 · Hook** (0–3s) | One giant claim + the visual contradiction, readable muted | First frame is the thumbnail |
| **2 · Reveal** | One clean physical action proves the point — drag, peel, slide, stamp | Shapes never morph; coastlines stay real |
| **3 · Mechanism** | *Why* it happens, shown as a visual metaphor (peel the globe like an orange) | Metaphor, not definition |
| **4 · Decision** | The practitioner rule: equal-area to measure, Mercator to navigate, UTM for local work | Tradeoffs, never one "correct" answer |
| **5 · Verdict** | Stamp flips LIE → BUSTED, ends on a comment question | "What did your map sacrifice?" |

Style system: high-saturation pop palette (yellow / electric blue / pink / green), thick black kinetic type, sticker-style landmasses with white outlines, hard cuts and punch-in zooms, a visual change every 2–3 seconds. Full spec in [`references/style-guide.md`](references/style-guide.md); beat-by-beat construction in [`references/episode-formula.md`](references/episode-formula.md).

## Accuracy rules (the part that makes it GIS, not just video)

- **Real outlines only.** Landmasses come from Natural Earth data and are translated / scaled / rotated — never generated, never melted. A coastline the audience can't recognize kills the episode.
- **Every number sourced, at most two per episode**, ratios preferred ("14× smaller" beats two areas in km²).
- **No repeated shots** to pad runtime. If a beat is missing, the episode isn't done.
- **Text is overlaid in post**, never rendered by a video model. Captions are timed from measured narration audio, sentence by sentence.
- **Metric units** by default. GIS choices presented as tradeoffs with a decision rule, not dogma.

## Quick start

Install the folder wherever your agent loads skills, then ask:

> "Make a 75-second vertical video explaining why buffer zones lie near rivers."
> "Script episode 2: the map that makes Russia look bigger than Africa."
> "Give me ten episode topics about remote sensing misconceptions."

The agent writes the script to the five-beat formula, checks it, and renders. A topic bank with ready-made misconceptions (projections, buffers, spatial joins, NDVI, geocoding, scale, choropleth breaks…) lives in [`references/topic-bank.md`](references/topic-bank.md).

### Check a script before rendering

```bash
python3 scripts/check_script.py examples/ep01-greenland-africa.md
```

Verifies hook strength, runtime estimate, number count, and the verdict ending.

### Render

`scripts/render.py` is the programmatic renderer from episode 1: Pillow-drawn vector animation over real country outlines, ffmpeg assembly, sentence-synced captions. It needs Pillow, ffmpeg, a heavy sans font, narration audio with a `timing.json`, and `data/countries-110m.json` (Natural Earth via world-atlas). The style system is fully reusable; scene functions are episode-1-specific and meant to be adapted per topic — the skill tells the agent how.

## Repository layout

```text
gis-explainer-video/
├── SKILL.md                        # the skill: formula, style, accuracy rules
├── README.md                       # you are here
├── LICENSE                         # MIT
├── assets/
│   ├── banner.svg
│   └── formula.svg
├── references/
│   ├── style-guide.md              # palette, type, motion, caption rules
│   ├── episode-formula.md          # five beats, construction detail
│   └── topic-bank.md               # misconception topics ready to script
├── examples/
│   └── ep01-greenland-africa.md    # full worked episode 1 script
├── evals/
│   └── test-prompts.md             # fresh-agent test prompts
└── scripts/
    ├── check_script.py             # script lint: hook, runtime, numbers, ending
    └── render.py                   # episode-1 renderer / style system reference
```

## Configuration

The format is generic; the identity is yours. Series name, stamp words (LIE/BUSTED or your language's equivalent), narration and caption language, palette, and voice are all configuration — the skill asks or defaults sensibly. Any call-to-action stays outside the educational beats.

## New in 1.1.0

- `scripts/render_config.py` — script JSON in, beat frames + manifest
  out; `aspect: "16:9"` for YouTube, `language: "zh"` for CJK caption
  wrapping and font selection. See `examples/ep01-script.json`.
- Episode 2–5 scripts in `examples/`: buffer zones, choropleth
  breaks, NDVI, geocoding.

## Roadmap

- [x] Configuration-driven renderer: script JSON in, episode out, no per-topic scene code
- [x] Episode 2–5 scripts (buffers, choropleth breaks, NDVI, geocoding)
- [x] Caption styles for CJK narration
- [x] 16:9 variant for YouTube

## Contributing

New misconception topics and episode scripts are the most valuable contribution — if a map ever lied to you, that's an episode. Renderer improvements welcome too.

## License

MIT © NikolasCH-EN
