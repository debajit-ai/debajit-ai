#!/usr/bin/env node
/**
 * Generates all static Royal Command Deck SVGs (dark & light variants) into /assets.
 * Strictly zero blue, zero cyan, zero green. Self-contained inline icons & SMIL animations.
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  THEMES,
  FONT_DISPLAY,
  FONT_MONO,
  escXml,
  renderDeckFrame,
  renderPanelHeader,
  renderStatusPill,
} from "./lib/svg-theme.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT_DIR = path.resolve(__dirname, "..");
const ASSETS_DIR = path.join(ROOT_DIR, "assets");

function writeSvg(filename, content) {
  fs.mkdirSync(ASSETS_DIR, { recursive: true });
  const target = path.join(ASSETS_DIR, filename);
  fs.writeFileSync(target, content.trim() + "\n", "utf8");
  return target;
}

// ============================================================================
// 1. HERO BANNER (1200x400)
// ============================================================================
function buildHeroBanner(theme) {
  const t = theme;
  const id = `hero-${t.mode}`;
  const isDark = t.mode === "dark";

  const particles = [
    [118, 108, 1.8, 5.2, 0.2, 0.85],
    [194, 290, 1.4, 6.7, 0.15, 0.7],
    [256, 134, 2.0, 7.5, 0.25, 0.9],
    [320, 318, 1.3, 4.9, 0.2, 0.65],
    [388, 96, 1.6, 6.1, 0.15, 0.75],
    [454, 336, 1.8, 8.3, 0.2, 0.8],
    [742, 98, 1.7, 5.8, 0.2, 0.8],
    [814, 332, 1.5, 7.1, 0.15, 0.7],
    [886, 128, 2.1, 6.4, 0.25, 0.9],
    [944, 298, 1.4, 5.5, 0.2, 0.7],
    [1028, 114, 1.9, 7.9, 0.2, 0.85],
    [1084, 282, 1.5, 6.8, 0.15, 0.75],
  ]
    .map(([cx, cy, r, dur, minOp, maxOp], idx) => {
      const fill = idx % 3 === 0 ? t.goldBright : idx % 2 === 0 ? t.gold : t.violetBright;
      const dy = idx % 2 === 0 ? -10 : 10;
      return `
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" opacity="${minOp}">
      <animate attributeName="opacity" values="${minOp};${maxOp};${minOp}" dur="${dur}s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="translate" values="0 0; 0 ${dy}; 0 0" dur="${(dur * 1.4).toFixed(1)}s" repeatCount="indefinite"/>
    </circle>`;
    })
    .join("");

  const titleGrad = isDark
    ? `<linearGradient id="${id}-title" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#F5D06F"/>
        <stop offset="35%" stop-color="#F4EFE6"/>
        <stop offset="68%" stop-color="#F5D06F"/>
        <stop offset="100%" stop-color="#D4AF37"/>
      </linearGradient>`
    : `<linearGradient id="${id}-title" x1="0%" y1="0%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#4B1FA8"/>
        <stop offset="48%" stop-color="#140E1F"/>
        <stop offset="100%" stop-color="#7D5B07"/>
      </linearGradient>`;

  const shimmerGrad = isDark
    ? `<linearGradient id="${id}-shimmer" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="260" y2="0">
        <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
        <stop offset="45%" stop-color="#FFF7DC" stop-opacity="0.72"/>
        <stop offset="55%" stop-color="#F5D06F" stop-opacity="0.55"/>
        <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
        <animateTransform attributeName="gradientTransform" type="translate" from="-320 0" to="1320 0" dur="5.8s" repeatCount="indefinite"/>
      </linearGradient>`
    : `<linearGradient id="${id}-shimmer" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="260" y2="0">
        <stop offset="0%" stop-color="#B88E1E" stop-opacity="0"/>
        <stop offset="50%" stop-color="#D4AF37" stop-opacity="0.75"/>
        <stop offset="100%" stop-color="#B88E1E" stop-opacity="0"/>
        <animateTransform attributeName="gradientTransform" type="translate" from="-320 0" to="1320 0" dur="5.8s" repeatCount="indefinite"/>
      </linearGradient>`;

  // Typewriter reveal clip: exact textLength="504" starting at x=374 -> ends at x=878
  const twStartX = 374;
  const twWidth = 504;
  const extraDefs = `
    ${titleGrad}
    ${shimmerGrad}
    <clipPath id="${id}-tw-clip">
      <rect x="${twStartX}" y="254" width="0" height="36">
        <animate attributeName="width"
          values="0;${twWidth + 6};${twWidth + 6};0;0"
          keyTimes="0;0.24;0.88;0.95;1"
          dur="6.8s"
          repeatCount="indefinite"/>
      </rect>
    </clipPath>
  `;

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" width="100%" role="img" aria-label="Debajit Goswami — Founder and CEO, Singularity Horizon Technologies">
  ${renderDeckFrame(t, 1200, 400, id, { extraDefs })}

  <!-- Subtle orbital HUD arcs -->
  <ellipse cx="600" cy="196" rx="450" ry="122" fill="none" stroke="${t.borderStrong}" stroke-width="1" stroke-dasharray="6 8" stroke-opacity="0.35"/>
  <ellipse cx="600" cy="196" rx="330" ry="86" fill="none" stroke="${t.gold}" stroke-width="0.75" stroke-opacity="0.22"/>

  <!-- Drifting starfield particles -->
  ${particles}

  <!-- Top Telemetry Bar -->
  <g font-family="${FONT_MONO}" font-size="12" letter-spacing="1.6">
    <circle cx="52" cy="44" r="4" fill="${t.gold}">
      <animate attributeName="opacity" values="0.35;1;0.35" dur="2.4s" repeatCount="indefinite"/>
    </circle>
    <text x="66" y="48" fill="${t.textMuted}">IDENTITY // FOUNDER-ALPHA-01</text>
    <text x="600" y="48" text-anchor="middle" font-weight="700" fill="${t.gold}">SINGULARITY HORIZON TECHNOLOGIES PVT. LTD. (SiHo)</text>
    <text x="1152" y="48" text-anchor="end" fill="${t.textMuted}">LOC 31.25&#176;N 75.70&#176;E</text>
  </g>
  <line x1="48" y1="64" x2="1152" y2="64" stroke="${t.borderSubtle}" stroke-width="1"/>

  <!-- Main Founder Name + Shimmer Sweep -->
  <text x="600" y="148" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="56" font-weight="900" letter-spacing="12" fill="url(#${id}-title)" filter="url(#${id}-softglow)">DEBAJIT GOSWAMI</text>
  <text x="600" y="148" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="56" font-weight="900" letter-spacing="12" fill="url(#${id}-shimmer)">DEBAJIT GOSWAMI</text>

  <!-- Luminous Horizon Rule + Pulsing Gold Node -->
  <line x1="180" y1="178" x2="1020" y2="178" stroke="url(#${id}-beam)" stroke-width="2"/>
  <circle cx="600" cy="178" r="10" fill="none" stroke="${t.gold}" stroke-width="1" opacity="0.4">
    <animate attributeName="r" values="6;16;6" dur="3.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.65;0;0.65" dur="3.2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="600" cy="178" r="4.5" fill="${t.goldBright}">
    <animate attributeName="r" values="3.8;6;3.8" dur="3.2s" repeatCount="indefinite"/>
  </circle>

  <!-- Role and Company Line -->
  <text x="600" y="218" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="16" font-weight="800" letter-spacing="3.5" fill="${t.gold}">
    FOUNDER &amp; CEO  &#8226;  SINGULARITY HORIZON TECHNOLOGIES
  </text>

  <!-- Looping SMIL Typewriter Pill -->
  <g>
    <rect x="284" y="246" width="632" height="46" rx="8" fill="${t.bgSurface}" stroke="${t.borderStrong}" stroke-width="1.2"/>
    <rect x="298" y="257" width="60" height="24" rx="4" fill="${t.pillGoldBg}" stroke="${t.pillGoldBorder}" stroke-width="0.9"/>
    <text x="328" y="273" text-anchor="middle" font-family="${FONT_MONO}" font-size="11.5" font-weight="700" fill="${t.pillGoldText}">ROLE</text>

    <g clip-path="url(#${id}-tw-clip)">
      <text x="${twStartX}" y="275" text-anchor="start" textLength="${twWidth}" lengthAdjust="spacing" font-family="${FONT_MONO}" font-size="14.5" font-weight="600" fill="${t.textPrimary}">AI Systems Engineer | Autonomous Workflows | Founder</text>
    </g>

    <!-- Synchronized Blinking Caret -->
    <rect x="${twStartX}" y="259" width="2.5" height="20" rx="1" fill="${t.goldBright}">
      <animate attributeName="x"
        values="${twStartX};${twStartX + twWidth + 4};${twStartX + twWidth + 4};${twStartX};${twStartX}"
        keyTimes="0;0.24;0.88;0.95;1"
        dur="6.8s"
        repeatCount="indefinite"/>
      <animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.49;0.5;0.99;1" dur="0.9s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Bottom Telemetry Bar -->
  <line x1="48" y1="328" x2="1152" y2="328" stroke="${t.borderSubtle}" stroke-width="1"/>
  <g font-family="${FONT_MONO}" font-size="12" letter-spacing="1.6">
    <text x="48" y="356" fill="${t.textMuted}">FLAGSHIP // <tspan fill="${t.textSecondary}" font-weight="700">ORION HELIX AI</tspan></text>
    <text x="600" y="356" text-anchor="middle" fill="${t.textMuted}">PUNJAB, INDIA &#8226; B.TECH CSE (AI &amp; ML) '29</text>
    <text x="1152" y="356" text-anchor="end" fill="${t.textMuted}">AXIOM // <tspan fill="${t.gold}" font-weight="700">SYSTEMS OVER DEMOS.</tspan></text>
  </g>
</svg>`;
}

// ============================================================================
// 2. QUICK-LINK DOCK BUTTONS (232x62)
// ============================================================================
const DOCK_ITEMS = [
  {
    key: "github",
    sub: "GITHUB ORG",
    label: "SingularityHorizon",
    aria: "GitHub Organization — SingularityHorizon",
    icon: (c) =>
      `<path d="M12 2C6.48 2 2 6.59 2 12.25c0 4.53 2.87 8.37 6.84 9.73.5.09.68-.22.68-.49 0-.24-.01-.88-.01-1.73-2.78.62-3.37-1.37-3.37-1.37-.45-1.18-1.11-1.5-1.11-1.5-.91-.64.07-.63.07-.63 1 .07 1.53 1.06 1.53 1.06.9 1.57 2.35 1.12 2.92.85.09-.67.35-1.12.64-1.38-2.22-.26-4.56-1.14-4.56-5.07 0-1.12.39-2.03 1.03-2.75-.1-.26-.45-1.3.1-2.71 0 0 .84-.27 2.75 1.05A9.3 9.3 0 0 1 12 6.96c.85 0 1.71.12 2.51.35 1.91-1.32 2.75-1.05 2.75-1.05.55 1.41.2 2.45.1 2.71.64.72 1.03 1.63 1.03 2.75 0 3.94-2.34 4.81-4.57 5.06.36.32.68.94.68 1.9 0 1.37-.01 2.47-.01 2.81 0 .27.18.59.69.49A10.26 10.26 0 0 0 22 12.25C22 6.59 17.52 2 12 2Z" fill="${c}"/>`,
  },
  {
    key: "linkedin",
    sub: "LINKEDIN",
    label: "debajit-goswami",
    aria: "LinkedIn — Debajit Goswami",
    icon: (c) =>
      `<path d="M5.5 3.5a2 2 0 1 1 0 4 2 2 0 0 1 0-4ZM3.8 9h3.4v11.5H3.8V9Zm5.7 0h3.25v1.58h.05c.45-.86 1.56-1.76 3.21-1.76 3.44 0 4.07 2.26 4.07 5.2v6.48h-3.4v-5.74c0-1.37-.03-3.13-1.91-3.13-1.91 0-2.2 1.49-2.2 3.03v5.84H9.5V9Z" fill="${c}"/>`,
  },
  {
    key: "x",
    sub: "X / SOCIAL",
    label: "@debajit_go60813",
    aria: "X — @debajit_go60813",
    icon: (c) =>
      `<path d="M18.24 3H21l-6.56 7.5L22 21h-6.06l-4.74-6.2L5.78 21H3l7.02-8.02L2.7 3h6.21l4.29 5.67L18.24 3Zm-1.06 16.2h1.68L7.92 4.7H6.12l11.06 14.5Z" fill="${c}"/>`,
  },
  {
    key: "email",
    sub: "SECURE MAIL",
    label: "Proton Mail",
    aria: "Email — debajit.singularity@proton.me",
    icon: (c) =>
      `<path d="M3 6.75A2.75 2.75 0 0 1 5.75 4h12.5A2.75 2.75 0 0 1 21 6.75v10.5A2.75 2.75 0 0 1 18.25 20H5.75A2.75 2.75 0 0 1 3 17.25V6.75Zm2-.38v.32l7 4.77 7-4.77v-.32a.75.75 0 0 0-.75-.37H5.75a.75.75 0 0 0-.75.37Zm14 2.74-6.44 4.39a1 1 0 0 1-1.12 0L5 9.11v8.14c0 .41.34.75.75.75h12.5c.41 0 .75-.34.75-.75V9.11Z" fill="${c}"/>`,
  },
  {
    key: "site",
    sub: "PORTFOLIO",
    label: "debajit-goswami",
    aria: "Website — debajit-goswami.vercel.app",
    icon: (c) =>
      `<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm6.93 6h-3.17a14.4 14.4 0 0 0-1.35-3.44A8.03 8.03 0 0 1 18.93 8ZM12 4.07c.78 1.07 1.4 2.47 1.77 3.93h-3.54c.37-1.46.99-2.86 1.77-3.93ZM4.26 14a8.1 8.1 0 0 1 0-4h3.38a16.4 16.4 0 0 0 0 4H4.26Zm.81 2h3.17c.33 1.24.79 2.41 1.35 3.44A8.03 8.03 0 0 1 5.07 16Zm3.17-8H5.07a8.03 8.03 0 0 1 4.52-3.44A14.4 14.4 0 0 0 8.24 8ZM12 19.93c-.78-1.07-1.4-2.47-1.77-3.93h3.54c-.37 1.46-.99 2.86-1.77 3.93ZM14.12 14H9.88a14.3 14.3 0 0 1 0-4h4.24a14.3 14.3 0 0 1 0 4Zm.29 5.44c.56-1.03 1.02-2.2 1.35-3.44h3.17a8.03 8.03 0 0 1-4.52 3.44ZM16.36 14c.14-1.32.14-2.68 0-4h3.38a8.1 8.1 0 0 1 0 4h-3.38Z" fill="${c}"/>`,
  },
];

function buildDockButton(theme, item) {
  const t = theme;
  const id = `dock-${item.key}-${t.mode}`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 232 62" width="100%" role="img" aria-label="${escXml(item.aria)}">
  <defs>
    <linearGradient id="${id}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${t.bgSurfaceAlt}"/>
      <stop offset="100%" stop-color="${t.bgDeep}"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="228" height="58" rx="9" fill="url(#${id}-bg)" stroke="${t.borderStrong}" stroke-width="1.2"/>
  <path d="M 2 14 L 2 2 L 14 2" fill="none" stroke="${t.gold}" stroke-width="2" stroke-linecap="square"/>
  <path d="M 218 60 L 230 60 L 230 48" fill="none" stroke="${t.gold}" stroke-width="2" stroke-linecap="square"/>

  <rect x="11" y="11" width="40" height="40" rx="7" fill="${t.violetFill}" stroke="${t.borderViolet}" stroke-width="0.9"/>
  <g transform="translate(19, 19)">
    ${item.icon(t.goldBright)}
  </g>

  <text x="62" y="26" font-family="${FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="${t.gold}">${escXml(item.sub)}</text>
  <text x="62" y="45" font-family="${FONT_DISPLAY}" font-size="14" font-weight="700" fill="${t.textPrimary}">${escXml(item.label)}</text>
</svg>`;
}

// ============================================================================
// 3. FOUNDER IDENTITY CARD (1200x416)
// ============================================================================
function buildFounderCard(theme) {
  const t = theme;
  const id = `founder-${t.mode}`;
  const rows = [
    ["OPERATOR", "Debajit Goswami"],
    ["EXECUTIVE ROLE", "Founder & CEO · Singularity Horizon Technologies (SiHo)"],
    ["DISCIPLINE", "AI Systems Engineer · AI/ML Developer · Startup Founder"],
    ["ACADEMICS", "B.Tech CSE (AI & ML) · Lovely Professional University ('29)"],
    ["BASE STATION", "Punjab, India [31.25°N, 75.70°E]"],
    ["WORKSTATION", "Acer Nitro V15 · Ryzen 5 · RTX 3050 · Win11 + WSL2"],
  ];

  const rowsXml = rows
    .map(([k, v], i) => {
      const y = 152 + i * 38;
      const divider =
        i < rows.length - 1
          ? `<line x1="68" y1="${y + 13}" x2="672" y2="${y + 13}" stroke="${t.borderSubtle}" stroke-width="0.8" stroke-opacity="0.7"/>`
          : "";
      return `
    <g>
      <circle cx="72" cy="${y - 4}" r="3" fill="${i === 0 ? t.goldBright : t.violetBright}"/>
      <text x="84" y="${y}" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1" fill="${t.gold}">${escXml(k)}</text>
      <text x="220" y="${y}" font-family="${FONT_DISPLAY}" font-size="14" font-weight="${i === 0 ? "800" : "600"}" fill="${t.textPrimary}">${escXml(v)}</text>
      ${divider}
    </g>`;
    })
    .join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 416" width="100%" role="img" aria-label="Founder Identity Card — Debajit Goswami, Founder and CEO">
  ${renderDeckFrame(t, 1200, 416, id)}
  ${renderPanelHeader(t, "FOUNDER IDENTITY // OPERATOR PROFILE", "VERIFIED LEADERSHIP TELEMETRY · SINGULARITY HORIZON (SiHo)", "FOUNDER-ALPHA-01", 1200)}

  <!-- Left Matrix Panel -->
  <rect x="48" y="118" width="644" height="258" rx="8" fill="${t.bgSurface}" stroke="${t.borderSubtle}" stroke-width="1.2"/>
  <rect x="48" y="118" width="4" height="258" rx="2" fill="${t.gold}"/>
  ${rowsXml}

  <!-- Right Strategic Command Sub-Panel -->
  <rect x="712" y="118" width="440" height="258" rx="8" fill="${t.bgSurface}" stroke="${t.borderStrong}" stroke-width="1.2"/>

  <!-- Geometric Emblem -->
  <g transform="translate(932, 184)">
    <circle cx="0" cy="0" r="46" fill="${t.violetFill}" stroke="${t.borderSubtle}" stroke-width="1"/>
    <circle cx="0" cy="0" r="36" fill="none" stroke="${t.gold}" stroke-width="1.5" stroke-dasharray="6 4">
      <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="24s" repeatCount="indefinite"/>
    </circle>
    <polygon points="0,-24 21,12 -21,12" fill="none" stroke="${t.goldBright}" stroke-width="1.8"/>
    <circle cx="0" cy="0" r="5" fill="${t.goldBright}">
      <animate attributeName="r" values="4;6.5;4" dur="2.8s" repeatCount="indefinite"/>
    </circle>
  </g>

  <text x="932" y="252" text-anchor="middle" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.violetBright}">FLAGSHIP // ORION HELIX AI</text>
  <text x="932" y="274" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="13" fill="${t.textSecondary}">Dual-LLM Routing · Stateful Infra · HITL Agents</text>

  <!-- Core Axiom Callout -->
  <rect x="736" y="294" width="392" height="64" rx="6" fill="${t.pillGoldBg}" stroke="${t.pillGoldBorder}" stroke-width="1.2"/>
  <text x="932" y="321" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="18" font-weight="900" letter-spacing="3.5" fill="${t.pillGoldText}">SYSTEMS OVER DEMOS.</text>
  <text x="932" y="343" text-anchor="middle" font-family="${FONT_MONO}" font-size="12" fill="${t.textSecondary}">Ship working software · Zero mock telemetry</text>
</svg>`;
}

// ============================================================================
// 4. ECOSYSTEM MAP (1200x548)
// ============================================================================
function buildEcosystemMap(theme) {
  const t = theme;
  const id = `eco-${t.mode}`;

  const conduits = [
    { d: "M 534 252 C 470 210, 420 185, 388 182", stroke: t.goldBright, dur: "3.2s" },
    { d: "M 666 252 C 730 210, 780 185, 812 182", stroke: t.gold, dur: "3.6s" },
    { d: "M 534 318 C 470 358, 420 385, 388 398", stroke: t.violet, dur: "4.0s" },
    { d: "M 666 318 C 730 358, 780 385, 812 398", stroke: t.violet, dur: "4.4s" },
    { d: "M 600 356 L 600 426", stroke: t.textMuted, dur: "4.8s" },
  ];

  const conduitXml = conduits
    .map(
      (c) => `
  <path d="${c.d}" fill="none" stroke="${c.stroke}" stroke-width="1.5" stroke-opacity="0.28"/>
  <path d="${c.d}" fill="none" stroke="${c.stroke}" stroke-width="2" stroke-dasharray="10 14" stroke-linecap="round">
    <animate attributeName="stroke-dashoffset" from="48" to="0" dur="${c.dur}" repeatCount="indefinite"/>
  </path>`
    )
    .join("");

  const nodes = [
    {
      x: 48,
      y: 124,
      w: 344,
      h: 112,
      title: "ORION HELIX AI",
      chip: "FLAGSHIP",
      tone: "gold",
      accent: t.gold,
      line1: "Generative AI platform evolving",
      line2: "toward agentic intelligence",
      stack: "Groq · Gemini · Socket.io · FastAPI",
    },
    {
      x: 808,
      y: 124,
      w: 344,
      h: 112,
      title: "CAMPVION (P55)",
      chip: "PROTOTYPE",
      tone: "gold",
      accent: t.gold,
      line1: "Campus workflow orchestration with",
      line2: "human-in-the-loop approval gate",
      stack: "Next.js · Python · FastAPI · SQLite",
    },
    {
      x: 48,
      y: 356,
      w: 344,
      h: 112,
      title: "BLACK-WEB",
      chip: "IN PROGRESS",
      tone: "violet",
      accent: t.violet,
      line1: "Personal AI OS powered by ORION",
      line2: "with zero-mock operator telemetry",
      stack: "React · Vite · FastAPI · PostgreSQL",
    },
    {
      x: 808,
      y: 356,
      w: 344,
      h: 112,
      title: "SIHO 3D EXPERIENCE",
      chip: "IN PROGRESS",
      tone: "violet",
      accent: t.violet,
      line1: "Official Singularity Horizon",
      line2: "spatial 3D web identity & shaders",
      stack: "Three.js · R3F · GLSL · Zustand · GSAP",
    },
  ];

  const nodesXml = nodes
    .map(
      (n) => `
  <g transform="translate(${n.x}, ${n.y})">
    <rect width="${n.w}" height="${n.h}" rx="8" fill="${t.bgSurface}" stroke="${n.tone === "gold" ? t.gold : t.borderStrong}" stroke-width="1.3"/>
    <rect x="0" y="0" width="4" height="${n.h}" rx="2" fill="${n.accent}"/>
    <text x="18" y="28" font-family="${FONT_DISPLAY}" font-size="16" font-weight="800" fill="${t.textPrimary}">${escXml(n.title)}</text>
    ${renderStatusPill(t, n.w - 118, 12, n.chip, n.tone, 106)}
    <text x="18" y="54" font-family="${FONT_DISPLAY}" font-size="13" fill="${t.textSecondary}">${escXml(n.line1)}</text>
    <text x="18" y="72" font-family="${FONT_DISPLAY}" font-size="13" fill="${t.textSecondary}">${escXml(n.line2)}</text>
    <text x="18" y="96" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">${escXml(n.stack)}</text>
  </g>`
    )
    .join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 548" width="100%" role="img" aria-label="Founder-Centric Ecosystem Map orbiting Debajit Goswami">
  ${renderDeckFrame(t, 1200, 548, id)}
  ${renderPanelHeader(t, "ECOSYSTEM TOPOLOGY // VENTURE GRAPH", "FOUNDER-LED PRODUCT FLEET · SINGULARITY HORIZON TECHNOLOGIES", "5 ACTIVE INITIATIVES", 1200)}

  <!-- Orbital Rings -->
  <ellipse cx="600" cy="288" rx="410" ry="145" fill="none" stroke="${t.borderSubtle}" stroke-width="1.2" stroke-dasharray="6 6"/>
  <ellipse cx="600" cy="288" rx="235" ry="86" fill="none" stroke="${t.violet}" stroke-width="0.9" stroke-opacity="0.35"/>

  <!-- Animated Conduits -->
  ${conduitXml}

  <!-- Central Node: Debajit Goswami -->
  <g transform="translate(600, 284)">
    <circle cx="0" cy="0" r="88" fill="${t.violet}" fill-opacity="${t.mode === "dark" ? "0.14" : "0.08"}"/>
    <circle cx="0" cy="0" r="76" fill="${t.bgDeep}" stroke="${t.gold}" stroke-width="2.2"/>
    <circle cx="0" cy="0" r="67" fill="${t.bgSurface}" stroke="${t.violet}" stroke-width="1.2">
      <animate attributeName="r" values="66;70;66" dur="3.4s" repeatCount="indefinite"/>
    </circle>
    <polygon points="0,-54 -7,-42 7,-42" fill="${t.goldBright}"/>
    <text x="0" y="-16" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="15" font-weight="900" letter-spacing="1.2" fill="${t.textPrimary}">DEBAJIT</text>
    <text x="0" y="3" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="15" font-weight="900" letter-spacing="1.2" fill="${t.textPrimary}">GOSWAMI</text>
    <line x1="-46" y1="13" x2="46" y2="13" stroke="${t.gold}" stroke-width="0.9" stroke-opacity="0.7"/>
    <text x="0" y="31" text-anchor="middle" font-family="${FONT_MONO}" font-size="12" font-weight="700" fill="${t.gold}">FOUNDER &amp; CEO</text>
    <text x="0" y="48" text-anchor="middle" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">SiHo HUB</text>
  </g>

  <!-- 4 Corner Nodes -->
  ${nodesXml}

  <!-- 5th Bottom-Center Node: NEXORA -->
  <g transform="translate(416, 426)">
    <rect width="368" height="94" rx="8" fill="${t.bgSurface}" stroke="${t.pillMutedBorder}" stroke-width="1.2"/>
    <rect x="0" y="0" width="4" height="94" rx="2" fill="${t.textMuted}"/>
    <text x="18" y="28" font-family="${FONT_DISPLAY}" font-size="16" font-weight="800" fill="${t.textPrimary}">NEXORA</text>
    ${renderStatusPill(t, 242, 12, "EXPLORATORY", "muted", 114)}
    <text x="18" y="54" font-family="${FONT_DISPLAY}" font-size="13" fill="${t.textSecondary}">Distributed architecture &amp; state sync R&amp;D lab</text>
    <text x="18" y="76" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">High-Concurrency Systems · State Sync</text>
  </g>
</svg>`;
}

// ============================================================================
// 5. ORION HELIX AI ARCHITECTURE (1200x664)
// ============================================================================
function buildOrionArchitecture(theme) {
  const t = theme;
  const id = `orion-${t.mode}`;

  function renderModule(x, y, w, h, title, desc, statusLabel, tone) {
    const borderColor =
      tone === "gold" ? t.gold : tone === "violet" ? t.borderStrong : t.pillMutedBorder;
    const pillW =
      statusLabel === "LONG-TERM RESEARCH"
        ? 162
        : statusLabel === "IN DEVELOPMENT"
        ? 130
        : statusLabel === "IMPLEMENTED"
        ? 112
        : 92;
    return `
    <g transform="translate(${x}, ${y})">
      <rect width="${w}" height="${h}" rx="6" fill="${t.bgInset}" stroke="${borderColor}" stroke-width="1.1"/>
      <circle cx="16" cy="24" r="4" fill="${tone === "gold" ? t.goldBright : tone === "violet" ? t.violetBright : t.textMuted}"/>
      <text x="28" y="29" font-family="${FONT_DISPLAY}" font-size="14.5" font-weight="800" fill="${t.textPrimary}">${escXml(title)}</text>
      ${renderStatusPill(t, w - pillW - 12, 12, statusLabel, tone, pillW)}
      <text x="16" y="56" font-family="${FONT_MONO}" font-size="12" fill="${t.textSecondary}">${escXml(desc)}</text>
    </g>`;
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 664" width="100%" role="img" aria-label="ORION HELIX AI — System Architecture Matrix">
  ${renderDeckFrame(t, 1200, 664, id)}
  ${renderPanelHeader(t, "FLAGSHIP // ORION HELIX AI ARCHITECTURE", "GENERATIVE AI PLATFORM EVOLVING TOWARD AGENTIC INTELLIGENCE", "STATUS: ACTIVE BUILD", 1200)}

  <!-- Classification Legend Strip -->
  <g transform="translate(48, 114)">
    <text x="0" y="18" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">CAPABILITY CLASSIFICATION:</text>
    ${renderStatusPill(t, 214, 2, "IMPLEMENTED", "gold", 118)}
    ${renderStatusPill(t, 344, 2, "IN DEVELOPMENT", "violet", 136)}
    ${renderStatusPill(t, 492, 2, "PLANNED / RESEARCH", "muted", 164)}
    <text x="1104" y="18" text-anchor="end" font-family="${FONT_MONO}" font-size="12" fill="${t.gold}">DUAL-LLM ROUTER · SOCKET.IO · CANVAS V4</text>
  </g>

  <!-- TIER 01: CLIENT AND WORKSPACE -->
  <g transform="translate(48, 152)">
    <rect width="1104" height="108" rx="8" fill="${t.bgSurface}" stroke="${t.borderSubtle}" stroke-width="1"/>
    <text x="16" y="24" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.gold}">[01] CLIENT &amp; WORKSPACE SURFACE</text>
    ${renderModule(16, 34, 348, 64, "Artifact Canvas V4", "Side-by-side workspace · React · Tailwind", "IMPLEMENTED", "gold")}
    ${renderModule(378, 34, 348, 64, "Streaming Engine", "Full-duplex Socket.io token & artifact bus", "IMPLEMENTED", "gold")}
    ${renderModule(740, 34, 348, 64, "OrionHelixOS Hub", "Workspace switcher & telemetry · TS", "IN DEVELOPMENT", "violet")}
  </g>

  <!-- Connector 1 -> 2 -->
  <line x1="600" y1="260" x2="600" y2="282" stroke="${t.gold}" stroke-width="2" stroke-dasharray="4 3">
    <animate attributeName="stroke-dashoffset" from="14" to="0" dur="1.8s" repeatCount="indefinite"/>
  </line>
  <polygon points="600,286 595,277 605,277" fill="${t.gold}"/>

  <!-- TIER 02: DUAL-LLM ROUTER AND GATEWAY -->
  <g transform="translate(48, 286)">
    <rect width="1104" height="108" rx="8" fill="${t.bgSurface}" stroke="${t.borderSubtle}" stroke-width="1"/>
    <text x="16" y="24" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.gold}">[02] DUAL-LLM ROUTER &amp; API GATEWAY</text>
    ${renderModule(16, 34, 348, 64, "Dual-LLM Router", "Groq (low-latency) + Gemini (multimodal)", "IMPLEMENTED", "gold")}
    ${renderModule(378, 34, 348, 64, "Chat & Auth Core", "Node.js · Express · MySQL · Supabase Auth", "IMPLEMENTED", "gold")}
    ${renderModule(740, 34, 348, 64, "Python Services", "Async FastAPI compute & Pydantic schemas", "IN DEVELOPMENT", "violet")}
  </g>

  <!-- Connector 2 -> 3 -->
  <line x1="600" y1="394" x2="600" y2="416" stroke="${t.violetBright}" stroke-width="2" stroke-dasharray="4 3">
    <animate attributeName="stroke-dashoffset" from="14" to="0" dur="1.8s" repeatCount="indefinite"/>
  </line>
  <polygon points="600,420 595,411 605,411" fill="${t.violetBright}"/>

  <!-- TIER 03: AGENTIC ORCHESTRATION AND INFRA -->
  <g transform="translate(48, 420)">
    <rect width="1104" height="108" rx="8" fill="${t.bgSurface}" stroke="${t.borderSubtle}" stroke-width="1"/>
    <text x="16" y="24" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.violetBright}">[03] AGENTIC ORCHESTRATION &amp; RUNTIME</text>
    ${renderModule(16, 34, 348, 64, "Agent Infra", "Goal DAG · Tool registry · Schema checks", "IN DEVELOPMENT", "violet")}
    ${renderModule(378, 34, 348, 64, "Multi-Agent Loops", "Coordinated execution & self-healing", "PLANNED", "muted")}
    ${renderModule(740, 34, 348, 64, "Tenant API Gateway", "Edge routing & isolated sandboxes", "LONG-TERM RESEARCH", "muted")}
  </g>

  <!-- Connector 3 -> 4 -->
  <line x1="600" y1="528" x2="600" y2="546" stroke="${t.violetBright}" stroke-width="2" stroke-dasharray="4 3">
    <animate attributeName="stroke-dashoffset" from="14" to="0" dur="1.8s" repeatCount="indefinite"/>
  </line>
  <polygon points="600,550 595,541 605,541" fill="${t.violetBright}"/>

  <!-- TIER 04: MEMORY AND MULTIMODAL SUBSYSTEM -->
  <g transform="translate(48, 550)">
    <rect width="1104" height="96" rx="8" fill="${t.bgSurface}" stroke="${t.borderSubtle}" stroke-width="1"/>
    <text x="16" y="22" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.gold}">[04] PERSISTENT MEMORY &amp; MULTIMODAL SUBSYSTEM</text>
    ${renderModule(16, 30, 528, 58, "Session Context & Relational State", "Active dialogue buffer · MySQL session history & auth", "IMPLEMENTED", "gold")}
    ${renderModule(560, 30, 528, 58, "Vector Recall & Unified Multimodal", "Cross-session semantic embeddings · Audio / Vision sync", "PLANNED", "muted")}
  </g>
</svg>`;
}

// ============================================================================
// 6. CAMPVION (PROJECT 55) WORKFLOW (1200x396)
// ============================================================================
function buildCampvionWorkflow(theme) {
  const t = theme;
  const id = `campvion-${t.mode}`;

  const steps = [
    {
      num: "01",
      title: "Request",
      sub: "Inbound campus task",
      b1: "Lab reservation",
      b2: "Equipment request",
      b3: "Next.js UI trigger",
      tag: "INGRESS",
      isGate: false,
    },
    {
      num: "02",
      title: "Decomposition",
      sub: "Structured plan DAG",
      b1: "Tool selection graph",
      b2: "Schema validation",
      b3: "Policy threshold check",
      tag: "PLANNER",
      isGate: false,
    },
    {
      num: "03",
      title: "Suspended",
      sub: "Consequential gate",
      b1: "Execution halted safely",
      b2: "State saved to SQLite",
      b3: "Approval token issued",
      tag: "HITL GOLD GATE",
      isGate: true,
    },
    {
      num: "04",
      title: "Approval",
      sub: "Human verification",
      b1: "Admin reviews params",
      b2: "POST /api/approve/{id}",
      b3: "Context restored from DB",
      tag: "AUTHORIZED",
      isGate: false,
    },
    {
      num: "05",
      title: "Execution &amp; Trace",
      sub: "Verified completion",
      b1: "External API invoked",
      b2: "Full audit trace saved",
      b3: "Deterministic outcome",
      tag: "200 OK TRACE",
      isGate: false,
    },
  ];

  const cardW = 198;
  const gap = 28;
  const startX = 48;

  const stepsXml = steps
    .map((s, idx) => {
      const x = startX + idx * (cardW + gap);
      const y = 122;
      const h = 212;
      const border = s.isGate ? t.goldBright : t.borderStrong;
      const bg = s.isGate ? t.pillGoldBg : t.bgSurface;
      const topBar = s.isGate ? t.goldBright : t.violet;
      const pillTone = s.isGate ? "gold" : "violet";

      const gatePulse = s.isGate
        ? `<rect x="-3" y="-3" width="${cardW + 6}" height="${h + 6}" rx="10" fill="none" stroke="${t.goldBright}" stroke-width="1.4" opacity="0.55">
            <animate attributeName="opacity" values="0.2;0.8;0.2" dur="2.6s" repeatCount="indefinite"/>
          </rect>`
        : "";

      const arrow =
        idx < steps.length - 1
          ? `<line x1="${x + cardW}" y1="${y + h / 2}" x2="${x + cardW + gap - 6}" y2="${y + h / 2}" stroke="${
              idx === 1 || idx === 2 ? t.goldBright : t.violetBright
            }" stroke-width="2" stroke-dasharray="5 4">
              <animate attributeName="stroke-dashoffset" from="18" to="0" dur="1.6s" repeatCount="indefinite"/>
            </line>
            <polygon points="${x + cardW + gap},${y + h / 2} ${x + cardW + gap - 8},${y + h / 2 - 5} ${x + cardW + gap - 8},${y + h / 2 + 5}" fill="${
              idx === 1 || idx === 2 ? t.goldBright : t.violetBright
            }"/>`
          : "";

      return `
    ${arrow}
    <g transform="translate(${x}, ${y})">
      ${gatePulse}
      <rect width="${cardW}" height="${h}" rx="8" fill="${bg}" stroke="${border}" stroke-width="${s.isGate ? "2" : "1.2"}"/>
      <rect x="0" y="0" width="${cardW}" height="4" rx="2" fill="${topBar}"/>
      <text x="14" y="28" font-family="${FONT_MONO}" font-size="12" font-weight="700" fill="${s.isGate ? t.goldBright : t.violetBright}">[STEP ${s.num}]</text>
      <text x="14" y="54" font-family="${FONT_DISPLAY}" font-size="16.5" font-weight="800" fill="${t.textPrimary}">${s.title}</text>
      <text x="14" y="76" font-family="${FONT_MONO}" font-size="12" fill="${s.isGate ? t.gold : t.textMuted}">${escXml(s.sub)}</text>
      <line x1="14" y1="90" x2="${cardW - 14}" y2="90" stroke="${t.borderSubtle}" stroke-width="0.9"/>
      <text x="14" y="114" font-family="${FONT_DISPLAY}" font-size="12.5" fill="${t.textSecondary}">&#8226; ${escXml(s.b1)}</text>
      <text x="14" y="134" font-family="${FONT_DISPLAY}" font-size="12.5" fill="${t.textSecondary}">&#8226; ${escXml(s.b2)}</text>
      <text x="14" y="154" font-family="${FONT_DISPLAY}" font-size="12.5" fill="${t.textSecondary}">&#8226; ${escXml(s.b3)}</text>
      ${renderStatusPill(t, 14, 174, s.tag, pillTone, cardW - 28)}
    </g>`;
    })
    .join("");

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 396" width="100%" role="img" aria-label="CampVion Project 55 — 5-Step Human-in-the-Loop State Machine">
  ${renderDeckFrame(t, 1200, 396, id)}
  ${renderPanelHeader(t, "CAMPVION (PROJECT 55) // HUMAN-IN-THE-LOOP WORKFLOW", "NEXT.JS · PYTHON · FASTAPI · SQLITE STATE SERIALIZATION · EXECUTION TRACE", "VERIFIED PROTOTYPE", 1200)}
  ${stepsXml}
  <text x="48" y="368" font-family="${FONT_MONO}" font-size="12" fill="${t.textMuted}">SAFETY INVARIANT: CONSEQUENTIAL TOOL CALLS HALT AT STEP 03 UNTIL EXPLICIT OPERATOR SIGN-OFF</text>
  <text x="1152" y="368" text-anchor="end" font-family="${FONT_MONO}" font-size="12" font-weight="700" fill="${t.gold}">HITL GATE ENFORCED</text>
</svg>`;
}

// ============================================================================
// 7. TECH STACK MONOCHROME GRID (1200x616)
// ============================================================================
function iconGlyph(key, strokeColor, fillColor) {
  switch (key) {
    case "Python":
      return `<path d="M9 3h6a3 3 0 0 1 3 3v4H8a2 2 0 0 0-2 2v3H4a2 2 0 0 1-2-2V9a3 3 0 0 1 3-3h4V3Zm6 18H9a3 3 0 0 1-3-3v-4h10a2 2 0 0 0 2-2V9h2a2 2 0 0 1 2 2v4a3 3 0 0 1-3 3h-4v3Z" fill="none" stroke="${strokeColor}" stroke-width="1.7" stroke-linejoin="round"/><circle cx="10.5" cy="6.2" r="1" fill="${fillColor}"/><circle cx="13.5" cy="17.8" r="1" fill="${fillColor}"/>`;
    case "Groq":
      return `<rect x="4" y="4" width="16" height="16" rx="4" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M15 9.5A3.5 3.5 0 1 0 15.5 13H12v-2h4.5" fill="none" stroke="${fillColor}" stroke-width="1.8" stroke-linecap="round"/>`;
    case "Gemini":
      return `<path d="M12 2.5C12.9 7.8 16.2 11.1 21.5 12C16.2 12.9 12.9 16.2 12 21.5C11.1 16.2 7.8 12.9 2.5 12C7.8 11.1 11.1 7.8 12 2.5Z" fill="none" stroke="${fillColor}" stroke-width="1.7" stroke-linejoin="round"/>`;
    case "FastAPI":
      return `<circle cx="12" cy="12" r="9" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M13 6.5L8.5 13h3.5l-1 4.5L15.5 11H12l1-4.5Z" fill="${fillColor}"/>`;
    case "Node.js":
      return `<polygon points="12,2.5 20.5,7.2 20.5,16.8 12,21.5 3.5,16.8 3.5,7.2" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M9.5 15V9l5 6V9" fill="none" stroke="${fillColor}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>`;
    case "Express":
      return `<path d="M3.5 12h7.5M3.5 8h7.5a3 3 0 0 1 0 4M3.5 16h8.5M14 8l6.5 8M20.5 8L14 16" fill="none" stroke="${strokeColor}" stroke-width="1.7" stroke-linecap="round"/>`;
    case "Socket.io":
      return `<circle cx="12" cy="12" r="9" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M13.5 6.5L8.5 12h4l-2 5.5L16 11.5h-4l1.5-5Z" fill="${fillColor}"/>`;
    case "MySQL":
    case "SQLite":
      return `<ellipse cx="12" cy="6.2" rx="7.5" ry="2.8" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M4.5 6.2v11.6c0 1.55 3.36 2.8 7.5 2.8s7.5-1.25 7.5-2.8V6.2M4.5 12c0 1.55 3.36 2.8 7.5 2.8s7.5-1.25 7.5-2.8" fill="none" stroke="${fillColor}" stroke-width="1.5"/>`;
    case "Supabase":
      return `<path d="M13.2 3L5.5 13.4h6.2l-.9 7.6 7.7-10.4h-6.2l.9-7.6Z" fill="none" stroke="${fillColor}" stroke-width="1.7" stroke-linejoin="round"/>`;
    case "TypeScript":
      return `<rect x="3.5" y="3.5" width="17" height="17" rx="3" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M6.5 10.5h5M9 10.5v7M17.2 11.4c-.5-.6-1.3-.9-2.2-.9-1.2 0-2 .6-2 1.5 0 2.1 4.4 1.2 4.4 3.6 0 1.1-.9 1.9-2.3 1.9-1.1 0-2-.4-2.6-1.1" fill="none" stroke="${fillColor}" stroke-width="1.6" stroke-linecap="round"/>`;
    case "React":
      return `<ellipse cx="12" cy="12" rx="9.5" ry="3.8" fill="none" stroke="${strokeColor}" stroke-width="1.4"/><ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(60 12 12)" fill="none" stroke="${strokeColor}" stroke-width="1.4"/><ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(120 12 12)" fill="none" stroke="${strokeColor}" stroke-width="1.4"/><circle cx="12" cy="12" r="2" fill="${fillColor}"/>`;
    case "Next.js":
      return `<circle cx="12" cy="12" r="9" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M8.5 16V8.5l8 9.5M15.5 8.5v4.5" fill="none" stroke="${fillColor}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>`;
    case "Vite":
      return `<polygon points="12,20.5 4,5.5 12,8.5 20,5.5" fill="none" stroke="${strokeColor}" stroke-width="1.7" stroke-linejoin="round"/><path d="M12.8 4L10 11h3l-1 5 4.2-6.5H13l-.2-5.5Z" fill="${fillColor}"/>`;
    case "Three.js / R3F":
      return `<polygon points="12,3 20.5,18.5 3.5,18.5" fill="none" stroke="${strokeColor}" stroke-width="1.7" stroke-linejoin="round"/><polygon points="12,18.5 7.8,10.8 16.2,10.8" fill="none" stroke="${fillColor}" stroke-width="1.4" stroke-linejoin="round"/>`;
    case "GLSL":
      return `<polygon points="12,3 20,7.5 20,16.5 12,21 4,16.5 4,7.5" fill="none" stroke="${strokeColor}" stroke-width="1.6"/><path d="M12 3v9l8 4.5M12 12l-8 4.5" fill="none" stroke="${fillColor}" stroke-width="1.5"/>`;
    case "Zustand":
      return `<rect x="4" y="5" width="16" height="5.5" rx="2" fill="none" stroke="${strokeColor}" stroke-width="1.6"/><rect x="4" y="13.5" width="16" height="5.5" rx="2" fill="none" stroke="${fillColor}" stroke-width="1.6"/><circle cx="8" cy="7.7" r="1" fill="${fillColor}"/><circle cx="16" cy="16.2" r="1" fill="${fillColor}"/>`;
    case "GSAP":
      return `<path d="M4 17c3.5 0 4.5-10 8-10s4.5 10 8 10" fill="none" stroke="${fillColor}" stroke-width="1.8" stroke-linecap="round"/><circle cx="4" cy="17" r="1.5" fill="${strokeColor}"/><circle cx="12" cy="7" r="1.5" fill="${strokeColor}"/><circle cx="20" cy="17" r="1.5" fill="${strokeColor}"/>`;
    case "Framer Motion":
      return `<polygon points="5,3.5 19,3.5 19,10 12,10" fill="none" stroke="${strokeColor}" stroke-width="1.6" stroke-linejoin="round"/><polygon points="5,10 12,10 19,16.5 5,16.5" fill="none" stroke="${fillColor}" stroke-width="1.6" stroke-linejoin="round"/><polygon points="5,16.5 12,16.5 12,21" fill="${fillColor}"/>`;
    case "Docker":
      return `<rect x="4" y="11" width="16" height="6" rx="2" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M7 11V8h3v3M10 11V6h3v5M13 11V8h3v3" fill="none" stroke="${fillColor}" stroke-width="1.5"/>`;
    case "Git":
      return `<circle cx="7" cy="6" r="2.2" fill="none" stroke="${fillColor}" stroke-width="1.7"/><circle cx="7" cy="18" r="2.2" fill="none" stroke="${fillColor}" stroke-width="1.7"/><circle cx="17" cy="10" r="2.2" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M7 8.2v7.6M7 14c0-3 10-1.5 10-1.8" fill="none" stroke="${strokeColor}" stroke-width="1.7"/>`;
    case "GitHub Actions":
      return `<circle cx="12" cy="12" r="8.5" fill="none" stroke="${strokeColor}" stroke-width="1.6"/><polygon points="10,8.2 16.5,12 10,15.8" fill="${fillColor}"/>`;
    case "WSL2":
      return `<rect x="3.5" y="4.5" width="17" height="15" rx="2.5" fill="none" stroke="${strokeColor}" stroke-width="1.7"/><path d="M7.5 9.5l3 2.5-3 2.5M12.5 15h4" fill="none" stroke="${fillColor}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>`;
    default:
      return `<circle cx="12" cy="12" r="7" fill="none" stroke="${fillColor}" stroke-width="1.7"/>`;
  }
}

function renderTechTile(t, x, y, w, h, label, accentTone = "gold") {
  const strokeColor = accentTone === "gold" ? t.gold : t.violetBright;
  const fillColor = accentTone === "gold" ? t.goldBright : t.textPrimary;
  return `
  <g transform="translate(${x}, ${y})">
    <rect width="${w}" height="${h}" rx="7" fill="${t.bgInset}" stroke="${t.borderSubtle}" stroke-width="1.1"/>
    <g transform="translate(${Math.round(w / 2 - 12)}, 12)">
      ${iconGlyph(label, strokeColor, fillColor)}
    </g>
    <text x="${Math.round(w / 2)}" y="${h - 14}" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="13" font-weight="700" fill="${t.textPrimary}">${escXml(label)}</text>
  </g>`;
}

function buildTechStack(theme) {
  const t = theme;
  const id = `stack-${t.mode}`;

  const aiItems = ["Python", "Groq", "Gemini"];
  const infraItems = ["Docker", "Git", "GitHub Actions", "WSL2"];
  const backendItems = ["FastAPI", "Node.js", "Express", "Socket.io", "MySQL", "SQLite", "Supabase"];
  const frontendRow1 = ["TypeScript", "React", "Next.js", "Vite", "Three.js / R3F"];
  const frontendRow2 = ["GLSL", "Zustand", "GSAP", "Framer Motion"];

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 616" width="100%" role="img" aria-label="Technical Stack — AI/ML, Backend, Frontend/3D, and Infrastructure">
  ${renderDeckFrame(t, 1200, 616, id)}
  ${renderPanelHeader(t, "TECHNICAL STACK // PRODUCTION TOOLING", "MONOCHROME HARDWARE-TO-FRONTEND INVENTORY · 23 CORE TECHNOLOGIES", "STACK VERIFIED", 1200)}

  <!-- Group 1: AI / ML (Left Top) -->
  <g transform="translate(48, 118)">
    <rect width="460" height="122" rx="8" fill="${t.bgSurface}" stroke="${t.borderStrong}" stroke-width="1.2"/>
    <text x="16" y="25" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.gold}">[01] AI / ML &amp; INFERENCE</text>
    ${aiItems.map((name, i) => renderTechTile(t, 16 + i * 144, 38, 134, 70, name, "gold")).join("")}
  </g>

  <!-- Group 4: Infra and Tools (Right Top) -->
  <g transform="translate(528, 118)">
    <rect width="624" height="122" rx="8" fill="${t.bgSurface}" stroke="${t.borderSubtle}" stroke-width="1.2"/>
    <text x="16" y="25" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.violetBright}">[04] INFRASTRUCTURE &amp; TOOLING</text>
    ${infraItems.map((name, i) => renderTechTile(t, 16 + i * 150, 38, 140, 70, name, "violet")).join("")}
  </g>

  <!-- Group 2: Backend and Data (Middle Full Width) -->
  <g transform="translate(48, 256)">
    <rect width="1104" height="124" rx="8" fill="${t.bgSurface}" stroke="${t.borderSubtle}" stroke-width="1.2"/>
    <text x="16" y="25" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.gold}">[02] BACKEND SERVICES &amp; DATA PERSISTENCE</text>
    ${backendItems.map((name, i) => renderTechTile(t, 16 + i * 154, 38, 144, 72, name, "gold")).join("")}
  </g>

  <!-- Group 3: Frontend and 3D (Bottom Full Width, 2 Clean Subrows) -->
  <g transform="translate(48, 396)">
    <rect width="1104" height="196" rx="8" fill="${t.bgSurface}" stroke="${t.borderSubtle}" stroke-width="1.2"/>
    <text x="16" y="25" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="${t.violetBright}">[03] FRONTEND ARCHITECTURE &amp; SPATIAL 3D GRAPHICS</text>
    ${frontendRow1.map((name, i) => renderTechTile(t, 16 + i * 216, 38, 204, 68, name, "violet")).join("")}
    ${frontendRow2.map((name, i) => renderTechTile(t, 16 + i * 216, 114, 204, 68, name, "gold")).join("")}
  </g>
</svg>`;
}

// ============================================================================
// 8. FOOTER BANNER (1200x228)
// ============================================================================
function buildFooterBanner(theme) {
  const t = theme;
  const id = `footer-${t.mode}`;

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 228" width="100%" role="img" aria-label="Systems Over Demos — Debajit Goswami, Singularity Horizon Technologies">
  ${renderDeckFrame(t, 1200, 228, id)}

  <!-- Animated Gold-Violet Divider Beam -->
  <line x1="120" y1="46" x2="1080" y2="46" stroke="url(#${id}-beam)" stroke-width="2"/>
  <circle cx="600" cy="46" r="4.5" fill="${t.goldBright}">
    <animate attributeName="r" values="3.5;6;3.5" dur="2.8s" repeatCount="indefinite"/>
  </circle>

  <!-- Closing Quote -->
  <text x="600" y="96" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="19" font-style="italic" font-weight="600" fill="${t.textPrimary}">
    &quot;The founder is the architect. The company is the venture. The software is the engineering proof.&quot;
  </text>

  <!-- Axiom and Sign-off -->
  <text x="600" y="136" text-anchor="middle" font-family="${FONT_DISPLAY}" font-size="15" font-weight="900" letter-spacing="3" fill="${t.gold}">
    SYSTEMS OVER DEMOS.  &#8226;  DEBAJIT GOSWAMI  &#8226;  FOUNDER &amp; CEO
  </text>
  <text x="600" y="162" text-anchor="middle" font-family="${FONT_MONO}" font-size="12.5" letter-spacing="1.8" fill="${t.textSecondary}">
    SINGULARITY HORIZON TECHNOLOGIES PVT. LTD. (SiHo)  &#8226;  PUNJAB, INDIA
  </text>

  <line x1="48" y1="180" x2="1152" y2="180" stroke="${t.borderSubtle}" stroke-width="0.9"/>
  <g font-family="${FONT_MONO}" font-size="12" letter-spacing="1.2" fill="${t.textMuted}">
    <text x="48" y="202">SELF-HOSTED SVG ENGINE // DARK &amp; LIGHT ADAPTIVE</text>
    <text x="1152" y="202" text-anchor="end">ZERO THIRD-PARTY TRACKERS · LIVE GRAPHQL TELEMETRY</text>
  </g>
</svg>`;
}

// ============================================================================
// BUILD ALL STATIC ASSETS
// ============================================================================
const generated = [];
for (const mode of ["dark", "light"]) {
  const theme = THEMES[mode];
  generated.push(writeSvg(`hero-banner-${mode}.svg`, buildHeroBanner(theme)));
  for (const item of DOCK_ITEMS) {
    generated.push(writeSvg(`dock-${item.key}-${mode}.svg`, buildDockButton(theme, item)));
  }
  generated.push(writeSvg(`founder-card-${mode}.svg`, buildFounderCard(theme)));
  generated.push(writeSvg(`ecosystem-map-${mode}.svg`, buildEcosystemMap(theme)));
  generated.push(writeSvg(`orion-architecture-${mode}.svg`, buildOrionArchitecture(theme)));
  generated.push(writeSvg(`campvion-workflow-${mode}.svg`, buildCampvionWorkflow(theme)));
  generated.push(writeSvg(`tech-stack-${mode}.svg`, buildTechStack(theme)));
  generated.push(writeSvg(`footer-banner-${mode}.svg`, buildFooterBanner(theme)));
}

console.log(`Generated ${generated.length} static SVG files in /assets.`);
