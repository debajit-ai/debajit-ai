#!/usr/bin/env python3
"""
Converts assets/avatar-source.jpg into a pure-OLED #000000 crimson/gold pixel-mosaic SVG (v6 Elite)
using Pillow (no external dependencies beyond Pillow).

OLED motion sequence:
  - Starts 100% pure black (#000000, opacity: 0 on all unlit pixels, ZERO faint outlines)
  - Separate delayed start (~3.1s after hero begins booting) inside hero.svg
  - Pixels ignite individually in truly random scattered order over ~6-8s with a soft
    low-opacity halo square behind each LED as it turns on, settling crisply to its final shade
  - Final touch: eyes & glasses edges ignite LAST with a slightly brighter crimson-white/gold flash + halo
  - Post-boot: ~6% subtle individual flicker + 2 tiny localized cluster micro-glitches
"""

from collections import deque
from pathlib import Path
import random
import sys
from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_core import (
    EMBER_DARK,
    EMBER_MID,
    FLASH_GOLD,
    FLASH_HOT,
    GOLD,
    RED_5,
    check_svg_constraints,
    cluster_glitch_css,
    crescendo_delay,
    crt_backdrop,
    crt_defs,
    reduced_motion_css,
    shimmer_groups_css,
)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC = ROOT / "assets" / "avatar-source.jpg"
DEFAULT_OUT = ROOT / "assets" / "avatar.svg"

# 10-step deep void-crimson -> bright neon blood-red portrait ramp (ZERO blue, ZERO green)
AVATAR_PALETTE = [
    "#1c0007",
    "#36000d",
    "#540014",
    "#73001b",
    "#940023",
    "#b5042a",
    "#d60c30",
    "#f2183a",
    "#ff3d57",
    "#ff7385",
]


def _segment_wall_mask(im: Image.Image) -> list[list[bool]]:
    """
    Returns a 2D boolean mask (True = foreground subject, False = background wall)
    using BFS flood-fill from top/left/right borders across low-saturation bright wall pixels.
    """
    w, h = im.size
    px = im.load()

    def is_wall_like(r: int, g: int, b: int) -> bool:
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        sat = max(r, g, b) - min(r, g, b)
        return luma >= 146 and sat <= 46

    bg = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()

    for x in range(w):
        if is_wall_like(*px[x, 0]):
            bg[0][x] = True
            q.append((x, 0))
    for y in range(int(h * 0.85)):
        for x in (0, w - 1):
            if not bg[y][x] and is_wall_like(*px[x, y]):
                bg[y][x] = True
                q.append((x, y))

    while q:
        x, y = q.popleft()
        r0, g0, b0 = px[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx]:
                r1, g1, b1 = px[nx, ny]
                if is_wall_like(r1, g1, b1) and abs(r1 - r0) + abs(g1 - g0) + abs(b1 - b0) < 90:
                    bg[ny][nx] = True
                    q.append((nx, ny))

    return [[not bg[y][x] for x in range(w)] for y in range(h)]


