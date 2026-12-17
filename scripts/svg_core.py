"""
Shared Crimson / Pure-Black / Royal-Gold OLED Pixel-Boot SVG Core (v6 Elite).
Hard constraints enforced:
  - Pure OLED #000000 background across every SVG — NO gradients, NO filters/glows/haze, NO scanline bands
  - Empty/unlit cells are completely invisible (opacity: 0, zero faint outlines) — t=0s is 100% #000000 black
  - Each powering-on cell emits a small soft square halo behind it (pure <rect>, no SVG filters),
    flashes warm crimson/gold, then settles crisply to its final OLED color
  - Deep crimson/blood red (#b0002a .. #ff1f3d) + royal gold (#d4af37 / #f5d06f) + off-white (#e8e8e8)
  - ABSOLUTELY NO BLUE AND NO GREEN ANYWHERE
  - ZERO sweeping scan lines, beams, or travelling waves anywhere
  - Zero <script>, zero external fonts/URLs/images
  - Shared CSS delay-bucket classes (48-64 buckets) + per-color keyframes keep every SVG < 300 KB
  - Respects @media (prefers-reduced-motion: reduce) with a calm static final state
"""

import html
import random
import re
import xml.etree.ElementTree as ET

# Strict palette (pure OLED black surfaces + zero blue, zero green)
BG_BLACK = "#000000"
BG_CARD = "#000000"
BG_TILE = "#000000"
BORDER_DIM = "#26040c"
BORDER_MID = "#4a0818"
BORDER_RED = "#8f0022"

RED_0 = "#2a040c"    # dim crimson active pip
RED_1 = "#4a0011"    # low
RED_2 = "#82001e"    # mid-low
RED_3 = "#b0002a"    # crimson core
RED_4 = "#dc0a2d"    # bright crimson
RED_5 = "#ff1f3d"    # neon blood red
RED_HOT = "#ff5c72"  # hot crimson spark

EMBER_DARK = "#36000c"   # dark ember ignition stage
EMBER_MID = "#78001c"    # warm ember rise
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
# PURE OLED BLACK SURFACE (NO GRADIENTS, NO HAZE, NO BANDS, NO FILTERS)
# ============================================================================
def crt_defs(prefix: str, include_noise: bool = False) -> str:
    """Empty defs hook kept for API stability; zero patterns, zero filters, zero gradients."""
    return ""


def crt_backdrop(
    prefix: str,
    width: int,
    height: int,
    border: bool = False,
    noise: bool = False,
    corner_ticks: bool = False,
) -> str:
    """Strict pure OLED #000000 backdrop with ZERO tints, ZERO bands, ZERO border at t=0s."""
    return f'<rect width="{width}" height="{height}" fill="{BG_BLACK}"/>'


# ============================================================================
# OLED PIXEL-BOOT ENGINE: SLOW-BUILD CRESCENDO + LED HALO SQUARE -> SETTLE
# ============================================================================
def crescendo_delay(bucket_idx: int, num_buckets: int, t_start: float = 0.45, t_span: float = 5.75) -> float:
    """
    Maps uniform bucket_idx in [0, num_buckets-1] onto an OLED power-on schedule:
      - Early (0s..2s): only a handful of isolated LEDs ignite (buckets spread wide in time)
      - Middle (2s..4.8s): dense organic crescendo across the entire panel
      - Final (4.8s..6.2s): final cells trickle in smoothly
    """
    u = bucket_idx / max(1, num_buckets - 1)
    x = 2.0 * u - 1.0  # [-1, 1]
    curve = 0.46 * u + 0.54 * (0.5 + 0.5 * (x * x * x))
    return round(t_start + curve * t_span, 2)


