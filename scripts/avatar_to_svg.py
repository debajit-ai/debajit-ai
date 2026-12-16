#!/usr/bin/env python3
"""
Converts assets/avatar-source.jpg into a pure-black crimson/gold pixel-mosaic SVG
using Pillow (no external dependencies beyond Pillow).

- Isolates subject from bright plain wall background via border flood-fill
- Enhances facial contrast so hair, glasses, and features remain crisp at mosaic scale
- Maps luminance onto a pure crimson -> neon red -> royal gold highlight palette (ZERO blue)
- Adds subtle staggered pixel flicker animations with prefers-reduced-motion support
"""

from collections import deque
from pathlib import Path
import random
import sys
from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_core import (
    BG_BLACK,
    BORDER_DIM,
    GOLD,
    GOLD_BRIGHT,
    RED_5,
    crt_backdrop,
    crt_defs,
    reduced_motion_css,
)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC = ROOT / "assets" / "avatar-source.jpg"
DEFAULT_OUT = ROOT / "assets" / "avatar.svg"

# 10-step deep void-crimson -> bright neon blood-red portrait ramp (ZERO blue)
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
        # Plain cream/white wall: bright and low saturation (skin has sat ~ 65-80, hair/jacket luma < 110)
        return luma >= 146 and sat <= 46

    bg = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()

    # Seed from top edge and upper 78% of left/right edges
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
                # Stay on wall: wall-like AND gradual transition (don't cross sharp skin/ear edges)
                if is_wall_like(r1, g1, b1) and abs(r1 - r0) + abs(g1 - g0) + abs(b1 - b0) < 90:
                    bg[ny][nx] = True
                    q.append((nx, ny))

    return [[not bg[y][x] for x in range(w)] for y in range(h)]


