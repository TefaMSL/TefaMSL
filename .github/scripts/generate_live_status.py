#!/usr/bin/env python3
"""Generate a Midnight-Slate Live Production Status SVG card via live HTTP health checks."""

from __future__ import annotations

import html
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OUT_PATH = Path(os.environ.get("STATUS_OUT_PATH", "assets/live-status.svg"))

TARGETS = [
    ("ClaraMed", "Cloudflare Workers", "https://claramed.msayid47.workers.dev"),
    ("VIION Group", "Cloudflare Workers", "https://viion-group.msayid47.workers.dev"),
    ("Naseej ERP", "Vercel", "https://naseejadmin.vercel.app/"),
    ("Portfolio", "GitHub Pages", "https://tefamsl.github.io/Portfolio/"),
    ("Web Templates", "GitHub Pages", "https://tefamsl.github.io/business-web-templates/"),
]


def probe(url: str) -> tuple[bool, int, int]:
    headers = {"User-Agent": "TefaMSL-Uptime-Monitor/1.0"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                ms = int((time.perf_counter() - t0) * 1000)
                code = int(getattr(resp, "status", 200))
                return (200 <= code < 400, code, max(ms, 1))
        except urllib.error.HTTPError as e:
            ms = int((time.perf_counter() - t0) * 1000)
            if method == "HEAD" and e.code in (403, 405, 501):
                continue
            return (200 <= e.code < 400, int(e.code), max(ms, 1))
        except Exception:
            if method == "HEAD":
                continue
            return (False, 0, 0)
    return (False, 0, 0)


def render_svg(results: list[tuple[str, str, bool, int, int]]) -> str:
    up_count = sum(1 for r in results if r[2])
    total = len(results)
    all_up = up_count == total
    pill_text = f"{up_count}/{total} OPERATIONAL" if all_up else f"{up_count}/{total} DEGRADED"
    pill_fg = "#2DD4BF" if all_up else "#FBBF24"
    pill_bg = "#102C33" if all_up else "#2D2310"

    rows = []
    start_y = 58
    row_h = 21
    for i, (name, host, ok, code, ms) in enumerate(results):
        y = start_y + i * row_h
        dot = "#2DD4BF" if ok else "#F87171"
        stat_txt = f"{code} OK · {ms}ms" if ok else (f"HTTP {code}" if code else "UNREACHABLE")
        stat_col = "#2DD4BF" if ok else "#F87171"
        rows.append(
            f'  <circle cx="26" cy="{y - 3.5:.1f}" r="3.2" fill="{dot}"/>\n'
            f'  <text x="38" y="{y}" class="name">{html.escape(name)}</text>\n'
            f'  <text x="166" y="{y}" class="host">{html.escape(host)}</text>\n'
            f'  <text x="471" y="{y}" text-anchor="end" class="stat" fill="{stat_col}">{html.escape(stat_txt)}</text>'
        )

    checked = datetime.now(timezone.utc).strftime("%b %d · %H:%M UTC")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="495" height="172" viewBox="0 0 495 172" fill="none" role="img" aria-label="Live Production Status">
  <title>Live Production Status</title>
  <defs>
    <linearGradient id="stBg" x1="0" y1="0" x2="495" y2="172" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0E1729"/>
      <stop offset="100%" stop-color="#132036"/>
    </linearGradient>
  </defs>
  <style>
    .title {{ font: 600 13px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #38BDF8; }}
    .pill {{ font: 600 9.5px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; }}
    .name {{ font: 600 11.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #F8FAFC; }}
    .host {{ font: 400 10px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; fill: #94A3B8; }}
    .stat {{ font: 500 10px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; }}
    .foot {{ font: 400 9px ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace; fill: #64748B; }}
  </style>

  <rect x="0.5" y="0.5" width="494" height="171" rx="10" fill="url(#stBg)" stroke="#243452"/>
  <text x="24" y="27" class="title">Live Production Status</text>

  <rect x="355" y="13" width="116" height="20" rx="10" fill="{pill_bg}" stroke="{pill_fg}" stroke-opacity="0.45"/>
  <text x="413" y="26.2" text-anchor="middle" class="pill" fill="{pill_fg}">{pill_text}</text>

  <line x1="20" y1="39" x2="475" y2="39" stroke="#22324F" stroke-width="1"/>

{chr(10).join(rows)}

  <text x="24" y="161" class="foot">Automated HTTP probe · Last checked {checked}</text>
</svg>
"""


def main() -> int:
    results = []
    for name, host, url in TARGETS:
        ok, code, ms = probe(url)
        results.append((name, host, ok, code, ms))
        print(f"  {name}: ok={ok} code={code} ms={ms}")
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(render_svg(results), encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
