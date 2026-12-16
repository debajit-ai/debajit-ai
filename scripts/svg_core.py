"""
Shared Crimson / Pure-Black / Royal-Gold Pixel-Boot SVG Core (v6 Elite).
Hard constraints enforced:
  - Pure black (#000000) baked into every SVG (renders identically on dark and light GitHub themes)
  - Deep crimson/blood red (#b0002a .. #ff1f3d) + royal gold (#d4af37 / #f5d06f) + off-white (#e8e8e8)
  - ABSOLUTELY NO BLUE AND NO GREEN ANYWHERE
  - ZERO sweeping scan lines, beams, or travelling waves (only faint static CRT texture)
  - Zero <script>, zero external fonts/URLs/images
  - Shared CSS delay-bucket classes (48-64 buckets) + per-color keyframes keep every SVG < 300 KB
  - Respects @media (prefers-reduced-motion: reduce) with a calm static final state
"""

import html
import re
import xml.etree.ElementTree as ET

# Strict palette (zero blue, zero green)
BG_BLACK = "#000000"
BG_CARD = "#080305"
BG_TILE = "#0b0406"
BORDER_DIM = "#22050b"
BORDER_MID = "#4a0818"
BORDER_RED = "#8f0022"

RED_0 = "#140508"    # empty / lowest grid cell
RED_1 = "#4a0011"    # low
RED_2 = "#82001e"    # mid-low
RED_3 = "#b0002a"    # crimson core
RED_4 = "#dc0a2d"    # bright crimson
RED_5 = "#ff1f3d"    # neon blood red
RED_HOT = "#ff5c72"  # hot crimson spark

EMBER_DARK = "#36000c"   # dark ember ignition stage
EMBER_MID = "#6b0019"    # warm ember rise
FLASH_HOT = "#fff4ee"    # brief crimson-white hot flash (R > G > B, zero blue)
FLASH_GOLD = "#f5d06f"   # royal gold afterglow flash

GOLD = "#d4af37"
GOLD_BRIGHT = "#f5d06f"
GOLD_DIM = "#8a6d1c"

TEXT_WHITE = "#e8e8e8"
TEXT_SOFT = "#c4b6b9"
TEXT_MUTED = "#7d6b6f"

FONT_MONO = "'Courier New', Courier, ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace"

# Chunky 5x7 uppercase bitmap font for pixel-block hero typography ("DEBAJIT")
PIXEL_FONT_5X7 = {
    "D": [
        "11110",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "11110",
    ],
    "E": [
        "11111",
        "10000",
        "10000",
        "11110",
        "10000",
        "10000",
        "11111",
    ],
    "B": [
        "11110",
        "10001",
        "10001",
        "11110",
        "10001",
        "10001",
        "11110",
    ],
    "A": [
        "01110",
        "10001",
        "10001",
        "11111",
        "10001",
        "10001",
        "10001",
    ],
    "J": [
        "00111",
        "00010",
        "00010",
        "00010",
        "10010",
        "10010",
        "01100",
    ],
    "I": [
        "11111",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "11111",
    ],
    "T": [
        "11111",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
    ],
    " ": [
        "00000",
        "00000",
        "00000",
        "00000",
        "00000",
        "00000",
        "00000",
    ],
}


def esc(text: object) -> str:
    """XML-safe text escaping."""
    return html.escape(str(text if text is not None else ""), quote=True)


def wrap_lines(text: str, max_chars: int = 50, max_lines: int = 2) -> list[str]:
    words = str(text or "").strip().split()
    if not words:
        return []
    lines: list[str] = []
    cur = ""
    for idx, w in enumerate(words):
        cand = f"{cur} {w}" if cur else w
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            if len(lines) == max_lines - 1:
                tail = " ".join(words[idx:])
                if len(tail) > max_chars:
                    tail = tail[: max(1, max_chars - 3)].rstrip() + "..."
                lines.append(tail)
                return lines
            cur = w if len(w) <= max_chars else w[: max_chars - 3] + "..."
    if cur:
        lines.append(cur)
    return lines[:max_lines]


