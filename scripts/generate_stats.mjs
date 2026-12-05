#!/usr/bin/env node
/**
 * Engineering Command Center & Featured Repositories SVG Generator
 *
 * Primary source: GitHub GraphQL API using GH_STATS_TOKEN (or GITHUB_TOKEN).
 * Supports --snapshot <path> for deterministic offline builds from captured public telemetry,
 * and automatic public REST + contributions fallback when run locally without a token.
 *
 * Outputs (dark + light):
 *   - assets/stats-overview-{dark,light}.svg
 *   - assets/stats-heatmap-{dark,light}.svg
 *   - assets/repo-card-{1..6}-{dark,light}.svg
 * Updates <!-- FEATURED_REPOS:START --> ... <!-- FEATURED_REPOS:END --> in README.md when present.
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  THEMES,
  FONT_DISPLAY,
  FONT_MONO,
  escXml,
  wrapText,
  renderDeckFrame,
  renderPanelHeader,
  renderStatusPill,
} from "./lib/svg-theme.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT_DIR = path.resolve(__dirname, "..");
const ASSETS_DIR = path.join(ROOT_DIR, "assets");
const README_PATH = path.join(ROOT_DIR, "README.md");

const USERNAME = process.env.GITHUB_USERNAME || "debajit-ai";
const TOKEN = process.env.GH_STATS_TOKEN || process.env.GITHUB_TOKEN || "";

const LEVEL_MAP = {
  NONE: 0,
  FIRST_QUARTILE: 1,
  SECOND_QUARTILE: 2,
  THIRD_QUARTILE: 3,
  FOURTH_QUARTILE: 4,
};

function parseCliArgs(argv) {
  const args = { snapshot: null };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--snapshot" && argv[i + 1]) {
      args.snapshot = argv[++i];
    }
  }
  return args;
}

function formatShortDate(isoDate) {
  if (!isoDate) return "";
  const [y, m, d] = isoDate.split("-").map(Number);
  const months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];
  return `${months[(m || 1) - 1]} ${String(d || 1).padStart(2, "0")}, ${y}`;
}

function formatBytes(bytes) {
  if (bytes >= 1_000_000) return `${(bytes / 1_000_000).toFixed(2)} MB`;
  if (bytes >= 1_000) return `${(bytes / 1_000).toFixed(1)} KB`;
  return `${bytes} B`;
}

function computeStreaks(days) {
  const sorted = [...days].sort((a, b) => a.date.localeCompare(b.date));
  let longest = 0;
  let longestStart = "";
  let longestEnd = "";
  let run = 0;
  let runStart = "";

  let activeDays = 0;
  let peak = { date: "", count: 0 };

  for (const d of sorted) {
    if (d.count > 0) {
      activeDays++;
      if (d.count > peak.count) peak = { date: d.date, count: d.count };
      if (run === 0) runStart = d.date;
      run++;
      if (run > longest) {
        longest = run;
        longestStart = runStart;
        longestEnd = d.date;
      }
    } else {
      run = 0;
    }
  }

  let current = 0;
  let currentStart = "";
  if (sorted.length > 0) {
    let idx = sorted.length - 1;
    // Allow today to still be 0 if yesterday had an active streak
    if (sorted[idx].count === 0 && idx - 1 >= 0 && sorted[idx - 1].count > 0) {
      idx--;
    }
    while (idx >= 0 && sorted[idx].count > 0) {
      current++;
      currentStart = sorted[idx].date;
      idx--;
    }
  }

  return {
    longest,
    longestStart,
    longestEnd,
    current,
    currentStart,
    activeDays,
    peak,
  };
}

// ============================================================================
// DATA SOURCES: GRAPHQL / SNAPSHOT / PUBLIC FALLBACK
// ============================================================================
async function fetchFromGraphQL(login, token) {
  const query = `
    query($login: String!) {
      user(login: $login) {
        login
        name
        followers { totalCount }
        pullRequests { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, orderBy: {field: STARGAZERS, direction: DESC}) {
          totalCount
          nodes {
            name
            nameWithOwner
            description
            url
            homepageUrl
            isFork
            isPrivate
            isArchived
            stargazerCount
            forkCount
            pushedAt
            primaryLanguage { name }
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        pinnedItems(first: 6, types: REPOSITORY) {
          nodes {
            ... on Repository {
              name
              nameWithOwner
              description
              url
              homepageUrl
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
          totalRepositoryContributions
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
  `;

  const res = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      "User-Agent": "debajit-ai-command-center",
    },
    body: JSON.stringify({ query, variables: { login } }),
  });

  if (!res.ok) {
    throw new Error(`GraphQL HTTP ${res.status}: ${await res.text()}`);
  }
  const json = await res.json();
  if (json.errors?.length) {
    throw new Error(`GraphQL error: ${JSON.stringify(json.errors)}`);
  }
  const user = json.data?.user;
  if (!user) throw new Error(`User '${login}' not found in GraphQL response`);

  const weeks = user.contributionsCollection.contributionCalendar.weeks.map((w) =>
    w.contributionDays.map((d) => ({
      date: d.date,
      count: d.contributionCount,
      level: LEVEL_MAP[d.contributionLevel] ?? 0,
    }))
  );
  const days = weeks.flat();

  const repos = user.repositories.nodes.filter(Boolean);
  const publicRepos = repos.filter((r) => !r.isPrivate);
  const ownPublicRepos = publicRepos.filter((r) => !r.isFork);

  const langTotals = {};
  for (const r of ownPublicRepos) {
    for (const edge of r.languages?.edges ?? []) {
      const name = edge.node?.name;
      if (name) langTotals[name] = (langTotals[name] || 0) + edge.size;
    }
  }

  const totalStars = publicRepos.reduce((sum, r) => sum + (r.stargazerCount || 0), 0);
  const pinned = (user.pinnedItems?.nodes ?? []).filter((r) => r && !r.isPrivate);
  const featured = buildFeaturedList(pinned, ownPublicRepos, login);

  const cc = user.contributionsCollection;
  const commits1Y = (cc.totalCommitContributions || 0) + (cc.restrictedContributionsCount || 0);

  return {
    sourceMode: "GRAPHQL LIVE",
    updatedDate: new Date().toISOString().slice(0, 10),
    login: user.login,
    publicReposCount: publicRepos.length,
    followers: user.followers?.totalCount ?? 0,
    totalContributions1Y: cc.contributionCalendar.totalContributions,
    commitsCount: commits1Y,
    commitsLabel: "COMMITS (1Y)",
    prsCount: user.pullRequests?.totalCount ?? cc.totalPullRequestContributions ?? 0,
    prsLabel: "PULL REQUESTS",
    totalStars,
    weeks,
    days,
    langTotals,
    featured,
  };
}

function groupDaysIntoWeeks(days) {
  const sorted = [...days].sort((a, b) => a.date.localeCompare(b.date));
  const weeks = [];
  let currentWeek = [];
  for (const d of sorted) {
    const dow = new Date(`${d.date}T00:00:00Z`).getUTCDay();
    if (dow === 0 && currentWeek.length > 0) {
      weeks.push(currentWeek);
      currentWeek = [];
    }
    currentWeek.push(d);
  }
  if (currentWeek.length > 0) weeks.push(currentWeek);
  return weeks;
}

function buildFeaturedList(pinned, ownPublicRepos, login) {
  const chosen = [];
  const seen = new Set();

  for (const r of pinned) {
    if (!r || seen.has(r.name)) continue;
    seen.add(r.name);
    chosen.push({
      name: r.name,
      description: r.description,
      url: r.url || `https://github.com/${login}/${r.name}`,
      language: r.primaryLanguage?.name || r.language || null,
      stars: r.stargazerCount ?? r.stars ?? 0,
      forks: r.forkCount ?? r.forks ?? 0,
      pinned: true,
    });
  }

  const fallbackPool = [...ownPublicRepos].sort(
    (a, b) =>
      (b.stargazerCount ?? b.stars ?? 0) - (a.stargazerCount ?? a.stars ?? 0) ||
      String(b.pushedAt || b.pushed_at || "").localeCompare(String(a.pushedAt || a.pushed_at || ""))
  );

  for (const r of fallbackPool) {
    if (chosen.length >= 6) break;
    if (seen.has(r.name) || r.name === login) continue;
    seen.add(r.name);
    chosen.push({
      name: r.name,
      description: r.description,
      url: r.url || `https://github.com/${login}/${r.name}`,
      language: r.primaryLanguage?.name || r.language || null,
      stars: r.stargazerCount ?? r.stars ?? 0,
      forks: r.forkCount ?? r.forks ?? 0,
      pinned: false,
    });
  }
  return chosen.slice(0, 6);
}

function loadFromSnapshot(snapshotPath) {
  const s = JSON.parse(fs.readFileSync(snapshotPath, "utf8"));
  const ownRepos = s.repos.filter((r) => !r.fork);
  const langTotals = {};
  for (const r of ownRepos) {
    for (const [k, v] of Object.entries(r.languages || {})) {
      langTotals[k] = (langTotals[k] || 0) + v;
    }
  }
  const byName = Object.fromEntries(s.repos.map((r) => [r.name, r]));
  const pinned = (s.pinned || []).map((name) => byName[name]).filter(Boolean);
  const featured = buildFeaturedList(pinned, ownRepos, s.user.login);
  const days = s.days.map((d) => ({ date: d.date, count: d.count, level: d.level }));
  const weeks = groupDaysIntoWeeks(days);

  return {
    sourceMode: "REAL TELEMETRY",
    updatedDate: (s.fetchedAt || new Date().toISOString()).slice(0, 10),
    login: s.user.login,
    publicReposCount: s.user.public_repos ?? s.repos.length,
    followers: s.user.followers ?? 0,
    totalContributions1Y: Number(String(s.contributionsHeader || "0").replace(/,/g, "")),
    commitsCount: s.publicCommits ?? null,
    commitsLabel: "PUBLIC COMMITS",
    prsCount: s.publicPrs ?? null,
    prsLabel: "PULL REQUESTS",
    totalStars: s.repos.reduce((sum, r) => sum + (r.stars || 0), 0),
    weeks,
    days,
    langTotals,
    featured,
  };
}

async function fetchPublicFallback(login) {
  const headers = { "User-Agent": "debajit-ai-command-center" };
  const [userRes, reposRes, prRes, commitsRes, contribRes, profileRes] = await Promise.all([
    fetch(`https://api.github.com/users/${login}`, { headers }),
    fetch(`https://api.github.com/users/${login}/repos?per_page=100`, { headers }),
    fetch(`https://api.github.com/search/issues?q=author:${login}+type:pr`, { headers }),
    fetch(`https://api.github.com/search/commits?q=author:${login}`, { headers }),
    fetch(`https://github.com/users/${login}/contributions`, { headers }),
    fetch(`https://github.com/${login}`, { headers }),
  ]);

  if (!userRes.ok || !reposRes.ok) {
    throw new Error(`Public GitHub REST failed: user=${userRes.status}, repos=${reposRes.status}`);
  }
  const user = await userRes.json();
  const repos = await reposRes.json();
  const prJson = prRes.ok ? await prRes.json() : {};
  const commitJson = commitsRes.ok ? await commitsRes.json() : {};
  const contribHtml = contribRes.ok ? await contribRes.text() : "";
  const profileHtml = profileRes.ok ? await profileRes.text() : "";

  const ownRepos = repos.filter((r) => !r.fork);
  const langTotals = {};
  for (const r of ownRepos) {
    const lr = await fetch(r.languages_url, { headers });
    if (lr.ok) {
      const langs = await lr.json();
      for (const [k, v] of Object.entries(langs)) {
        langTotals[k] = (langTotals[k] || 0) + v;
      }
    }
  }

  const tipMap = {};
  for (const m of contribHtml.matchAll(/<tool-tip[^>]*for="([^"]+)"[^>]*>([\s\S]*?)<\/tool-tip>/g)) {
    tipMap[m[1]] = m[2].trim();
  }
  const days = [];
  for (const m of contribHtml.matchAll(/<td[^>]*>/g)) {
    const tag = m[0];
    const dateM = tag.match(/data-date="(\d{4}-\d{2}-\d{2})"/);
    const levelM = tag.match(/data-level="(\d)"/);
    const idM = tag.match(/id="([^"]+)"/);
    if (dateM && levelM) {
      const tip = idM ? tipMap[idM[1]] || "" : "";
      const cm = tip.match(/^(\d+)\s+contribution/i);
      days.push({
        date: dateM[1],
        level: Number(levelM[1]),
        count: cm ? Number(cm[1]) : 0,
      });
    }
  }
  const totalMatch = contribHtml.match(/([0-9,]+)\s+contributions\s+in\s+the\s+last\s+year/i);
  const pinnedNames = [...profileHtml.matchAll(/class="repo"[^>]*>\s*([^<\s]+)\s*</g)].map((m) => m[1]);
  const byName = Object.fromEntries(
    repos.map((r) => [
      r.name,
      {
        name: r.name,
        description: r.description,
        url: r.html_url,
        language: r.language,
        stars: r.stargazers_count,
        forks: r.forks_count,
        pushedAt: r.pushed_at,
      },
    ])
  );

  return {
    sourceMode: "PUBLIC REST LIVE",
    updatedDate: new Date().toISOString().slice(0, 10),
    login: user.login,
    publicReposCount: user.public_repos ?? repos.length,
    followers: user.followers ?? 0,
    totalContributions1Y: totalMatch ? Number(totalMatch[1].replace(/,/g, "")) : days.reduce((s, d) => s + d.count, 0),
    commitsCount: typeof commitJson.total_count === "number" ? commitJson.total_count : null,
    commitsLabel: "PUBLIC COMMITS",
    prsCount: typeof prJson.total_count === "number" ? prJson.total_count : null,
    prsLabel: "PULL REQUESTS",
    totalStars: repos.reduce((s, r) => s + (r.stargazers_count || 0), 0),
    weeks: groupDaysIntoWeeks(days),
    days,
    langTotals,
    featured: buildFeaturedList(
      pinnedNames.map((n) => byName[n]).filter(Boolean),
      ownRepos.map((r) => byName[r.name]),
      user.login
    ),
  };
}

// ============================================================================
// SVG BUILDERS (ROYAL COMMAND DECK)
// ============================================================================
function buildStatsOverviewSvg(theme, data) {
  const t = theme;
  const id = `stats-${t.mode}`;
  const streak = computeStreaks(data.days);

  // Prepare Top 5 Languages in strict royal palette
  const totalLangBytes = Object.values(data.langTotals).reduce((a, b) => a + b, 0) || 1;
  const sortedLangs = Object.entries(data.langTotals)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5)
    .map(([name, bytes]) => ({
      name,
      bytes,
      pct: (bytes / totalLangBytes) * 100,
    }));

  const langPalette =
    t.mode === "dark"
      ? [t.goldBright, t.violet, t.gold, t.violetBright, t.textMuted]
      : [t.gold, t.violet, t.goldBright, t.violetDeep, t.textMuted];

  // Stacked language bar (width = 368px)
  const barW = 368;
  let barCursor = 0;
  const barRects = sortedLangs
    .map((l, idx) => {
      const segW = idx === sortedLangs.length - 1 ? Math.max(2, barW - barCursor) : Math.max(4, Math.round((l.pct / 100) * barW));
      const rx = idx === 0 ? 4 : 0;
      const x = barCursor;
      barCursor += segW;
      return `<rect x="${x}" y="0" width="${segW}" height="12" rx="${rx}" fill="${langPalette[idx]}"/>`;
    })
    .join("");

  const langRows = sortedLangs
    .map((l, idx) => {
      const y = 94 + idx * 32;
      return `
      <g transform="translate(0, ${y})">
        <circle cx="8" cy="-4" r="5" fill="${langPalette[idx]}"/>
        <text x="22" y="0" font-family="${FONT_DISPLAY}" font-size="13.5" font-weight="700" fill="${t.textPrimary}">${escXml(l.name)}</text>
        <text x="275" y="0" text-anchor="end" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">${escXml(formatBytes(l.bytes))}</text>
        <text x="368" y="0" text-anchor="end" font-family="${FONT_MONO}" font-size="13" font-weight="700" fill="${idx === 0 ? t.gold : t.textPrimary}">${l.pct.toFixed(1)}%</text>
      </g>`;
    })
    .join("");

  // Current Streak intentional ring geometry (r = 25, circ = 157.08)
  const r = 25;
  const circ = 2 * Math.PI * r;
  const ratio = streak.longest > 0 ? Math.min(1, streak.current / streak.longest) : 0;
  const dashLen = ratio > 0 ? Math.max(8, ratio * circ) : 0;
  const streakActive = streak.current > 0;

  const streakRing = streakActive
    ? `<circle cx="176" cy="56" r="${r}" fill="none" stroke="${t.borderSubtle}" stroke-width="5"/>
       <circle cx="176" cy="56" r="${r}" fill="none" stroke="${t.goldBright}" stroke-width="5"
         stroke-dasharray="${dashLen.toFixed(1)} ${circ.toFixed(1)}" stroke-linecap="round"
         transform="rotate(-90 176 56)"/>
       <circle cx="176" cy="56" r="4" fill="${t.goldBright}"/>`
    : `<circle cx="176" cy="56" r="${r}" fill="none" stroke="${t.borderSubtle}" stroke-width="4" stroke-dasharray="4 4"/>
       <circle cx="176" cy="56" r="15" fill="none" stroke="${t.gold}" stroke-width="1" stroke-opacity="0.55"/>
       <circle cx="176" cy="56" r="4" fill="${t.gold}">
         <animate attributeName="opacity" values="0.35;1;0.35" dur="3s" repeatCount="indefinite"/>
       </circle>`;

  // 6 KPI Cards in Left Panel (3x2 grid, w=214, h=116, gap=14 -> 3*214 + 28 = 670px)
  const kpis = [
    {
      label: "CONTRIBUTIONS (1Y)",
      value: String(data.totalContributions1Y),
      sub: `${streak.activeDays} ACTIVE DAYS`,
      accent: t.goldBright,
      isStreakRing: false,
    },
    {
      label: "CURRENT STREAK",
      value: `${streak.current}d`,
      sub: streakActive ? `SINCE ${formatShortDate(streak.currentStart)}` : "STANDBY · NEXT PUSH",
      accent: streakActive ? t.goldBright : t.gold,
      isStreakRing: true,
    },
    {
      label: "LONGEST STREAK",
      value: `${streak.longest}d`,
      sub: streak.longestStart ? `${streak.longestStart.slice(5)} → ${streak.longestEnd.slice(5)}` : "RECORD SPAN",
      accent: t.violetBright,
      isStreakRing: false,
    },
    {
      label: "TOTAL STARS",
      value: String(data.totalStars),
      sub: `${data.publicReposCount} PUBLIC REPOS`,
      accent: t.gold,
      isStreakRing: false,
    },
    {
      label: data.commitsLabel,
      value: data.commitsCount === null ? "PAT REQ" : String(data.commitsCount),
      sub: data.commitsCount === null ? "SET GH_STATS_TOKEN" : "VERIFIED AUTHORED",
      accent: t.violetBright,
      isStreakRing: false,
    },
    {
      label: data.prsLabel,
      value: data.prsCount === null ? "PAT REQ" : String(data.prsCount),
      sub: `${data.followers} FOLLOWERS`,
      accent: t.gold,
      isStreakRing: false,
    },
  ];

  const kpiCardsXml = kpis
    .map((k, idx) => {
      const col = idx % 3;
      const row = Math.floor(idx / 3);
      const x = 48 + col * 228;
      const y = 120 + row * 128;
      return `
    <g transform="translate(${x}, ${y})">
      <rect width="214" height="114" rx="8" fill="${t.bgSurface}" stroke="${idx === 1 ? t.gold : t.borderSubtle}" stroke-width="1.2"/>
      <rect x="0" y="0" width="214" height="3" rx="1.5" fill="${k.accent}"/>
      <text x="16" y="26" font-family="${FONT_MONO}" font-size="12" font-weight="700" fill="${t.textMuted}">${escXml(k.label)}</text>
      <text x="16" y="68" font-family="${FONT_DISPLAY}" font-size="32" font-weight="900" fill="${idx === 0 || idx === 3 ? t.goldBright : t.textPrimary}">${escXml(k.value)}</text>
      <text x="16" y="96" font-family="${FONT_MONO}" font-size="12" fill="${idx === 1 && !streakActive ? t.gold : t.textSecondary}">${escXml(k.sub)}</text>
      ${k.isStreakRing ? streakRing : ""}
    </g>`;
    })
    .join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 398" width="100%" role="img" aria-label="Engineering Command Center — Live GitHub Metrics and Top Languages">
  ${renderDeckFrame(t, 1200, 398, id)}
  ${renderPanelHeader(t, "ENGINEERING COMMAND CENTER // LIVE TELEMETRY", `@${data.login.toUpperCase()} · ${data.publicReposCount} REPOS · ${data.followers} FOLLOWERS · SYNCED ${data.updatedDate}`, data.sourceMode, 1200)}

  ${kpiCardsXml}

  <!-- Right Panel: Top Languages -->
  <g transform="translate(744, 120)">
    <rect width="408" height="242" rx="8" fill="${t.bgSurface}" stroke="${t.borderStrong}" stroke-width="1.2"/>
    <text x="20" y="28" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.4" fill="${t.gold}">TOP LANGUAGES // OWNED REPOS</text>
    <text x="388" y="28" text-anchor="end" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">NON-FORK</text>

    <g transform="translate(20, 44)">
      <clipPath id="${id}-bar-clip">
        <rect width="${barW}" height="12" rx="4"/>
      </clipPath>
      <g clip-path="url(#${id}-bar-clip)">
        ${barRects}
      </g>
      ${langRows}
    </g>
  </g>
</svg>`;
}

function buildHeatmapSvg(theme, data) {
  const t = theme;
  const id = `heatmap-${t.mode}`;
  const streak = computeStreaks(data.days);

  const weeks = data.weeks.slice(-53);
  const startX = 92;
  const startY = 148;
  const cell = 15;
  const step = 20;

  // Month headers (skip partial first week if next month starts within 2 columns)
  const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  let lastMonth = -1;
  let lastLabelCol = -10;
  const monthLabels = [];
  const cellsXml = [];
  const snakePts = [];

  weeks.forEach((week, colIdx) => {
    if (!week.length) return;
    const firstDate = week[0].date;
    const m = Number(firstDate.slice(5, 7)) - 1;
    const nextWeek = weeks[colIdx + 1];
    const nextMonth = nextWeek?.length ? Number(nextWeek[0].date.slice(5, 7)) - 1 : m;
    const skipPartialStart = colIdx === 0 && nextMonth !== m;
    if (!skipPartialStart && m !== lastMonth && colIdx < weeks.length - 1 && colIdx - lastLabelCol >= 3) {
      monthLabels.push(
        `<text x="${startX + colIdx * step}" y="${startY - 12}" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">${monthNames[m]}</text>`
      );
      lastLabelCol = colIdx;
    }
    lastMonth = m;

    let bestCell = null;
    for (const day of week) {
      const dow = new Date(`${day.date}T00:00:00Z`).getUTCDay();
      const x = startX + colIdx * step;
      const y = startY + dow * step;
      const fill = t.heatmap[day.level] ?? t.heatmap[0];
      const stroke = day.level >= 3 ? ` stroke="${t.gold}" stroke-width="0.6" stroke-opacity="0.5"` : "";
      cellsXml.push(`<rect x="${x}" y="${y}" width="${cell}" height="${cell}" rx="3" fill="${fill}"${stroke}/>`);

      if (!bestCell || day.count > bestCell.count) {
        bestCell = { x: x + cell / 2, y: y + cell / 2, count: day.count };
      }
    }

    if (bestCell) {
      if (bestCell.count === 0) {
        snakePts.push({ x: startX + colIdx * step + cell / 2, y: startY + 3 * step + cell / 2 });
      } else {
        snakePts.push({ x: bestCell.x, y: bestCell.y });
      }
    }
  });

  // Build smooth polyline path for the Royal Contribution Snake
  const snakePathD =
    snakePts.length > 1
      ? `M ${snakePts[0].x} ${snakePts[0].y} ` +
        snakePts
          .slice(1)
          .map((p) => `L ${p.x} ${p.y}`)
          .join(" ")
      : `M ${startX} ${startY + 60} L ${startX + 1000} ${startY + 60}`;

  const snakeTailDots = t.snakeTail
    .map((color, idx) => {
      const radius = 5.2 - idx * 0.85;
      const delay = (idx + 1) * 0.14;
      const opacity = (0.88 - idx * 0.16).toFixed(2);
      return `
    <circle r="${radius}" fill="${color}" opacity="${opacity}">
      <animateMotion dur="20s" begin="${delay}s" repeatCount="indefinite" path="${snakePathD}"/>
    </circle>`;
    })
    .join("");

  const legendSwatches = t.heatmap
    .map((c, idx) => `<rect x="${972 + idx * 20}" y="302" width="14" height="14" rx="3" fill="${c}"/>`)
    .join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 342" width="100%" role="img" aria-label="Contribution Activity Heatmap and Royal Snake Trajectory">
  ${renderDeckFrame(t, 1200, 342, id)}
  ${renderPanelHeader(t, "CONTRIBUTION MATRIX // 53-WEEK ACTIVITY", `${data.totalContributions1Y} CONTRIBUTIONS · ${streak.activeDays} ACTIVE DAYS · PEAK ${streak.peak.count} (${streak.peak.date || "N/A"})`, "VIOLET → GOLD", 1200)}

  <!-- Weekday Labels -->
  <g font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">
    <text x="48" y="${startY + 1 * step + 12}">Mon</text>
    <text x="48" y="${startY + 3 * step + 12}">Wed</text>
    <text x="48" y="${startY + 5 * step + 12}">Fri</text>
  </g>

  <!-- Month Labels -->
  ${monthLabels.join("\n  ")}

  <!-- Contribution Cells -->
  <g>
    ${cellsXml.join("")}
  </g>

  <!-- Subtle Orbital Snake Trail and Animated Royal Snake -->
  <path d="${snakePathD}" fill="none" stroke="${t.gold}" stroke-width="1" stroke-opacity="0.16"/>
  ${snakeTailDots}
  <circle r="6.5" fill="${t.snakeHead}" filter="url(#${id}-softglow)">
    <animateMotion dur="20s" repeatCount="indefinite" path="${snakePathD}"/>
  </circle>

  <!-- Bottom Legend -->
  <text x="48" y="314" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">ANIMATED TRAJECTORY: WEEKLY PEAK CONTRIBUTION PATH</text>
  <text x="932" y="314" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">LESS</text>
  ${legendSwatches}
  <text x="1080" y="314" font-family="${FONT_MONO}" font-size="12" fill="${t.gold}">MORE</text>
</svg>`;
}

function buildRepoCardSvg(theme, repo, index) {
  const t = theme;
  const id = `repo-${index}-${t.mode}`;
  const isFlagship = index === 1 || repo.stars >= 3;
  const accent = isFlagship ? t.gold : t.violet;
  const pillLabel = repo.pinned ? (isFlagship ? "PINNED · KEY" : "PINNED") : "FEATURED";
  const pillTone = isFlagship ? "gold" : "violet";

  const descText =
    repo.description && repo.description.trim().length > 0
      ? repo.description.trim()
      : "Public engineering repository under @debajit-ai.";
  const descLines = wrapText(descText, 54, 2);

  const langName = repo.language || "Docs / Spec";
  const langDot = repo.language ? (repo.language === "Python" ? t.violetBright : t.goldBright) : t.textMuted;

  const titleSize = repo.name.length > 26 ? 15.5 : repo.name.length > 20 ? 17 : 19;
  const displayRepoName = repo.name.length > 36 ? `${repo.name.slice(0, 35)}…` : repo.name;

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 584 224" width="100%" role="img" aria-label="${escXml(repo.name)} — ${escXml(descText)}">
  ${renderDeckFrame(t, 584, 224, id, { pad: 10, radius: 9, bracketLen: 16, gridStep: 28 })}

  <!-- Top Accent Stripe -->
  <rect x="14" y="14" width="556" height="3" rx="1.5" fill="${accent}"/>

  <!-- Repo Icon + Name + Pill -->
  <g transform="translate(26, 36)">
    <path d="M4 2.5A2.5 2.5 0 0 1 6.5 0h10A1.5 1.5 0 0 1 18 1.5v16.25a.75.75 0 0 1-.75.75H6.5A2.5 2.5 0 0 0 4 21V2.5Zm2.5-1a1 1 0 0 0-1 1v14.8c.32-.19.65-.3 1-.3h10V1.5h-10ZM4 18.5v2A2.5 2.5 0 0 0 6.5 23h10.75a.75.75 0 0 0 0-1.5H6.5a1 1 0 0 1-1-1 1 1 0 0 1 1-1h11.25a.75.75 0 0 0 .75-.75V1.5" fill="none" stroke="${t.gold}" stroke-width="1.4"/>
    <text x="26" y="16" font-family="${FONT_DISPLAY}" font-size="${titleSize}" font-weight="800" fill="${t.textPrimary}">${escXml(displayRepoName)}</text>
  </g>
  ${renderStatusPill(t, 584 - 134, 30, pillLabel, pillTone, 110)}

  <!-- Wrapped Description -->
  <text x="26" y="88" font-family="${FONT_DISPLAY}" font-size="14.5" fill="${t.textSecondary}">${escXml(descLines[0] || "")}</text>
  <text x="26" y="112" font-family="${FONT_DISPLAY}" font-size="14.5" fill="${t.textSecondary}">${escXml(descLines[1] || "")}</text>

  <!-- Bottom Divider and Telemetry -->
  <line x1="26" y1="154" x2="558" y2="154" stroke="${t.borderSubtle}" stroke-width="1"/>
  <g transform="translate(26, 185)" font-family="${FONT_MONO}" font-size="13">
    <circle cx="6" cy="-4" r="5" fill="${langDot}"/>
    <text x="18" y="0" font-weight="700" fill="${t.textPrimary}">${escXml(langName)}</text>

    <!-- Star Icon and Count -->
    <polygon points="184,-11 186.5,-6 192,-5.2 188,-1.3 189,4.2 184,1.6 179,4.2 180,-1.3 176,-5.2 181.5,-6" fill="${t.goldBright}"/>
    <text x="198" y="0" font-weight="700" fill="${t.textPrimary}">${repo.stars}</text>

    <!-- Fork Icon and Count -->
    <circle cx="252" cy="-9" r="2.2" fill="none" stroke="${t.violetBright}" stroke-width="1.5"/>
    <circle cx="262" cy="-9" r="2.2" fill="none" stroke="${t.violetBright}" stroke-width="1.5"/>
    <circle cx="257" cy="1" r="2.2" fill="none" stroke="${t.violetBright}" stroke-width="1.5"/>
    <path d="M252 -6.8V-4a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2v-2.8M257 -2v.8" fill="none" stroke="${t.violetBright}" stroke-width="1.4"/>
    <text x="272" y="0" font-weight="700" fill="${t.textPrimary}">${repo.forks}</text>

    <text x="532" y="0" text-anchor="end" font-weight="700" fill="${t.gold}">OPEN REPO &#8594;</text>
  </g>
</svg>`;
}

function escHtmlAttr(value) {
  return String(value ?? "")
    .replace(/"/g, "'")
    .replace(/</g, "")
    .replace(/>/g, "");
}

function updateReadmeFeaturedSection(featured) {
  if (!fs.existsSync(README_PATH)) return;
  const readme = fs.readFileSync(README_PATH, "utf8");
  const startMarker = "<!-- FEATURED_REPOS:START -->";
  const endMarker = "<!-- FEATURED_REPOS:END -->";
  if (!readme.includes(startMarker) || !readme.includes(endMarker)) return;

  const cardsHtml = featured
    .map((repo, idx) => {
      const n = idx + 1;
      const alt = escHtmlAttr(`${repo.name} — ${repo.description || "GitHub repository"} (${repo.stars} stars)`);
      return `<a href="${escHtmlAttr(repo.url)}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/repo-card-${n}-dark.svg" /><source media="(prefers-color-scheme: light)" srcset="assets/repo-card-${n}-light.svg" /><img src="assets/repo-card-${n}-dark.svg" alt="${alt}" width="388" /></picture></a>`;
    })
    .join("\n");

  const replacement = `${startMarker}\n<div align="center">\n\n${cardsHtml}\n\n</div>\n${endMarker}`;
  const updated = readme.replace(
    new RegExp(`${startMarker}[\\s\\S]*?${endMarker}`),
    replacement
  );
  if (updated !== readme) {
    fs.writeFileSync(README_PATH, updated, "utf8");
    console.log("Updated README.md FEATURED_REPOS block.");
  }
}

async function main() {
  const args = parseCliArgs(process.argv.slice(2));
  fs.mkdirSync(ASSETS_DIR, { recursive: true });

  let data;
  if (args.snapshot) {
    data = loadFromSnapshot(args.snapshot);
  } else if (TOKEN) {
    data = await fetchFromGraphQL(USERNAME, TOKEN);
  } else {
    console.log("No GH_STATS_TOKEN/GITHUB_TOKEN set; using public REST + contributions fallback.");
    data = await fetchPublicFallback(USERNAME);
  }

  for (const mode of ["dark", "light"]) {
    const theme = THEMES[mode];
    fs.writeFileSync(
      path.join(ASSETS_DIR, `stats-overview-${mode}.svg`),
      buildStatsOverviewSvg(theme, data).trim() + "\n",
      "utf8"
    );
    fs.writeFileSync(
      path.join(ASSETS_DIR, `stats-heatmap-${mode}.svg`),
      buildHeatmapSvg(theme, data).trim() + "\n",
      "utf8"
    );
    data.featured.forEach((repo, idx) => {
      fs.writeFileSync(
        path.join(ASSETS_DIR, `repo-card-${idx + 1}-${mode}.svg`),
        buildRepoCardSvg(theme, repo, idx + 1).trim() + "\n",
        "utf8"
      );
    });
  }

  // Clean up any leftover repo-card-N files if count < 6
  for (let i = data.featured.length + 1; i <= 6; i++) {
    for (const mode of ["dark", "light"]) {
      const p = path.join(ASSETS_DIR, `repo-card-${i}-${mode}.svg`);
      if (fs.existsSync(p)) fs.unlinkSync(p);
    }
  }

  updateReadmeFeaturedSection(data.featured);
  console.log(`Generated stats & ${data.featured.length} featured repo cards (${data.sourceMode}).`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
