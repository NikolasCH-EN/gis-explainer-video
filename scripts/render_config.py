#!/usr/bin/env python3
"""Configuration-driven episode renderer.

Script JSON in, episode frames out — no per-topic scene code.
Each beat becomes a kinetic-type scene in the MAP LIES style system;
landmass scenes still belong in render.py, this renderer covers the
typography/stamp/caption layer for any topic.

Script JSON shape:
{
  "series": "MAP LIES",
  "aspect": "9:16",            // or "16:9" for YouTube
  "language": "en",            // "zh" enables CJK caption wrapping
  "beats": [
    {"kind": "hook", "headline": "GREENLAND IS LYING TO YOU",
     "caption": "Greenland is not the size of Africa.", "seconds": 4},
    {"kind": "reveal", "headline": "14x SMALLER", "caption": "...", "seconds": 8}
  ]
}

Usage:
    python3 render_config.py script.json --out frames/
    # then assemble: ffmpeg -framerate 1 -i frames/beat-%02d.png ...

Requires Pillow. Finds a heavy sans font automatically, including
CJK fonts (Noto Sans CJK / PingFang / Microsoft YaHei) for zh.
"""
import argparse
import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PALETTE = {
    "hook": ("#ffd400", "#111111"),
    "reveal": ("#00b4ff", "#111111"),
    "mechanism": ("#ff5da2", "#111111"),
    "decision": ("#37d67a", "#111111"),
    "verdict": ("#e60023", "#ffffff"),
}
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "C:/Windows/Fonts/msyhbd.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def load_font(size):
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap(text, language, width_chars):
    if language == "zh":
        # CJK: wrap by character count, no spaces to rely on
        return [text[i:i + width_chars]
                for i in range(0, len(text), width_chars)] or [""]
    return textwrap.wrap(text, width=width_chars) or [""]


def render(script, out_dir):
    aspect = script.get("aspect", "9:16")
    w, h = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    language = script.get("language", "en")
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for i, beat in enumerate(script["beats"], 1):
        bg, fg = PALETTE.get(beat.get("kind", "hook"), ("#ffd400", "#111111"))
        img = Image.new("RGB", (w, h), bg)
        d = ImageDraw.Draw(img)
        headline_font = load_font(110 if aspect == "9:16" else 96)
        caption_font = load_font(54)
        series_font = load_font(40)
        d.text((60, 60), script.get("series", "MAP LIES"),
               font=series_font, fill=fg)
        lines = wrap(beat["headline"], language, 14 if aspect == "9:16" else 24)
        y = h // 2 - len(lines) * 70
        for line in lines:
            d.text((w // 2, y), line, font=headline_font, fill=fg, anchor="ma")
            y += 140
        # caption band, bottom third; CJK wraps tighter
        cap_lines = wrap(beat.get("caption", ""), language,
                         16 if language == "zh" else 28)
        cy = h - 320
        for line in cap_lines:
            d.text((w // 2, cy), line, font=caption_font, fill=fg, anchor="ma")
            cy += 72
        path = out_dir / f"beat-{i:02d}.png"
        img.save(path)
        manifest.append({"file": path.name, "seconds": beat.get("seconds", 6),
                         "kind": beat.get("kind")})
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--out", default="frames")
    args = ap.parse_args()
    script = json.loads(Path(args.script).read_text(encoding="utf-8"))
    manifest = render(script, Path(args.out))
    total = sum(m["seconds"] for m in manifest)
    print(f"{len(manifest)} beats, {total}s total, frames in {args.out}/")
    print("Assemble with ffmpeg using manifest.json durations, "
          "or feed frames to your editor of choice.")


if __name__ == "__main__":
    main()
