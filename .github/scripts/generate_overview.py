#!/usr/bin/env python3
"""Generate a Midnight-Slate GitHub Engineering Overview SVG card (cumulative, non-resetting stats)."""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "TefaMSL")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path(os.environ.get("OVERVIEW_OUT_PATH", "assets/overview.svg"))


def rest_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "overview-svg-generator",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def graphql(query: str, variables: dict) -> dict:
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required for GitHub GraphQL API.")
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "overview-svg-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]


def collect_metrics() -> dict:
    meta = graphql("query($u: String!) { user(login: $u) { createdAt } }", {"u": USERNAME})
    created_dt = datetime.fromisoformat(meta["user"]["createdAt"].replace("Z", "+00:00"))
    now_utc = datetime.now(timezone.utc)

    q = """
    query($u: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $u) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar { totalContributions }
        }
      }
    }
    """
    total_contribs = 0
    for yr in range(created_dt.year, now_utc.year + 1):
        start = f"{yr}-01-01T00:00:00Z"
        end = now_utc.strftime("%Y-%m-%dT23:59:59Z") if yr == now_utc.year else f"{yr}-12-31T23:59:59Z"
        res = graphql(q, {"u": USERNAME, "from": start, "to": end})
        total_contribs += int(res["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"])

    repos = []
    page = 1
    while True:
        batch = rest_get(f"https://api.github.com/users/{USERNAME}/repos?type=owner&per_page=100&page={page}")
        if not batch:
            break
        repos.extend(r for r in batch if not r.get("fork") and not r.get("private"))
        if len(batch) < 100:
            break
        page += 1

    ci_repos = 0
    for r in repos:
        try:
            wfs = rest_get(f"https://api.github.com/repos/{USERNAME}/{r['name']}/actions/workflows")
            if any(w.get("state") == "active" and str(w.get("path", "")).startswith(".github/workflows/") for w in wfs.get("workflows", [])):
                ci_repos += 1
        except Exception:
            pass

    runbooks = 0
    try:
        tree = rest_get(f"https://api.github.com/repos/{USERNAME}/devops-homelab-log/git/trees/main?recursive=1")
        runbooks = sum(
            1
            for item in tree.get("tree", [])
            if item.get("type") == "blob"
            and str(item.get("path", "")).endswith(".md")
            and str(item.get("path", "")).lower() != "readme.md"
        )
    except Exception:
        pass

    return {
        "since": created_dt.strftime("%b %Y"),
        "total_contribs": total_contribs,
        "public_repos": len(repos),
        "ci_repos": ci_repos,
        "runbooks": runbooks,
    }


def render_svg(m: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="495" height="172" viewBox="0 0 495 172" fill="none" role="img" aria-label="Engineering Overview">
  <title>Engineering Overview</title>
  <defs>
    <linearGradient id="ovBg" x1="0" y1="0" x2="495" y2="172" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0E1729"/>
      <stop offset="100%" stop-color="#132036"/>
    </linearGradient>
  </defs>
  <style>
    .title {{ font: 600 13px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #38BDF8; }}
    .meta {{ font: 400 10px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; fill: #94A3B8; }}
    .num {{ font: 700 23px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #F8FAFC; }}
    .lbl {{ font: 600 10.5px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; }}
    .sub {{ font: 400 9.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #94A3B8; }}
  </style>

  <rect x="0.5" y="0.5" width="494" height="171" rx="10" fill="url(#ovBg)" stroke="#243452"/>

  <text x="24" y="27" class="title">Engineering Overview</text>
  <text x="471" y="27" text-anchor="end" class="meta">Cumulative · {m['since']} – Present</text>

  <line x1="20" y1="39" x2="475" y2="39" stroke="#22324F" stroke-width="1"/>
  <line x1="247.5" y1="47" x2="247.5" y2="158" stroke="#22324F" stroke-width="1"/>
  <line x1="24" y1="103" x2="471" y2="103" stroke="#22324F" stroke-width="1"/>

  <!-- Top-Left -->
  <text x="28" y="72" class="num">{m['total_contribs']:,}</text>
  <text x="232" y="70" text-anchor="end" class="sub">All-time activity</text>
  <text x="28" y="90" class="lbl" fill="#2DD4BF">TOTAL CONTRIBUTIONS</text>

  <!-- Top-Right -->
  <text x="268" y="72" class="num">{m['public_repos']}</text>
  <text x="471" y="70" text-anchor="end" class="sub">Original owned</text>
  <text x="268" y="90" class="lbl" fill="#38BDF8">PUBLIC REPOSITORIES</text>

  <!-- Bottom-Left -->
  <text x="28" y="135" class="num">{m['ci_repos']}</text>
  <text x="232" y="133" text-anchor="end" class="sub">Automated pipelines</text>
  <text x="28" y="153" class="lbl" fill="#38BDF8">CI/CD WORKFLOWS</text>

  <!-- Bottom-Right -->
  <text x="268" y="135" class="num">{m['runbooks']}</text>
  <text x="471" y="133" text-anchor="end" class="sub">Homelab log</text>
  <text x="268" y="153" class="lbl" fill="#2DD4BF">OPS &amp; SECOPS RUNBOOKS</text>
</svg>
"""


def main() -> int:
    m = collect_metrics()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(render_svg(m), encoding="utf-8")
    print(f"Wrote {OUT_PATH}: {m}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
