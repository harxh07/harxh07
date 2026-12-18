#!/usr/bin/env python3
"""Generate dual-theme Telemetry Git Log SVGs for harxh07's GitHub profile README."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import pathlib
import urllib.error
import urllib.request

USERNAME = "harxh07"
ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
CACHE_PATH = ASSETS_DIR / "telemetry_cache.json"

FEATURED_REPOS = [
    {
        "name": "browser-automation-mcp",
        "branch": "feat/mcp",
        "color_key": "cyan",
        "summary": "Playwright + CDP MCP server with 147 tools, AI planner, self-healing codegen & swarm mode",
        "fallback_sha": "7888fc1",
        "fallback_date": "2026-10-11",
        "fallback_lang": "Python",
        "fallback_stars": 1,
        "tag": "147 tools",
    },
    {
        "name": "future-climate-simulator",
        "branch": "feat/webgl",
        "color_key": "violet",
        "summary": "Earth 2076 interactive climate trajectory simulator with WebGL globe & SSP scenario engine",
        "fallback_sha": "5e313b8",
        "fallback_date": "2026-10-11",
        "fallback_lang": "JavaScript",
        "fallback_stars": 0,
        "tag": "Hack Club",
    },
    {
        "name": "studybuddy-zero-to-chat",
        "branch": "feat/realtime",
        "color_key": "amber",
        "summary": "Real-time study rooms, 1:1 DMs and voice/video calls built with CometChat MCP",
        "fallback_sha": "1ee658d",
        "fallback_date": "2026-10-03",
        "fallback_lang": "TypeScript",
        "fallback_stars": 0,
        "tag": "#ZeroToChat",
    },
    {
        "name": "discord-relay-bot",
        "branch": "feat/relay",
        "color_key": "blue",
        "summary": "Event-driven Discord-to-n8n webhook bridge powering automated AI reply workflows",
        "fallback_sha": "2053d2e",
        "fallback_date": "2026-10-11",
        "fallback_lang": "JavaScript",
        "fallback_stars": 1,
        "tag": "n8n relay",
    },
]

FEATURED_PRS = [
    {
        "owner": "questdb",
        "repo": "documentation",
        "number": 534,
        "slug": "questdb",
        "fallback_status": "OPEN",
        "fallback_title": "docs: add file descriptor limits section to Docker guide",
    },
    {
        "owner": "juspay",
        "repo": "hyperswitch",
        "number": 13929,
        "slug": "hyperswitch",
        "fallback_status": "OPEN",
        "fallback_title": "fix(devcontainer): use lightweight Dockerfile instead of production Dockerfile",
    },
    {
        "owner": "RichardLitt",
        "repo": "knowledge",
        "number": 32,
        "slug": "knowledge",
        "fallback_status": "MERGED",
        "fallback_title": "Update amending-a-commit-guide.md",
    },
]

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "card": "#11161d",
        "card_alt": "#161c24",
        "border": "#262c36",
        "grid": "#1b222c",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "dim": "#6e7681",
        "pill_bg": "#18202a",
        "green": "#3fb950",
        "green_bg": "#12261e",
        "cyan": "#39c5cf",
        "cyan_bg": "#10272c",
        "violet": "#a371f7",
        "violet_bg": "#211934",
        "amber": "#d29922",
        "amber_bg": "#2a2112",
        "blue": "#58a6ff",
        "blue_bg": "#132338",
        "red": "#f85149",
        "red_bg": "#2d1619",
    },
    "light": {
        "bg": "#ffffff",
        "card": "#f6f8fa",
        "card_alt": "#eef2f6",
        "border": "#d0d7de",
        "grid": "#e6ebf1",
        "text": "#1f2328",
        "muted": "#59636e",
        "dim": "#6e7781",
        "pill_bg": "#eaeef2",
        "green": "#1a7f37",
        "green_bg": "#dafbe1",
        "cyan": "#0969da",
        "cyan_bg": "#ddf4ff",
        "violet": "#8250df",
        "violet_bg": "#fbefff",
        "amber": "#9a6700",
        "amber_bg": "#fff8c5",
        "blue": "#0550ae",
        "blue_bg": "#ddf4ff",
        "red": "#cf222e",
        "red_bg": "#ffebe9",
    },
}

LANG_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
}


def api_request(url: str, token: str | None, body: dict | None = None) -> dict | list | None:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-telemetry-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError):
        return None


def load_cache() -> dict:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {
        "total_contribs": 98,
        "total_commits": 51,
        "total_prs": 11,
        "original_repos": 14,
        "weekly_contribs": [19, 15, 1, 5, 3, 13, 21, 0, 0, 1, 0, 11, 0, 0, 0, 0],
    }


def collect_telemetry() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GITHUB_PERSONAL_ACCESS_TOKEN")
    cache = load_cache()

    gql_query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
              }
            }
          }
        }
        repositories(privacy: PUBLIC, isFork: false, first: 100) {
          totalCount
        }
      }
    }
    """
    gql = api_request(
        "https://api.github.com/graphql",
        token,
        {"query": gql_query, "variables": {"login": USERNAME}},
    )
    if isinstance(gql, dict) and gql.get("data", {}).get("user"):
        u = gql["data"]["user"]
        cc = u["contributionsCollection"]
        cal = cc["contributionCalendar"]
        weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"][-16:]]
        cache["total_contribs"] = cal["totalContributions"]
        cache["total_commits"] = cc["totalCommitContributions"]
        cache["total_prs"] = cc["totalPullRequestContributions"]
        cache["original_repos"] = u["repositories"]["totalCount"]
        if weeks:
            cache["weekly_contribs"] = weeks

    repos_data = []
    for item in FEATURED_REPOS:
        r = api_request(f"https://api.github.com/repos/{USERNAME}/{item['name']}", token)
        c = api_request(f"https://api.github.com/repos/{USERNAME}/{item['name']}/commits?per_page=1", token)
        sha = item["fallback_sha"]
        date = item["fallback_date"]
        lang = item["fallback_lang"]
        stars = item["fallback_stars"]
        if isinstance(r, dict) and r.get("name"):
            lang = r.get("language") or lang
            stars = r.get("stargazers_count", stars)
        if isinstance(c, list) and c:
            sha = c[0]["sha"][:7]
            date = c[0]["commit"]["author"]["date"][:10]
        repos_data.append({**item, "sha": sha, "date": date, "lang": lang, "stars": stars})

    prs_data = []
    for pr in FEATURED_PRS:
        resp = api_request(f"https://api.github.com/repos/{pr['owner']}/{pr['repo']}/pulls/{pr['number']}", token)
        status = pr["fallback_status"]
        title = pr["fallback_title"]
        if isinstance(resp, dict) and resp.get("number"):
            status = "MERGED" if resp.get("merged") else str(resp.get("state", "open")).upper()
            title = resp.get("title") or title
        prs_data.append({**pr, "status": status, "title": title})

    ist_now = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
    cache["synced_at"] = ist_now.strftime("%Y-%m-%d %H:%M IST")
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(cache, indent=2) + "\n", encoding="utf-8")

    return {"stats": cache, "repos": repos_data, "prs": prs_data}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def render_hero(theme_name: str, data: dict) -> str:
    t = THEMES[theme_name]
    s = data["stats"]
    weeks = s.get("weekly_contribs", [19, 15, 1, 5, 3, 13, 21, 0, 0, 1, 0, 11, 0, 0, 0, 0])
    max_w = max(weeks) or 1

    # Grid lines
    grid_lines = []
    for gx in range(40, 860, 40):
        grid_lines.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="216" stroke="{t["grid"]}" stroke-width="1" />')
    for gy in range(36, 216, 36):
        grid_lines.append(f'<line x1="0" y1="{gy}" x2="860" y2="{gy}" stroke="{t["grid"]}" stroke-width="1" />')

    # Animated voice waveform bars (12 bars, SMIL height + y animations)
    wave_bars = []
    base_heights = [14, 28, 20, 38, 26, 44, 32, 40, 22, 34, 18, 26]
    bar_colors = [t["cyan"], t["blue"], t["violet"], t["green"]]
    for i, bh in enumerate(base_heights):
        bx = 582 + i * 19
        h_min = max(8, bh // 2)
        h_max = min(48, bh + 8)
        y_center = 90
        y_min = y_center - h_min // 2
        y_max = y_center - h_max // 2
        dur = f"{1.1 + (i % 4) * 0.25:.2f}s"
        begin = f"{i * 0.09:.2f}s"
        col = bar_colors[i % len(bar_colors)]
        wave_bars.append(
            f'<rect x="{bx}" y="{y_center - bh // 2}" width="8" height="{bh}" rx="4" fill="{col}">'
            f'<animate attributeName="height" values="{h_min};{h_max};{h_min}" dur="{dur}" begin="{begin}" repeatCount="indefinite" />'
            f'<animate attributeName="y" values="{y_min};{y_max};{y_min}" dur="{dur}" begin="{begin}" repeatCount="indefinite" />'
            f"</rect>"
        )

    # 16-week telemetry sparkline bars
    spark_bars = []
    pts = []
    for idx, val in enumerate(weeks[-16:]):
        sx = 582 + idx * 14.5
        bar_h = max(3, int((val / max_w) * 34)) if val > 0 else 2
        sy = 178 - bar_h
        fill = t["green"] if val >= 10 else (t["cyan"] if val > 0 else t["border"])
        spark_bars.append(f'<rect x="{sx:.1f}" y="{sy}" width="9" height="{bar_h}" rx="2" fill="{fill}" opacity="0.85" />')
        pts.append(f"{sx + 4.5:.1f},{sy}")
    polyline = " ".join(pts)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="216" viewBox="0 0 860 216" fill="none">
  <rect x="0.5" y="0.5" width="859" height="215" rx="12" fill="{t["card"]}" stroke="{t["border"]}" />
  <g opacity="0.65">{"".join(grid_lines)}</g>
  <rect x="0.5" y="0.5" width="859" height="215" rx="12" fill="none" stroke="{t["border"]}" />

  <!-- Top telemetry header -->
  <line x1="24" y1="38" x2="836" y2="38" stroke="{t["border"]}" stroke-width="1" />
  <circle cx="32" cy="20" r="4.5" fill="{t["green"]}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite" />
  </circle>
  <circle cx="32" cy="20" r="8" fill="none" stroke="{t["green"]}" stroke-width="1.2">
    <animate attributeName="r" values="4.5;10;4.5" dur="2s" repeatCount="indefinite" />
    <animate attributeName="opacity" values="0.7;0;0.7" dur="2s" repeatCount="indefinite" />
  </circle>
  <text x="48" y="24" fill="{t["muted"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600">SYS.TELEMETRY // {USERNAME}</text>
  <text x="836" y="24" text-anchor="end" fill="{t["dim"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">{s["original_repos"]} ORIGINAL REPOS · {s["total_contribs"]} CONTRIBS (1Y) · SYNC {esc(s["synced_at"])}</text>

  <!-- Identity -->
  <text x="28" y="84" fill="{t["text"]}" font-family="'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="32" font-weight="800" letter-spacing="-0.5">HARSH KUMAR</text>
  <text x="28" y="108" fill="{t["cyan"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="600">@{USERNAME}  ·  harshkumar.me</text>
  <text x="28" y="133" fill="{t["muted"]}" font-family="'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="14">AI Automation · MCP Systems · WebGL &amp; Voice Interfaces</text>

  <!-- Bottom telemetry pills -->
  <rect x="28" y="156" width="160" height="28" rx="6" fill="{t["green_bg"]}" stroke="{t["green"]}" stroke-opacity="0.4" />
  <text x="40" y="174" fill="{t["green"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600">NOW: JARVIS (PyQt6)</text>

  <rect x="196" y="156" width="168" height="28" rx="6" fill="{t["pill_bg"]}" stroke="{t["border"]}" />
  <text x="208" y="174" fill="{t["text"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5">NEXT: Unified Four AI</text>

  <rect x="372" y="156" width="94" height="28" rx="6" fill="{t["pill_bg"]}" stroke="{t["border"]}" />
  <text x="384" y="174" fill="{t["muted"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5">COMMITS {s["total_commits"]}</text>

  <rect x="474" y="156" width="72" height="28" rx="6" fill="{t["pill_bg"]}" stroke="{t["border"]}" />
  <text x="486" y="174" fill="{t["muted"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5">PRS {s["total_prs"]}</text>

  <!-- Right telemetry monitor -->
  <rect x="562" y="52" width="274" height="146" rx="8" fill="{t["bg"]}" stroke="{t["border"]}" />
  <text x="578" y="69" fill="{t["dim"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5">VOICE.STREAM // JARVIS</text>
  <text x="820" y="69" text-anchor="end" fill="{t["cyan"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5">LIVE</text>
  {"".join(wave_bars)}
  <line x1="578" y1="126" x2="820" y2="126" stroke="{t["border"]}" stroke-width="1" />
  <text x="578" y="140" fill="{t["dim"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5">16W CONTRIB SIGNAL</text>
  {"".join(spark_bars)}
  <polyline points="{polyline}" fill="none" stroke="{t["cyan"]}" stroke-width="1.4" opacity="0.7" />
</svg>
'''


def render_git_graph(theme_name: str, data: dict) -> str:
    t = THEMES[theme_name]
    repos = data["repos"]
    c0, c1, c2, c3 = repos[0], repos[1], repos[2], repos[3]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="154" viewBox="0 0 860 154" fill="none">
  <rect x="0.5" y="0.5" width="859" height="153" rx="10" fill="{t["card"]}" stroke="{t["border"]}" />
  <text x="20" y="24" fill="{t["muted"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600">$ git log --graph --all --decorate --oneline</text>
  <text x="840" y="24" text-anchor="end" fill="{t["dim"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">CLICK ANY COMMIT CARD BELOW</text>
  <line x1="20" y1="34" x2="840" y2="34" stroke="{t["border"]}" stroke-width="1" />

  <!-- Top badges cleanly above main rail -->
  <rect x="24" y="40" width="106" height="19" rx="4" fill="{t["green_bg"]}" stroke="{t["green"]}" stroke-opacity="0.45" />
  <text x="77" y="53" text-anchor="middle" fill="{t["green"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="600">HEAD -&gt; main</text>
  <text x="824" y="53" text-anchor="end" fill="{t["blue"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="600">{esc(c3["sha"])}  feat/relay  ({esc(c3["name"])})</text>

  <!-- Main rail -->
  <line x1="36" y1="68" x2="824" y2="68" stroke="{t["green"]}" stroke-width="2.2" stroke-linecap="round" />
  <line x1="36" y1="68" x2="824" y2="68" stroke="{t["cyan"]}" stroke-width="2.2" stroke-dasharray="14 820" stroke-linecap="round">
    <animate attributeName="stroke-dashoffset" values="0;-834" dur="3.6s" repeatCount="indefinite" />
  </line>

  <!-- Branch curves terminating cleanly at each commit node -->
  <path d="M 115 68 C 145 68, 150 94, 175 94 L 200 94" stroke="{t["cyan"]}" stroke-width="2" fill="none" />
  <path d="M 265 68 C 295 68, 300 116, 325 116 L 350 116" stroke="{t["violet"]}" stroke-width="2" fill="none" />
  <path d="M 415 68 C 445 68, 450 138, 470 138 L 495 138" stroke="{t["amber"]}" stroke-width="2" fill="none" />

  <!-- Nodes on main -->
  <circle cx="46" cy="68" r="5" fill="{t["green"]}" />
  <circle cx="115" cy="68" r="4.5" fill="{t["bg"]}" stroke="{t["green"]}" stroke-width="2.2" />
  <circle cx="265" cy="68" r="4.5" fill="{t["bg"]}" stroke="{t["green"]}" stroke-width="2.2" />
  <circle cx="415" cy="68" r="4.5" fill="{t["bg"]}" stroke="{t["green"]}" stroke-width="2.2" />
  <circle cx="655" cy="68" r="5.5" fill="{t["blue"]}" />
  <circle cx="822" cy="68" r="5.5" fill="{t["green"]}">
    <animate attributeName="r" values="4.5;6.5;4.5" dur="2.2s" repeatCount="indefinite" />
  </circle>

  <!-- Branch labels -->
  <circle cx="200" cy="94" r="4.5" fill="{t["cyan"]}" />
  <text x="214" y="98" fill="{t["cyan"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="600">{esc(c0["sha"])}  feat/mcp  ({esc(c0["name"])})</text>

  <circle cx="350" cy="116" r="4.5" fill="{t["violet"]}" />
  <text x="364" y="120" fill="{t["violet"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="600">{esc(c1["sha"])}  feat/webgl  ({esc(c1["name"])})</text>

  <circle cx="495" cy="138" r="4.5" fill="{t["amber"]}" />
  <text x="509" y="142" fill="{t["amber"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="600">{esc(c2["sha"])}  feat/realtime  ({esc(c2["name"])})</text>
</svg>
'''


def render_repo_card(theme_name: str, repo: dict) -> str:
    t = THEMES[theme_name]
    accent = t[repo["color_key"]]
    accent_bg = t[f"{repo['color_key']}_bg"]
    lang_col = LANG_COLORS.get(repo["lang"], t["muted"])

    sha_x = 46
    sha_w = 66
    branch_text = f"({repo['branch']})"
    branch_x = sha_x + sha_w + 10
    branch_w = int(len(branch_text) * 7.2) + 16
    title_x = branch_x + branch_w + 12

    right_meta = f"★ {repo['stars']}  ·  {repo['date']}" if repo["stars"] > 0 else f"{repo['tag']}  ·  {repo['date']}"
    lang_x = 678

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="72" viewBox="0 0 860 72" fill="none">
  <rect x="0.5" y="0.5" width="859" height="71" rx="9" fill="{t["card"]}" stroke="{t["border"]}" />
  <rect x="0.5" y="8" width="4" height="56" rx="2" fill="{accent}" />
  <line x1="25" y1="0" x2="25" y2="72" stroke="{t["border"]}" stroke-width="1.5" />
  <circle cx="25" cy="25" r="5.5" fill="{t["bg"]}" stroke="{accent}" stroke-width="2.5" />

  <!-- Commit SHA -->
  <rect x="{sha_x}" y="14" width="{sha_w}" height="22" rx="5" fill="{t["pill_bg"]}" stroke="{t["border"]}" />
  <text x="{sha_x + sha_w / 2:.1f}" y="29" text-anchor="middle" fill="{t["text"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600">{esc(repo["sha"])}</text>

  <!-- Branch badge -->
  <rect x="{branch_x}" y="14" width="{branch_w}" height="22" rx="5" fill="{accent_bg}" />
  <text x="{branch_x + branch_w / 2:.1f}" y="29" text-anchor="middle" fill="{accent}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="600">{esc(branch_text)}</text>

  <!-- Repo name -->
  <text x="{title_x}" y="30" fill="{t["text"]}" font-family="'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="15.5" font-weight="700">{esc(repo["name"])}</text>

  <!-- Summary -->
  <text x="{sha_x}" y="54" fill="{t["muted"]}" font-family="'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12.5">{esc(repo["summary"])}</text>

  <!-- Right metadata -->
  <circle cx="{lang_x}" cy="24" r="4.5" fill="{lang_col}" />
  <text x="{lang_x + 10}" y="28" fill="{t["text"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600">{esc(repo["lang"])}</text>
  <text x="840" y="28" text-anchor="end" fill="{t["dim"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">{esc(right_meta)}</text>
  <text x="840" y="54" text-anchor="end" fill="{accent}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">open repo -&gt;</text>
</svg>
'''


def render_pr_header(theme_name: str, data: dict) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="36" viewBox="0 0 860 36" fill="none">
  <rect x="0.5" y="0.5" width="859" height="35" rx="8" fill="{t["card_alt"]}" stroke="{t["border"]}" />
  <text x="18" y="22" fill="{t["muted"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="600">$ gh pr status --upstream  //  open-source telemetry</text>
  <text x="842" y="22" text-anchor="end" fill="{t["green"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="600">AUTO-SYNCED EVERY 12H</text>
</svg>
'''


def render_pr_card(theme_name: str, pr: dict) -> str:
    t = THEMES[theme_name]
    status = pr["status"].upper()
    if status == "MERGED":
        s_col, s_bg = t["green"], t["green_bg"]
    elif status == "OPEN":
        s_col, s_bg = t["amber"], t["amber_bg"]
    else:
        s_col, s_bg = t["red"], t["red_bg"]

    repo_ref = f"{pr['owner']}/{pr['repo']} #{pr['number']}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="62" viewBox="0 0 860 62" fill="none">
  <rect x="0.5" y="0.5" width="859" height="61" rx="8" fill="{t["card"]}" stroke="{t["border"]}" />
  <rect x="18" y="12" width="70" height="20" rx="5" fill="{s_bg}" stroke="{s_col}" stroke-opacity="0.4" />
  <text x="53" y="26" text-anchor="middle" fill="{s_col}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="700">{esc(status)}</text>
  <text x="102" y="27" fill="{t["text"]}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12.5" font-weight="700">{esc(repo_ref)}</text>
  <text x="842" y="27" text-anchor="end" fill="{s_col}" font-family="'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11">view PR -&gt;</text>
  <text x="18" y="48" fill="{t["muted"]}" font-family="'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif" font-size="12.5">{esc(pr["title"])}</text>
</svg>
'''


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    data = collect_telemetry()

    repo_file_map = {
        "browser-automation-mcp": "repo-mcp",
        "future-climate-simulator": "repo-earth",
        "studybuddy-zero-to-chat": "repo-study",
        "discord-relay-bot": "repo-relay",
    }

    for theme_name in ("dark", "light"):
        (ASSETS_DIR / f"hero-{theme_name}.svg").write_text(render_hero(theme_name, data), encoding="utf-8")
        (ASSETS_DIR / f"git-graph-{theme_name}.svg").write_text(render_git_graph(theme_name, data), encoding="utf-8")
        (ASSETS_DIR / f"pr-header-{theme_name}.svg").write_text(render_pr_header(theme_name, data), encoding="utf-8")

        for repo in data["repos"]:
            slug = repo_file_map[repo["name"]]
            (ASSETS_DIR / f"{slug}-{theme_name}.svg").write_text(render_repo_card(theme_name, repo), encoding="utf-8")

        for pr in data["prs"]:
            (ASSETS_DIR / f"pr-{pr['slug']}-{theme_name}.svg").write_text(render_pr_card(theme_name, pr), encoding="utf-8")

    print("Generated telemetry SVGs in", ASSETS_DIR)


if __name__ == "__main__":
    main()