def extract_mosaic_cells(
    src_path: Path = DEFAULT_SRC,
    grid_n: int = 44,
) -> list[tuple[int, int, int, float, bool]]:
    """
    Returns list of (col, row, palette_idx, opacity, is_eye_edge) for foreground mosaic blocks.
    `is_eye_edge` identifies eyes, pupils, glasses rims, and bridge edges so they ignite last.
    """
    im = Image.open(src_path).convert("RGB")
    w, h = im.size

    side = int(min(w, h) * 0.70)
    cx = int(w * 0.54)
    cy = int(h * 0.42)
    left = max(0, min(w - side, cx - side // 2))
    top = max(0, min(h - side, cy - side // 2))
    cropped = im.crop((left, top, left + side, top + side))

    work_n = grid_n * 4
    work = cropped.resize((work_n, work_n), Image.Resampling.LANCZOS)
    mask = _segment_wall_mask(work)

    gray = work.convert("L")
    gray = ImageEnhance.Contrast(gray).enhance(1.42)
    gray = gray.filter(ImageFilter.UnsharpMask(radius=1.6, percent=155, threshold=2))
    edges = gray.filter(ImageFilter.FIND_EDGES)
    gpx = gray.load()
    epx = edges.load()

    fg_lumas: list[float] = []
    cell_info: list[tuple[int, int, float, float, float]] = []
    block = work_n // grid_n

    for row in range(grid_n):
        for col in range(grid_n):
            fg_count = 0
            luma_sum = 0.0
            edge_sum = 0.0
            for dy in range(block):
                for dx in range(block):
                    yy = row * block + dy
                    xx = col * block + dx
                    if mask[yy][xx]:
                        fg_count += 1
                        luma_sum += gpx[xx, yy]
                        edge_sum += epx[xx, yy]
            coverage = fg_count / (block * block)
            if coverage >= 0.35:
                avg_l = luma_sum / fg_count
                avg_e = edge_sum / fg_count
                fg_lumas.append(avg_l)
                cell_info.append((col, row, avg_l, coverage, avg_e))

    if not fg_lumas:
        return []

    fg_lumas.sort()
    p_lo = fg_lumas[int(len(fg_lumas) * 0.03)]
    p_hi = fg_lumas[int(len(fg_lumas) * 0.99)]
    span = max(1.0, p_hi - p_lo)

    r_lo = round(grid_n * 0.34)
    r_hi = round(grid_n * 0.50)
    c_lo = round(grid_n * 0.34)
    c_hi = round(grid_n * 0.80)

    band_edges = sorted(
        e for c, r, _, _, e in cell_info if r_lo <= r <= r_hi and c_lo <= c <= c_hi
    )
    edge_thresh = band_edges[int(len(band_edges) * 0.52)] if band_edges else 999.0

    cells: list[tuple[int, int, int, float, bool]] = []
    n_pal = len(AVATAR_PALETTE)
    for col, row, avg_l, coverage, avg_e in cell_info:
        norm = max(0.0, min(1.0, (avg_l - p_lo) / span))
        edge_fade = 1.0
        if row >= grid_n - 4:
            edge_fade = (grid_n - row) / 4.5

        idx = min(n_pal - 1, int((norm ** 0.92) * n_pal))
        if idx == 0 and norm > 0.04:
            idx = 1

        opacity = round(min(1.0, (0.52 + 0.48 * coverage) * edge_fade), 2)
        if opacity < 0.2:
            continue

        in_eye_band = r_lo <= row <= r_hi and c_lo <= col <= c_hi
        in_pupil_zone = (r_lo + 2) <= row <= (r_hi - 1) and (c_lo + 3) <= col <= (c_hi - 2)
        is_eye_edge = in_eye_band and (
            avg_e >= edge_thresh
            or (in_pupil_zone and idx <= 2)
            or (in_eye_band and idx >= 8)
        )
        cells.append((col, row, idx, opacity, is_eye_edge))

    return cells


def render_avatar_blocks(
    cells: list[tuple[int, int, int, float, bool]],
    origin_x: int,
    origin_y: int,
    cell_size: int = 5,
    gap: int = 1,
    prefix: str = "av",
    seed: int = 55,
    start_delay: float = 3.1,
    body_span: float = 5.9,
    eye_start: float = 8.7,
    eye_span: float = 1.2,
    halo_pad: int = 2,
) -> tuple[str, str]:
    """
    Returns (css, svg_markup) for the pure-OLED delayed pixel portrait:
      - Zero outlines, opacity: 0 until start_delay (~3.1s in hero.svg)
      - Each LED gets a small soft square halo behind it (peaks softly on ignition, fades to 0 on settle)
      - Random scatter ignition over ~6s, with eyes/glasses edges flashing slightly brighter LAST
      - Post-boot ~6% calm pixel flicker + 2 tiny localized cluster micro-glitches
    """
    rng = random.Random(seed)
    step = cell_size + gap
    halo_size = cell_size + 2 * halo_pad
    num_body_buckets = 56
    num_eye_buckets = 12
    post_boot_t = round(eye_start + eye_span + 1.0, 2)

    css_lines: list[str] = [
        f".{prefix}-px {{ opacity: 0; animation-duration: 0.78s; "
        f"animation-timing-function: cubic-bezier(0.22, 0.61, 0.36, 1); animation-fill-mode: forwards; }}",
        f".{prefix}-epx {{ opacity: 0; animation-duration: 0.84s; "
        f"animation-timing-function: cubic-bezier(0.22, 0.61, 0.36, 1); animation-fill-mode: forwards; }}",
        f".{prefix}-hl {{ opacity: 0; fill: {RED_5}; animation-name: {prefix}-hk; animation-duration: 0.78s; "
        f"animation-timing-function: cubic-bezier(0.22, 0.61, 0.36, 1); animation-fill-mode: forwards; }}",
        f".{prefix}-ehl {{ opacity: 0; fill: {GOLD}; animation-name: {prefix}-ehk; animation-duration: 0.84s; "
        f"animation-timing-function: cubic-bezier(0.22, 0.61, 0.36, 1); animation-fill-mode: forwards; }}",
        f"@keyframes {prefix}-hk {{ 0%{{opacity:0}} 26%{{opacity:0.22}} 44%{{opacity:0.30}} 75%{{opacity:0.10}} 100%{{opacity:0}} }}",
        f"@keyframes {prefix}-ehk {{ 0%{{opacity:0}} 24%{{opacity:0.28}} 42%{{opacity:0.42}} 75%{{opacity:0.14}} 100%{{opacity:0}} }}",
    ]

    for i, final_hex in enumerate(AVATAR_PALETTE):
        spark = "#ff7a8a" if i >= 5 else "#cc1635"
        css_lines.append(f".{prefix}-c{i}{{fill:{final_hex};animation-name:{prefix}-k{i}}}")
        css_lines.append(
            f"@keyframes {prefix}-k{i}{{"
            f"0%{{opacity:0;fill:#220007}}"
            f"25%{{opacity:0.58;fill:{EMBER_DARK}}}"
            f"50%{{opacity:1;fill:{spark}}}"
            f"100%{{opacity:1;fill:{final_hex}}}"
            f"}}"
        )
        css_lines.append(f".{prefix}-e{i}{{fill:{final_hex};animation-name:{prefix}-ek{i}}}")
        css_lines.append(
            f"@keyframes {prefix}-ek{i}{{"
            f"0%{{opacity:0;fill:{EMBER_DARK}}}"
            f"20%{{opacity:0.75;fill:{EMBER_MID}}}"
            f"42%{{opacity:1;fill:{FLASH_HOT}}}"
            f"64%{{opacity:1;fill:{FLASH_GOLD}}}"
            f"100%{{opacity:1;fill:{final_hex}}}"
            f"}}"
        )

    for b in range(num_body_buckets):
        d = crescendo_delay(b, num_body_buckets, t_start=start_delay, t_span=body_span)
        css_lines.append(f".{prefix}-d{b}{{animation-delay:{d:.2f}s}}")

    for eb in range(num_eye_buckets):
        ed = crescendo_delay(eb, num_eye_buckets, t_start=eye_start, t_span=eye_span)
        css_lines.append(f".{prefix}-ed{eb}{{animation-delay:{ed:.2f}s}}")

    css_lines.append(shimmer_groups_css(prefix, post_boot_t=post_boot_t, n_groups=6))
    css_lines.append(cluster_glitch_css(prefix, step_x=step, post_boot_t=round(post_boot_t + 1.2, 2), n_clusters=2))

    body_indices = [i for i, c in enumerate(cells) if not c[4]]
    cluster_map: dict[int, int] = {}
    cluster_anchors = [(20, 26), (28, 32)]
    for cid, (ac, ar) in enumerate(cluster_anchors):
        near = [
            i for i in body_indices
            if abs(cells[i][0] - ac) <= 2 and abs(cells[i][1] - ar) <= 1 and i not in cluster_map
        ]
        for idx in near[:5]:
            cluster_map[idx] = cid

    shimmer_pool = [i for i in range(len(cells)) if i not in cluster_map]
    shimmer_count = max(12, int(len(cells) * 0.06))
    shimmer_set = set(rng.sample(shimmer_pool, min(shimmer_count, len(shimmer_pool))))

    halo_rects: list[str] = []
    normal_rects: list[str] = []
    sh_groups: dict[int, list[str]] = {k: [] for k in range(6)}
    cl_halos: dict[int, list[str]] = {0: [], 1: []}
    cl_groups: dict[int, list[str]] = {0: [], 1: []}
    cl_ghost_r: dict[int, list[str]] = {0: [], 1: []}
    cl_ghost_g: dict[int, list[str]] = {0: [], 1: []}

    for idx, (col, row, cidx, op, is_eye_edge) in enumerate(cells):
        x = origin_x + col * step
        y = origin_y + row * step
        op_attr = f' fill-opacity="{op}"' if op < 1.0 else ""

        if is_eye_edge:
            eb = rng.randrange(num_eye_buckets)
            cls = f"{prefix}-epx {prefix}-e{cidx} {prefix}-ed{eb}"
            hcls = f"{prefix}-ehl {prefix}-ed{eb}"
        else:
            b = rng.randrange(num_body_buckets)
            cls = f"{prefix}-px {prefix}-c{cidx} {prefix}-d{b}"
            hcls = f"{prefix}-hl {prefix}-d{b}"

        halo_s = f'<rect class="{hcls}" x="{x - halo_pad}" y="{y - halo_pad}" width="{halo_size}" height="{halo_size}"/>'
        rect_s = f'<rect class="{cls}" x="{x}" y="{y}" width="{cell_size}" height="{cell_size}"{op_attr}/>'

        if idx in cluster_map:
            cid = cluster_map[idx]
            cl_halos[cid].append(halo_s)
            cl_groups[cid].append(rect_s)
            cl_ghost_r[cid].append(f'<rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" fill="{RED_5}"/>')
            cl_ghost_g[cid].append(f'<rect x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" fill="{GOLD}"/>')
        elif idx in shimmer_set:
            halo_rects.append(halo_s)
            sh_groups[idx % 6].append(rect_s)
        else:
            halo_rects.append(halo_s)
            normal_rects.append(rect_s)

    parts: list[str] = [
        '<g class="oled-halo">' + "".join(halo_rects) + "</g>",
    ]
    for cid in range(2):
        if cl_halos[cid]:
            parts.append(f'<g class="oled-halo {prefix}-cl{cid}">' + "".join(cl_halos[cid]) + "</g>")
    parts.append("<g>" + "".join(normal_rects) + "</g>")
    for k in range(6):
        if sh_groups[k]:
            parts.append(f'<g class="{prefix}-sh{k}">' + "".join(sh_groups[k]) + "</g>")
    for cid in range(2):
        if cl_groups[cid]:
            parts.append(f'<g class="glitch-ghost {prefix}-cl{cid}-r">' + "".join(cl_ghost_r[cid]) + "</g>")
            parts.append(f'<g class="glitch-ghost {prefix}-cl{cid}-g">' + "".join(cl_ghost_g[cid]) + "</g>")
            parts.append(f'<g class="{prefix}-cl{cid}">' + "".join(cl_groups[cid]) + "</g>")

    return "\n    ".join(css_lines), "\n    ".join(parts)


def build_standalone_avatar_svg(
    src_path: Path = DEFAULT_SRC,
    out_path: Path = DEFAULT_OUT,
    grid_n: int = 44,
) -> Path:
    cells = extract_mosaic_cells(src_path, grid_n=grid_n)
    cell_size = 5
    gap = 1
    step = cell_size + gap
    pad = 16
    size = pad * 2 + grid_n * step - gap

    eye_count = sum(1 for c in cells if c[4])
    av_css, av_markup = render_avatar_blocks(
        cells,
        pad,
        pad,
        cell_size=cell_size,
        gap=gap,
        prefix="av",
        start_delay=0.35,
        body_span=5.7,
        eye_start=5.5,
        eye_span=1.1,
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" role="img" aria-label="Debajit red pixel-mosaic avatar">
  <defs>
    {crt_defs("av", include_noise=False)}
  </defs>
  <style>
    {av_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("av", size, size)}
  <g>
    {av_markup}
  </g>
</svg>
"""
    issues = check_svg_constraints(out_path.name, svg)
    if issues:
        raise ValueError("Avatar SVG audit failed:\n" + "\n".join(issues))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Generated {out_path.name}: {len(cells)} blocks ({eye_count} eye/glasses finale), {len(svg.encode('utf-8'))} bytes.")
    return out_path


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    build_standalone_avatar_svg(src, out)
