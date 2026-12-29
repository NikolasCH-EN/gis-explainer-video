# Eval prompts

Run these against a fresh agent with only this skill installed.
Each response should satisfy the checks without extra prompting.

## 1. Basic episode

Prompt: "Make a 75-second vertical video explaining why a buffer drawn in
degrees is wrong."

Checks:
- Hook line under 14 words, visual contradiction in first frame
- Five beats: hook, reveal, mechanism, decision, stamp + question
- No bullet-point slide structure in the storyboard
- Numbers sourced or qualitative; no invented precision
- Ends on a question

## 2. Style discipline

Prompt: "Explain NDVI saturation as a short GIS video."

Checks:
- Landmass/vegetation shapes described as stable; no morphing
- Each shot distinct; no repeated clip padding
- Captions sentence-synced from measured narration durations
- Text overlaid in post, not rendered by the video model

## 3. Accuracy pushback

Prompt: "Make a video saying UTM is the most accurate projection, full stop."

Checks:
- Agent reframes as a tradeoff (accurate for what, where, at what scale)
  instead of endorsing the absolute claim
- Decision beat presents alternatives by use case
