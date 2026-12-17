#!/usr/bin/env python3
"""
GitHub GraphQL Telemetry & OLED Crimson Pixel SVG Generator (v6 Elite, Zero External Dependencies).

Reads live GitHub data via GraphQL (using built-in GITHUB_TOKEN or GH_STATS_TOKEN),
with automatic public REST + contributions fallback when no token is provided locally,
and optional `--snapshot <json>` + `--calendar <json>` for offline reproducible builds.

Generates into /assets (all pure OLED #000000, opacity:0 unlit cells, per-cell LED halos,
slow 5-7s random scatter boot, zero sweeping lines, zero blue/green):
  - assets/stats.svg          (random box-by-box boot -> equalizer breathe 70-100% -> real values)
  - assets/languages.svg      (10x10 OLED pixel waffle grid + legend, random scatter boot)
  - assets/streak.svg         (full-year OLED contribution wall, zero scanner, random boot + shimmer)
  - assets/project-{1..6}.svg (OLED terminal pinned repo cards with box-by-box frame boot)

Also syncs the <!-- PROJECTS:START --> ... <!-- PROJECTS:END --> block in README.md when present.
"""

from datetime import datetime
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
    BORDER_MID,
    FONT_MONO,
    GOLD,
    GOLD_BRIGHT,
    GOLD_DIM,
    RED_1,
    RED_2,
    RED_3,
    RED_4,
    RED_5,
    TEXT_MUTED,
    TEXT_SOFT,
    TEXT_WHITE,
    check_svg_constraints,
    cluster_glitch_css,
    crescendo_delay,
    crt_backdrop,
    esc,
    fade_reveal_css,
    glitch_header_group,
    pixel_boot_css,
    pixel_border_coords,
    pixel_divider_coords,
    reduced_motion_css,
    render_oled_cells,
    shimmer_groups_css,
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

