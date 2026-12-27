#!/usr/bin/env python3
"""Generate a Midnight-Slate Engineering Focus Breakdown SVG card from owned GitHub repositories."""

from __future__ import annotations

import html
import json
import os
import sys
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "TefaMSL")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path(os.environ.get("FOCUS_OUT_PATH", "assets/focus.svg"))

DOMAINS = [
    ("Infrastructure & DevOps", "#38BDF8"),
    ("Security, SOC & DFIR", "#2DD4BF"),
    ("Networking & NetDevOps", "#60A5FA"),
    ("Web & SaaS Products", "#818CF8"),
]


def api_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "focus-svg-generator",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def classify_repo(name: str, desc: str) -> str:
    n = name.lower()
    text = f"{n} {(desc or '').lower()}"
    if any(k in n for k in ("security", "soc-", "wazuh", "incident-response", "secprof")):
        return "Security, SOC & DFIR"
    if any(k in n for k in ("network", "cisco")):
        return "Networking & NetDevOps"
    if any(k in n for k in ("terraform", "ansible", "devops", "infra-", "ci-cd", "homelab")):
        return "Infrastructure & DevOps"
    if any(k in text for k in ("siem", "blue-team", "dfir", "soc")):
        return "Security, SOC & DFIR"
    if any(k in text for k in ("netmiko", "ospf", "bgp", "vlan")):
        return "Networking & NetDevOps"
    if any(k in text for k in ("terraform", "ansible", "kubernetes", "docker", "devops")):
        return "Infrastructure & DevOps"
    return "Web & SaaS Products"


def fetch_breakdown() -> tuple[list[tuple[str, str, int, float]], int]:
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

    counts = {label: 0 for label, _ in DOMAINS}
    total = 0
    for r in repos:
        if r.get("fork") or r.get("private") or r.get("name", "").lower() == USERNAME.lower():
            continue
        domain = classify_repo(r.get("name", ""), r.get("description", ""))
        counts[domain] += 1
        total += 1

    denom = max(total, 1)
    rows = [(label, color, counts[label], (counts[label] / denom) * 100.0) for label, color in DOMAINS]
    rows.sort(key=lambda x: x[2], reverse=True)
    return rows, total


def render_svg(rows: list[tuple[str, str, int, float]], total: int) -> str:
    width = 385
    height = 172
    bar_w = width - 48
    items = []
    start_y = 55
    row_h = 28
    for i, (label, color, count, pct) in enumerate(rows):
        y = start_y + i * row_h
        fill_w = max(bar_w * (pct / 100.0), 4.0) if count > 0 else 0.0
        unit = "repo" if count == 1 else "repos"
        items.append(
            f'  <text x="24" y="{y}" class="dom">{html.escape(label)}</text>\n'
            f'  <text x="361" y="{y}" text-anchor="end" class="pct">{pct:.0f}% · {count} {unit}</text>\n'
            f'  <rect x="24" y="{y + 6}" width="{bar_w}" height="6" rx="3" fill="#1B2A44"/>\n'
            f'  <rect x="24" y="{y + 6}" width="{fill_w:.1f}" height="6" rx="3" fill="{color}"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none" role="img" aria-label="Engineering Focus">
  <title>Engineering Focus</title>
  <defs>
    <linearGradient id="fcBg" x1="0" y1="0" x2="{width}" y2="{height}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0E1729"/>
      <stop offset="100%" stop-color="#132036"/>
    </linearGradient>
  </defs>
  <style>
    .title {{ font: 600 13px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #38BDF8; }}
    .meta {{ font: 400 10px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; fill: #94A3B8; }}
    .dom {{ font: 500 11px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #E2E8F0; }}
    .pct {{ font: 400 10px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; fill: #94A3B8; }}
  </style>

  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="url(#fcBg)" stroke="#243452"/>
  <text x="24" y="27" class="title">Engineering Focus</text>
  <text x="361" y="27" text-anchor="end" class="meta">{total} public repos</text>
  <line x1="20" y1="38" x2="365" y2="38" stroke="#22324F" stroke-width="1"/>

{chr(10).join(items)}
</svg>
"""


def main() -> int:
    rows, total = fetch_breakdown()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(render_svg(rows, total), encoding="utf-8")
    print(f"Wrote {OUT_PATH}: total={total} rows={rows}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