# ============================================================================
# CRT STATIC SURFACE (PURE BLACK + VERY FAINT STATIC SCANLINE TEXTURE ONLY)
# ============================================================================
def crt_defs(prefix: str, include_noise: bool = False) -> str:
    """Pure black CRT static scanline texture and optional very faint grain (no moving lines)."""
    noise_filter = ""
    if include_noise:
        noise_filter = f"""
    <filter id="{prefix}-noise" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix type="matrix" values="0.30 0 0 0 0.05  0 0.02 0 0 0  0 0 0.03 0 0  0 0 0 0.045 0" in="n"/>
    </filter>"""
    return f"""
    <pattern id="{prefix}-scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ff1f3d" fill-opacity="0.024"/>
      <rect y="2" width="4" height="1" fill="#000000" fill-opacity="0.26"/>
    </pattern>{noise_filter}"""


def crt_backdrop(
    prefix: str,
    width: int,
    height: int,
    border: bool = True,
    noise: bool = False,
    corner_ticks: bool = False,
) -> str:
    """
    Baked pure black (#000000) surface with ultra-faint static scanline texture.
    Border starts as a subtle dark-red hairline (~5-8% presence) so panels boot cleanly from black.
    """
    parts = [
        f'<rect width="{width}" height="{height}" fill="{BG_BLACK}"/>',
        f'<rect width="{width}" height="{height}" fill="url(#{prefix}-scan)"/>',
    ]
    if noise:
        parts.append(f'<rect width="{width}" height="{height}" filter="url(#{prefix}-noise)" opacity="0.65"/>')
    if border:
        parts.append(
            f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" '
            f'fill="none" stroke="{RED_5}" stroke-width="1" stroke-opacity="0.08"/>'
        )
    if corner_ticks:
        parts.append(
            f'<rect x="1" y="1" width="8" height="2" fill="{RED_5}" fill-opacity="0.5"/>'
            f'<rect x="1" y="1" width="2" height="8" fill="{RED_5}" fill-opacity="0.5"/>'
            f'<rect x="{width - 9}" y="1" width="8" height="2" fill="{GOLD}" fill-opacity="0.5"/>'
            f'<rect x="{width - 3}" y="1" width="2" height="8" fill="{GOLD}" fill-opacity="0.5"/>'
            f'<rect x="1" y="{height - 3}" width="8" height="2" fill="{GOLD}" fill-opacity="0.5"/>'
            f'<rect x="1" y="{height - 9}" width="2" height="8" fill="{GOLD}" fill-opacity="0.5"/>'
            f'<rect x="{width - 9}" y="{height - 3}" width="8" height="2" fill="{RED_5}" fill-opacity="0.5"/>'
            f'<rect x="{width - 3}" y="{height - 9}" width="2" height="8" fill="{RED_5}" fill-opacity="0.5"/>'
        )
    return "\n  ".join(parts)


# ============================================================================
# PIXEL-BOOT ENGINE: BELL-CURVE CRESCENDO + EMBER -> HOT FLASH -> SETTLE
# ============================================================================
def crescendo_delay(bucket_idx: int, num_buckets: int, t_start: float = 0.15, t_span: float = 5.45) -> float:
    """
    Maps bucket_idx in [0, num_buckets-1] onto a bell-density arrival schedule:
      - Early phase: sparse isolated cells igniting across the black canvas
      - Middle phase: accelerating crescendo of scattered cells
      - Final phase: slow cinematic trickle to completion
    """
    u = bucket_idx / max(1, num_buckets - 1)
    x = 2.0 * u - 1.0  # [-1, 1]
    curve = 0.30 * u + 0.70 * (0.5 + 0.5 * (x * x * x))
    return round(t_start + curve * t_span, 2)