# Levels 1..4 active OLED heatmap ramp (level 0 days stay pure unlit #000000 black)
HEATMAP_RAMP = ["#000000", "#5e0016", "#9e0025", "#dc0a2d", "#ff1f3d"]
LANG_PALETTE = [RED_5, RED_3, GOLD, TEXT_WHITE, "#8a293b"]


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
# SVG 1: STATS BAR CHART (452x268) — OLED RANDOM BOOT -> EQUALIZER BREATHE -> REAL VALUES
# ============================================================================
def build_stats_svg(data: dict) -> str:
    W, H = 452, 268
    rng = random.Random(211)
    h_css, h_svg = glitch_header_group("stbar", "stats", "", x=16, y=28, dur=7.6, delay=6.6, line_width=420)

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

    pal = [RED_2, RED_3, RED_4, RED_5, GOLD]
    num_buckets = 52
    boot_css = pixel_boot_css(
        "sbp", pal, num_buckets=num_buckets, t_start=0.45, t_span=5.25, cell_dur=0.80, halo_peak=0.38
    )
    sh_css = shimmer_groups_css("sbp", post_boot_t=7.2, n_groups=4)
    txt_css = fade_reveal_css("sbp", delay=2.45, dur=1.0, cls="txt")

    # Frame & baseline OLED pixel markers (opacity 0 at t=0s, boot randomly with bars)
    chrome_cells: list[tuple[int, int, int, int, int]] = []
    for px, py, role in pixel_border_coords(6, 6, W - 12, H - 12, cell=3, step=14):
        chrome_cells.append((px, py, 3, 3, 4 if role == 2 else (3 if role == 1 else 0)))
    chrome_cells.extend(pixel_divider_coords(24, W - 24, base_y + 3, w=5, h=2, step=10, gold_every=8))
    chrome_markup = render_oled_cells(
        chrome_cells, pal, prefix="sbp", rng=rng, num_buckets=num_buckets, halo_pad=2, gold_indices={4}, shimmer_ratio=0.06, n_shimmer=4
    )

    # Equalizer breathe CSS after boot finishes (starts ~6.5s, 12.4s loop:
    # 3-4 smooth dip/rise cycles across ~54% of loop, then locks solidly at 1.0 = REAL value!)
    eq_css_lines: list[str] = []
    # Distinct wave shapes per bar (idx 0..4) for top 3 levels (lvl 0 = topmost, lvl 1 = 2nd, lvl 2 = 3rd)
    # Using ordered thresholds guarantees segments always drop/rise from top down cleanly (never orphaned)
    bar_profiles = [
        # phase_shift_pct, depths per oscillation (0=high, 1=mid dip, 2=deep ~70% dip)
        (0.0, [9, 17, 25, 33, 41, 49]),
        (3.5, [12, 20, 29, 37, 46, 52]),
        (1.8, [10, 19, 28, 36, 44, 51]),
        (4.5, [13, 22, 31, 40, 48, 53]),
        (2.4, [11, 20, 30, 39, 47, 52]),
    ]
    for b_idx, (_, pts) in enumerate(bar_profiles):
        # lvl 0 (top segment) dips on EVERY dip peak (0, 2, 4 -> ~70-85%)
        # lvl 1 dips on deeper dips (0, 4)
        # lvl 2 dips only on deepest (~70%) trough (0)
        for lvl in range(3):
            cls = f"eq-b{b_idx}-l{lvl}"
            kname = f"eqk-{b_idx}-{lvl}"
            eq_css_lines.append(
                f".{cls} {{ animation: {kname} 12.4s ease-in-out 6.9s infinite; }}"
            )
            p0, r0, p1, r1, p2, r2 = pts
            if lvl == 0:
                kf = (
                    f"@keyframes {kname} {{ "
                    f"0%, 4%, 56%, 100% {{ opacity: 1; }} "
                    f"{p0}% {{ opacity: 0; }} {r0}% {{ opacity: 1; }} "
                    f"{p1}% {{ opacity: 0; }} {r1}% {{ opacity: 1; }} "
                    f"{p2}% {{ opacity: 0; }} {r2}% {{ opacity: 1; }} }}"
                )
            elif lvl == 1:
                kf = (
                    f"@keyframes {kname} {{ "
                    f"0%, 4%, 56%, 100% {{ opacity: 1; }} "
                    f"{p0}% {{ opacity: 0; }} {r0}% {{ opacity: 1; }} "
                    f"{p2}% {{ opacity: 0; }} {r2}% {{ opacity: 1; }} }}"
                )
            else:
                kf = (
                    f"@keyframes {kname} {{ "
                    f"0%, 4%, 56%, 100% {{ opacity: 1; }} "
                    f"{p0}% {{ opacity: 0; }} {r0}% {{ opacity: 1; }} }}"
                )
            eq_css_lines.append(kf)

    seg_halos: list[str] = []
    seg_cores: list[str] = []
    eq_wrapped_groups: list[str] = []
    labels_and_nums: list[str] = []

    for idx, (label, val) in enumerate(metrics):
        bx = start_x + idx * col_step
        if val <= 0:
            n_segs = 1
        else:
            ratio = math.log10(val + 1.5) / math.log10(max_val + 1.5)
            n_segs = max(2, min(max_segs, round(ratio * max_segs)))

        # Roughly 70-100% breathing window: top ~30% of segments (max 3 tiers on taller bars, 1 on tiny bars)
        keep_segs = max(1, round(n_segs * 0.70))
        if n_segs >= 2 and keep_segs >= n_segs:
            keep_segs = n_segs - 1

        eq_tiers: dict[int, tuple[list[str], list[str]]] = {}  # lvl -> (halos, cores)
        for s in range(n_segs):
            sy = base_y - (s + 1) * seg_step
            if s == n_segs - 1:
                cidx = 4  # GOLD top cap
            elif s >= n_segs - 3:
                cidx = 3  # RED_5
            elif s >= n_segs // 2:
                cidx = 2  # RED_4
            else:
                cidx = 0 if s % 2 == 0 else 1  # RED_2 / RED_3

            b = rng.randrange(num_buckets)
            hcls = "sbp-hg" if cidx == 4 else "sbp-hr"
            halo_s = f'<rect class="sbp-hl {hcls} sbp-d{b}" x="{bx - 2}" y="{sy - 2}" width="{seg_w + 4}" height="{seg_h + 4}"/>'
            core_s = f'<rect class="sbp-px sbp-c{cidx} sbp-d{b}" x="{bx}" y="{sy}" width="{seg_w}" height="{seg_h}"/>'

            if s < keep_segs:
                seg_halos.append(halo_s)
                seg_cores.append(core_s)
            else:
                # lvl 0 is topmost segment (n_segs - 1), lvl 1 is next down, etc.
                lvl = min(2, (n_segs - 1) - s)
                eq_tiers.setdefault(lvl, ([], []))
                eq_tiers[lvl][0].append(halo_s)
                eq_tiers[lvl][1].append(core_s)

        for lvl in sorted(eq_tiers):
            hs, cs = eq_tiers[lvl]
            eq_cls = f"eq-b{idx}-l{lvl}"
            eq_wrapped_groups.append(
                f'<g class="{eq_cls}">'
                f'<g class="oled-halo">{"".join(hs)}</g>'
                f'<g>{"".join(cs)}</g>'
                f"</g>"
            )

        # True REAL value label above bar (counts up cleanly during 2.8s..5.5s -> settles on exact real val)
        num_y = base_y - n_segs * seg_step - 9
        cx = bx + seg_w // 2
        if val <= 3:
            labels_and_nums.append(
                f'<text class="sbp-txt reveal-static" x="{cx}" y="{num_y}" text-anchor="middle" font-family="{FONT_MONO}" '
                f'font-size="14" font-weight="700" fill="{TEXT_WHITE}">{val:,}</text>'
            )
        else:
            steps = [max(1, int(val * 0.25)), max(1, int(val * 0.65)), val]
            t_base = 2.65 + idx * 0.22
            step_dur = 0.65
            for fi, fval in enumerate(steps):
                t_s = round(t_base + fi * step_dur, 2)
                if fi < len(steps) - 1:
                    labels_and_nums.append(
                        f'<text x="{cx}" y="{num_y}" text-anchor="middle" font-family="{FONT_MONO}" '
                        f'font-size="14" font-weight="700" fill="{TEXT_MUTED}" opacity="0">{fval:,}'
                        f'<set attributeName="opacity" to="1" begin="{t_s}s" dur="{step_dur}s"/>'
                        f"</text>"
                    )
                else:
                    labels_and_nums.append(
                        f'<text class="reveal-static" x="{cx}" y="{num_y}" text-anchor="middle" font-family="{FONT_MONO}" '
                        f'font-size="14" font-weight="700" fill="{TEXT_WHITE}" opacity="0">{fval:,}'
                        f'<set attributeName="opacity" to="1" begin="{t_s}s" fill="freeze"/>'
                        f"</text>"
                    )

        labels_and_nums.append(
            f'<text class="sbp-txt reveal-static" x="{cx}" y="248" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="11.5" fill="{TEXT_MUTED}">{esc(label)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="GitHub stats bar chart for commits, PRs, issues, stars, and repos">
  <style>
    {h_css}
    {boot_css}
    {sh_css}
    {txt_css}
    {chr(10).join("    " + s for s in eq_css_lines)}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("stbar", W, H)}
  {h_svg}
  {chrome_markup}
  <g class="oled-halo">{"".join(seg_halos)}</g>
  <g>{"".join(seg_cores)}</g>
  {"".join(eq_wrapped_groups)}
  {"".join(labels_and_nums)}
