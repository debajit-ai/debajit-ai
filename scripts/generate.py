#!/usr/bin/env python3
"""
GitHub GraphQL Telemetry & Animated Crimson Pixel SVG Generator (Zero External Dependencies).

Reads live GitHub data via GraphQL (using built-in GITHUB_TOKEN or GH_STATS_TOKEN),
with automatic public REST + contributions fallback when no token is provided locally,
and optional `--snapshot <json>` + `--calendar <json>` for offline reproducible builds.

Generates into /assets:
  - assets/stats.svg          (animated segmented red pixel bar chart with count-up numbers)
  - assets/languages.svg      (10x10 pixel waffle grid + legend, zero blue)
  - assets/streak.svg         (full-year red pixel contribution wall + scanner sweep + flicker + streaks)
  - assets/project-{1..6}.svg (terminal-style pinned repo cards with subtle load glitch)

Also syncs the <!-- PROJECTS:START --> ... <!-- PROJECTS:END --> block in README.md when present.
"""

from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import random
import re
import sys
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_core import (
    BG_BLACK,
    BG_CARD,
    BG_TILE,
    BORDER_DIM,
    BORDER_MID,
    BORDER_RED,
    FONT_MONO,
    GOLD,
    GOLD_BRIGHT,
    GOLD_DIM,
    RED_0,
    RED_1,
    RED_2,
    RED_3,
    RED_4,
    RED_5,
    RED_HOT,
    TEXT_MUTED,
    TEXT_SOFT,
    TEXT_WHITE,
    check_svg_constraints,
    crt_backdrop,
    crt_defs,
    esc,
    glitch_header_group,
    reduced_motion_css,
    wrap_lines,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README_PATH = ROOT / "README.md"

USERNAME = os.environ.get("GITHUB_USERNAME", "debajit-ai")
TOKEN = os.environ.get("GH_STATS_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

HEATMAP_RAMP = ["#120407", "#5e0016", "#9e0025", "#dc0a2d", "#ff1f3d"]
LANG_PALETTE = [RED_5, RED_3, GOLD, TEXT_WHITE, "#6e2230"]


# ============================================================================
# DATA COLLECTION (GraphQL / Public Fallback / Offline Snapshot)
# ============================================================================
def _http_json(url: str, data: dict | None = None, headers: dict | None = None) -> dict:
    hdrs = {"User-Agent": "debajit-ai-profile-generator"}
    if headers:
        hdrs.update(headers)
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=hdrs)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "debajit-ai-profile-generator"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8")


def _group_weeks(days: list[dict]) -> list[list[dict]]:
    sorted_days = sorted(days, key=lambda d: d["date"])
    weeks: list[list[dict]] = []
    cur: list[dict] = []
    for d in sorted_days:
        dow = (datetime.strptime(d["date"], "%Y-%m-%d").weekday() + 1) % 7  # Sun=0..Sat=6
        if dow == 0 and cur:
            weeks.append(cur)
            cur = []
        cur.append(d)
    if cur:
        weeks.append(cur)
    return weeks


def _build_featured(pinned: list[dict], own_public: list[dict], login: str) -> list[dict]:
    chosen: list[dict] = []
    seen: set[str] = set()
    for r in pinned:
        if not r or r.get("isPrivate") or r["name"] in seen:
            continue
        seen.add(r["name"])
        chosen.append({
            "name": r["name"],
            "description": r.get("description") or "",
            "url": r.get("url") or f"https://github.com/{login}/{r['name']}",
            "language": (r.get("primaryLanguage") or {}).get("name") if isinstance(r.get("primaryLanguage"), dict) else r.get("language"),
            "stars": r.get("stargazerCount", r.get("stars", 0)),
            "forks": r.get("forkCount", r.get("forks", 0)),
            "pinned": True,
        })

    pool = sorted(
        own_public,
        key=lambda r: (r.get("stargazerCount", r.get("stars", 0)), r.get("pushedAt") or r.get("pushed_at") or ""),
        reverse=True,
    )
    for r in pool:
        if len(chosen) >= 6:
            break
        if r["name"] in seen or r["name"] == login or r.get("isPrivate"):
            continue
        seen.add(r["name"])
        chosen.append({
            "name": r["name"],
            "description": r.get("description") or "",
            "url": r.get("url") or f"https://github.com/{login}/{r['name']}",
            "language": (r.get("primaryLanguage") or {}).get("name") if isinstance(r.get("primaryLanguage"), dict) else r.get("language"),
            "stars": r.get("stargazerCount", r.get("stars", 0)),
            "forks": r.get("forkCount", r.get("forks", 0)),
            "pinned": False,
        })
    return chosen[:6]


def fetch_graphql(login: str, token: str) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        login
        followers { totalCount }
        pullRequests { totalCount }
        issues { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, orderBy: {field: STARGAZERS, direction: DESC}) {
          totalCount
          nodes {
            name
            description
            url
            isFork
            isPrivate
            stargazerCount
            forkCount
            pushedAt
            primaryLanguage { name }
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name } }
            }
          }
        }
        pinnedItems(first: 6, types: REPOSITORY) {
          nodes {
            ... on Repository {
              name
              description
              url
              isPrivate
              stargazerCount
              forkCount
              pushedAt
              primaryLanguage { name }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    res = _http_json(
        "https://api.github.com/graphql",
        data={"query": query, "variables": {"login": login}},
        headers={"Authorization": f"Bearer {token}"},
    )
    if res.get("errors"):
        raise RuntimeError(f"GraphQL errors: {res['errors']}")
    user = res["data"]["user"]

    cc = user["contributionsCollection"]
    weeks = [
        [
            {
                "date": d["date"],
                "count": d["contributionCount"],
                "level": LEVEL_MAP.get(d["contributionLevel"], 0),
            }
            for d in w["contributionDays"]
        ]
        for w in cc["contributionCalendar"]["weeks"]
    ]
    days = [d for w in weeks for d in w]

    repos = [r for r in user["repositories"]["nodes"] if r]
    pub_repos = [r for r in repos if not r.get("isPrivate")]
    own_pub = [r for r in pub_repos if not r.get("isFork")]

    lang_totals: dict[str, int] = {}
    for r in own_pub:
        for edge in (r.get("languages") or {}).get("edges") or []:
            nm = (edge.get("node") or {}).get("name")
            if nm:
                lang_totals[nm] = lang_totals.get(nm, 0) + int(edge.get("size", 0))

    commits = int(cc.get("totalCommitContributions", 0)) + int(cc.get("restrictedContributionsCount", 0))
    prs = int((user.get("pullRequests") or {}).get("totalCount", cc.get("totalPullRequestContributions", 0)))
    issues = int((user.get("issues") or {}).get("totalCount", cc.get("totalIssueContributions", 0)))
    stars = sum(int(r.get("stargazerCount", 0)) for r in pub_repos)
    repo_count = len(pub_repos)

    pinned = [r for r in (user.get("pinnedItems") or {}).get("nodes") or [] if r]
    return {
        "login": user["login"],
        "commits": commits,
        "prs": prs,
        "issues": issues,
        "stars": stars,
        "repos": repo_count,
        "total_contributions": int(cc["contributionCalendar"]["totalContributions"]),
        "weeks": weeks,
        "days": days,
        "lang_totals": lang_totals,
        "featured": _build_featured(pinned, own_pub, user["login"]),
    }


def fetch_public_fallback(login: str) -> dict:
    user = _http_json(f"https://api.github.com/users/{login}")
    repos = _http_json(f"https://api.github.com/users/{login}/repos?per_page=100")
    pr_res = _http_json(f"https://api.github.com/search/issues?q=author:{login}+type:pr")
    iss_res = _http_json(f"https://api.github.com/search/issues?q=author:{login}+type:issue")
    cmt_res = _http_json(f"https://api.github.com/search/commits?q=author:{login}")

    own = [r for r in repos if not r.get("fork")]
    lang_totals: dict[str, int] = {}
    for r in own:
        langs = _http_json(r["languages_url"])
        for k, v in langs.items():
            lang_totals[k] = lang_totals.get(k, 0) + int(v)

    html_cal = _http_text(f"https://github.com/users/{login}/contributions")
    tip_map = {
        m.group(1): m.group(2).strip()
        for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([\s\S]*?)</tool-tip>', html_cal)
    }
    days: list[dict] = []
    for m in re.finditer(r"<td[^>]*>", html_cal):
        tag = m.group(0)
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        lm = re.search(r'data-level="(\d)"', tag)
        im = re.search(r'id="([^"]+)"', tag)
        if dm and lm:
            tip = tip_map.get(im.group(1), "") if im else ""
            cm = re.match(r"^(\d+)\s+contribution", tip, re.I)
            days.append({"date": dm.group(1), "level": int(lm.group(1)), "count": int(cm.group(1)) if cm else 0})

    tm = re.search(r"([0-9,]+)\s+contributions\s+in\s+the\s+last\s+year", html_cal, re.I)
    total_c = int(tm.group(1).replace(",", "")) if tm else sum(d["count"] for d in days)

    prof_html = _http_text(f"https://github.com/{login}")
    pinned_names = re.findall(r'class="repo"[^>]*>\s*([^<\s]+)\s*<', prof_html)
    by_name = {
        r["name"]: {
            "name": r["name"],
            "description": r.get("description") or "",
            "url": r["html_url"],
            "language": r.get("language"),
            "stars": r.get("stargazers_count", 0),
            "forks": r.get("forks_count", 0),
            "pushed_at": r.get("pushed_at", ""),
        }
        for r in repos
    }

    return {
        "login": user["login"],
        "commits": int(cmt_res.get("total_count", 0)),
        "prs": int(pr_res.get("total_count", 0)),
        "issues": int(iss_res.get("total_count", 0)),
        "stars": sum(int(r.get("stargazers_count", 0)) for r in repos),
        "repos": int(user.get("public_repos", len(repos))),
        "total_contributions": total_c,
        "weeks": _group_weeks(days),
        "days": sorted(days, key=lambda d: d["date"]),
        "lang_totals": lang_totals,
        "featured": _build_featured([by_name[n] for n in pinned_names if n in by_name], [by_name[r["name"]] for r in own], login),
    }


def load_snapshot(snapshot_path: Path, calendar_path: Path | None = None) -> dict:
    s = json.loads(snapshot_path.read_text(encoding="utf-8"))
    own = [r for r in s["repos"] if not r.get("fork")]
    lang_totals: dict[str, int] = {}
    for r in own:
        for k, v in (r.get("languages") or {}).items():
            lang_totals[k] = lang_totals.get(k, 0) + int(v)

    by_name = {r["name"]: r for r in s["repos"]}
    pinned = [by_name[n] for n in (s.get("pinned") or []) if n in by_name]

    if calendar_path and calendar_path.exists():
        cal = json.loads(calendar_path.read_text(encoding="utf-8"))
        days = cal["days"]
        total_c = int(cal["totalContributions"])
    else:
        days = [{"date": d["date"], "count": d["count"], "level": d["level"]} for d in s["days"]]
        total_c = int(str(s.get("contributionsHeader", "0")).replace(",", ""))

    return {
        "login": s["user"]["login"],
        "commits": int(s.get("publicCommits", 275)),
        "prs": int(s.get("publicPrs", 26)),
        "issues": int(s.get("publicIssues", 2)),
        "stars": sum(int(r.get("stars", 0)) for r in s["repos"]),
        "repos": int(s["user"].get("public_repos", len(s["repos"]))),
        "total_contributions": total_c,
        "weeks": _group_weeks(days),
        "days": sorted(days, key=lambda d: d["date"]),
        "lang_totals": lang_totals,
        "featured": _build_featured(pinned, own, s["user"]["login"]),
    }


def compute_streaks(days: list[dict]) -> dict:
    ordered = sorted(days, key=lambda d: d["date"])
    longest = 0
    longest_start = ""
    longest_end = ""
    run = 0
    run_start = ""

    for d in ordered:
        if d["count"] > 0:
            if run == 0:
                run_start = d["date"]
            run += 1
            if run > longest:
                longest = run
                longest_start = run_start
                longest_end = d["date"]
        else:
            run = 0

    current = 0
    current_start = ""
    current_end = ""
    if ordered:
        idx = len(ordered) - 1
        if ordered[idx]["count"] == 0 and idx - 1 >= 0 and ordered[idx - 1]["count"] > 0:
            idx -= 1
        if ordered[idx]["count"] > 0:
            current_end = ordered[idx]["date"]
        while idx >= 0 and ordered[idx]["count"] > 0:
            current += 1
            current_start = ordered[idx]["date"]
            idx -= 1

    return {
        "current": current,
        "current_start": current_start,
        "current_end": current_end,
        "longest": longest,
        "longest_start": longest_start,
        "longest_end": longest_end,
    }


def _short_date(iso_str: str) -> str:
    if not iso_str:
        return ""
    dt = datetime.strptime(iso_str, "%Y-%m-%d")
    return dt.strftime("%b %d")


# ============================================================================
# SVG 1: STATS BAR CHART (452x268)
# ============================================================================
def build_stats_svg(data: dict) -> str:
    W, H = 452, 268
    h_css, h_svg = glitch_header_group("stbar", "stats", "", x=16, y=28, dur=5.6, delay=1.3)

    metrics = [
        ("commits", data["commits"]),
        ("PRs", data["prs"]),
        ("issues", data["issues"]),
        ("stars", data["stars"]),
        ("repos", data["repos"]),
    ]

    max_val = max(1, max(v for _, v in metrics))
    max_segs = 13
    seg_w = 50
    seg_h = 8
    seg_gap = 2
    seg_step = seg_h + seg_gap  # 10px
    base_y = 226
    start_x = 34
    col_step = 83

    bars_svg: list[str] = []
    for idx, (label, val) in enumerate(metrics):
        bx = start_x + idx * col_step
        # Smooth log-hybrid scaling so small non-zero bars are clearly visible while commits tower tallest
        if val <= 0:
            n_segs = 1
        else:
            ratio = math.log10(val + 1.5) / math.log10(max_val + 1.5)
            n_segs = max(2, min(max_segs, round(ratio * max_segs)))

        bar_delay = 0.08 + idx * 0.08
        for s in range(n_segs):
            sy = base_y - (s + 1) * seg_step
            s_delay = round(bar_delay + s * 0.035, 3)
            if s == n_segs - 1:
                fill = GOLD
            elif s >= n_segs - 3:
                fill = RED_5
            elif s >= n_segs // 2:
                fill = RED_4
            else:
                fill = RED_2 if s % 2 == 0 else RED_3

            bars_svg.append(
                f'<rect class="sb-seg reveal-static" style="animation-delay:{s_delay}s" '
                f'x="{bx}" y="{sy}" width="{seg_w}" height="{seg_h}" fill="{fill}"/>'
            )

        # Count-up number above bar (4 discrete SMIL frames -> final value frozen)
        num_y = base_y - n_segs * seg_step - 8
        cx = bx + seg_w // 2
        if val <= 3:
            steps = [val]
        else:
            steps = [0, max(1, int(val * 0.32)), max(1, int(val * 0.71)), val]

        if len(steps) == 1:
            bars_svg.append(
                f'<text x="{cx}" y="{num_y}" text-anchor="middle" font-family="{FONT_MONO}" '
                f'font-size="14" font-weight="700" fill="{TEXT_WHITE}">{val:,}</text>'
            )
        else:
            step_dur = 0.24
            for fi, fval in enumerate(steps):
                t_start = round(bar_delay + fi * step_dur, 2)
                if fi < len(steps) - 1:
                    bars_svg.append(
                        f'<text x="{cx}" y="{num_y}" text-anchor="middle" font-family="{FONT_MONO}" '
                        f'font-size="14" font-weight="700" fill="{TEXT_MUTED}" opacity="0">{fval:,}'
                        f'<set attributeName="opacity" to="1" begin="{t_start}s" dur="{step_dur}s"/>'
                        f"</text>"
                    )
                else:
                    bars_svg.append(
                        f'<text class="reveal-static" x="{cx}" y="{num_y}" text-anchor="middle" font-family="{FONT_MONO}" '
                        f'font-size="14" font-weight="700" fill="{TEXT_WHITE}" opacity="0">{fval:,}'
                        f'<set attributeName="opacity" to="1" begin="{t_start}s" fill="freeze"/>'
                        f"</text>"
                    )

        # Label below bar
        bars_svg.append(
            f'<text x="{cx}" y="248" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="11.5" fill="{TEXT_MUTED}">{esc(label)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="GitHub stats bar chart for commits, PRs, issues, stars, and repos">
  <defs>
    {crt_defs("stbar", include_noise=False)}
  </defs>
  <style>
    {h_css}
    .sb-seg {{
      opacity: 0.12;
      animation: sb-up 0.14s steps(2, end) forwards;
    }}
    @keyframes sb-up {{
      0% {{ opacity: 0.12; transform: translateY(4px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("stbar", W, H, border=True, noise=False)}
  {h_svg}
  <line x1="16" y1="42" x2="{W - 16}" y2="42" stroke="{BORDER_DIM}" stroke-width="1"/>
  <!-- Baseline -->
  <line x1="24" y1="{base_y + 2}" x2="{W - 24}" y2="{base_y + 2}" stroke="{BORDER_MID}" stroke-width="1"/>
  {"".join(bars_svg)}
</svg>"""


# ============================================================================
# SVG 2: LANGUAGES 10x10 PIXEL WAFFLE GRID (452x268)
# ============================================================================
def build_languages_svg(data: dict) -> str:
    W, H = 452, 268
    h_css, h_svg = glitch_header_group("lang", "languages", "", x=16, y=28, dur=6.8, delay=2.1)

    total_bytes = sum(data["lang_totals"].values()) or 1
    top = sorted(data["lang_totals"].items(), key=lambda kv: kv[1], reverse=True)[:5]

    # Allocate exactly 100 blocks using largest-remainder method
    raw_shares = [(name, (b / total_bytes) * 100.0) for name, b in top]
    floors = [(name, int(math.floor(pct)), pct - math.floor(pct), pct) for name, pct in raw_shares]
    used = sum(f[1] for f in floors)
    rem = max(0, 100 - used)
    order_rem = sorted(range(len(floors)), key=lambda i: floors[i][2], reverse=True)
    counts = [f[1] for f in floors]
    for k in range(min(rem, len(counts))):
        counts[order_rem[k]] += 1
    # Ensure any displayed language with >0% gets at least 1 visible block
    for i, c in enumerate(counts):
        if c == 0 and raw_shares[i][1] > 0:
            max_i = counts.index(max(counts))
            counts[max_i] -= 1
            counts[i] += 1

    cell_colors: list[str] = []
    for idx, c in enumerate(counts):
        cell_colors.extend([LANG_PALETTE[idx % len(LANG_PALETTE)]] * c)
    while len(cell_colors) < 100:
        cell_colors.append(RED_0)

    # Render 10x10 waffle grid on left
    gx0, gy0 = 22, 62
    cs = 15
    cg = 3
    cstep = cs + cg  # 18px -> 10*18 - 3 = 177px
    grid_rects: list[str] = []
    for idx in range(100):
        row = idx // 10
        col = idx % 10
        x = gx0 + col * cstep
        y = gy0 + row * cstep
        delay = round(0.05 + (row + col) * 0.028, 3)
        grid_rects.append(
            f'<rect class="lg-blk reveal-static" style="animation-delay:{delay}s" '
            f'x="{x}" y="{y}" width="{cs}" height="{cs}" fill="{cell_colors[idx]}"/>'
        )

    # Render right-side legend
    legend_svg: list[str] = []
    for idx, (name, pct) in enumerate(raw_shares):
        ly = 82 + idx * 34
        color = LANG_PALETTE[idx % len(LANG_PALETTE)]
        legend_svg.append(f"""
  <g transform="translate(222, {ly})">
    <rect x="0" y="-11" width="12" height="12" fill="{color}"/>
    <text x="20" y="0" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TEXT_WHITE}">{esc(name)}</text>
    <text x="208" y="0" text-anchor="end" font-family="{FONT_MONO}" font-size="12.5" fill="{GOLD if idx == 0 else TEXT_SOFT}">{pct:.1f}%</text>
    <line x1="0" y1="11" x2="208" y2="11" stroke="{BORDER_DIM}" stroke-width="1"/>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Language distribution 10x10 pixel block grid">
  <defs>
    {crt_defs("lang", include_noise=False)}
  </defs>
  <style>
    {h_css}
    .lg-blk {{
      opacity: 0.15;
      animation: lg-in 0.18s steps(2, end) forwards;
    }}
    @keyframes lg-in {{
      0% {{ opacity: 0.15; transform: scale(0.8); }}
      100% {{ opacity: 1; transform: scale(1); }}
    }}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("lang", W, H, border=True, noise=False)}
  {h_svg}
  <line x1="16" y1="42" x2="{W - 16}" y2="42" stroke="{BORDER_DIM}" stroke-width="1"/>
  <g>
    {"".join(grid_rects)}
  </g>
  {"".join(legend_svg)}
</svg>"""


# ============================================================================
# SVG 3: STREAK & CONTRIBUTION WALL (920x236)
# ============================================================================
def build_streak_svg(data: dict) -> str:
    W, H = 920, 236
    h_css, h_svg = glitch_header_group("strk", "streak", 'git log --since="1 year ago"', x=16, y=28, dur=7.1, delay=0.8)
    streaks = compute_streaks(data["days"])
    weeks = data["weeks"][-53:]

    start_x = 50
    start_y = 74
    cell = 11
    gap = 2
    step = cell + gap  # 13px -> 53*13 = 689px (x=50..737)
    grid_w = len(weeks) * step
    grid_h = 7 * step - gap

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    last_m = -1
    last_col = -10
    month_svg: list[str] = []
    cells_svg: list[str] = []
    rng = random.Random(101)

    active_coords: list[tuple[int, int, str]] = []
    for col, week in enumerate(weeks):
        if not week:
            continue
        m_idx = int(week[0]["date"][5:7]) - 1
        next_m = int(weeks[col + 1][0]["date"][5:7]) - 1 if col + 1 < len(weeks) and weeks[col + 1] else m_idx
        skip_partial = col == 0 and next_m != m_idx
        if not skip_partial and m_idx != last_m and col < len(weeks) - 1 and col - last_col >= 3:
            month_svg.append(
                f'<text x="{start_x + col * step}" y="{start_y - 10}" font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_MUTED}">{months[m_idx]}</text>'
            )
            last_col = col
        last_m = m_idx

        for d in week:
            dow = (datetime.strptime(d["date"], "%Y-%m-%d").weekday() + 1) % 7
            cx = start_x + col * step
            cy = start_y + dow * step
            lvl = max(0, min(4, int(d["level"])))
            fill = HEATMAP_RAMP[lvl]
            delay = round(0.03 + col * 0.012 + dow * 0.008, 3)
            stroke = f' stroke="{GOLD}" stroke-width="0.9" stroke-opacity="0.85"' if lvl == 4 else ""

            flk_cls = ""
            if lvl >= 2 and rng.random() < 0.16:
                flk_cls = f" wk-flk-{(col + dow) % 3 + 1}"
                active_coords.append((cx, cy, fill))

            cells_svg.append(
                f'<rect class="wk-cell{flk_cls} reveal-static" style="animation-delay:{delay}s" '
                f'x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="{fill}"{stroke}/>'
            )

    # Streak summary column on right (x=758..900)
    cur_s = streaks["current"]
    cur_span = (
        f"{_short_date(streaks['current_start'])} - {_short_date(streaks['current_end'])}"
        if cur_s > 0
        else "awaiting next push"
    )
    long_span = (
        f"{_short_date(streaks['longest_start'])} - {_short_date(streaks['longest_end'])}"
        if streaks["longest"] > 0
        else "no streak yet"
    )

    # Legend swatches bottom-left
    legend_swatches = "".join(
        f'<rect x="{584 + i * 16}" y="198" width="11" height="11" fill="{HEATMAP_RAMP[i]}"/>'
        for i in range(5)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Contribution heatmap wall: {data['total_contributions']} contributions, {cur_s} day current streak, {streaks['longest']} day longest streak">
  <defs>
    {crt_defs("strk", include_noise=False)}
    <linearGradient id="strk-sweep-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{RED_5}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{RED_5}" stop-opacity="0.24"/>
      <stop offset="50%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.45"/>
      <stop offset="55%" stop-color="{RED_5}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{RED_5}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="strk-grid-clip">
      <rect x="{start_x}" y="{start_y - 2}" width="{grid_w}" height="{grid_h + 4}"/>
    </clipPath>
  </defs>
  <style>
    {h_css}
    .wk-cell {{
      opacity: 0.25;
      animation: wk-pop 0.16s steps(2, end) forwards;
    }}
    @keyframes wk-pop {{
      0% {{ opacity: 0.25; }}
      100% {{ opacity: 1; }}
    }}
    .wk-flk-1 {{ animation: wk-pop 0.2s steps(2, end) forwards, wkf 4.3s steps(1, end) 2.2s infinite; }}
    .wk-flk-2 {{ animation: wk-pop 0.2s steps(2, end) forwards, wkf 5.9s steps(1, end) 3.1s infinite; }}
    .wk-flk-3 {{ animation: wk-pop 0.2s steps(2, end) forwards, wkf 7.1s steps(1, end) 1.7s infinite; }}
    @keyframes wkf {{
      0%, 88%, 100% {{ opacity: 1; }}
      89% {{ opacity: 0.22; }}
      91% {{ opacity: 1; }}
      94% {{ opacity: 0.35; }}
      96% {{ opacity: 1; }}
    }}
    .strk-scanner {{
      animation: strk-scan 8.2s linear infinite;
    }}
    @keyframes strk-scan {{
      0% {{ transform: translateX(-76px); }}
      100% {{ transform: translateX({grid_w + 40}px); }}
    }}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("strk", W, H, border=True, noise=False)}
  {h_svg}
  <line x1="16" y1="42" x2="{W - 16}" y2="42" stroke="{BORDER_DIM}" stroke-width="1"/>

  <!-- Weekday axis -->
  <g font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_MUTED}">
    <text x="18" y="{start_y + 1 * step + 9}">Mon</text>
    <text x="18" y="{start_y + 3 * step + 9}">Wed</text>
    <text x="18" y="{start_y + 5 * step + 9}">Fri</text>
  </g>

  <!-- Months -->
  {"".join(month_svg)}

  <!-- Pixel Wall -->
  <g>
    {"".join(cells_svg)}
  </g>

  <!-- Scanning Light Sweep Frame (matches screenshots 3 and 4) -->
  <g class="scan-sweep" clip-path="url(#strk-grid-clip)">
    <g class="strk-scanner">
      <rect x="{start_x}" y="{start_y}" width="64" height="{grid_h}" fill="url(#strk-sweep-grad)"/>
      <rect x="{start_x}" y="{start_y}" width="64" height="{grid_h}" fill="none" stroke="{RED_5}" stroke-width="1.2" stroke-opacity="0.7"/>
      <line x1="{start_x + 32}" y1="{start_y}" x2="{start_x + 32}" y2="{start_y + grid_h}" stroke="{GOLD_BRIGHT}" stroke-width="1" stroke-opacity="0.75"/>
    </g>
  </g>

  <!-- Bottom Legend -->
  <text x="50" y="208" font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_MUTED}">SCAN: ACTIVE // LIVE GRAPHQL WALL</text>
  <text x="550" y="208" font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_MUTED}">less</text>
  {legend_swatches}
  <text x="668" y="208" font-family="{FONT_MONO}" font-size="10.5" fill="{GOLD}">more</text>

  <!-- Right Streak Metrics Column -->
  <line x1="748" y1="54" x2="748" y2="216" stroke="{BORDER_DIM}" stroke-width="1"/>
  <g transform="translate(762, 74)" font-family="{FONT_MONO}">
    <text x="0" y="0" font-size="22" font-weight="700" fill="{RED_5}">{data['total_contributions']:,}</text>
    <text x="0" y="16" font-size="10.5" fill="{TEXT_MUTED}">contributions this year</text>

    <line x1="0" y1="28" x2="136" y2="28" stroke="{BORDER_DIM}" stroke-width="1"/>
    <text x="0" y="54" font-size="18" font-weight="700" fill="{GOLD if cur_s == 0 else TEXT_WHITE}">{cur_s} {'day' if cur_s == 1 else 'days'}</text>
    <text x="0" y="70" font-size="10.5" fill="{TEXT_MUTED}">current streak</text>
    <text x="0" y="84" font-size="9.5" fill="{GOLD_DIM}">{esc(cur_span)}</text>

    <line x1="0" y1="96" x2="136" y2="96" stroke="{BORDER_DIM}" stroke-width="1"/>
    <text x="0" y="120" font-size="18" font-weight="700" fill="{TEXT_WHITE}">{streaks['longest']} {'day' if streaks['longest'] == 1 else 'days'}</text>
    <text x="0" y="136" font-size="10.5" fill="{TEXT_MUTED}">longest streak</text>
    <text x="0" y="150" font-size="9.5" fill="{RED_4}">{esc(long_span)}</text>
  </g>
</svg>"""


# ============================================================================
# SVG 4..N: TERMINAL PINNED REPO CARDS (452x164)
# ============================================================================
def build_project_card_svg(repo: dict, idx: int) -> str:
    W, H = 452, 164
    p = f"prj{idx}"
    name = repo["name"]
    display_name = name if len(name) <= 28 else name[:26] + ".."
    desc = repo["description"] or f"Public repository under @{USERNAME}."
    lines = wrap_lines(desc, max_chars=48, max_lines=2)
    lang = repo.get("language") or "Docs"
    stars = int(repo.get("stars", 0))
    forks = int(repo.get("forks", 0))
    load_delay = round(0.06 + (idx - 1) * 0.07, 2)

    # Strict zero-blue language dot color
    lang_dot = GOLD if lang in ("Python", "JavaScript") else RED_5 if lang in ("TypeScript", "HTML") else TEXT_SOFT

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Pinned repository {esc(name)}: {esc(desc)}">
  <defs>
    {crt_defs(p, include_noise=False)}
  </defs>
  <style>
    .{p}-card {{
      opacity: 0.25;
      animation: {p}-load 0.38s steps(3, end) {load_delay}s forwards;
    }}
    @keyframes {p}-load {{
      0% {{ opacity: 0.25; transform: translateX(-5px); }}
      40% {{ opacity: 0.8; transform: translateX(3px); }}
      70% {{ opacity: 0.55; transform: translateX(-2px); }}
      100% {{ opacity: 1; transform: translateX(0); }}
    }}
    .{p}-g {{
      opacity: 0;
      animation: {p}-gb 0.55s steps(1, end) {load_delay}s 1 forwards;
    }}
    @keyframes {p}-gb {{
      0%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      25% {{ opacity: 0.85; transform: translate(4px, 0); }}
      60% {{ opacity: 0.65; transform: translate(-4px, 1px); }}
    }}
    {reduced_motion_css()}
  </style>
  {crt_backdrop(p, W, H, border=True, noise=False)}

  <g class="{p}-card reveal-static">
    <!-- Top accent bar -->
    <rect x="2" y="2" width="{W - 4}" height="2" fill="{RED_3}"/>
    <rect x="2" y="2" width="64" height="2" fill="{RED_5}"/>

    <!-- Repo pixel icon + name + public badge -->
    <g transform="translate(18, 22)">
      <rect x="0" y="1" width="10" height="12" fill="none" stroke="{GOLD}" stroke-width="1.4"/>
      <rect x="3" y="4" width="4" height="2" fill="{RED_5}"/>
      <rect x="3" y="8" width="4" height="2" fill="{RED_5}"/>
      <text x="18" y="12" font-family="{FONT_MONO}" font-size="14.5" font-weight="700" fill="{RED_5}">{esc(display_name)}</text>
      <text class="glitch-ghost {p}-g" x="18" y="12" font-family="{FONT_MONO}" font-size="14.5" font-weight="700" fill="{GOLD}">{esc(display_name)}</text>
    </g>

    <!-- Top-right public pill + pixel pips -->
    <rect x="372" y="20" width="62" height="18" fill="{BG_TILE}" stroke="{BORDER_MID}" stroke-width="1"/>
    <text x="403" y="33" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{TEXT_MUTED}">public</text>

    <!-- Description -->
    <text x="18" y="68" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_WHITE}">{esc(lines[0] if len(lines) > 0 else "")}</text>
    <text x="18" y="88" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_SOFT}">{esc(lines[1] if len(lines) > 1 else "")}</text>

    <!-- Bottom divider and metadata -->
    <line x1="18" y1="116" x2="{W - 18}" y2="116" stroke="{BORDER_DIM}" stroke-width="1"/>
    <g transform="translate(18, 140)" font-family="{FONT_MONO}" font-size="12">
      <rect x="0" y="-9" width="9" height="9" fill="{lang_dot}"/>
      <text x="16" y="0" font-weight="700" fill="{TEXT_WHITE}">{esc(lang)}</text>

      <!-- Gold Star -->
      <polygon points="154,-10 156.2,-5.5 161,-4.8 157.5,-1.4 158.4,3.4 154,1 149.6,3.4 150.5,-1.4 147,-4.8 151.8,-5.5" fill="{GOLD}"/>
      <text x="167" y="0" fill="{GOLD_BRIGHT}" font-weight="700">{stars}</text>

      <text x="212" y="0" fill="{TEXT_MUTED}">forks:{forks}</text>
      <text x="416" y="0" text-anchor="end" fill="{RED_5}" font-weight="700">open -&gt;</text>
    </g>
  </g>
</svg>"""


def write_svg(name: str, content: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    clean = content.strip() + "\n"
    issues = check_svg_constraints(name, clean)
    if issues:
        raise ValueError("SVG audit failed:\n" + "\n".join(issues))
    (ASSETS / name).write_text(clean, encoding="utf-8")
    print(f"Wrote assets/{name} ({len(clean.encode('utf-8'))} bytes)")


def sync_readme_projects(featured: list[dict]) -> None:
    if not README_PATH.exists():
        return
    txt = README_PATH.read_text(encoding="utf-8")
    start_m = "<!-- PROJECTS:START -->"
    end_m = "<!-- PROJECTS:END -->"
    if start_m not in txt or end_m not in txt:
        return

    cards = []
    for i, r in enumerate(featured, start=1):
        alt = esc(f"{r['name']} — {r['description'] or 'Pinned repository'}").replace("&amp;", "and")
        cards.append(f'<a href="{r["url"]}"><img src="assets/project-{i}.svg" alt="{alt}" width="415" /></a>')

    block = f"{start_m}\n<div align=\"center\">\n\n" + "\n".join(cards) + f"\n\n</div>\n{end_m}"
    updated = re.sub(f"{re.escape(start_m)}[\\s\\S]*?{re.escape(end_m)}", block, txt)
    if updated != txt:
        README_PATH.write_text(updated, encoding="utf-8")
        print("Updated README.md PROJECTS block.")


def main() -> None:
    snapshot_arg = None
    calendar_arg = None
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--snapshot" and i + 1 < len(args):
            snapshot_arg = Path(args[i + 1])
        elif a == "--calendar" and i + 1 < len(args):
            calendar_arg = Path(args[i + 1])

    if snapshot_arg:
        data = load_snapshot(snapshot_arg, calendar_arg)
    elif TOKEN:
        data = fetch_graphql(USERNAME, TOKEN)
    else:
        print("No GITHUB_TOKEN set; falling back to public GitHub REST + contributions.")
        data = fetch_public_fallback(USERNAME)

    write_svg("stats.svg", build_stats_svg(data))
    write_svg("languages.svg", build_languages_svg(data))
    write_svg("streak.svg", build_streak_svg(data))

    for i, repo in enumerate(data["featured"], start=1):
        write_svg(f"project-{i}.svg", build_project_card_svg(repo, i))

    # Remove stale project-N.svg if fewer than 6 pinned repos
    for i in range(len(data["featured"]) + 1, 7):
        stale = ASSETS / f"project-{i}.svg"
        if stale.exists():
            stale.unlink()

    sync_readme_projects(data["featured"])
    print(f"Generated stats, languages, streak, and {len(data['featured'])} pinned project SVGs.")


if __name__ == "__main__":
    main()