def pixel_boot_css(
    prefix: str,
    palette: list[str],
    num_buckets: int = 56,
    t_start: float = 0.45,
    t_span: float = 5.75,
    cell_dur: float = 0.82,
    halo_peak: float = 0.36,
    flash_hot: str = FLASH_HOT,
    flash_gold: str = FLASH_GOLD,
    ember_color: str = EMBER_DARK,
) -> str:
    """
    Generates compact OLED boot CSS:
      - .{prefix}-px  : invisible at t=0s, ember -> hot flash -> settles to final LED color
      - .{prefix}-c{i}: per-color @keyframes (keeps static fill in class too)
      - .{prefix}-hl  : behind-cell soft glow halo square (0 -> halo_peak -> 0 on settle)
      - .{prefix}-hr / .{prefix}-hg / .{prefix}-ho : crimson/gold/off-white halo colors
      - .{prefix}-d{b}: 48-64 shared crescendo delay classes shared by core + halo
    Only animates opacity and fill (ZERO heavy SVG filters).
    """
    lines: list[str] = [
        f".{prefix}-px {{ opacity: 0; animation-duration: {cell_dur:.2f}s; "
        f"animation-timing-function: cubic-bezier(0.22, 0.61, 0.36, 1); animation-fill-mode: forwards; }}",
        f".{prefix}-hl {{ opacity: 0; animation-duration: {cell_dur:.2f}s; "
        f"animation-timing-function: cubic-bezier(0.22, 0.61, 0.36, 1); animation-fill-mode: forwards; }}",
        f".{prefix}-hr {{ fill: {RED_5}; animation-name: {prefix}-hkr; }}",
        f".{prefix}-hg {{ fill: {GOLD}; animation-name: {prefix}-hkg; }}",
        f"@keyframes {prefix}-hkr {{ 0%{{opacity:0}} 22%{{opacity:{round(halo_peak*0.58,2)}}} 40%{{opacity:{halo_peak:.2f}}} 72%{{opacity:{round(halo_peak*0.32,2)}}} 100%{{opacity:0}} }}",
        f"@keyframes {prefix}-hkg {{ 0%{{opacity:0}} 22%{{opacity:{round(halo_peak*0.58,2)}}} 40%{{opacity:{halo_peak:.2f}}} 72%{{opacity:{round(halo_peak*0.32,2)}}} 100%{{opacity:0}} }}",
    ]

    for i, final_hex in enumerate(palette):
        lines.append(f".{prefix}-c{i} {{ fill: {final_hex}; animation-name: {prefix}-k{i}; }}")
        lines.append(
            f"@keyframes {prefix}-k{i} {{"
            f"0%{{opacity:0;fill:{ember_color}}}"
            f"22%{{opacity:0.65;fill:{EMBER_MID}}}"
            f"42%{{opacity:1;fill:{flash_hot}}}"
            f"60%{{opacity:1;fill:{flash_gold}}}"
            f"100%{{opacity:1;fill:{final_hex}}}"
            f"}}"
        )

    for b in range(num_buckets):
        d = crescendo_delay(b, num_buckets, t_start=t_start, t_span=t_span)
        lines.append(f".{prefix}-d{b}{{animation-delay:{d:.2f}s}}")

    return "\n    ".join(lines)


