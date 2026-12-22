#!/usr/bin/env python3
"""Generate a Tokyo Night 'Most Used Languages' SVG card directly from the GitHub API."""

from __future__ import annotations

import html
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "TefaMSL")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path(os.environ.get("OUT_PATH", "assets/top-langs.svg"))
MAX_LANGS = 8
SIZE_WEIGHT = 0.5
COUNT_WEIGHT = 0.5

# Official GitHub Linguist colors for common languages
LANG_COLORS = {
    "Python": "#3572A5",
    "HTML": "#e34c26",
    "CSS": "#663399",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Shell": "#89e051",
    "PowerShell": "#012456",
    "Dockerfile": "#384d54",
    "YAML": "#cb171e",
    "Go": "#00ADD8",
    "C#": "#178600",
    "C++": "#f34b7d",
    "C": "#555555",
    "Java": "#b07219",
    "PHP": "#4F5D95",
    "Ruby": "#701516",
    "Rust": "#dea584",
    "Makefile": "#427819",
    "Batchfile": "#C1F12E",
    "HCL": "#844FBA",
}


def api_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "top-langs-svg-generator",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_languages() -> list[tuple[str, float]]:
    repos = []
    page = 1
    while True:
        batch = api_get(f"https://api.github.com/users/{USERNAME}/repos?type=owner&per_page=100&page={page}")
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    totals: dict[str, int] = {}
    counts: dict[str, int] = {}

    for repo in repos:
        if repo.get("fork") or repo.get("private"):
            continue
        langs_url = repo.get("languages_url")
        if not langs_url:
            continue
        langs = api_get(langs_url)
        for lang, size in langs.items():
            if size <= 0:
                continue
            totals[lang] = totals.get(lang, 0) + size
            counts[lang] = counts.get(lang, 0) + 1

    if not totals:
        return [("Python", 100.0)]

    weighted = {
        lang: (math.pow(totals[lang], SIZE_WEIGHT) * math.pow(counts[lang], COUNT_WEIGHT))
        for lang in totals
    }
    top = sorted(weighted.items(), key=lambda kv: kv[1], reverse=True)[:MAX_LANGS]
    total_w = sum(w for _, w in top) or 1.0
    return [(lang, (w / total_w) * 100.0) for lang, w in top]


def render_svg(langs: list[tuple[str, float]]) -> str:
    width = 385
    height = 172
    bar_x = 24
    bar_y = 48
    bar_w = width - 48
    bar_h = 7

    # Build stacked progress bar segments
    segments = []
    cur_x = 0.0
    for idx, (lang, pct) in enumerate(langs):
        seg_w = (bar_w - cur_x) if idx == len(langs) - 1 else (bar_w * pct / 100.0)
        color = LANG_COLORS.get(lang, "#8b949e")
        segments.append(
            f'<rect x="{cur_x:.2f}" y="0" width="{max(seg_w, 0.5):.2f}" height="{bar_h}" fill="{color}"/>'
        )
        cur_x += seg_w

    # Build 2-column compact legend (up to 4 rows x 2 cols = 8 langs)
    legend_items = []
    col_x = [24, 204]
    start_y = 80
    row_h = 22
    for i, (lang, pct) in enumerate(langs):
        col = i % 2
        row = i // 2
        x = col_x[col]
        y = start_y + row * row_h
        color = LANG_COLORS.get(lang, "#8b949e")
        safe_lang = html.escape(lang)
        legend_items.append(
            f'<g transform="translate({x}, {y})">'
            f'<circle cx="4.5" cy="-4" r="4" fill="{color}"/>'
            f'<text x="15" y="0" class="lang-name">{safe_lang} '
            f'<tspan class="lang-pct">{pct:.1f}%</tspan></text>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="Languages">
  <title>Languages</title>
  <style>
    .title {{ font: 600 13px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #38BDF8; }}
    .lang-name {{ font: 500 11.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #E2E8F0; }}
    .lang-pct {{ font: 400 10.5px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; fill: #94A3B8; }}
  </style>
  <defs>
    <linearGradient id="langBg" x1="0" y1="0" x2="{width}" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0E1729"/>
      <stop offset="100%" stop-color="#132036"/>
    </linearGradient>
    <clipPath id="bar-clip">
      <rect x="0" y="0" width="{bar_w}" height="{bar_h}" rx="3.5" ry="3.5"/>
    </clipPath>
  </defs>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="url(#langBg)" stroke="#243452"/>
  <text x="24" y="31" class="title">Languages</text>
  <g transform="translate({bar_x}, {bar_y})" clip-path="url(#bar-clip)">
    {''.join(segments)}
  </g>
  {''.join(legend_items)}
</svg>
"""


def main() -> int:
    langs = fetch_languages()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(render_svg(langs), encoding="utf-8")
    summary = ", ".join(f"{l} {p:.1f}%" for l, p in langs)
    print(f"Wrote {OUT_PATH}: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