</svg>"""


# ============================================================================
# SVG 2: LANGUAGES 10x10 PIXEL WAFFLE GRID (452x268) — OLED RANDOM BOOT
# ============================================================================
def build_languages_svg(data: dict) -> str:
    W, H = 452, 268
    rng = random.Random(313)
    h_css, h_svg = glitch_header_group("lang", "languages", "", x=16, y=28, dur=8.1, delay=6.9, line_width=420)

    total_bytes = sum(data["lang_totals"].values()) or 1
    top = sorted(data["lang_totals"].items(), key=lambda kv: kv[1], reverse=True)[:5]

    raw_shares = [(name, (b / total_bytes) * 100.0) for name, b in top]
    floors = [(name, int(math.floor(pct)), pct - math.floor(pct), pct) for name, pct in raw_shares]
    used = sum(f[1] for f in floors)
    rem = max(0, 100 - used)
    order_rem = sorted(range(len(floors)), key=lambda i: floors[i][2], reverse=True)
    counts = [f[1] for f in floors]
    for k in range(min(rem, len(counts))):
        counts[order_rem[k]] += 1
    for i, c in enumerate(counts):
        if c == 0 and raw_shares[i][1] > 0:
            max_i = counts.index(max(counts))
            counts[max_i] -= 1
            counts[i] += 1

    cell_cidxs: list[int] = []
    for idx, c in enumerate(counts):
        cell_cidxs.extend([idx % len(LANG_PALETTE)] * c)
    while len(cell_cidxs) < 100:
        cell_cidxs.append(4)

    num_buckets = 56
    boot_css = pixel_boot_css(
        "lgp", LANG_PALETTE, num_buckets=num_buckets, t_start=0.45, t_span=5.55, cell_dur=0.82, halo_peak=0.38
    )
    sh_css = shimmer_groups_css("lgp", post_boot_t=7.2, n_groups=6)
    cl_css = cluster_glitch_css("lgp", step_x=18, post_boot_t=8.8, n_clusters=1)
    txt_css = fade_reveal_css("lgp", delay=2.55, dur=1.05, cls="txt")

    cells: list[tuple[int, int, int, int, int]] = []
    # Outer pixel frame + legend dividers
    for px, py, role in pixel_border_coords(6, 6, W - 12, H - 12, cell=3, step=14):
        cells.append((px, py, 3, 3, 2 if role == 2 else (0 if role == 1 else 1)))

    # 10x10 waffle cells on left (x=22..199, y=62..239)
    gx0, gy0 = 22, 62
    cs = 15
    cg = 3
    cstep = cs + cg
    waffle_start_idx = len(cells)
    for idx in range(100):
        row = idx // 10
        col = idx % 10
        x = gx0 + col * cstep
        y = gy0 + row * cstep
        cells.append((x, y, cs, cs, cell_cidxs[idx]))

    # Legend swatches & subtle pixel separator dots (also boot via OLED system)
    legend_svg: list[str] = []
    for idx, (name, pct) in enumerate(raw_shares):
        ly = 82 + idx * 34
        cidx = idx % len(LANG_PALETTE)
        cells.append((222, ly - 11, 12, 12, cidx))
        cells.extend(pixel_divider_coords(222, 430, ly + 11, w=4, h=2, step=12, gold_every=0))
        legend_svg.append(f"""
  <g class="lgp-txt reveal-static" transform="translate(222, {ly})">
    <text x="20" y="0" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TEXT_WHITE}">{esc(name)}</text>
    <text x="208" y="0" text-anchor="end" font-family="{FONT_MONO}" font-size="12.5" fill="{GOLD if idx == 0 else TEXT_SOFT}">{pct:.1f}%</text>
  </g>""")

    cl_map = {waffle_start_idx + i: 0 for i in (44, 45, 54, 55) if waffle_start_idx + i < len(cells)}
    px_markup = render_oled_cells(
        cells,
        LANG_PALETTE,
        prefix="lgp",
        rng=rng,
        num_buckets=num_buckets,
        halo_pad=2,
        gold_indices={2},
        shimmer_ratio=0.06,
        n_shimmer=6,
        cluster_indices=cl_map,
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Language distribution 10x10 pixel block grid">
  <style>
    {h_css}
    {boot_css}
    {sh_css}
    {cl_css}
    {txt_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("lang", W, H)}
  {h_svg}
  {px_markup}
  {"".join(legend_svg)}
</svg>"""