def render_oled_cells(
    cells: list[tuple[int, int, int, int, int]],
    palette: list[str],
    prefix: str,
    rng: random.Random,
    num_buckets: int = 56,
    halo_pad: int = 2,
    gold_indices: set[int] | None = None,
    shimmer_ratio: float = 0.06,
    n_shimmer: int = 6,
    cluster_indices: dict[int, int] | None = None,
) -> str:
    """
    Renders OLED LED cells with a slightly larger soft low-opacity halo square strictly BEHIND
    the core cells (two layer groups: halos first, cores second), completely invisible at t=0s,
    truly random box-by-box timing across the whole panel, plus calm post-boot shimmer
    and optional localized cluster micro-glitch.
    """
    cluster_indices = cluster_indices or {}
    if gold_indices is None:
        gold_indices = {i for i, c in enumerate(palette) if c in (GOLD, GOLD_BRIGHT)}

    pool = [i for i in range(len(cells)) if i not in cluster_indices]
    sh_count = max(2, int(len(cells) * shimmer_ratio)) if shimmer_ratio > 0 and pool else 0
    sh_set = set(rng.sample(pool, min(sh_count, len(pool))))

    halo_normal: list[str] = []
    core_normal: list[str] = []
    sh_groups: dict[int, list[str]] = {k: [] for k in range(n_shimmer)}
    cl_halos: dict[int, list[str]] = {}
    cl_groups: dict[int, list[str]] = {}
    cl_r: dict[int, list[str]] = {}
    cl_g: dict[int, list[str]] = {}

    for idx, (x, y, w, h, cidx) in enumerate(cells):
        b = rng.randrange(num_buckets)
        hcls = f"{prefix}-hg" if cidx in gold_indices else f"{prefix}-hr"
        hx, hy = x - halo_pad, y - halo_pad
        hw, hh = w + 2 * halo_pad, h + 2 * halo_pad

        halo_s = f'<rect class="{prefix}-hl {hcls} {prefix}-d{b}" x="{hx}" y="{hy}" width="{hw}" height="{hh}"/>'
        core_s = f'<rect class="{prefix}-px {prefix}-c{cidx} {prefix}-d{b}" x="{x}" y="{y}" width="{w}" height="{h}"/>'

        if idx in cluster_indices:
            cid = cluster_indices[idx]
            cl_halos.setdefault(cid, []).append(halo_s)
            cl_groups.setdefault(cid, []).append(core_s)
            cl_r.setdefault(cid, []).append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{RED_5}"/>')
            cl_g.setdefault(cid, []).append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{GOLD}"/>')
        elif idx in sh_set:
            halo_normal.append(halo_s)
            sh_groups[idx % n_shimmer].append(core_s)
        else:
            halo_normal.append(halo_s)
            core_normal.append(core_s)

    parts: list[str] = []
    # Layer 1: Halo layer (behind all core cells so OLED halos bleed onto pure black behind LEDs)
    if halo_normal:
        parts.append('<g class="oled-halo">' + "".join(halo_normal) + "</g>")
    for cid in sorted(cl_halos):
        parts.append(f'<g class="oled-halo {prefix}-cl{cid}">' + "".join(cl_halos[cid]) + "</g>")
    # Layer 2: Core OLED pixels
    if core_normal:
        parts.append("<g>" + "".join(core_normal) + "</g>")
    for k in range(n_shimmer):
        if sh_groups[k]:
            parts.append(f'<g class="{prefix}-sh{k}">' + "".join(sh_groups[k]) + "</g>")
    for cid in sorted(cl_groups):
        parts.append(f'<g class="glitch-ghost {prefix}-cl{cid}-r">' + "".join(cl_r[cid]) + "</g>")
        parts.append(f'<g class="glitch-ghost {prefix}-cl{cid}-g">' + "".join(cl_g[cid]) + "</g>")
        parts.append(f'<g class="{prefix}-cl{cid}">' + "".join(cl_groups[cid]) + "</g>")

    return "\n  ".join(parts)


def shimmer_groups_css(prefix: str, post_boot_t: float = 7.4, n_groups: int = 6) -> str:
    """
    Slow, calm post-boot pulse/flicker classes (.{prefix}-sh0 .. .{prefix}-sh{n-1})
    applied to 4-8% of pixels via grouped <g> wrappers. Zero fast strobing.
    """
    durs = [4.1, 4.9, 5.6, 4.4, 6.1, 4.7, 5.3, 6.4]
    offsets = [0.0, 1.0, 1.9, 2.7, 0.5, 1.5, 2.3, 3.2]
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
    post_boot_t: float = 8.4,
    n_clusters: int = 2,
) -> str:
    """
    Brief post-boot micro-glitch every ~8.8-9.9s on tiny random clusters:
    1-cell horizontal offset + crimson/gold RGB-style split, snapping cleanly back.
    Zero travelling waves, zero blue.
    """
    durs = [8.8, 9.8, 9.2]
    delays = [post_boot_t, round(post_boot_t + 3.5, 2), round(post_boot_t + 6.2, 2)]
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
    step: int = 12,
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

    add(x, y, 2)
    add(right, y, 2)
    add(x, bottom, 2)
    add(right, bottom, 2)

    cx = x + step
    idx = 0
    while cx < right - cell // 2:
        role = 1 if idx % 4 == 0 else 0
        add(cx, y, role)
        add(cx, bottom, 0 if idx % 3 else 1)
        cx += step
        idx += 1

    cy = y + step
    idx = 0
    while cy < bottom - cell // 2:
        role = 1 if idx % 3 == 0 else 0
        add(x, cy, role)
        add(right, cy, role)
        cy += step
        idx += 1

    return pts


def pixel_divider_coords(x0: int, x1: int, y: int, w: int = 4, h: int = 2, step: int = 10, gold_every: int = 12) -> list[tuple[int, int, int, int, int]]:
    """Subtle segmented OLED pixel divider row replacing static lines."""
    pts: list[tuple[int, int, int, int, int]] = []
    cx = x0
    i = 0
    while cx <= x1 - w:
        role = 2 if (gold_every and i % gold_every == 0) else (1 if i % 4 == 0 else 0)
        pts.append((cx, y, w, h, role))
        cx += step
        i += 1
    return pts


