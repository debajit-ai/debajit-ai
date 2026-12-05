/**
 * Royal Command Deck — Shared Design System Tokens & SVG Primitives
 * Zero blue, zero cyan, zero green. Strict dark/light WCAG-safe contrast.
 */

export const FONT_DISPLAY =
  "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif";
export const FONT_MONO =
  "ui-monospace, 'SFMono-Regular', 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace";

export const THEMES = {
  dark: {
    mode: "dark",
    bgVoid: "#05030A",
    bgDeep: "#0B0714",
    bgSurface: "#120C21",
    bgSurfaceAlt: "#18102C",
    bgInset: "#080510",

    gridStroke: "#261847",
    gridOpacity: "0.32",
    borderSubtle: "#2D1C54",
    borderStrong: "#4B1FA8",
    borderViolet: "#7C3AED",

    gold: "#D4AF37",
    goldBright: "#F5D06F",
    goldMuted: "#9F8028",
    goldFill: "#261D09",
    goldFillOpacity: "0.85",

    violet: "#7C3AED",
    violetDeep: "#4B1FA8",
    violetBright: "#A78BFA",
    violetSoft: "#C4B5FD",
    violetFill: "#20133D",

    textPrimary: "#F4EFE6",
    textSecondary: "#C8BEDF",
    textMuted: "#9A92B5",

    pillGoldText: "#F5D06F",
    pillGoldBg: "#261D09",
    pillGoldBorder: "#D4AF37",

    pillVioletText: "#DDD6FE",
    pillVioletBg: "#221442",
    pillVioletBorder: "#7C3AED",

    pillMutedText: "#B8B0CE",
    pillMutedBg: "#171224",
    pillMutedBorder: "#534873",

    heatmap: ["#120C21", "#3B1B7A", "#7C3AED", "#B68E28", "#F5D06F"],
    snakeHead: "#F5D06F",
    snakeTail: ["#D4AF37", "#A78BFA", "#7C3AED", "#4B1FA8"],
    ambientGlowOpacity: "0.36",
  },
  light: {
    mode: "light",
    bgVoid: "#FAF7F2",
    bgDeep: "#FFFFFF",
    bgSurface: "#F6F1FC",
    bgSurfaceAlt: "#EFE8FA",
    bgInset: "#F2ECF8",

    gridStroke: "#DDD3EE",
    gridOpacity: "0.55",
    borderSubtle: "#D7C9EE",
    borderStrong: "#7C3AED",
    borderViolet: "#4B1FA8",

    gold: "#7D5B07",
    goldBright: "#B88E1E",
    goldMuted: "#684A05",
    goldFill: "#FBF3DC",
    goldFillOpacity: "0.95",

    violet: "#6D28D9",
    violetDeep: "#4B1FA8",
    violetBright: "#5B21B6",
    violetSoft: "#4B1FA8",
    violetFill: "#EFE9FC",

    textPrimary: "#140E1F",
    textSecondary: "#3A2F52",
    textMuted: "#5B5273",

    pillGoldText: "#755509",
    pillGoldBg: "#FBF3DC",
    pillGoldBorder: "#B88E1E",

    pillVioletText: "#4B1FA8",
    pillVioletBg: "#EFE9FC",
    pillVioletBorder: "#7C3AED",

    pillMutedText: "#4E4666",
    pillMutedBg: "#ECE8F3",
    pillMutedBorder: "#8D84A8",

    heatmap: ["#ECE7F4", "#D3BEF5", "#8B5CF6", "#C89B24", "#8A650C"],
    snakeHead: "#8A650C",
    snakeTail: ["#B88E1E", "#6D28D9", "#4B1FA8", "#9A92B5"],
    ambientGlowOpacity: "0.14",
  },
};

export function escXml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

/**
 * Word-wraps plain text into maxLines lines of up to maxChars characters.
 */