def pixel_boot_css(
    prefix: str,
    palette: list[str],
    num_buckets: int = 56,
    t_start: float = 0.15,
    t_span: float = 5.45,
    cell_dur: float = 0.68,
    flash_hot: str = FLASH_HOT,
    flash_gold: str = FLASH_GOLD,
    ember_color: str = EMBER_DARK,
) -> str:
    """
    Generates compact shared CSS for box-by-box boot:
      - .{prefix}-px : base invisible state + smooth cubic-bezier settle
      - .{prefix}-c{i} + @keyframes {prefix}-k{i} : invisible -> dim ember -> brief hot flash (~170ms) -> final fill
      - .{prefix}-d{b} : 48-64 shared bell-curve delay classes
    Only animates opacity and fill (zero per-cell filters).
    """
    lines: list[str] = [
        f".{prefix}-px {{ opacity: 0; animation-duration: {cell_dur:.2f}s; "
        f"animation-timing-function: cubic-bezier(0.22, 0.61, 0.36, 1); animation-fill-mode: forwards; }}"
    ]

    for i, final_hex in enumerate(palette):
        lines.append(f".{prefix}-c{i} {{ animation-name: {prefix}-k{i}; }}")
        lines.append(
            f"@keyframes {prefix}-k{i} {{"
            f"0%{{opacity:0;fill:{ember_color}}}"
            f"20%{{opacity:0.62;fill:{EMBER_MID}}}"
            f"42%{{opacity:1;fill:{flash_hot}}}"
            f"62%{{opacity:1;fill:{flash_gold}}}"
            f"100%{{opacity:1;fill:{final_hex}}}"
            f"}}"
        )

    for b in range(num_buckets):
        d = crescendo_delay(b, num_buckets, t_start=t_start, t_span=t_span)
        lines.append(f".{prefix}-d{b}{{animation-delay:{d:.2f}s}}")

    return "\n    ".join(lines)


def pixel_grid_pattern_def(
    pat_id: str,
    origin_x: int,
    origin_y: int,
    cell_w: int,
    cell_h: int,
    step_x: int,
    step_y: int,
    stroke_opacity: float = 0.065,
) -> str:
    """Compact ~170-byte <pattern> providing faint ~5% dark-red empty cell outlines at t=0s."""
    return (
        f'<pattern id="{pat_id}" x="{origin_x}" y="{origin_y}" width="{step_x}" height="{step_y}" patternUnits="userSpaceOnUse">'
        f'<rect x="0.4" y="0.4" width="{cell_w - 0.8:.1f}" height="{cell_h - 0.8:.1f}" '
        f'fill="#160206" fill-opacity="0.22" stroke="{RED_5}" stroke-width="0.7" stroke-opacity="{stroke_opacity:.3f}"/>'
        f"</pattern>"
    )


def shimmer_groups_css(prefix: str, post_boot_t: float = 6.6, n_groups: int = 6) -> str:
    """
    Slow, calm post-boot pulse/flicker classes (.{prefix}-sh0 .. .{prefix}-sh{n-1})
    applied to 4-8% of pixels via grouped <g> wrappers. Zero fast strobing.
    """
    durs = [3.8, 4.7, 5.4, 4.1, 5.9, 4.5, 5.1, 6.2]
    offsets = [0.0, 0.9, 1.8, 2.6, 0.4, 1.4, 2.2, 3.1]
    lines: list[str] = []
    for i in range(n_groups):
        dur = durs[i % len(durs)]
        dl = round(post_boot_t + offsets[i % len(offsets)], 2)
        lines.append(
            f".{prefix}-sh{i} {{ animation: {prefix}-shk{i % 3} {dur:.1f}s ease-in-out {dl:.2f}s infinite; }}"
        )
    lines.append(
        f"@keyframes {prefix}-shk0 {{ 0%, 76%, 100% {{ opacity: 1; }} 84% {{ opacity: 0.34; }} 92% {{ opacity: 1; }} }}"
    )
    lines.append(
        f"@keyframes {prefix}-shk1 {{ 0%, 68%, 100% {{ opacity: 1; }} 75% {{ opacity: 0.42; }} 81% {{ opacity: 0.95; }} 87% {{ opacity: 0.32; }} 94% {{ opacity: 1; }} }}"
    )
    lines.append(
        f"@keyframes {prefix}-shk2 {{ 0%, 80%, 100% {{ opacity: 1; }} 88% {{ opacity: 0.28; }} 96% {{ opacity: 1; }} }}"
    )
    return "\n    ".join(lines)