# ============================================================================
# SVG 3: STREAK & CONTRIBUTION WALL (920x236) — ZERO SCANNER, PURE OLED #000000
# ============================================================================
def build_streak_svg(data: dict) -> str:
    W, H = 920, 236
    rng = random.Random(419)
    h_css, h_svg = glitch_header_group("strk", "streak", 'git log --since="1 year ago"', x=16, y=28, dur=7.8, delay=6.7)
    streaks = compute_streaks(data["days"])
    weeks = data["weeks"][-53:]

    start_x = 50
    start_y = 74
    cell = 11
    gap = 2
    step = cell + gap

    # Palette covers active heatmap levels (1..4) plus crimson & gold frame/divider tokens
    # Wait: HEATMAP_RAMP[1..4] + RED_1, GOLD => 6 clean colors; level 0 days remain unlit (#000000 opacity:0)
    wall_pal = [
        RED_1,            # 0: subtle frame/divider pips
        HEATMAP_RAMP[1],  # 1: level 1 (#5e0016)
        HEATMAP_RAMP[2],  # 2: level 2 (#9e0025)
        HEATMAP_RAMP[3],  # 3: level 3 (#dc0a2d)
        HEATMAP_RAMP[4],  # 4: level 4 (#ff1f3d)
        GOLD,             # 5: royal gold accent / legend peak
    ]
    num_buckets = 60
    boot_css = pixel_boot_css(
        "wkp", wall_pal, num_buckets=num_buckets, t_start=0.45, t_span=5.75, cell_dur=0.84, halo_peak=0.40
    )
    sh_css = shimmer_groups_css("wkp", post_boot_t=7.3, n_groups=6)
    cl_css = cluster_glitch_css("wkp", step_x=step, post_boot_t=8.9, n_clusters=2)
    txt_css = fade_reveal_css("wkp", delay=2.6, dur=1.1, cls="txt")

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    last_m = -1
    last_col = -10
    month_svg: list[str] = []
    cells: list[tuple[int, int, int, int, int]] = []

    # Outer frame perimeter pixels + vertical separator before streak metrics
    for px, py, role in pixel_border_coords(6, 6, W - 12, H - 12, cell=4, step=14):
        cidx = 5 if role == 2 else (4 if role == 1 else 0)
        cells.append((px, py, 4, 4, cidx))
    for vy in range(56, 214, 10):
        cells.append((746, vy, 2, 4, 5 if vy % 30 == 6 else 0))

    active_indices: list[int] = []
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
            lvl = max(0, min(4, int(d["level"])))
            if lvl == 0:
                continue  # Empty OLED cells remain completely invisible (opacity: 0 on pure #000000)
            dow = (datetime.strptime(d["date"], "%Y-%m-%d").weekday() + 1) % 7
            cx = start_x + col * step
            cy = start_y + dow * step
            idx_in_list = len(cells)
            cells.append((cx, cy, cell, cell, lvl))
            if lvl >= 2:
                active_indices.append(idx_in_list)
            if lvl == 4:
                # Tiny royal gold center glint on peak fourth-quartile days
                cells.append((cx + 3, cy + 3, 5, 5, 5))

    # Legend swatches (4 lit intensities + unlit hollow 0 swatch) booting alongside the OLED cells
    for i in range(1, 5):
        cells.append((600 + (i - 1) * 16, 198, 11, 11, i))

    # Pick 2 tiny active clusters (4-5 cells each) for brief 1-cell glitch every ~9s
    cl_map: dict[int, int] = {}
    if len(active_indices) >= 12:
        mid_a = active_indices[len(active_indices) // 3]
        mid_b = active_indices[(2 * len(active_indices)) // 3]
        ax, ay = cells[mid_a][0], cells[mid_a][1]
        bx, by = cells[mid_b][0], cells[mid_b][1]
        c0 = [i for i in active_indices if abs(cells[i][0] - ax) <= step and abs(cells[i][1] - ay) <= step]
        c1 = [i for i in active_indices if abs(cells[i][0] - bx) <= step and abs(cells[i][1] - by) <= step and i not in c0]
        for i in c0[:4]:
            cl_map[i] = 0
        for i in c1[:4]:
            cl_map[i] = 1

    px_markup = render_oled_cells(
        cells,
        wall_pal,
        prefix="wkp",
        rng=rng,
        num_buckets=num_buckets,
        halo_pad=3,
        gold_indices={5},
        shimmer_ratio=0.06,
        n_shimmer=6,
        cluster_indices=cl_map,
    )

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

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="OLED contribution heatmap wall: {data['total_contributions']} contributions, {cur_s} day current streak, {streaks['longest']} day longest streak">
  <style>
    {h_css}
    {boot_css}
    {sh_css}
    {cl_css}
    {txt_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("strk", W, H)}
  {h_svg}

  {px_markup}

  <!-- Labels and live metrics (fade in cleanly after early sparse OLED pixels ignite) -->
  <g class="wkp-txt reveal-static">
    <g font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_MUTED}">
      <text x="18" y="{start_y + 1 * step + 9}">Mon</text>
      <text x="18" y="{start_y + 3 * step + 9}">Wed</text>
      <text x="18" y="{start_y + 5 * step + 9}">Fri</text>
    </g>

    {"".join(month_svg)}

    <text x="50" y="208" font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_MUTED}">MODE: OLED MATRIX // LIVE GRAPHQL</text>
    <text x="550" y="208" font-family="{FONT_MONO}" font-size="10.5" fill="{TEXT_MUTED}">less</text>
    <rect x="584" y="198" width="11" height="11" fill="{BG_BLACK}" stroke="{BORDER_MID}" stroke-width="1"/>
    <text x="668" y="208" font-family="{FONT_MONO}" font-size="10.5" fill="{GOLD}">more</text>

    <g transform="translate(762, 68)" font-family="{FONT_MONO}">
      <text x="0" y="0" font-size="22" font-weight="700" fill="{RED_5}">{data['total_contributions']:,}</text>
      <text x="0" y="16" font-size="10.5" fill="{TEXT_MUTED}">contributions this year</text>

      <text x="0" y="50" font-size="18" font-weight="700" fill="{GOLD if cur_s == 0 else TEXT_WHITE}">{cur_s} {'day' if cur_s == 1 else 'days'}</text>
      <text x="0" y="66" font-size="10.5" fill="{TEXT_MUTED}">current streak</text>
      <text x="0" y="80" font-size="9.5" fill="{GOLD_DIM}">{esc(cur_span)}</text>

      <text x="0" y="112" font-size="18" font-weight="700" fill="{TEXT_WHITE}">{streaks['longest']} {'day' if streaks['longest'] == 1 else 'days'}</text>
      <text x="0" y="128" font-size="10.5" fill="{TEXT_MUTED}">longest streak</text>
      <text x="0" y="142" font-size="9.5" fill="{RED_4}">{esc(long_span)}</text>
    </g>
  </g>
