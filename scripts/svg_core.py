"""
Shared Crimson / Pure-Black / Royal-Gold Pixel-Glitch SVG Core.
Hard constraints enforced:
  - Pure black (#000000) baked into every SVG (renders cleanly on dark & light GitHub themes)
  - Deep crimson/blood red (#b0002a .. #ff1f3d) + royal gold (#d4af37) + off-white (#e8e8e8)
  - ABSOLUTELY NO BLUE ANYWHERE
  - Zero <script>, zero external fonts/URLs/images
  - Respects @media (prefers-reduced-motion: reduce)
"""

import html
import re

# Strict palette (zero blue/cyan/green)
BG_BLACK = "#000000"
BG_CARD = "#080305"
BG_TILE = "#0b0406"
BORDER_DIM = "#24060d"
BORDER_MID = "#4a0818"
BORDER_RED = "#8f0022"

RED_0 = "#140508"   # empty grid cell
RED_1 = "#4a0011"   # low
RED_2 = "#82001e"   # mid-low
RED_3 = "#b0002a"   # crimson core
RED_4 = "#dc0a2d"   # bright crimson
RED_5 = "#ff1f3d"   # neon blood red
RED_HOT = "#ff5c72" # hot crimson spark

GOLD = "#d4af37"
GOLD_BRIGHT = "#f5d06f"
GOLD_DIM = "#8a6d1c"

TEXT_WHITE = "#e8e8e8"
TEXT_SOFT = "#c4b6b9"
TEXT_MUTED = "#7d6b6f"

FONT_MONO = "'Courier New', Courier, ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace"

# Chunky 5x7 uppercase bitmap font for pixel-block hero typography ("DEBAJIT" & digits/letters)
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


def crt_defs(prefix: str, include_noise: bool = True) -> str:
    """Pure black CRT scanline pattern, subtle crimson glow filter, and optional faint noise."""
    noise_filter = ""
    if include_noise:
        noise_filter = f"""
    <filter id="{prefix}-noise" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch" result="n"/>
      <feColorMatrix type="matrix" values="0.35 0 0 0 0.08  0 0.03 0 0 0  0 0 0.04 0 0  0 0 0 0.06 0" in="n"/>
    </filter>"""
    return f"""
    <pattern id="{prefix}-scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ff1f3d" fill-opacity="0.045"/>
      <rect y="2" width="4" height="1" fill="#000000" fill-opacity="0.35"/>
    </pattern>
    <filter id="{prefix}-glow" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="2.5" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>{noise_filter}"""


def crt_backdrop(prefix: str, width: int, height: int, border: bool = True, noise: bool = True) -> str:
    """Baked pure black (#000000) surface with subtle scanlines, optional noise, and pixel corner ticks."""
    parts = [
        f'<rect width="{width}" height="{height}" fill="{BG_BLACK}"/>',
        f'<rect width="{width}" height="{height}" fill="url(#{prefix}-scan)"/>',
    ]
    if noise:
        parts.append(f'<rect width="{width}" height="{height}" filter="url(#{prefix}-noise)" opacity="0.7"/>')
    if border:
        parts.append(
            f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" fill="none" stroke="{BORDER_DIM}" stroke-width="1"/>'
        )
        # Pixel corner ticks in crimson + gold
        parts.append(
            f'<rect x="1" y="1" width="10" height="2" fill="{RED_5}"/>'
            f'<rect x="1" y="1" width="2" height="10" fill="{RED_5}"/>'
            f'<rect x="{width - 11}" y="1" width="10" height="2" fill="{GOLD}"/>'
            f'<rect x="{width - 3}" y="1" width="2" height="10" fill="{GOLD}"/>'
            f'<rect x="1" y="{height - 3}" width="10" height="2" fill="{GOLD}"/>'
            f'<rect x="1" y="{height - 11}" width="2" height="10" fill="{GOLD}"/>'
            f'<rect x="{width - 11}" y="{height - 3}" width="10" height="2" fill="{RED_5}"/>'
            f'<rect x="{width - 3}" y="{height - 11}" width="2" height="10" fill="{RED_5}"/>'
        )
    return "\n  ".join(parts)


def reduced_motion_css() -> str:
    return """
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation: none !important;
        transition: none !important;
      }
      .reveal-static { opacity: 1 !important; transform: none !important; }
      .glitch-ghost, .scan-sweep { display: none !important; }
    }"""