def cluster_glitch_css(
    prefix: str,
    step_x: int = 13,
    post_boot_t: float = 7.4,
    n_clusters: int = 2,
) -> str:
    """
    Brief post-boot micro-glitch every ~8.5-9.8s on tiny random clusters:
    1-cell horizontal offset + crimson/gold RGB-style split, snapping cleanly back.
    Zero travelling waves, zero blue.
    """
    durs = [8.6, 9.7, 9.1]
    delays = [post_boot_t, round(post_boot_t + 3.4, 2), round(post_boot_t + 6.1, 2)]
    dirs = [1, -1, 1]
    lines: list[str] = []
    for i in range(n_clusters):
        dur = durs[i % len(durs)]
        dl = delays[i % len(delays)]
        dx = step_x * dirs[i % len(dirs)]
        dx_r = -max(3, step_x // 2) * dirs[i % len(dirs)]
        dx_g = max(3, step_x // 2) * dirs[i % len(dirs)]
        lines.append(f".{prefix}-cl{i} {{ animation: {prefix}-clm{i} {dur:.1f}s steps(1, end) {dl:.2f}s infinite; }}")
        lines.append(
            f".{prefix}-cl{i}-r {{ opacity: 0; animation: {prefix}-clr{i} {dur:.1f}s steps(1, end) {dl:.2f}s infinite; }}"
        )
        lines.append(
            f".{prefix}-cl{i}-g {{ opacity: 0; animation: {prefix}-clg{i} {dur:.1f}s steps(1, end) {dl:.2f}s infinite; }}"
        )
        lines.append(
            f"@keyframes {prefix}-clm{i} {{"
            f"0%, 95.5%, 100% {{ transform: translate(0, 0); }}"
            f"96.2% {{ transform: translate({dx}px, 0); }}"
            f"98.0% {{ transform: translate({-dx // 2}px, 0); }}"
            f"99.0% {{ transform: translate(0, 0); }}"
            f"}}"
        )
        lines.append(
            f"@keyframes {prefix}-clr{i} {{"
            f"0%, 95.5%, 99.0%, 100% {{ opacity: 0; transform: translate(0, 0); }}"
            f"96.2% {{ opacity: 0.72; transform: translate({dx + dx_r}px, 0); }}"
            f"98.0% {{ opacity: 0.55; transform: translate({dx_r}px, -1px); }}"
            f"}}"
        )
        lines.append(
            f"@keyframes {prefix}-clg{i} {{"
            f"0%, 95.5%, 99.0%, 100% {{ opacity: 0; transform: translate(0, 0); }}"
            f"96.2% {{ opacity: 0.68; transform: translate({dx + dx_g}px, 0); }}"
            f"98.0% {{ opacity: 0.50; transform: translate({dx_g}px, 1px); }}"
            f"}}"
        )
    return "\n    ".join(lines)


def pixel_border_coords(
    x: int,
    y: int,
    w: int,
    h: int,
    cell: int = 4,
    step: int = 10,
) -> list[tuple[int, int, int]]:
    """
    Returns perimeter pixel-block coordinates (px, py, color_role) around rectangle (x, y, w, h).
    color_role: 0 = deep crimson, 1 = bright crimson, 2 = royal gold (corners/accents).
    """
    pts: list[tuple[int, int, int]] = []
    seen: set[tuple[int, int]] = set()

    def add(px: int, py: int, role: int) -> None:
        if (px, py) not in seen:
            seen.add((px, py))
            pts.append((px, py, role))

    right = x + w - cell
    bottom = y + h - cell

    # Corners in royal gold / bright crimson
    add(x, y, 2)
    add(right, y, 2)
    add(x, bottom, 2)
    add(right, bottom, 2)

    # Top and bottom edges
    cx = x + step
    idx = 0
    while cx < right - cell // 2:
        role = 1 if idx % 4 == 0 else 0
        add(cx, y, role)
        add(cx, bottom, 0 if idx % 3 else 1)
        cx += step
        idx += 1

    # Left and right edges
    cy = y + step
    idx = 0
    while cy < bottom - cell // 2:
        role = 1 if idx % 3 == 0 else 0
        add(x, cy, role)
        add(right, cy, role)
        cy += step
        idx += 1

    return pts


def fade_reveal_css(prefix: str, delay: float, dur: float = 0.85, cls: str = "txt") -> str:
    """Smooth cubic-bezier reveal for vector icons and text after their pixel frame boots."""
    return (
        f".{prefix}-{cls} {{ opacity: 0; animation: {prefix}-{cls}-in {dur:.2f}s "
        f"cubic-bezier(0.22, 0.61, 0.36, 1) {delay:.2f}s forwards; }}\n    "
        f"@keyframes {prefix}-{cls}-in {{ 0% {{ opacity: 0; }} 100% {{ opacity: 1; }} }}"
    )


def reduced_motion_css() -> str:
    return """
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation: none !important;
        transition: none !important;
      }
      .reveal-static, [class*="-px"], [class*="-epx"] { opacity: 1 !important; transform: none !important; }
      .glitch-ghost { display: none !important; }
    }"""


# ============================================================================
# TERMINAL SECTION HEADER (BOOTING PIXEL SQUARES + TYPING + GLITCH BURSTS)
# ============================================================================
def glitch_header_group(
    prefix: str,
    title: str,
    cmd: str,
    x: int = 16,
    y: int = 28,
    dur: float = 7.4,
    delay: float = 2.6,
    count_tag: str = "",
    line_width: int = 888,
    seed: int = 17,
) -> tuple[str, str]:
    """
    Returns (css, svg_markup) for a terminal-style section header:
      ■ <title>  <cmd>  [count_tag]
    Built with pixel-boot square blocks (bullet + segmented pixel underline booting in
    truly random order over ~5.0s, NO sweeping lines), smooth typing command, blinking cursor,
    and staggered crimson/gold glitch bursts.
    """
    import random

    rng = random.Random(seed + sum(ord(c) for c in prefix))
    cmd_x = x + 22 + len(title) * 11 + 16
    cmd_w = max(44, round(len(cmd) * 8.0) + 14)
    count_markup = ""
    count_end_x = cmd_x + round(len(cmd) * 7.9) + 6
    if count_tag:
        cx = cmd_x + round(len(cmd) * 7.9) + 10
        count_markup = (
            f'<text class="{prefix}-txt reveal-static" x="{cx}" y="{y}" font-family="{FONT_MONO}" font-size="13" '
            f'font-weight="700" fill="{GOLD}">{esc(count_tag)}</text>'
        )
        count_end_x = cx + round(len(count_tag) * 8.2) + 8

    # Build pixel-block bullet (3x3 micro squares) + pixel-block bottom rule
    hdr_palette = [RED_2, RED_4, RED_5, GOLD]
    num_buckets = 48
    boot_css = pixel_boot_css(
        f"{prefix}b",
        hdr_palette,
        num_buckets=num_buckets,
        t_start=0.10,
        t_span=4.60,
        cell_dur=0.58,
    )

    # Pixel blocks for bullet + bottom segmented pixel rule
    rule_y = y + 12
    px_cells: list[tuple[int, int, int, int, int]] = []  # (bx, by, w, h, cidx)
    # 3x3 pixel bullet at (x, y-12)
    for br in range(3):
        for bc in range(3):
            cidx = 3 if (br == 1 and bc == 1) else (2 if (br + bc) % 2 == 0 else 1)
            px_cells.append((x + bc * 4, y - 12 + br * 4, 3, 3, cidx))

    # Segmented pixel underline across line_width
    ux = x
    u_idx = 0
    while ux <= x + line_width - 5:
        if u_idx < 8:
            cidx = 2  # neon crimson lead pixels
        elif u_idx in (9, 10, 11):
            cidx = 3  # royal gold accent pixels
        else:
            cidx = 0  # deep crimson rail pixels
        px_cells.append((ux, rule_y, 5, 2, cidx))
        ux += 8
        u_idx += 1

    # Assign truly random bell-curve delay buckets
    b_indices = [rng.randrange(num_buckets) for _ in px_cells]
    # Keep ~5% of bottom pixels pulsing gently after boot
    sh_indices = set(rng.sample(range(len(px_cells)), max(2, len(px_cells) // 16)))

    base_rects: list[str] = []
    sh_buckets: dict[int, list[str]] = {0: [], 1: [], 2: []}
    outline_rects: list[str] = []
    for idx, (bx, by, bw, bh, cidx) in enumerate(px_cells):
        bi = b_indices[idx]
        fill = hdr_palette[cidx]
        outline_rects.append(
            f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="#180206" fill-opacity="0.35" '
            f'stroke="{RED_5}" stroke-width="0.4" stroke-opacity="0.07"/>'
        )
        rect_s = f'<rect class="{prefix}b-px {prefix}b-c{cidx} {prefix}b-d{bi}" x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{fill}"/>'
        if idx in sh_indices:
            sh_buckets[idx % 3].append(rect_s)
        else:
            base_rects.append(rect_s)

    sh_css = shimmer_groups_css(f"{prefix}b", post_boot_t=5.6, n_groups=3)
    txt_css = fade_reveal_css(prefix, delay=0.55, dur=0.75, cls="txt")

    css = f"""
    {boot_css}
    {sh_css}
    {txt_css}
    .{prefix}-g-red {{
      opacity: 0;
      animation: {prefix}-gr {dur}s steps(1, end) {delay}s infinite;
    }}
    .{prefix}-g-gold {{
      opacity: 0;
      animation: {prefix}-gg {dur}s steps(1, end) {delay}s infinite;
    }}
    .{prefix}-base {{
      animation: {prefix}-jit {dur}s steps(1, end) {delay}s infinite;
    }}
    @keyframes {prefix}-gr {{
      0%, 93%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      94% {{ opacity: 0.80; transform: translate(-3px, 0); }}
      95.5% {{ opacity: 0.65; transform: translate(3px, -1px); }}
      97% {{ opacity: 0; transform: translate(0, 0); }}
      98% {{ opacity: 0.72; transform: translate(-2px, 1px); }}
      99% {{ opacity: 0; transform: translate(0, 0); }}
    }}
    @keyframes {prefix}-gg {{
      0%, 93%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      94% {{ opacity: 0.72; transform: translate(3px, 0); }}
      95.5% {{ opacity: 0.58; transform: translate(-3px, 1px); }}
      97% {{ opacity: 0; transform: translate(0, 0); }}
      98% {{ opacity: 0.65; transform: translate(2px, -1px); }}
      99% {{ opacity: 0; transform: translate(0, 0); }}
    }}
    @keyframes {prefix}-jit {{
      0%, 93%, 100% {{ transform: translate(0, 0); }}
      94.5% {{ transform: translate(1px, 0); }}
      96% {{ transform: translate(-1px, 0); }}
      97.5% {{ transform: translate(0, 0); }}
    }}
    .{prefix}-cur {{
      animation: {prefix}-blink 1.05s steps(1, end) infinite;
    }}
    @keyframes {prefix}-blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      #{prefix}-cmd-clip rect {{ width: {cmd_w}px !important; }}
    }}"""

    cmd_markup = ""
    cursor_markup = ""
    clip_def = ""
    if cmd:
        clip_def = f"""
  <defs>
    <clipPath id="{prefix}-cmd-clip">
      <rect x="{cmd_x}" y="{y - 16}" width="0" height="22">
        <animate attributeName="width" from="0" to="{cmd_w}" dur="1.35s" begin="0.8s" calcMode="spline" keySplines="0.22 0.61 0.36 1" keyTimes="0;1" fill="freeze"/>
      </rect>
    </clipPath>
  </defs>"""
        cmd_markup = (
            f'<g clip-path="url(#{prefix}-cmd-clip)">'
            f'<text x="{cmd_x}" y="{y}" font-family="{FONT_MONO}" font-size="13" fill="{TEXT_MUTED}">{esc(cmd)}</text>'
            f"</g>"
        )
        cursor_end_x = count_end_x
        cursor_markup = (
            f'<g class="{prefix}-txt reveal-static">'
            f'<rect class="{prefix}-cur" x="{cmd_x}" y="{y - 12}" width="7" height="13" fill="{RED_5}">'
            f'<animate attributeName="x" from="{cmd_x}" to="{cursor_end_x}" dur="1.35s" begin="0.8s" calcMode="spline" keySplines="0.22 0.61 0.36 1" keyTimes="0;1" fill="freeze"/>'
            f"</rect></g>"
        )

    sh_markup = "\n  ".join(
        f'<g class="{prefix}b-sh{k}">{"".join(sh_buckets[k])}</g>' for k in range(3) if sh_buckets[k]
    )

    markup = f"""{clip_def}
  <g>{"".join(outline_rects)}</g>
  <g class="{prefix}-base">
    {"".join(base_rects)}
    {sh_markup}
    <text class="{prefix}-txt reveal-static" x="{x + 20}" y="{y}" font-family="{FONT_MONO}" font-size="16" font-weight="700" letter-spacing="1" fill="{TEXT_WHITE}">{esc(title)}</text>
  </g>
  <g class="glitch-ghost {prefix}-g-red">
    <text x="{x + 20}" y="{y}" font-family="{FONT_MONO}" font-size="16" font-weight="700" letter-spacing="1" fill="{RED_5}">{esc(title)}</text>
  </g>
  <g class="glitch-ghost {prefix}-g-gold">
    <text x="{x + 20}" y="{y}" font-family="{FONT_MONO}" font-size="16" font-weight="700" letter-spacing="1" fill="{GOLD}">{esc(title)}</text>
  </g>
  {cmd_markup}
  {count_markup}
  {cursor_markup}"""
    return css, markup


# ============================================================================
# STRICT GITHUB SVG AUDITOR
# ============================================================================
def check_svg_constraints(filename: str, svg_text: str, max_kb: int = 300) -> list[str]:
    """Audit SVG for strict XML validity, GitHub compatibility, zero blue/green, zero sweep beams, and reduced-motion."""
    issues: list[str] = []
    try:
        ET.fromstring(svg_text)
    except ET.ParseError as exc:
        issues.append(f"{filename}: invalid XML ({exc})")
    size_bytes = len(svg_text.encode("utf-8"))
    if size_bytes > max_kb * 1024:
        issues.append(f"{filename}: {size_bytes // 1024} KB exceeds {max_kb} KB limit")
    if re.search(r"<script\b", svg_text, re.I):
        issues.append(f"{filename}: contains forbidden <script> tag")
    if re.search(r"https?://", svg_text, re.I):
        non_ns = re.findall(r"https?://[^\s\"'<>]+", svg_text, re.I)
        bad_urls = [u for u in non_ns if "w3.org/" not in u]
        if bad_urls:
            issues.append(f"{filename}: contains external URLs {bad_urls}")
    if re.search(r"&(?!amp;|lt;|gt;|quot;|apos;|#\d+;|#x[0-9a-fA-F]+;)", svg_text):
        issues.append(f"{filename}: contains unescaped &")
    if "prefers-reduced-motion" not in svg_text:
        issues.append(f"{filename}: missing @media (prefers-reduced-motion: reduce)")
    for bad_token in ("scanbeam", "strk-scanner", "scan-sweep", "h-scanline"):
        if bad_token in svg_text:
            issues.append(f"{filename}: contains forbidden sweeping line token '{bad_token}'")

    # Strict NO-BLUE and NO-GREEN check across all 6-digit hex colors
    for hx in set(re.findall(r"#[0-9a-fA-F]{6}\b", svg_text)):
        r = int(hx[1:3], 16)
        g = int(hx[3:5], 16)
        b = int(hx[5:7], 16)
        if b > r + 10 or g > r + 10:
            issues.append(f"{filename}: forbidden blue/green/cyan color {hx} ({r},{g},{b})")
    return issues
