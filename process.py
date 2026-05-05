#!/usr/bin/env python3
import os, re, sys
from pathlib import Path

CHANNELS = [
    ("nicktheriot", "Nick Theriot"),
    ("daradenney", "Dara Denney"),
    ("markbuildsbrands", "Mark Builds Brands"),
    ("digitaladguide", "Digital Ad Guide"),
    ("alecordeddu", "Alessio Cordeddu"),
]

OUT = Path("/tmp/yt-links")
OUT.mkdir(exist_ok=True)

def fmt_dur(seconds):
    s = int(float(seconds))
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def load(slug):
    rows = []
    with open(f"/tmp/{slug}.tsv") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 2)
            if len(parts) != 3:
                continue
            vid, dur, title = parts
            if not dur or dur == "NA":
                continue
            try:
                d = float(dur)
            except ValueError:
                continue
            if d <= 60:
                continue
            rows.append((vid, d, title))
    return rows

# Topic buckets for Nick Theriot — keyword groups
NICK_BUCKETS = [
    ("creative-strategy", ["creative", "ad creative", "ugc", "hook", "script", "angle", "ad copy", "thumbnail", "static ad", "video ad"]),
    ("scaling-budget",    ["scal", "budget", "cbo", "abo", "bid cap", "cost cap", "spend"]),
    ("audiences-targeting", ["audience", "lookalike", "interest", "target", "retarget", "broad", "advantage+", "advantage plus"]),
    ("testing-iteration", ["test", "split test", "iteration", "iterate", "experiment"]),
    ("case-study-strategy", ["case study", "$", "million", "revenue", "roas", "client", "agency", "supplement", "ecom", "shopify", "brand"]),
    ("ios-tracking-pixel", ["ios", "ios14", "pixel", "tracking", "attribution", "capi", "conversion api"]),
    ("learning-fundamentals", ["learning", "fundamentals", "basics", "beginner", "how to", "tutorial", "guide", "explained"]),
    ("ai-automation", ["ai", "chatgpt", "automation", "advantage"]),
    ("interview-podcast",  ["interview", "podcast", "q&a", "answering", "questions"]),
    ("personal-vlog",      ["vlog", "morning", "routine", "day in", "behind the scenes", "office"]),
]

def bucket_for(title):
    t = title.lower()
    for name, kws in NICK_BUCKETS:
        for kw in kws:
            if kw in t:
                return name
    return "other"

def write_tsv(path, rows):
    with open(path, "w") as f:
        f.write("url\tduration\ttitle\n")
        for vid, d, title in rows:
            f.write(f"https://www.youtube.com/watch?v={vid}\t{fmt_dur(d)}\t{title}\n")

def write_md(path, rows, title_h):
    with open(path, "w") as f:
        f.write(f"# {title_h}\n\n")
        f.write(f"Total: {len(rows)} videos (newest first)\n\n")
        f.write("| # | Duration | Title | URL |\n")
        f.write("|---|----------|-------|-----|\n")
        for i, (vid, d, title) in enumerate(rows, 1):
            safe_title = title.replace("|", "\\|")
            f.write(f"| {i} | {fmt_dur(d)} | {safe_title} | https://www.youtube.com/watch?v={vid} |\n")

def write_urls(path, rows):
    with open(path, "w") as f:
        for vid, _, _ in rows:
            f.write(f"https://www.youtube.com/watch?v={vid}\n")

summary = []
for slug, name in CHANNELS:
    rows = load(slug)
    deep = [r for r in rows if r[1] >= 600]   # 10+ minutes

    # full curation file
    write_tsv(OUT / f"{slug}-curate.tsv", rows)
    write_md(OUT / f"{slug}-curate.md", rows, f"{name} — All Longform")
    # deep dive
    write_tsv(OUT / f"{slug}-10min.tsv", deep)
    write_md(OUT / f"{slug}-10min.md", deep, f"{name} — 10+ min videos")
    write_urls(OUT / f"{slug}-10min-urls.txt", deep)

    summary.append((name, len(rows), len(deep)))

# Topic buckets just for Nick
nick_rows = load("nicktheriot")
buckets = {}
for r in nick_rows:
    b = bucket_for(r[2])
    buckets.setdefault(b, []).append(r)

for bname, rows in sorted(buckets.items(), key=lambda x: -len(x[1])):
    write_tsv(OUT / f"nicktheriot-bucket-{bname}.tsv", rows)
    write_md(OUT / f"nicktheriot-bucket-{bname}.md", rows, f"Nick Theriot — {bname}")
    write_urls(OUT / f"nicktheriot-bucket-{bname}-urls.txt", rows)

print("CHANNEL SUMMARY")
print(f"{'Channel':<22} {'All longform':>14} {'10+ min':>10}")
for name, total, deep in summary:
    print(f"{name:<22} {total:>14} {deep:>10}")
print()
print("NICK THERIOT BUCKETS")
for bname, rows in sorted(buckets.items(), key=lambda x: -len(x[1])):
    print(f"  {bname:<24} {len(rows):>5}")