def extract_mosaic_cells(
    src_path: Path = DEFAULT_SRC,
    grid_n: int = 44,
) -> list[tuple[int, int, str, float]]:
    """
    Returns list of (col, row, hex_color, opacity) for foreground mosaic blocks.
    """
    im = Image.open(src_path).convert("RGB")
    w, h = im.size

    # Tighter head + upper collar portrait crop so face, eyes & glasses read sharply
    side = int(min(w, h) * 0.70)
    cx = int(w * 0.54)
    cy = int(h * 0.42)
    left = max(0, min(w - side, cx - side // 2))
    top = max(0, min(h - side, cy - side // 2))
    cropped = im.crop((left, top, left + side, top + side))

    # Work at moderate resolution for clean wall flood-fill segmentation
    work_n = grid_n * 4
    work = cropped.resize((work_n, work_n), Image.Resampling.LANCZOS)
    mask = _segment_wall_mask(work)

    # Contrast + edge detail boost for crisp glasses, brows, eyes & jawline
    gray = work.convert("L")
    gray = ImageEnhance.Contrast(gray).enhance(1.42)
    gray = gray.filter(ImageFilter.UnsharpMask(radius=1.6, percent=155, threshold=2))
    gpx = gray.load()

    # Collect foreground luminances for percentile stretching
    fg_lumas: list[float] = []
    cell_info: list[tuple[int, int, float, float]] = []
    block = work_n // grid_n

    for row in range(grid_n):
        for col in range(grid_n):
            fg_count = 0
            luma_sum = 0.0
            for dy in range(block):
                for dx in range(block):
                    yy = row * block + dy
                    xx = col * block + dx
                    if mask[yy][xx]:
                        fg_count += 1
                        luma_sum += gpx[xx, yy]
            coverage = fg_count / (block * block)
            if coverage >= 0.35:
                avg_l = luma_sum / fg_count
                fg_lumas.append(avg_l)
                cell_info.append((col, row, avg_l, coverage))

    if not fg_lumas:
        return []

    fg_lumas.sort()
    p_lo = fg_lumas[int(len(fg_lumas) * 0.03)]
    p_hi = fg_lumas[int(len(fg_lumas) * 0.99)]
    span = max(1.0, p_hi - p_lo)

    cells: list[tuple[int, int, str, float]] = []
    n_pal = len(AVATAR_PALETTE)
    for col, row, avg_l, coverage in cell_info:
        norm = max(0.0, min(1.0, (avg_l - p_lo) / span))
        # Subtle bottom edge fade on last 4 rows for clean floating bust look
        edge_fade = 1.0
        if row >= grid_n - 4:
            edge_fade = (grid_n - row) / 4.5

        idx = min(n_pal - 1, int((norm ** 0.92) * n_pal))
        if idx == 0 and norm > 0.04:
            idx = 1

        opacity = round(min(1.0, (0.52 + 0.48 * coverage) * edge_fade), 2)
        if opacity < 0.2:
            continue
        cells.append((col, row, AVATAR_PALETTE[idx], opacity))

    return cells


def render_avatar_blocks(
    cells: list[tuple[int, int, str, float]],
    origin_x: int,
    origin_y: int,
    cell_size: int = 6,
    gap: int = 1,
    prefix: str = "av",
    seed: int = 55,
) -> tuple[str, str]:
    """
    Returns (css, svg_group) for embedding the red pixel-mosaic avatar inside hero.svg or avatar.svg.
    """
    rng = random.Random(seed)
    step = cell_size + gap
    # Pick ~36 pixels to flicker subtly + staggered entrance classes
    flicker_indices = set(rng.sample(range(len(cells)), min(36, len(cells))))

    css = f"""
    .{prefix}-flk-a {{ animation: {prefix}-f1 4.7s steps(1, end) infinite; }}
    .{prefix}-flk-b {{ animation: {prefix}-f2 6.3s steps(1, end) 1.4s infinite; }}
    .{prefix}-flk-c {{ animation: {prefix}-f3 5.5s steps(1, end) 2.8s infinite; }}
    @keyframes {prefix}-f1 {{
      0%, 88%, 100% {{ opacity: 1; }}
      89% {{ opacity: 0.2; }}
      91% {{ opacity: 1; }}
      93% {{ opacity: 0.35; }}
      95% {{ opacity: 1; }}
    }}
    @keyframes {prefix}-f2 {{
      0%, 84%, 100% {{ opacity: 1; }}
      85% {{ opacity: 0.15; }}
      87% {{ opacity: 1; }}
    }}
    @keyframes {prefix}-f3 {{
      0%, 92%, 100% {{ opacity: 1; }}
      93% {{ opacity: 0.25; }}
      95% {{ opacity: 1; }}
      96.5% {{ opacity: 0.1; }}
      98% {{ opacity: 1; }}
    }}"""

    rects: list[str] = []
    flk_classes = (f"{prefix}-flk-a", f"{prefix}-flk-b", f"{prefix}-flk-c")
    for idx, (col, row, color, op) in enumerate(cells):
        x = origin_x + col * step
        y = origin_y + row * step
        cls = f' class="{flk_classes[idx % 3]}"' if idx in flicker_indices else ""
        op_attr = f' fill-opacity="{op}"' if op < 1.0 else ""
        rects.append(
            f'<rect{cls} x="{x}" y="{y}" width="{cell_size}" height="{cell_size}" fill="{color}"{op_attr}/>'
        )

    return css, "\n    ".join(rects)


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

    av_css, av_rects = render_avatar_blocks(cells, pad, pad, cell_size=cell_size, gap=gap, prefix="av")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" role="img" aria-label="Debajit red pixel-mosaic avatar">
  <defs>
    {crt_defs("av", include_noise=False)}
  </defs>
  <style>
    {av_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("av", size, size, border=True, noise=False)}
  <g>
    {av_rects}
  </g>
</svg>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Generated {out_path.name}: {len(cells)} pixel blocks, {len(svg.encode('utf-8'))} bytes.")
    return out_path


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    build_standalone_avatar_svg(src, out)