export function wrapText(text, maxChars, maxLines = 2) {
  const words = String(text ?? "").trim().split(/\s+/).filter(Boolean);
  if (words.length === 0) return [];
  const out = [];
  let line = "";
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const next = line ? `${line} ${w}` : w;
    if (next.length <= maxChars) {
      line = next;
    } else {
      if (line) out.push(line);
      if (out.length === maxLines - 1) {
        let tail = words.slice(i).join(" ");
        if (tail.length > maxChars) {
          tail = tail.slice(0, Math.max(1, maxChars - 1)).trimEnd() + "…";
        }
        out.push(tail);
        return out;
      }
      line = w.length > maxChars ? w.slice(0, maxChars - 1) + "…" : w;
    }
  }
  if (line) out.push(line);
  return out.slice(0, maxLines);
}

/**
 * Shared outer deck shell: background, subtle grid, royal violet radial glow,
 * outer hairline borders, and 4 imperial gold corner brackets.
 */
export function renderDeckFrame(theme, width, height, idPrefix, options = {}) {
  const t = theme;
  const pad = options.pad ?? 16;
  const radius = options.radius ?? 10;
  const gridStep = options.gridStep ?? 32;
  const showGrid = options.showGrid ?? true;
  const bLen = options.bracketLen ?? 24;
  const bOff = pad - 4;

  return `
  <defs>
    <linearGradient id="${idPrefix}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="${t.bgVoid}"/>
      <stop offset="50%" stop-color="${t.bgDeep}"/>
      <stop offset="100%" stop-color="${t.bgVoid}"/>
    </linearGradient>
    <radialGradient id="${idPrefix}-glow" cx="50%" cy="35%" r="60%">
      <stop offset="0%" stop-color="${t.violet}" stop-opacity="${t.ambientGlowOpacity}"/>
      <stop offset="55%" stop-color="${t.violetDeep}" stop-opacity="${t.mode === "dark" ? "0.14" : "0.06"}"/>
      <stop offset="100%" stop-color="${t.bgVoid}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="${idPrefix}-royal" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="${t.violetDeep}"/>
      <stop offset="100%" stop-color="${t.violet}"/>
    </linearGradient>
    <linearGradient id="${idPrefix}-gold-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="${t.goldBright}"/>
      <stop offset="55%" stop-color="${t.gold}"/>
      <stop offset="100%" stop-color="${t.goldMuted}"/>
    </linearGradient>
    <linearGradient id="${idPrefix}-beam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="${t.violet}" stop-opacity="0"/>
      <stop offset="25%" stop-color="${t.violet}" stop-opacity="0.85"/>
      <stop offset="50%" stop-color="${t.goldBright}" stop-opacity="1"/>
      <stop offset="75%" stop-color="${t.violet}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="${t.violet}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="${idPrefix}-grid" width="${gridStep}" height="${gridStep}" patternUnits="userSpaceOnUse">
      <path d="M ${gridStep} 0 L 0 0 0 ${gridStep}" fill="none" stroke="${t.gridStroke}" stroke-width="0.75" stroke-opacity="${t.gridOpacity}"/>
    </pattern>
    <filter id="${idPrefix}-softglow" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    ${options.extraDefs ?? ""}
  </defs>

  <rect width="${width}" height="${height}" rx="${radius + 2}" fill="url(#${idPrefix}-bg)"/>
  ${showGrid ? `<rect width="${width}" height="${height}" rx="${radius + 2}" fill="url(#${idPrefix}-grid)"/>` : ""}
  <rect width="${width}" height="${height}" rx="${radius + 2}" fill="url(#${idPrefix}-glow)"/>

  <!-- Double hairline chassis -->
  <rect x="${pad}" y="${pad}" width="${width - pad * 2}" height="${height - pad * 2}" rx="${radius}" fill="none" stroke="${t.borderSubtle}" stroke-width="1.2"/>
  <rect x="${pad + 4}" y="${pad + 4}" width="${width - (pad + 4) * 2}" height="${height - (pad + 4) * 2}" rx="${Math.max(4, radius - 3)}" fill="none" stroke="${t.violet}" stroke-width="0.6" stroke-opacity="0.35"/>

  <!-- Imperial Gold Corner Brackets -->
  <path d="M ${bOff} ${bOff + bLen} L ${bOff} ${bOff} L ${bOff + bLen} ${bOff}" fill="none" stroke="${t.gold}" stroke-width="2" stroke-linecap="square"/>
  <circle cx="${bOff}" cy="${bOff}" r="2.5" fill="${t.goldBright}"/>

  <path d="M ${width - bOff - bLen} ${bOff} L ${width - bOff} ${bOff} L ${width - bOff} ${bOff + bLen}" fill="none" stroke="${t.gold}" stroke-width="2" stroke-linecap="square"/>
  <circle cx="${width - bOff}" cy="${bOff}" r="2.5" fill="${t.goldBright}"/>

  <path d="M ${bOff} ${height - bOff - bLen} L ${bOff} ${height - bOff} L ${bOff + bLen} ${height - bOff}" fill="none" stroke="${t.gold}" stroke-width="2" stroke-linecap="square"/>
  <circle cx="${bOff}" cy="${height - bOff}" r="2.5" fill="${t.goldBright}"/>

  <path d="M ${width - bOff - bLen} ${height - bOff} L ${width - bOff} ${height - bOff} L ${width - bOff} ${height - bOff - bLen}" fill="none" stroke="${t.gold}" stroke-width="2" stroke-linecap="square"/>
  <circle cx="${width - bOff}" cy="${height - bOff}" r="2.5" fill="${t.goldBright}"/>
`;
}