def glitch_header_group(
    prefix: str,
    title: str,
    cmd: str,
    x: int = 16,
    y: int = 30,
    dur: float = 6.2,
    delay: float = 0.6,
    count_tag: str = "",
) -> tuple[str, str]:
    """
    Returns (css, svg_markup) for a terminal-style section header:
      ■ <title>  <cmd>  [count_tag]
    with typing reveal on the command, blinking cursor, and staggered crimson/gold glitch bursts.
    """
    cmd_x = x + 22 + len(title) * 11 + 16
    cmd_w = max(40, round(len(cmd) * 7.8) + 12)
    count_markup = ""
    count_end_x = cmd_x + round(len(cmd) * 7.8) + 6
    if count_tag:
        cx = cmd_x + round(len(cmd) * 7.8) + 10
        count_markup = (
            f'<text x="{cx}" y="{y}" font-family="{FONT_MONO}" font-size="13" '
            f'font-weight="700" fill="{GOLD}">{esc(count_tag)}</text>'
        )
        count_end_x = cx + round(len(count_tag) * 8.2) + 8

    css = f"""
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
      0%, 91%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      92% {{ opacity: 0.85; transform: translate(-3px, 0); }}
      94% {{ opacity: 0.7; transform: translate(4px, -1px); }}
      96% {{ opacity: 0; transform: translate(0, 0); }}
      97% {{ opacity: 0.8; transform: translate(-2px, 1px); }}
      98.5% {{ opacity: 0; transform: translate(0, 0); }}
    }}
    @keyframes {prefix}-gg {{
      0%, 91%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      92% {{ opacity: 0.75; transform: translate(3px, 0); }}
      94% {{ opacity: 0.6; transform: translate(-3px, 1px); }}
      96% {{ opacity: 0; transform: translate(0, 0); }}
      97% {{ opacity: 0.7; transform: translate(2px, -1px); }}
      98.5% {{ opacity: 0; transform: translate(0, 0); }}
    }}
    @keyframes {prefix}-jit {{
      0%, 91%, 100% {{ transform: translate(0, 0); }}
      93% {{ transform: translate(1px, 0); }}
      95% {{ transform: translate(-1px, 0); }}
      97% {{ transform: translate(0, 0); }}
    }}
    .{prefix}-cur {{
      animation: {prefix}-blink 1.05s steps(1, end) infinite;
    }}
    @keyframes {prefix}-blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}"""

    cmd_markup = ""
    cursor_markup = ""
    clip_def = ""
    if cmd:
        clip_def = f"""
  <defs>
    <clipPath id="{prefix}-cmd-clip">
      <rect x="{cmd_x}" y="{y - 16}" width="0" height="22">
        <animate attributeName="width" from="0" to="{cmd_w}" dur="0.75s" begin="0.1s" fill="freeze"/>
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
            f'<rect class="{prefix}-cur" x="{cursor_end_x}" y="{y - 12}" width="7" height="13" fill="{RED_5}">'
            f'<animate attributeName="x" from="{cmd_x}" to="{cursor_end_x}" dur="0.75s" begin="0.1s" fill="freeze"/>'
            f"</rect>"
        )

    markup = f"""{clip_def}
  <g class="{prefix}-base">
    <rect x="{x}" y="{y - 12}" width="11" height="11" fill="{RED_5}"/>
    <rect x="{x + 3}" y="{y - 9}" width="5" height="5" fill="{GOLD}" opacity="0.65"/>
    <text x="{x + 20}" y="{y}" font-family="{FONT_MONO}" font-size="16" font-weight="700" letter-spacing="1" fill="{TEXT_WHITE}">{esc(title)}</text>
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


def check_svg_constraints(filename: str, svg_text: str, max_kb: int = 300) -> list[str]:
    """Audit SVG for strict GitHub compatibility and zero-blue palette compliance."""
    issues: list[str] = []
    size_bytes = len(svg_text.encode("utf-8"))
    if size_bytes > max_kb * 1024:
        issues.append(f"{filename}: {size_bytes // 1024} KB exceeds {max_kb} KB limit")
    if re.search(r"<script\b", svg_text, re.I):
        issues.append(f"{filename}: contains forbidden <script> tag")
    if re.search(r"https?://", svg_text, re.I):
        # Allow standard xmlns URIs only
        non_ns = re.findall(r"https?://[^\s\"'<>]+", svg_text, re.I)
        bad_urls = [u for u in non_ns if "w3.org/" not in u]
        if bad_urls:
            issues.append(f"{filename}: contains external URLs {bad_urls}")
    if re.search(r"&(?!amp;|lt;|gt;|quot;|apos;|#\d+;|#x[0-9a-fA-F]+;)", svg_text):
        issues.append(f"{filename}: contains unescaped &")

    # Strict NO-BLUE check across all hex colors
    for hx in set(re.findall(r"#[0-9a-fA-F]{6}\b", svg_text)):
        r = int(hx[1:3], 16)
        g = int(hx[3:5], 16)
        b = int(hx[5:7], 16)
        # Disallow any blue-dominant or cyan/teal colors
        if b > r + 10 or (g > r + 15 and b > r):
            issues.append(f"{filename}: forbidden blue/cyan/green color {hx} ({r},{g},{b})")
    return issues