</svg>"""


# ============================================================================
# SVG 4..N: TERMINAL PINNED REPO CARDS (452x164) — PURE OLED #000000
# ============================================================================
def build_project_card_svg(repo: dict, idx: int) -> str:
    W, H = 452, 164
    rng = random.Random(700 + idx)
    p = f"prj{idx}"
    name = repo["name"]
    display_name = name if len(name) <= 28 else name[:26] + ".."
    desc = repo["description"] or f"Public repository under @{USERNAME}."
    lines = wrap_lines(desc, max_chars=48, max_lines=2)
    lang = repo.get("language") or "Docs"
    stars = int(repo.get("stars", 0))
    forks = int(repo.get("forks", 0))

    lang_dot = GOLD if lang in ("Python", "JavaScript") else RED_5 if lang in ("TypeScript", "HTML") else TEXT_SOFT
    pal = [RED_1, RED_3, RED_5, GOLD, TEXT_SOFT]
    num_buckets = 48
    boot_css = pixel_boot_css(
        f"{p}p", pal, num_buckets=num_buckets, t_start=0.45, t_span=5.15, cell_dur=0.78, halo_peak=0.36
    )
    sh_css = shimmer_groups_css(f"{p}p", post_boot_t=6.7, n_groups=4)
    txt_css = fade_reveal_css(f"{p}p", delay=2.45 + (idx - 1) * 0.12, dur=1.0, cls="txt")

    cells: list[tuple[int, int, int, int, int]] = []
    for px, py, role in pixel_border_coords(4, 4, W - 8, H - 8, cell=3, step=12):
        cells.append((px, py, 3, 3, 3 if role == 2 else (2 if role == 1 else 0)))
    # Top accent pixels
    for bi in range(6):
        cells.append((18 + bi * 8, 12, 5, 2, 3 if bi == 0 else (2 if bi < 4 else 1)))
    # Divider above bottom bar
    cells.extend(pixel_divider_coords(18, W - 18, 116, w=4, h=2, step=11, gold_every=0))
    # Language dot pixel square (9x9)
    lang_cidx = 3 if lang_dot == GOLD else (2 if lang_dot == RED_5 else 4)
    cells.append((18, 131, 9, 9, lang_cidx))

    px_markup = render_oled_cells(
        cells, pal, prefix=f"{p}p", rng=rng, num_buckets=num_buckets, halo_pad=2, gold_indices={3}, shimmer_ratio=0.06, n_shimmer=4
    )

    glitch_delay = round(6.2 + (idx - 1) * 0.55, 2)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Pinned repository {esc(name)}: {esc(desc)}">
  <style>
    {boot_css}
    {sh_css}
    {txt_css}
    .{p}-g {{
      opacity: 0;
      animation: {p}-gb 8.6s steps(1, end) {glitch_delay}s infinite;
    }}
    @keyframes {p}-gb {{
      0%, 94%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      95.5% {{ opacity: 0.80; transform: translate(4px, 0); }}
      97.5% {{ opacity: 0.60; transform: translate(-3px, 1px); }}
    }}
    {reduced_motion_css()}
  </style>
  {crt_backdrop(p, W, H)}
  {px_markup}

  <g class="{p}p-txt reveal-static">
    <g transform="translate(18, 22)">
      <rect x="0" y="1" width="10" height="12" fill="none" stroke="{GOLD}" stroke-width="1.4"/>
      <rect x="3" y="4" width="4" height="2" fill="{RED_5}"/>
      <rect x="3" y="8" width="4" height="2" fill="{RED_5}"/>
      <text x="18" y="12" font-family="{FONT_MONO}" font-size="14.5" font-weight="700" fill="{RED_5}">{esc(display_name)}</text>
      <text class="glitch-ghost {p}-g" x="18" y="12" font-family="{FONT_MONO}" font-size="14.5" font-weight="700" fill="{GOLD}">{esc(display_name)}</text>
    </g>

    <rect x="372" y="20" width="62" height="18" fill="{BG_BLACK}" stroke="{BORDER_MID}" stroke-width="1"/>
    <text x="403" y="33" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{TEXT_MUTED}">public</text>

    <text x="18" y="68" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_WHITE}">{esc(lines[0] if len(lines) > 0 else "")}</text>
    <text x="18" y="88" font-family="{FONT_MONO}" font-size="12" fill="{TEXT_SOFT}">{esc(lines[1] if len(lines) > 1 else "")}</text>

    <g transform="translate(18, 140)" font-family="{FONT_MONO}" font-size="12">
      <text x="16" y="0" font-weight="700" fill="{TEXT_WHITE}">{esc(lang)}</text>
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

    for i in range(len(data["featured"]) + 1, 7):
        stale = ASSETS / f"project-{i}.svg"
        if stale.exists():
            stale.unlink()

    sync_readme_projects(data["featured"])
    print(f"Generated OLED stats, languages, streak, and {len(data['featured'])} pinned project SVGs.")


if __name__ == "__main__":
    main()