def fade_reveal_css(prefix: str, delay: float, dur: float = 1.15, cls: str = "txt") -> str:
    """Smooth cubic-bezier reveal for vector icons and text after their pixel frame starts booting."""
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
      .glitch-ghost, .oled-halo { display: none !important; }
    }"""


# ============================================================================
# TERMINAL SECTION HEADER (PURE OLED PIXEL SQUARES + TYPING + GLITCH BURSTS)
# ============================================================================
def glitch_header_group(
    prefix: str,
    title: str,
    cmd: str,
    x: int = 16,
    y: int = 28,
    dur: float = 7.4,
    delay: float = 6.2,
    count_tag: str = "",
    line_width: int = 888,
    seed: int = 17,
) -> tuple[str, str]:
    """
    Returns (css, svg_markup) for an OLED terminal section header:
      ■ <title>  <cmd>  [count_tag]
    Starts 100% pure #000000 black at t=0s; pixel bullet & rule squares boot randomly with soft halos
    over ~5.5s, text fades in cleanly around ~2.6s, command types smoothly.
    """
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

    hdr_palette = [RED_2, RED_4, RED_5, GOLD]
    num_buckets = 48
    boot_css = pixel_boot_css(
        f"{prefix}b",
        hdr_palette,
        num_buckets=num_buckets,
        t_start=0.35,
        t_span=5.15,
        cell_dur=0.76,
        halo_peak=0.34,
    )

    rule_y = y + 12
    px_cells: list[tuple[int, int, int, int, int]] = []
    for br in range(3):
        for bc in range(3):
            cidx = 3 if (br == 1 and bc == 1) else (2 if (br + bc) % 2 == 0 else 1)
            px_cells.append((x + bc * 4, y - 12 + br * 4, 3, 3, cidx))

    ux = x
    u_idx = 0
    while ux <= x + line_width - 5:
        if u_idx < 8:
            cidx = 2
        elif u_idx in (9, 10, 11):
            cidx = 3
        else:
            cidx = 0
        px_cells.append((ux, rule_y, 5, 2, cidx))
        ux += 8
        u_idx += 1

    px_markup = render_oled_cells(
        px_cells,
        hdr_palette,
        prefix=f"{prefix}b",
        rng=rng,
        num_buckets=num_buckets,
        halo_pad=2,
        gold_indices={3},
        shimmer_ratio=0.06,
        n_shimmer=3,
    )

    sh_css = shimmer_groups_css(f"{prefix}b", post_boot_t=6.4, n_groups=3)
    txt_css = fade_reveal_css(prefix, delay=2.4, dur=1.0, cls="txt")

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
        <animate attributeName="width" from="0" to="{cmd_w}" dur="1.4s" begin="2.5s" calcMode="spline" keySplines="0.22 0.61 0.36 1" keyTimes="0;1" fill="freeze"/>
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
            f'<animate attributeName="x" from="{cmd_x}" to="{cursor_end_x}" dur="1.4s" begin="2.5s" calcMode="spline" keySplines="0.22 0.61 0.36 1" keyTimes="0;1" fill="freeze"/>'
            f"</rect></g>"
        )

    markup = f"""{clip_def}
  {px_markup}
  <g class="{prefix}-base">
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
# STRICT GITHUB + OLED SVG AUDITOR
# ============================================================================
def check_svg_constraints(filename: str, svg_text: str, max_kb: int = 300) -> list[str]:
    """Audit SVG for XML validity, zero blue/green, zero sweep beams, zero gradients/filters/patterns, < 300 KB."""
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
    for bad_token in ("scanbeam", "strk-scanner", "scan-sweep", "h-scanline", "linearGradient", "radialGradient", "<filter", "<pattern", "#080305", "#0b0406", "#160206"):
        if bad_token in svg_text:
            issues.append(f"{filename}: contains forbidden OLED/sweep token '{bad_token}'")

    for hx in set(re.findall(r"#[0-9a-fA-F]{6}\b", svg_text)):
        r = int(hx[1:3], 16)
        g = int(hx[3:5], 16)
        b = int(hx[5:7], 16)
        if b > r + 10 or g > r + 10:
            issues.append(f"{filename}: forbidden blue/green/cyan color {hx} ({r},{g},{b})")
    return issues
