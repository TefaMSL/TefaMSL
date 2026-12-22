#!/usr/bin/env python3
"""Generate a Tokyo Night GitHub Streak SVG card directly from the GitHub GraphQL API."""

from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

USERNAME = os.environ.get("GH_USERNAME", "TefaMSL")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path(os.environ.get("STREAK_OUT_PATH", "assets/streak.svg"))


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
            "User-Agent": "streak-svg-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]


def fetch_daily_contributions() -> dict[date, int]:
    meta = graphql(
        "query($u: String!) { user(login: $u) { createdAt } }",
        {"u": USERNAME},
    )
    created_year = int(meta["user"]["createdAt"][:4])
    now_utc = datetime.now(timezone.utc)
    current_year = now_utc.year

    days: dict[date, int] = {}
    q = """
    query($u: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $u) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    for yr in range(created_year, current_year + 1):
        start = f"{yr}-01-01T00:00:00Z"
        end = now_utc.strftime("%Y-%m-%dT23:59:59Z") if yr == current_year else f"{yr}-12-31T23:59:59Z"
        res = graphql(q, {"u": USERNAME, "from": start, "to": end})
        weeks = res["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        for w in weeks:
            for d in w["contributionDays"]:
                dt = date.fromisoformat(d["date"])
                days[dt] = max(days.get(dt, 0), int(d["contributionCount"]))
    return days


def fmt_date(d: date, show_year: bool = False) -> str:
    month = d.strftime("%b")
    return f"{month} {d.day}, {d.year}" if show_year else f"{month} {d.day}"


def fmt_range(start: date | None, end: date | None) -> str:
    if not start or not end:
        return "No activity"
    if start == end:
        return fmt_date(start)
    same_year = start.year == end.year == datetime.now(timezone.utc).year
    return f"{fmt_date(start, not same_year)} - {fmt_date(end, not same_year)}"


def compute_stats(days: dict[date, int]) -> dict:
    if not days:
        today = datetime.now(timezone.utc).date()
        return {
            "total": 0,
            "total_range": f"{fmt_date(today, True)} - Present",
            "current": 0,
            "current_range": fmt_date(today),
            "longest": 0,
            "longest_range": fmt_date(today),
        }

    sorted_dates = sorted(days.keys())
    total = sum(days.values())
    active_dates = [d for d in sorted_dates if days[d] > 0]
    first_active = active_dates[0] if active_dates else sorted_dates[0]
    total_range = f"{fmt_date(first_active, True)} - Present"

    # Longest streak
    best_len = 0
    best_start = best_end = None
    run_len = 0
    run_start = prev_d = None
    for d in sorted_dates:
        if days[d] > 0:
            if prev_d and d == prev_d + timedelta(days=1):
                run_len += 1
            else:
                run_len = 1
                run_start = d
            if run_len >= best_len:
                best_len = run_len
                best_start, best_end = run_start, d
            prev_d = d
        else:
            run_len = 0
            prev_d = None

    # Current streak (anchored at today or yesterday if today has 0 yet)
    today = datetime.now(timezone.utc).date()
    anchor = today if days.get(today, 0) > 0 else (today - timedelta(days=1))
    cur_len = 0
    cur_start = cur_end = None
    cursor = anchor
    while days.get(cursor, 0) > 0:
        cur_len += 1
        cur_start = cursor
        if cur_end is None:
            cur_end = cursor
        cursor -= timedelta(days=1)

    return {
        "total": total,
        "total_range": total_range,
        "current": cur_len,
        "current_range": fmt_range(cur_start, cur_end) if cur_len > 0 else fmt_date(today),
        "longest": best_len,
        "longest_range": fmt_range(best_start, best_end),
    }


def render_svg(stats: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="495" height="172" viewBox="0 0 495 172" fill="none" role="img" aria-label="GitHub Streak">
  <title>GitHub Contribution Streak</title>
  <defs>
    <linearGradient id="stkBg" x1="0" y1="0" x2="495" y2="172" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0E1729"/>
      <stop offset="100%" stop-color="#132036"/>
    </linearGradient>
    <mask id="ringGap">
      <rect x="0" y="0" width="495" height="172" fill="white"/>
      <circle cx="247.5" cy="29" r="15" fill="black"/>
    </mask>
  </defs>
  <style>
    .num {{ font: 700 26px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #F8FAFC; text-anchor: middle; }}
    .num-cur {{ font: 700 26px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #F8FAFC; text-anchor: middle; }}
    .lbl {{ font: 600 12px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #38BDF8; text-anchor: middle; }}
    .lbl-cur {{ font: 600 12px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #2DD4BF; text-anchor: middle; }}
    .sub {{ font: 400 10.5px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; fill: #94A3B8; text-anchor: middle; }}
  </style>

  <!-- Midnight-Slate Card -->
  <rect x="0.5" y="0.5" width="494" height="171" rx="10" fill="url(#stkBg)" stroke="#243452"/>

  <!-- Column dividers -->
  <line x1="165" y1="24" x2="165" y2="148" stroke="#22324F" stroke-width="1"/>
  <line x1="330" y1="24" x2="330" y2="148" stroke="#22324F" stroke-width="1"/>

  <!-- Left: Total Contributions -->
  <text x="82.5" y="76" class="num">{stats['total']:,}</text>
  <text x="82.5" y="106" class="lbl">Total Contributions</text>
  <text x="82.5" y="128" class="sub">{stats['total_range']}</text>

  <!-- Center: Current Streak Ring (masked gap at top) + Flame -->
  <circle cx="247.5" cy="66" r="35" stroke="#2DD4BF" stroke-width="4" fill="none" mask="url(#ringGap)"/>
  <g transform="translate(235.5, 15) scale(1.0)">
    <path d="M13.5.67s.74 2.65.74 4.8c0 2.06-1.35 3.73-3.41 3.73-2.07 0-3.63-1.67-3.63-3.73l.03-.36C5.21 7.51 4 10.62 4 14c0 4.42 3.58 8 8 8s8-3.58 8-8C20 8.61 17.41 3.8 13.5.67zM11.71 19c-1.78 0-3.22-1.4-3.22-3.14 0-1.62 1.05-2.76 2.81-3.12 1.77-.36 3.6-1.21 4.62-2.58.39 1.29.59 2.65.59 4.04 0 2.65-2.15 4.8-4.8 4.8z"
          fill="#2DD4BF"/>
  </g>
  <text x="247.5" y="75" class="num-cur">{stats['current']}</text>
  <text x="247.5" y="127" class="lbl-cur">Current Streak</text>
  <text x="247.5" y="147" class="sub">{stats['current_range']}</text>

  <!-- Right: Longest Streak -->
  <text x="412.5" y="76" class="num">{stats['longest']}</text>
  <text x="412.5" y="106" class="lbl">Longest Streak</text>
  <text x="412.5" y="128" class="sub">{stats['longest_range']}</text>
</svg>
"""


def main() -> int:
    days = fetch_daily_contributions()
    stats = compute_stats(days)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(render_svg(stats), encoding="utf-8")
    print(f"Wrote {OUT_PATH}: total={stats['total']} current={stats['current']} ({stats['current_range']}) longest={stats['longest']} ({stats['longest_range']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