/**
 * Standard panel header strip at y=44..92 on 1200px canvases.
 */
export function renderPanelHeader(theme, title, subtitle, rightChip, width = 1200) {
  const t = theme;
  const chipWidth = Math.max(150, rightChip.length * 8.2 + 34);
  const chipX = width - 48 - chipWidth;
  return `
  <g transform="translate(48, 48)">
    <polygon points="8,2 16,10 8,18 0,10" fill="${t.gold}" />
    <polygon points="8,5 13,10 8,15 3,10" fill="${t.goldBright}" />
    <text x="28" y="16" font-family="${FONT_DISPLAY}" font-size="20" font-weight="800" letter-spacing="2.5" fill="${t.textPrimary}">${escXml(title)}</text>
    <text x="28" y="38" font-family="${FONT_MONO}" font-size="12.5" letter-spacing="1.2" fill="${t.textMuted}">${escXml(subtitle)}</text>
  </g>
  <g transform="translate(${chipX}, 48)">
    <rect width="${chipWidth}" height="32" rx="6" fill="${t.pillVioletBg}" stroke="${t.pillVioletBorder}" stroke-width="1"/>
    <circle cx="15" cy="16" r="4" fill="${t.gold}">
      <animate attributeName="opacity" values="0.45;1;0.45" dur="2.8s" repeatCount="indefinite"/>
    </circle>
    <text x="${26 + (chipWidth - 32) / 2}" y="20" text-anchor="middle" font-family="${FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.2" fill="${t.pillVioletText}">${escXml(rightChip)}</text>
  </g>
  <line x1="48" y1="100" x2="${width - 48}" y2="100" stroke="${t.borderSubtle}" stroke-width="1"/>
`;
}

/**
 * Status pill generator: tone = 'gold' | 'violet' | 'muted'
 */
export function renderStatusPill(theme, x, y, label, tone = "gold", pillWidth = null) {
  const t = theme;
  const map = {
    gold: { text: t.pillGoldText, bg: t.pillGoldBg, border: t.pillGoldBorder },
    violet: { text: t.pillVioletText, bg: t.pillVioletBg, border: t.pillVioletBorder },
    muted: { text: t.pillMutedText, bg: t.pillMutedBg, border: t.pillMutedBorder },
  };
  const c = map[tone] ?? map.muted;
  const w = pillWidth ?? Math.max(96, label.length * 8 + 26);
  return `
  <g transform="translate(${x}, ${y})">
    <rect width="${w}" height="24" rx="4" fill="${c.bg}" stroke="${c.border}" stroke-width="1"/>
    <text x="${w / 2}" y="16" text-anchor="middle" font-family="${FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="0.8" fill="${c.text}">${escXml(label)}</text>
  </g>
`;
}
