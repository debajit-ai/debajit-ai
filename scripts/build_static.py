#!/usr/bin/env python3
"""
Generates all static-animated crimson/black/gold pixel-boot SVGs (v6 Elite) into /assets:
  - assets/hero.svg               (pixel-block DEBAJIT + delayed separate pixel avatar + CRT breath; ZERO sweep lines)
  - assets/header-{about,startup,products,education,stack,builds,focus,projects,now,contact}.svg
  - assets/about.svg              (git log --graph with pixel-block rail & random box-by-box boot)
  - assets/startup.svg            (SiHo company card + mini pixel org/ecosystem diagram)
  - assets/products.svg           (OrionHelix AI, ORION Core, Singularity Horizon Web)
  - assets/education.svg          (LPU B.Tech CSE AI & ML 2025-2029, Year 1 of 4 pixel timeline + TODOs)
  - assets/stack.svg              (12 pixel-boot frames + crisp vector icons fading in last)
  - assets/builds.svg             (ORCA, ACS, SCHEMORA AI, CampVion — honest descriptions only)
  - assets/focus.svg              (non-numeric pixel-block focus tags: AI/ML, GenAI, Backend, Systems, 3D Web)
  - assets/now.svg                (currently building terminal block with TODO placeholders)
  - assets/contact-{github,linkedin,instagram,email}.svg
  - assets/footer-terminal.svg    (pixel-boot frame + looping $ git push origin main to 100% done)
"""

from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from avatar_to_svg import DEFAULT_SRC, extract_mosaic_cells, render_avatar_blocks
from svg_core import (
    BG_BLACK,
    BG_CARD,
    BG_TILE,
    BORDER_DIM,
    BORDER_MID,
    EMBER_DARK,
    FLASH_GOLD,
    FLASH_HOT,
    FONT_MONO,
    GOLD,
    GOLD_BRIGHT,
    GOLD_DIM,
    PIXEL_FONT_5X7,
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
    cluster_glitch_css,
    crt_backdrop,
    crt_defs,
    esc,
    fade_reveal_css,
    glitch_header_group,
    pixel_boot_css,
    pixel_border_coords,
    pixel_grid_pattern_def,
    reduced_motion_css,
    shimmer_groups_css,
    wrap_lines,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# TODO: Customize the 3 cycling hero taglines below and re-run `python scripts/build_static.py`
HERO_TAGLINES = [
    "Founder & CEO @ Singularity Horizon Technologies",
    "B.Tech CSE (AI & ML) // LPU 2025-2029",
    "Building AI systems independently while studying",
]

# TODO: Customize your education coursework and research interests below
EDUCATION_COURSEWORK_TODO = "TODO: add key coursework (e.g. DSA, OS, ML foundations)"
EDUCATION_INTERESTS_TODO = "TODO: add research & engineering interests"

# TODO: Update your active "now" items below and re-run `python scripts/build_static.py`
NOW_ITEMS_TODO = [
    ("01", "TODO: current OrionHelix AI / SiHo milestone"),
    ("02", "TODO: current coursework or systems build in progress"),
    ("03", "TODO: next open-source release or experiment"),
]

# Official 24x24 crisp inline vector SVG icon paths (zero external hosting, zero blue/green)
ICON_PATHS = {
    "Python": "M11.858 0c-.978.005-1.913.088-2.736.234C6.7.662 6.26 1.558 6.26 3.21v2.182h5.725v.727H4.111c-1.664 0-3.121 1-3.577 2.903-.526 2.181-.549 3.542 0 5.82.407 1.694 1.379 2.902 3.043 2.902h1.969v-2.616c0-1.89 1.635-3.557 3.576-3.557h5.72c1.591 0 2.862-1.31 2.862-2.91v-5.45c0-1.553-1.309-2.718-2.863-2.977A18 18 0 0 0 11.858 0M8.762 1.755c.591 0 1.074.491 1.074 1.095 0 .601-.483 1.087-1.074 1.087A1.08 1.08 0 0 1 7.688 2.85c0-.604.48-1.095 1.074-1.095m9.656 4.364v2.543c0 1.971-1.671 3.63-3.577 3.63H9.122c-1.566 0-2.862 1.34-2.862 2.91v5.452c0 1.551 1.349 2.464 2.862 2.91 1.813.532 3.55.628 5.72 0 1.44-.418 2.862-1.258 2.862-2.91V18.47h-5.719v-.727h8.582c1.664 0 2.284-1.16 2.862-2.903.598-1.793.573-3.518 0-5.819-.41-1.656-1.196-2.903-2.862-2.903zm-3.216 13.807a1.08 1.08 0 0 1 1.074 1.088c0 .604-.48 1.094-1.074 1.094-.592 0-1.075-.49-1.075-1.094 0-.601.483-1.088 1.075-1.088",
    "JavaScript": "M0 0h24v24H0V0zm22.034 18.276c-.175-1.095-.888-2.015-3.003-2.873-.736-.345-1.554-.585-1.797-1.14-.091-.33-.105-.51-.046-.705.15-.646.915-.84 1.515-.66.39.12.75.42.976.9 1.034-.676 1.034-.676 1.755-1.125-.27-.42-.404-.601-.586-.78-.63-.705-1.469-1.065-2.834-1.034l-.705.089c-.676.165-1.32.525-1.71 1.005-1.14 1.291-.811 3.541.569 4.471 1.365 1.02 3.361 1.244 3.616 2.205.24 1.17-.87 1.545-1.966 1.41-.811-.18-1.26-.586-1.755-1.336l-1.83 1.051c.21.48.45.689.81 1.109 1.74 1.756 6.09 1.666 6.871-1.004.029-.09.24-.705.074-1.65l.046.067zm-8.983-7.245h-2.248c0 1.938-.009 3.864-.009 5.805 0 1.232.063 2.363-.138 2.711-.33.689-1.18.601-1.566.48-.396-.196-.597-.466-.83-.855-.063-.105-.11-.196-.127-.196l-1.825 1.125c.305.63.75 1.172 1.324 1.517.855.51 2.004.675 3.207.405.783-.226 1.458-.691 1.811-1.411.51-.93.402-2.07.397-3.346.012-2.054 0-4.109 0-6.179l.004-.056z",
    "TypeScript": "M1.125 0C.502 0 0 .502 0 1.125v21.75C0 23.498.502 24 1.125 24h21.75c.623 0 1.125-.502 1.125-1.125V1.125C24 .502 23.498 0 22.875 0zm17.363 9.75c.612 0 1.154.037 1.627.111a6.38 6.38 0 0 1 1.306.34v2.458a3.95 3.95 0 0 0-.643-.361 5.093 5.093 0 0 0-.717-.26 5.453 5.453 0 0 0-1.426-.2c-.3 0-.573.028-.819.086a2.1 2.1 0 0 0-.623.242c-.17.104-.3.229-.393.374a.888.888 0 0 0-.14.49c0 .196.053.373.156.529.104.156.252.304.443.444s.423.276.696.41c.273.135.582.274.926.416.47.197.892.407 1.266.628.374.222.695.473.963.753.268.279.472.598.614.957.142.359.214.776.214 1.253 0 .657-.125 1.21-.373 1.656a3.033 3.033 0 0 1-1.012 1.085 4.38 4.38 0 0 1-1.487.596c-.566.12-1.163.18-1.79.18a9.916 9.916 0 0 1-1.84-.164 5.544 5.544 0 0 1-1.512-.493v-2.63a5.033 5.033 0 0 0 3.237 1.2c.333 0 .624-.03.872-.09.249-.06.456-.144.623-.25.166-.108.29-.234.373-.38a1.023 1.023 0 0 0-.074-1.089 2.12 2.12 0 0 0-.537-.5 5.597 5.597 0 0 0-.807-.444 27.72 27.72 0 0 0-1.007-.436c-.918-.383-1.602-.852-2.053-1.405-.45-.553-.676-1.222-.676-2.005 0-.614.123-1.141.369-1.582.246-.441.58-.804 1.004-1.089a4.494 4.494 0 0 1 1.47-.629 7.536 7.536 0 0 1 1.77-.201zm-15.113.188h9.563v2.166H9.506v9.646H6.789v-9.646H3.375z",
    "React": "M14.23 12.004a2.236 2.236 0 0 1-2.235 2.236 2.236 2.236 0 0 1-2.236-2.236 2.236 2.236 0 0 1 2.235-2.236 2.236 2.236 0 0 1 2.236 2.236zm2.648-10.69c-1.346 0-3.107.96-4.888 2.622-1.78-1.653-3.542-2.602-4.887-2.602-.41 0-.783.093-1.106.278-1.375.793-1.683 3.264-.973 6.365C1.98 8.917 0 10.42 0 12.004c0 1.59 1.99 3.097 5.043 4.03-.704 3.113-.39 5.588.988 6.38.32.187.69.275 1.102.275 1.345 0 3.107-.96 4.888-2.624 1.78 1.654 3.542 2.603 4.887 2.603.41 0 .783-.09 1.106-.275 1.374-.792 1.683-3.263.973-6.365C22.02 15.096 24 13.59 24 12.004c0-1.59-1.99-3.097-5.043-4.032.704-3.11.39-5.587-.988-6.38-.318-.184-.688-.277-1.092-.278zm-.005 1.09v.006c.225 0 .406.044.558.127.666.382.955 1.835.73 3.704-.054.46-.142.945-.25 1.44-.96-.236-2.006-.417-3.107-.534-.66-.905-1.345-1.727-2.035-2.447 1.592-1.48 3.087-2.292 4.105-2.295zm-9.77.02c1.012 0 2.514.808 4.11 2.28-.686.72-1.37 1.537-2.02 2.442-1.107.117-2.154.298-3.113.538-.112-.49-.195-.964-.254-1.42-.23-1.868.054-3.32.714-3.707.19-.09.4-.127.563-.132zm4.882 3.05c.455.468.91.992 1.36 1.564-.44-.02-.89-.034-1.345-.034-.46 0-.915.01-1.36.034.44-.572.895-1.096 1.345-1.565zM12 8.1c.74 0 1.477.034 2.202.093.406.582.802 1.203 1.183 1.86.372.64.71 1.29 1.018 1.946-.308.655-.646 1.31-1.013 1.95-.38.66-.773 1.288-1.18 1.87-.728.063-1.466.098-2.21.098-.74 0-1.477-.035-2.202-.093-.406-.582-.802-1.204-1.183-1.86-.372-.64-.71-1.29-1.018-1.946.303-.657.646-1.313 1.013-1.954.38-.66.773-1.286 1.18-1.868.728-.064 1.466-.098 2.21-.098zm-3.635.254c-.24.377-.48.763-.704 1.16-.225.39-.435.782-.635 1.174-.265-.656-.49-1.31-.676-1.947.64-.15 1.315-.283 2.015-.386zm7.26 0c.695.103 1.365.23 2.006.387-.18.632-.405 1.282-.66 1.933-.2-.39-.41-.783-.64-1.174-.225-.392-.465-.774-.705-1.146zm3.063.675c.484.15.944.317 1.375.498 1.732.74 2.852 1.708 2.852 2.476-.005.768-1.125 1.74-2.857 2.475-.42.18-.88.342-1.355.493-.28-.958-.646-1.956-1.1-2.98.45-1.017.81-2.01 1.085-2.964zm-13.395.004c.278.96.645 1.957 1.1 2.98-.45 1.017-.812 2.01-1.086 2.964-.484-.15-.944-.318-1.37-.5-1.732-.737-2.852-1.706-2.852-2.474 0-.768 1.12-1.742 2.852-2.476.42-.18.88-.342 1.356-.494zm11.678 4.28c.265.657.49 1.312.676 1.948-.64.157-1.316.29-2.016.39.24-.375.48-.762.705-1.158.225-.39.435-.788.636-1.18zm-9.945.02c.2.392.41.783.64 1.175.23.39.465.772.705 1.143-.695-.102-1.365-.23-2.006-.386.18-.63.406-1.282.66-1.933zM17.92 16.32c.112.493.2.968.254 1.423.23 1.868-.054 3.32-.714 3.708-.147.09-.338.128-.563.128-1.012 0-2.514-.807-4.11-2.28.686-.72 1.37-1.536 2.02-2.44 1.107-.118 2.154-.3 3.113-.54zm-11.83.01c.96.234 2.006.415 3.107.532.66.905 1.345 1.727 2.035 2.446-1.595 1.483-3.092 2.295-4.11 2.295-.22-.005-.406-.05-.553-.132-.666-.38-.955-1.834-.73-3.703.054-.46.142-.944.25-1.438zm4.56.64c.44.02.89.034 1.345.034.46 0 .915-.01 1.36-.034-.44.572-.895 1.095-1.345 1.565-.455-.47-.91-.993-1.36-1.565z",
    "Vite": "M13.056 23.238a.57.57 0 0 1-1.02-.355v-5.202c0-.63-.512-1.143-1.144-1.143H5.148a.57.57 0 0 1-.464-.903l3.777-5.29c.54-.753 0-1.804-.93-1.804H.57a.574.574 0 0 1-.543-.746.6.6 0 0 1 .08-.157L5.008.78a.57.57 0 0 1 .467-.24h14.589a.57.57 0 0 1 .466.903l-3.778 5.29c-.54.755 0 1.806.93 1.806h5.745c.238 0 .424.138.513.322a.56.56 0 0 1-.063.603z",
    "Three.js": "M.38 0a.268.268 0 0 0-.256.332l2.894 11.716a.268.268 0 0 0 .01.04l2.89 11.708a.268.268 0 0 0 .447.128L23.802 7.15a.268.268 0 0 0-.112-.45l-5.784-1.667a.268.268 0 0 0-.123-.035L6.38 1.715a.268.268 0 0 0-.144-.04L.456.01A.268.268 0 0 0 .38 0zm.374.654L5.71 2.08 1.99 5.664zM6.61 2.34l4.864 1.4-3.65 3.515zm-.522.12l1.217 4.926-4.877-1.4zm6.28 1.538l4.878 1.404-3.662 3.53zm-.52.13l1.208 4.9-4.853-1.392zm6.3 1.534l4.947 1.424-3.715 3.574zm-.524.12l1.215 4.926-4.876-1.398zm-15.432.696l4.964 1.424-3.726 3.586zM8.047 8.15l4.877 1.4-3.66 3.527zm-.518.137l1.236 5.017-4.963-1.432zm6.274 1.535l4.965 1.425-3.73 3.586zm-.52.127l1.235 5.012-4.958-1.43zm-9.63 2.438l4.873 1.406-3.656 3.523zm5.854 1.687l4.863 1.403-3.648 3.51zm-.54.04l1.214 4.927-4.875-1.4zm-3.896 4.02l5.037 1.442-3.782 3.638z",
    "Node.js": "M11.998,24c-0.321,0-0.641-0.084-0.922-0.247l-2.936-1.737c-0.438-0.245-0.224-0.332-0.08-0.383 c0.585-0.203,0.703-0.25,1.328-0.604c0.065-0.037,0.151-0.023,0.218,0.017l2.256,1.339c0.082,0.045,0.197,0.045,0.272,0l8.795-5.076 c0.082-0.047,0.134-0.141,0.134-0.238V6.921c0-0.099-0.053-0.192-0.137-0.242l-8.791-5.072c-0.081-0.047-0.189-0.047-0.271,0 L3.075,6.68C2.99,6.729,2.936,6.825,2.936,6.921v10.15c0,0.097,0.054,0.189,0.139,0.235l2.409,1.392 c1.307,0.654,2.108-0.116,2.108-0.89V7.787c0-0.142,0.114-0.253,0.256-0.253h1.115c0.139,0,0.255,0.112,0.255,0.253v10.021 c0,1.745-0.95,2.745-2.604,2.745c-0.508,0-0.909,0-2.026-0.551L2.28,18.675c-0.57-0.329-0.922-0.945-0.922-1.604V6.921 c0-0.659,0.353-1.275,0.922-1.603l8.795-5.082c0.557-0.315,1.296-0.315,1.848,0l8.794,5.082c0.57,0.329,0.924,0.944,0.924,1.603 v10.15c0,0.659-0.354,1.273-0.924,1.604l-8.794,5.078C12.643,23.916,12.324,24,11.998,24z M19.099,13.993 c0-1.9-1.284-2.406-3.987-2.763c-2.731-0.361-3.009-0.548-3.009-1.187c0-0.528,0.235-1.233,2.258-1.233 c1.807,0,2.473,0.389,2.747,1.607c0.024,0.115,0.129,0.199,0.247,0.199h1.141c0.071,0,0.138-0.031,0.186-0.081 c0.048-0.054,0.074-0.123,0.067-0.196c-0.177-2.098-1.571-3.076-4.388-3.076c-2.508,0-4.004,1.058-4.004,2.833 c0,1.925,1.488,2.457,3.895,2.695c2.88,0.282,3.103,0.703,3.103,1.269c0,0.983-0.789,1.402-2.642,1.402 c-2.327,0-2.839-0.584-3.011-1.742c-0.02-0.124-0.126-0.215-0.253-0.215h-1.137c-0.141,0-0.254,0.112-0.254,0.253 c0,1.482,0.806,3.248,4.655,3.248C17.501,17.007,19.099,15.91,19.099,13.993z",
    "Tailwind": "M12.001 4.8c-3.2 0-5.2 1.6-6 4.8 1.2-1.6 2.6-2.2 4.2-1.8.913.228 1.565.89 2.288 1.624C13.666 10.618 15.027 12 18.001 12c3.2 0 5.2-1.6 6-4.8-1.2 1.6-2.6 2.2-4.2 1.8-.913-.228-1.565-.89-2.288-1.624C16.337 6.182 14.976 4.8 12.001 4.8zm-6 7.2c-3.2 0-5.2 1.6-6 4.8 1.2-1.6 2.6-2.2 4.2-1.8.913.228 1.565.89 2.288 1.624 1.177 1.194 2.538 2.576 5.512 2.576 3.2 0 5.2-1.6 6-4.8-1.2 1.6-2.6 2.2-4.2 1.8-.913-.228-1.565-.89-2.288-1.624C10.337 13.382 8.976 12 6.001 12z",
    "Git": "M23.546 10.93L13.067.452c-.604-.603-1.582-.603-2.188 0L8.708 2.627l2.76 2.76c.645-.215 1.379-.07 1.889.441.516.515.658 1.258.438 1.9l2.658 2.66c.645-.223 1.387-.078 1.9.435.721.72.721 1.884 0 2.604-.719.719-1.881.719-2.6 0-.539-.541-.674-1.337-.404-1.996L12.86 8.955v6.525c.176.086.342.203.488.348.713.721.713 1.883 0 2.6-.719.721-1.889.721-2.609 0-.719-.719-.719-1.879 0-2.598.182-.18.387-.316.605-.406V8.835c-.217-.091-.424-.222-.6-.401-.545-.545-.676-1.342-.396-2.009L7.636 3.7.45 10.881c-.6.605-.6 1.584 0 2.189l10.48 10.477c.604.604 1.582.604 2.186 0l10.43-10.43c.605-.603.605-1.582 0-2.187",
    "PyTorch": "M12.005 0L4.952 7.053a9.865 9.865 0 0 0 0 14.022 9.866 9.866 0 0 0 14.022 0c3.984-3.9 3.986-10.205.085-14.023l-1.744 1.743c2.904 2.905 2.904 7.634 0 10.538s-7.634 2.904-10.538 0-2.904-7.634 0-10.538l4.647-4.646.581-.664zm3.568 3.9a1.327 1.327 0 0 0-1.328 1.328 1.327 1.327 0 0 0 1.328 1.328 1.327 1.327 0 0 0 1.328-1.328A1.327 1.327 0 0 0 15.573 3.9z",
    "TensorFlow": "M1.292 5.856L11.54 0v24l-4.095-2.378V7.603l-6.168 3.564.015-5.31zm21.43 5.311l-.014-5.31L12.46 0v24l4.095-2.378V14.87l3.092 1.788-.018-4.618-3.074-1.756V7.603l6.168 3.564z",
    "Hugging Face": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 2c4.41 0 8 3.59 8 8 0 1.48-.41 2.86-1.12 4.05-.36-.95-1.13-1.69-2.1-1.95.24-.65.22-1.38-.07-2.02a2.5 2.5 0 0 0-1.12-1.1c.26-.6.41-1.26.41-1.98a4 4 0 0 0-8 0c0 .72.15 1.38.41 1.98-.49.26-.88.65-1.12 1.1-.29.64-.31 1.37-.07 2.02-.97.26-1.74 1-2.1 1.95A7.96 7.96 0 0 1 4 12c0-4.41 3.59-8 8-8zm-3 6.25a1.25 1.25 0 1 0 0-2.5 1.25 1.25 0 0 0 0 2.5zm6 0a1.25 1.25 0 1 0 0-2.5 1.25 1.25 0 0 0 0 2.5zm-6.1 2.45c.75 1.15 1.85 1.8 3.1 1.8s2.35-.65 3.1-1.8l1.25.8c-1.05 1.6-2.6 2.5-4.35 2.5s-3.3-.9-4.35-2.5l1.25-.8z",
    "GitHub": "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12",
    "LinkedIn": "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z",
    "Instagram": "M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 1 0 0 12.324 6.162 6.162 0 0 0 0-12.324zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.406-11.845a1.44 1.44 0 1 0 0 2.881 1.44 1.44 0 0 0 0-2.881z",
    "Email": "M2 4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h20a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2H2zm0 2h20l-10 6.5L2 6zm0 2.4V18h20V8.4l-9.45 6.14a1 1 0 0 1-1.1 0L2 8.4z",
}


def write_svg(name: str, content: str) -> Path:
    ASSETS.mkdir(parents=True, exist_ok=True)
    target = ASSETS / name
    clean = content.strip() + "\n"
    issues = check_svg_constraints(name, clean)
    if issues:
        raise ValueError("SVG audit failed:\n" + "\n".join(issues))
    target.write_text(clean, encoding="utf-8")
    print(f"Wrote assets/{name} ({len(clean.encode('utf-8'))} bytes)")
    return target


def _render_scattered_cells(
    cells: list[tuple[int, int, int, int, int]],
    palette: list[str],
    prefix: str,
    rng: random.Random,
    num_buckets: int = 56,
    shimmer_ratio: float = 0.06,
    n_shimmer: int = 6,
    draw_outlines: bool = True,
    cluster_indices: dict[int, int] | None = None,
) -> tuple[str, str]:
    """
    Renders arbitrary (x, y, w, h, color_idx) cells with:
      - Faint ~5% dark-red empty outlines at t=0s
      - Truly random bell-curve bucket assignment across ALL cells
      - Grouped calm post-boot shimmer on ~shimmer_ratio of cells
      - Optional localized cluster glitch groups (1-cell offset + crimson/gold split)
    Returns (outlines_svg, cells_svg).
    """
    cluster_indices = cluster_indices or {}
    outlines: list[str] = []
    normal: list[str] = []
    sh_groups: dict[int, list[str]] = {k: [] for k in range(n_shimmer)}
    cl_groups: dict[int, list[str]] = {}
    cl_r: dict[int, list[str]] = {}
    cl_g: dict[int, list[str]] = {}

    pool = [i for i in range(len(cells)) if i not in cluster_indices]
    sh_count = max(2, int(len(cells) * shimmer_ratio)) if shimmer_ratio > 0 and pool else 0
    sh_set = set(rng.sample(pool, min(sh_count, len(pool))))

    for idx, (x, y, w, h, cidx) in enumerate(cells):
        fill = palette[cidx]
        b = rng.randrange(num_buckets)
        if draw_outlines:
            outlines.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#160206" fill-opacity="0.22" '
                f'stroke="{RED_5}" stroke-width="0.6" stroke-opacity="0.065"/>'
            )
        rect_s = f'<rect class="{prefix}-px {prefix}-c{cidx} {prefix}-d{b}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
        if idx in cluster_indices:
            cid = cluster_indices[idx]
            cl_groups.setdefault(cid, []).append(rect_s)
            cl_r.setdefault(cid, []).append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{RED_5}"/>')
            cl_g.setdefault(cid, []).append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{GOLD}"/>')
        elif idx in sh_set:
            sh_groups[idx % n_shimmer].append(rect_s)
        else:
            normal.append(rect_s)

    parts: list[str] = []
    if normal:
        parts.append("<g>" + "".join(normal) + "</g>")
    for k in range(n_shimmer):
        if sh_groups[k]:
            parts.append(f'<g class="{prefix}-sh{k}">' + "".join(sh_groups[k]) + "</g>")
    for cid in sorted(cl_groups):
        parts.append(f'<g class="glitch-ghost {prefix}-cl{cid}-r">' + "".join(cl_r[cid]) + "</g>")
        parts.append(f'<g class="glitch-ghost {prefix}-cl{cid}-g">' + "".join(cl_g[cid]) + "</g>")
        parts.append(f'<g class="{prefix}-cl{cid}">' + "".join(cl_groups[cid]) + "</g>")

    return "".join(outlines), "\n  ".join(parts)


# ============================================================================
# 1. HERO BANNER (920x340) — NO SWEEPING LINES; DEBAJIT BOOTS FIRST, AVATAR ~3s LATER
# ============================================================================
def build_hero() -> str:
    W, H = 920, 340
    rng = random.Random(42)

    # Left: 44x44 red pixel-mosaic portrait — starts SEPARATELY at t=3.0s from completely black,
    # builds over ~6.2s, with eyes & glasses edges flashing LAST (~8.9s..10.1s)
    av_cells = extract_mosaic_cells(DEFAULT_SRC, grid_n=44)
    av_css, av_markup = render_avatar_blocks(
        av_cells,
        origin_x=24,
        origin_y=36,
        cell_size=5,
        gap=1,
        prefix="hav",
        seed=55,
        start_delay=3.0,
        body_span=6.2,
        eye_start=8.9,
        eye_span=1.2,
    )

    # Right: giant pixel-block "DEBAJIT" + pixel divider + frame pixels booting randomly over ~5.4s
    hero_palette = [RED_2, RED_3, RED_4, RED_5, GOLD, GOLD_BRIGHT]
    num_buckets = 56
    h_boot_css = pixel_boot_css("hb", hero_palette, num_buckets=num_buckets, t_start=0.15, t_span=5.25, cell_dur=0.68)
    h_sh_css = shimmer_groups_css("hb", post_boot_t=6.4, n_groups=6)
    h_cl_css = cluster_glitch_css("hb", step_x=13, post_boot_t=7.6, n_clusters=2)

    word = "DEBAJIT"
    cell = 11
    gap = 2
    step = cell + gap
    letter_w = 5 * step - gap
    letter_gap = 14
    start_x = 324
    start_y = 66
    word_h = 7 * step - gap

    # Partition DEBAJIT blocks directly into 3 horizontal glitch bands (rows 0-1, 2-4, 5-6)
    # so every block lives once in the main DOM (zero <use> shadow-tree CSS issues, compact size)
    band_cells: dict[int, list[tuple[int, int, int, int, int]]] = {0: [], 1: [], 2: []}
    block_coords: list[tuple[int, int, int, int]] = []
    for li, ch in enumerate(word):
        grid = PIXEL_FONT_5X7[ch]
        lx = start_x + li * (letter_w + letter_gap)
        for r_idx, row_str in enumerate(grid):
            band = 0 if r_idx <= 1 else (1 if r_idx <= 4 else 2)
            for c_idx, bit in enumerate(row_str):
                if bit == "1":
                    block_coords.append((lx + c_idx * step, start_y + r_idx * step, li, band))

    gold_set = set(rng.sample(range(len(block_coords)), min(12, len(block_coords))))
    crimson_idxs = [0, 1, 2, 3, 2, 3]
    for i, (bx, by, li, band) in enumerate(block_coords):
        if i in gold_set:
            cidx = 4 if i % 2 == 0 else 5
        else:
            cidx = crimson_idxs[(bx + by + li) % len(crimson_idxs)]
        band_cells[band].append((bx, by, cell, cell, cidx))

    band_outlines: list[str] = []
    band_markups: list[str] = []
    for b_idx in range(3):
        b_list = band_cells[b_idx]
        cl_map = {k: 0 for k in range(3, min(7, len(b_list)))} if b_idx == 1 else (
            {k: 1 for k in range(2, min(6, len(b_list)))} if b_idx == 2 else {}
        )
        o_svg, m_svg = _render_scattered_cells(
            b_list,
            hero_palette,
            prefix="hb",
            rng=rng,
            num_buckets=num_buckets,
            shimmer_ratio=0.07,
            n_shimmer=6,
            draw_outlines=True,
            cluster_indices=cl_map,
        )
        band_outlines.append(o_svg)
        band_markups.append(m_svg)

    word_outlines = "".join(band_outlines)

    # Shared ghost geometry for DEBAJIT RGB-style crimson/gold bursts (static fill, safe in <use>)
    ghost_rects = "".join(
        f'<rect x="{bx}" y="{by}" width="{cell}" height="{cell}"/>' for bx, by, _, _ in block_coords
    )

    # Pixel-segmented divider below DEBAJIT + pixel-boot portrait frame + micro top divider
    chrome_cells: list[tuple[int, int, int, int, int]] = []
    # Divider below DEBAJIT (x=324..884, y=174)
    dx = 324
    di = 0
    while dx <= 880:
        cidx = 3 if di < 15 else (4 if di < 20 else 0)
        chrome_cells.append((dx, 174, 5, 3, cidx))
        dx += 8
        di += 1
    # Portrait frame perimeter pixels (boots early with hero, while inside portrait stays pure black until 3.0s)
    for px, py, role in pixel_border_coords(19, 33, 274, 274, cell=4, step=12):
        cidx = 4 if role == 2 else (3 if role == 1 else 0)
        chrome_cells.append((px, py, 4, 4, cidx))
    # Subtle outer panel corner pixels
    for px, py, cidx in (
        (2, 2, 3), (8, 2, 3), (2, 8, 3),
        (W - 6, 2, 4), (W - 12, 2, 4), (W - 6, 8, 4),
        (2, H - 6, 4), (8, H - 6, 4), (2, H - 12, 4),
        (W - 6, H - 6, 3), (W - 12, H - 6, 3), (W - 6, H - 12, 3),
    ):
        chrome_cells.append((px, py, 4, 4, cidx))

    chrome_outlines, chrome_markup = _render_scattered_cells(
        chrome_cells,
        hero_palette,
        prefix="hb",
        rng=rng,
        num_buckets=num_buckets,
        shimmer_ratio=0.05,
        n_shimmer=4,
        draw_outlines=True,
    )

    # 3 horizontal glitch slice bands across DEBAJIT (delayed until after boot!)
    slice_h = word_h // 3 + 2
    s1_y = start_y - 2
    s2_y = start_y + slice_h - 1
    s3_y = start_y + slice_h * 2 - 2

    # Cycling tagline typing animation (starts after hero boot gets going)
    slot = 4.5
    total_cycle = slot * len(HERO_TAGLINES)
    tag_x = 348
    tag_y = 225
    tag_groups: list[str] = []
    for idx, line in enumerate(HERO_TAGLINES):
        t0 = idx * slot
        t_in = t0 / total_cycle
        t_typed = (t0 + 1.25) / total_cycle
        t_hold = (t0 + 3.90) / total_cycle
        t_out = (t0 + 4.30) / total_cycle
        line_w = round(len(line) * 8.2) + 12
        tag_groups.append(f"""
    <clipPath id="hero-tl-clip-{idx}">
      <rect x="{tag_x}" y="{tag_y - 16}" width="0" height="22">
        <animate attributeName="width"
          values="0;0;{line_w};{line_w};0;0"
          keyTimes="0;{t_in:.4f};{t_typed:.4f};{t_hold:.4f};{t_out:.4f};1"
          dur="{total_cycle:.1f}s" begin="2.4s" repeatCount="indefinite"/>
      </rect>
    </clipPath>""")

    tag_texts = "".join(
        f'<g clip-path="url(#hero-tl-clip-{idx})">'
        f'<text x="{tag_x}" y="{tag_y}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="{TEXT_WHITE}">{esc(line)}</text>'
        f"</g>"
        for idx, line in enumerate(HERO_TAGLINES)
    )

    cur_vals: list[str] = []
    cur_times: list[str] = []
    for idx, line in enumerate(HERO_TAGLINES):
        t0 = idx * slot
        line_w = round(len(line) * 8.2) + 6
        cur_vals.extend([str(tag_x), str(tag_x + line_w), str(tag_x + line_w), str(tag_x)])
        cur_times.extend([
            f"{t0 / total_cycle:.4f}",
            f"{(t0 + 1.25) / total_cycle:.4f}",
            f"{(t0 + 3.90) / total_cycle:.4f}",
            f"{(t0 + 4.30) / total_cycle:.4f}",
        ])
    cur_vals.append(str(tag_x))
    cur_times.append("1")

    ui_fade = fade_reveal_css("hu", delay=2.2, dur=1.1, cls="ui")
    meta_fade = fade_reveal_css("hm", delay=1.4, dur=0.9, cls="meta")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="DEBAJIT — Founder and CEO of Singularity Horizon Technologies">
  <defs>
    {crt_defs("hero", include_noise=True)}
    <g id="hero-ghost-geom">{ghost_rects}</g>
    {"".join(tag_groups)}
  </defs>
  <style>
    {av_css}
    {h_boot_css}
    {h_sh_css}
    {h_cl_css}
    {ui_fade}
    {meta_fade}

    /* Subtle whole-hero CRT opacity breath (0.96 to 1.0, calm and cinematic) */
    .hero-crt {{ animation: hero-crt-flk 6.4s ease-in-out 2.0s infinite; }}
    @keyframes hero-crt-flk {{
      0%, 72%, 78%, 100% {{ opacity: 1; }}
      75% {{ opacity: 0.96; }}
      91% {{ opacity: 0.975; }}
      94% {{ opacity: 1; }}
    }}

    /* Post-boot chromatic crimson + gold split bursts on DEBAJIT (ZERO BLUE) */
    .h-ghost-red {{ opacity: 0; animation: h-gr 8.8s steps(1, end) 6.6s infinite; }}
    .h-ghost-gold {{ opacity: 0; animation: h-gg 8.8s steps(1, end) 6.6s infinite; }}
    @keyframes h-gr {{
      0%, 93%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      94% {{ opacity: 0.72; transform: translate(-5px, 0); }}
      95.2% {{ opacity: 0.55; transform: translate(6px, -1px); }}
      96.4% {{ opacity: 0; transform: translate(0, 0); }}
      97.6% {{ opacity: 0.65; transform: translate(-3px, 1px); }}
      98.8% {{ opacity: 0; transform: translate(0, 0); }}
    }}
    @keyframes h-gg {{
      0%, 93%, 100% {{ opacity: 0; transform: translate(0, 0); }}
      94% {{ opacity: 0.65; transform: translate(5px, 0); }}
      95.2% {{ opacity: 0.50; transform: translate(-6px, 1px); }}
      96.4% {{ opacity: 0; transform: translate(0, 0); }}
      97.6% {{ opacity: 0.60; transform: translate(3px, -1px); }}
      98.8% {{ opacity: 0; transform: translate(0, 0); }}
    }}

    /* Post-boot 3-slice horizontal displacement bursts on DEBAJIT */
    .h-s1 {{ animation: h-shift1 8.8s steps(1, end) 6.6s infinite; }}
    .h-s2 {{ animation: h-shift2 8.8s steps(1, end) 6.6s infinite; }}
    .h-s3 {{ animation: h-shift3 8.8s steps(1, end) 6.6s infinite; }}
    @keyframes h-shift1 {{
      0%, 93%, 96.4%, 98.8%, 100% {{ transform: translate(0, 0); }}
      94% {{ transform: translate(-7px, 0); }}
      95.2% {{ transform: translate(4px, 0); }}
      97.6% {{ transform: translate(-3px, 0); }}
    }}
    @keyframes h-shift2 {{
      0%, 93%, 96.4%, 98.8%, 100% {{ transform: translate(0, 0); }}
      94% {{ transform: translate(8px, 0); }}
      95.2% {{ transform: translate(-6px, 0); }}
      97.6% {{ transform: translate(5px, 0); }}
    }}
    @keyframes h-shift3 {{
      0%, 93%, 96.4%, 98.8%, 100% {{ transform: translate(0, 0); }}
      94% {{ transform: translate(-4px, 0); }}
      95.2% {{ transform: translate(7px, 0); }}
      97.6% {{ transform: translate(-3px, 0); }}
    }}

    .h-cur {{ animation: h-blink 0.95s steps(1, end) infinite; }}
    @keyframes h-blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      #hero-tl-clip-0 rect {{ width: 420px !important; }}
    }}
    {reduced_motion_css()}
  </style>

  <g class="hero-crt">
    {crt_backdrop("hero", W, H, border=True, noise=True, corner_ticks=False)}

    <!-- Faint dark-red empty cell outlines at t=0s -->
    <g>{chrome_outlines}</g>
    <g>{word_outlines}</g>

    <!-- Booting frame and divider pixels -->
    {chrome_markup}

    <!-- Top micro telemetry strip (subtle fade-in, ZERO horizontal moving line) -->
    <g class="hm-meta reveal-static" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.2">
      <rect x="24" y="13" width="6" height="6" fill="{RED_5}"/>
      <text x="38" y="20" fill="{TEXT_MUTED}">debajit-ai / README.md</text>
      <text x="896" y="20" text-anchor="end" fill="{GOLD}">SINGULARITY HORIZON // FOUNDER</text>
    </g>

    <!-- Left: Pure-black portrait chamber; avatar pixels start lighting up SEPARATELY at t=3.0s -->
    <rect x="21" y="35" width="270" height="270" fill="{BG_BLACK}"/>
    <g>
      {av_markup}
    </g>

    <!-- Right: Pixel-Block "DEBAJIT" with post-boot crimson/gold split and 3-slice displacement -->
    <g class="glitch-ghost h-ghost-red" fill="{RED_5}"><use href="#hero-ghost-geom"/></g>
    <g class="glitch-ghost h-ghost-gold" fill="{GOLD}"><use href="#hero-ghost-geom"/></g>
    <g class="h-s1">{band_markups[0]}</g>
    <g class="h-s2">{band_markups[1]}</g>
    <g class="h-s3">{band_markups[2]}</g>

    <!-- Cycling Terminal Tagline Bar + Identity Pills + Status (fade in cleanly as panel boots) -->
    <g class="hu-ui reveal-static">
      <rect x="324" y="196" width="560" height="44" fill="{BG_CARD}" stroke="{BORDER_MID}" stroke-width="1"/>
      <rect x="324" y="196" width="4" height="44" fill="{RED_5}"/>
      <text x="334" y="225" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{GOLD}">&gt;</text>
      {tag_texts}
      <rect class="h-cur" x="{tag_x}" y="211" width="8" height="16" fill="{RED_5}">
        <animate attributeName="x" values="{";".join(cur_vals)}" keyTimes="{";".join(cur_times)}" dur="{total_cycle:.1f}s" begin="2.4s" repeatCount="indefinite"/>
      </rect>

      <g font-family="{FONT_MONO}" font-size="11.5">
        <rect x="324" y="256" width="174" height="24" fill="{BG_TILE}" stroke="{BORDER_DIM}"/>
        <rect x="324" y="256" width="3" height="24" fill="{GOLD}"/>
        <text x="336" y="272" fill="{GOLD}">ROLE</text>
        <text x="376" y="272" fill="{TEXT_WHITE}">Founder &amp; CEO</text>

        <rect x="508" y="256" width="176" height="24" fill="{BG_TILE}" stroke="{BORDER_DIM}"/>
        <rect x="508" y="256" width="3" height="24" fill="{RED_5}"/>
        <text x="520" y="272" fill="{RED_5}">STUDY</text>
        <text x="564" y="272" fill="{TEXT_WHITE}">LPU AI&amp;ML '29</text>

        <rect x="694" y="256" width="190" height="24" fill="{BG_TILE}" stroke="{BORDER_DIM}"/>
        <rect x="694" y="256" width="3" height="24" fill="{GOLD}"/>
        <text x="706" y="272" fill="{GOLD}">MODE</text>
        <text x="746" y="272" fill="{TEXT_WHITE}">Indie Builder</text>
      </g>

      <g font-family="{FONT_MONO}" font-size="11" letter-spacing="1">
        <text x="324" y="312" fill="{TEXT_MUTED}">USER: <tspan fill="{TEXT_SOFT}">debajit-ai</tspan> // <tspan fill="{RED_5}">ONLINE</tspan></text>
        <text x="884" y="312" text-anchor="end" fill="{TEXT_MUTED}">SIGNAL: <tspan fill="{GOLD}">[LOCKED]</tspan></text>
      </g>
    </g>
  </g>
</svg>"""


# ============================================================================
# 2. TERMINAL SECTION HEADERS (920x46)
# ============================================================================
def build_header(prefix: str, title: str, cmd: str, dur: float, delay: float, count_tag: str = "") -> str:
    W, H = 920, 46
    h_css, h_svg = glitch_header_group(
        prefix, title, cmd, x=16, y=28, dur=dur, delay=delay, count_tag=count_tag, line_width=888
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{esc(title)} — {esc(cmd)}">
  <defs>
    {crt_defs(prefix, include_noise=False)}
  </defs>
  <style>
    {h_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop(prefix, W, H, border=False, noise=False)}
  {h_svg}
</svg>"""


# ============================================================================
# 3. ABOUT — git log --graph (920x244, real facts ONLY, pixel-block rail, NO line draw)
# ============================================================================
def build_about() -> str:
    W, H = 920, 244
    rng = random.Random(108)
    commits = [
        ("a7c4e1b", "(HEAD -> main)", "Founder & CEO of Singularity Horizon Technologies Pvt. Ltd.", "active", True),
        ("8f2d904", "", "co-founded Singularity Horizon with Divyanshu Sisodiya", "co-founder", False),
        ("5e9b31a", "", "building the company independently while studying", "indie", False),
        ("3c7a0f2", "", "B.Tech CSE (AI & ML) student at Lovely Professional University", "2025-2029", False),
        ("1b04d8e", "", "init: Debajit — debajit.singularity@proton.me", "origin", False),
    ]

    pal = [RED_2, RED_4, RED_5, GOLD]
    num_buckets = 52
    boot_css = pixel_boot_css("abp", pal, num_buckets=num_buckets, t_start=0.15, t_span=5.2, cell_dur=0.65)
    sh_css = shimmer_groups_css("abp", post_boot_t=6.3, n_groups=5)
    cl_css = cluster_glitch_css("abp", step_x=8, post_boot_t=7.8, n_clusters=1)

    # Pixel perimeter + pixel-block vertical git rail (NO continuous animated line!)
    cells: list[tuple[int, int, int, int, int]] = []
    for px, py, role in pixel_border_coords(6, 6, W - 12, H - 12, cell=4, step=14):
        cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))

    # Vertical git rail made of discrete 4x4 pixel blocks (y=36..204)
    ry = 36
    while ry <= 204:
        cells.append((28, ry, 4, 4, 1))
        ry += 8

    # Commit node pixel clusters
    for idx, (_, _, _, _, is_head) in enumerate(commits):
        cy = 40 + idx * 42
        if is_head:
            # 3x3 hollow crimson square + gold core
            for dy in (-6, -2, 2):
                for dx in (-6, -2, 2):
                    cidx = 3 if (dx == -2 and dy == -2) else 2
                    cells.append((30 + dx, cy + dy, 4, 4, cidx))
        else:
            for dy in (-4, 0):
                for dx in (-4, 0):
                    cells.append((30 + dx, cy + dy, 4, 4, 2 if dx == dy else 1))

    cl_map = {i: 0 for i in range(4, 9)}
    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="abp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.06, n_shimmer=5, cluster_indices=cl_map
    )

    clips: list[str] = []
    rows: list[str] = []
    for idx, (hsh, tag, msg, meta, is_head) in enumerate(commits):
        y = 44 + idx * 42
        begin = round(0.9 + idx * 0.72, 2)
        clips.append(
            f'<clipPath id="ab-clip-{idx}">'
            f'<rect x="52" y="{y - 16}" width="0" height="24">'
            f'<animate attributeName="width" from="0" to="848" dur="0.95s" begin="{begin}s" '
            f'calcMode="spline" keySplines="0.22 0.61 0.36 1" keyTimes="0;1" fill="freeze"/>'
            f"</rect></clipPath>"
        )
        tag_span = f' <tspan fill="{RED_5}" font-weight="700">{esc(tag)}</tspan>' if tag else ""
        rows.append(f"""
  <g clip-path="url(#ab-clip-{idx})" class="reveal-static">
    <text x="54" y="{y}" font-family="{FONT_MONO}" font-size="13.5">
      <tspan fill="{GOLD if is_head else RED_4}" font-weight="700">{hsh}</tspan>{tag_span}
      <tspan fill="{TEXT_WHITE}">  {esc(msg)}</tspan>
    </text>
    <text x="894" y="{y}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{TEXT_MUTED}">{esc(meta)}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="About Debajit styled as git log graph">
  <defs>
    {crt_defs("ab", include_noise=False)}
    {"".join(clips)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {cl_css}
    @media (prefers-reduced-motion: reduce) {{
      clipPath rect {{ width: 848px !important; }}
    }}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("ab", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}
  {"".join(rows)}
</svg>"""


# ============================================================================
# 4. STARTUP — cat ~/singularity-horizon/README (920x238, NEW)
# ============================================================================
def build_startup() -> str:
    W, H = 920, 238
    rng = random.Random(204)
    pal = [RED_1, RED_3, RED_5, GOLD, GOLD_BRIGHT]
    num_buckets = 56
    boot_css = pixel_boot_css("stp", pal, num_buckets=num_buckets, t_start=0.15, t_span=5.55, cell_dur=0.68)
    sh_css = shimmer_groups_css("stp", post_boot_t=6.7, n_groups=6)
    cl_css = cluster_glitch_css("stp", step_x=8, post_boot_t=8.2, n_clusters=2)
    txt_css = fade_reveal_css("stp", delay=2.4, dur=1.1, cls="txt")

    cells: list[tuple[int, int, int, int, int]] = []
    # Left company card border (18, 16, 434, 206)
    for px, py, role in pixel_border_coords(18, 16, 434, 206, cell=4, step=12):
        cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))
    # Right mini org/ecosystem diagram border (468, 16, 434, 206)
    for px, py, role in pixel_border_coords(468, 16, 434, 206, cell=4, step=12):
        cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))

    # Left card pixel emblem (small 4x4 SiHo matrix badge at x=36, y=34)
    emblem = ["1111", "1001", "1011", "1111"]
    for er, row_s in enumerate(emblem):
        for ec, bit in enumerate(row_s):
            if bit == "1":
                cidx = 4 if (er == 2 and ec == 2) else (3 if (er in (0, 3) and ec in (0, 3)) else 2)
                cells.append((36 + ec * 6, 34 + er * 6, 4, 4, cidx))

    # Right diagram: Mini Org / Ecosystem Pixel Graph (ZERO lines — pixel-dot links only!)
    # Top hub box: SiHo CORE (x=612, y=34, w=146, h=42)
    for px, py, role in pixel_border_coords(612, 34, 146, 42, cell=3, step=9):
        cells.append((px, py, 3, 3, 4 if role == 2 else 2))

    # 3 child node boxes (y=138, h=62): LEADERSHIP, AI SYSTEMS, WEB / 3D
    node_boxes = [
        (486, 138, 126, 62),
        (622, 138, 126, 62),
        (758, 138, 126, 62),
    ]
    for nx, ny, nw, nh in node_boxes:
        for px, py, role in pixel_border_coords(nx, ny, nw, nh, cell=3, step=9):
            cells.append((px, py, 3, 3, 3 if role == 2 else 1))

    # Discrete pixel-dot connectors from hub bottom (x=685, y=82) to bus (y=106) and down to 3 children
    for py in (82, 90, 98, 106):
        cells.append((683, py, 4, 4, 3 if py == 106 else 2))
    # Horizontal pixel bus (x=549 .. 821, y=106)
    bx = 549
    while bx <= 821:
        if bx != 683:
            cells.append((bx, 106, 4, 4, 1 if (bx // 8) % 2 else 2))
        bx += 8
    # Vertical drops into the 3 child nodes
    for drop_x in (549, 683, 821):
        for py in (114, 122, 130):
            cells.append((drop_x, py, 4, 4, 2 if py == 130 else 1))

    cl_map = {i: 0 for i in range(10, 15)}
    cl_map.update({i: 1 for i in range(len(cells) - 12, len(cells) - 7)})

    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="stp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.06, n_shimmer=6, cluster_indices=cl_map
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Singularity Horizon Technologies Pvt. Ltd. (SiHo) company profile and mini ecosystem diagram">
  <defs>
    {crt_defs("st", include_noise=False)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {cl_css}
    {txt_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("st", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}

  <!-- Left: Company Pixel Card -->
  <g class="stp-txt reveal-static" font-family="{FONT_MONO}">
    <text x="72" y="45" font-size="14" font-weight="700" fill="{TEXT_WHITE}">Singularity Horizon</text>
    <text x="72" y="61" font-size="11" fill="{GOLD}">Technologies Pvt. Ltd.  [SiHo]</text>

    <line x1="34" y1="76" x2="436" y2="76" stroke="{BORDER_DIM}" stroke-width="1"/>
    <text x="34" y="100" font-size="12"><tspan fill="{RED_5}" font-weight="700">FOUNDER  </tspan><tspan fill="{TEXT_WHITE}">Debajit Goswami (Founder &amp; CEO)</tspan></text>
    <text x="34" y="124" font-size="12"><tspan fill="{GOLD}" font-weight="700">CO-FNDR  </tspan><tspan fill="{TEXT_WHITE}">Divyanshu Sisodiya</tspan></text>
    <text x="34" y="148" font-size="12"><tspan fill="{RED_5}" font-weight="700">DOMAIN   </tspan><tspan fill="{TEXT_SOFT}">AI systems &amp; software platforms</tspan></text>
    <text x="34" y="172" font-size="12"><tspan fill="{GOLD}" font-weight="700">MODE     </tspan><tspan fill="{TEXT_SOFT}">Built independently while studying</tspan></text>
    <text x="34" y="204" font-size="10.5" fill="{TEXT_MUTED}">$ status --entity siho  //  <tspan fill="{GOLD}">INDEPENDENT</tspan></text>
  </g>

  <!-- Right: Mini Org / Ecosystem Diagram Labels -->
  <g class="stp-txt reveal-static" font-family="{FONT_MONO}" text-anchor="middle">
    <text x="685" y="53" font-size="12.5" font-weight="700" fill="{GOLD_BRIGHT}">SiHo CORE</text>
    <text x="685" y="68" font-size="9.5" fill="{TEXT_MUTED}">AI SYSTEMS VENTURE</text>

    <text x="549" y="159" font-size="11" font-weight="700" fill="{RED_5}">FOUNDERS</text>
    <text x="549" y="175" font-size="10" fill="{TEXT_WHITE}">Debajit</text>
    <text x="549" y="189" font-size="10" fill="{TEXT_SOFT}">Divyanshu</text>

    <text x="685" y="159" font-size="11" font-weight="700" fill="{GOLD}">AI SYSTEMS</text>
    <text x="685" y="175" font-size="10" fill="{TEXT_WHITE}">OrionHelix AI</text>
    <text x="685" y="189" font-size="10" fill="{TEXT_SOFT}">ORION Core</text>

    <text x="821" y="159" font-size="11" font-weight="700" fill="{RED_5}">EXPERIENCE</text>
    <text x="821" y="175" font-size="10" fill="{TEXT_WHITE}">Company Web</text>
    <text x="821" y="189" font-size="10" fill="{TEXT_SOFT}">Cinematic 3D</text>
  </g>
</svg>"""


# ============================================================================
# 5. PRODUCTS — ls ~/products (920x208, NEW — 3 honest pixel cards)
# ============================================================================
def build_products() -> str:
    W, H = 920, 208
    rng = random.Random(309)
    pal = [RED_1, RED_3, RED_5, GOLD, GOLD_BRIGHT]
    num_buckets = 56
    boot_css = pixel_boot_css("prp", pal, num_buckets=num_buckets, t_start=0.15, t_span=5.45, cell_dur=0.68)
    sh_css = shimmer_groups_css("prp", post_boot_t=6.6, n_groups=6)
    cl_css = cluster_glitch_css("prp", step_x=8, post_boot_t=8.0, n_clusters=2)
    txt_css = fade_reveal_css("prp", delay=2.5, dur=1.0, cls="txt")

    products = [
        (
            "OrionHelix AI",
            "GEN-AI PLATFORM",
            "Generative AI platform built under SiHo (not a fully autonomous agentic system).",
            GOLD,
            "SiHo // Flagship",
        ),
        (
            "ORION Core",
            "AI OS ENGINE",
            "Core intelligence engine powering the personal AI OS project BLACK-WEB.",
            RED_5,
            "BLACK-WEB // Core",
        ),
        (
            "SiHo 3D Web",
            "COMPANY SITE",
            "Official Singularity Horizon website built with a cinematic 3D experience.",
            GOLD_BRIGHT,
            "Web // 3D UI",
        ),
    ]

    card_w = 284
    card_h = 174
    gap = 16
    x0 = 18
    y0 = 17

    cells: list[tuple[int, int, int, int, int]] = []
    cards_txt: list[str] = []

    for idx, (name, badge, desc, accent, footer) in enumerate(products):
        cx = x0 + idx * (card_w + gap)
        # Pixel perimeter
        for px, py, role in pixel_border_coords(cx, y0, card_w, card_h, cell=4, step=12):
            cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))
        # Top status pixel strip (6 small blocks inside card)
        for bi in range(6):
            cidx = 4 if (idx == 0 and bi < 3) else (2 if bi < 4 else 0)
            cells.append((cx + 16 + bi * 8, y0 + 16, 5, 5, cidx))

        lines = wrap_lines(desc, max_chars=34, max_lines=3)
        line_svg = "".join(
            f'<text x="{cx + 16}" y="{y0 + 88 + li * 18}" font-family="{FONT_MONO}" font-size="11.5" '
            f'fill="{TEXT_WHITE if li == 0 else TEXT_SOFT}">{esc(ln)}</text>'
            for li, ln in enumerate(lines)
        )
        cards_txt.append(f"""
  <g class="prp-txt reveal-static" font-family="{FONT_MONO}">
    <text x="{cx + card_w - 14}" y="{y0 + 23}" text-anchor="end" font-size="9.5" fill="{accent}">{esc(badge)}</text>
    <text x="{cx + 16}" y="{y0 + 56}" font-size="15" font-weight="700" fill="{accent}">{esc(name)}</text>
    <line x1="{cx + 16}" y1="{y0 + 66}" x2="{cx + card_w - 16}" y2="{y0 + 66}" stroke="{BORDER_DIM}" stroke-width="1"/>
    {line_svg}
    <line x1="{cx + 16}" y1="{y0 + 144}" x2="{cx + card_w - 16}" y2="{y0 + 144}" stroke="{BORDER_DIM}" stroke-width="1"/>
    <text x="{cx + 16}" y="{y0 + 161}" font-size="10.5" fill="{TEXT_MUTED}">{esc(footer)}</text>
  </g>""")

    cl_map = {i: 0 for i in range(6, 11)}
    cl_map.update({i: 1 for i in range(len(cells) - 10, len(cells) - 5)})
    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="prp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.06, n_shimmer=6, cluster_indices=cl_map
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Products: OrionHelix AI, ORION Core, and Singularity Horizon 3D company website">
  <defs>
    {crt_defs("prd", include_noise=False)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {cl_css}
    {txt_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("prd", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}
  {"".join(cards_txt)}
</svg>"""


# ============================================================================
# 6. EDUCATION — git log --oneline education (920x218, NEW — 4-year pixel progress)
# ============================================================================
def build_education() -> str:
    W, H = 920, 218
    rng = random.Random(412)
    pal = [RED_1, RED_3, RED_4, RED_5, GOLD, GOLD_BRIGHT]
    num_buckets = 56
    boot_css = pixel_boot_css("edp", pal, num_buckets=num_buckets, t_start=0.15, t_span=5.65, cell_dur=0.68)
    sh_css = shimmer_groups_css("edp", post_boot_t=6.8, n_groups=6)
    cl_css = cluster_glitch_css("edp", step_x=11, post_boot_t=8.3, n_clusters=1)
    txt_css = fade_reveal_css("edp", delay=2.2, dur=1.0, cls="txt")

    cells: list[tuple[int, int, int, int, int]] = []
    # Outer pixel frame
    for px, py, role in pixel_border_coords(6, 6, W - 12, H - 12, cell=4, step=14):
        cells.append((px, py, 4, 4, 4 if role == 2 else (3 if role == 1 else 0)))

    # 4-year pixel progress matrix: 4 segments x (18 cols x 3 rows = 54 blocks each)
    # Year 1 of 4 is lit in crimson/gold; Years 2-4 show faint ~5% empty future cell outlines
    y_grid_top = 86
    cell_s = 9
    cell_g = 2
    cstep = cell_s + cell_g  # 11px -> 18*11 = 198px per year block
    year_gap = 24
    start_x = 28

    year_outlines: list[str] = []
    year_labels = [
        ("Y1", "2025-26", "ACTIVE", GOLD),
        ("Y2", "2026-27", "NEXT", TEXT_MUTED),
        ("Y3", "2027-28", "NEXT", TEXT_MUTED),
        ("Y4", "2028-29", "NEXT", TEXT_MUTED),
    ]
    year_txt: list[str] = []

    for yi, (ylbl, yspan, ystat, ycol) in enumerate(year_labels):
        yx = start_x + yi * (18 * cstep + year_gap)
        for r in range(3):
            for c in range(18):
                bx = yx + c * cstep
                by = y_grid_top + r * cstep
                # Every cell in all 4 years has a faint dark-red empty outline
                year_outlines.append(
                    f'<rect x="{bx}" y="{by}" width="{cell_s}" height="{cell_s}" fill="#180206" fill-opacity="0.28" '
                    f'stroke="{RED_5}" stroke-width="0.7" stroke-opacity="0.11"/>'
                )
                if yi == 0:
                    # Year 1 of 4: active lit pixel blocks (crimson core -> bright crimson -> gold tip)
                    if c >= 15:
                        cidx = 5 if r == 1 else 4
                    elif c >= 10:
                        cidx = 3
                    elif c >= 5:
                        cidx = 2
                    else:
                        cidx = 1 if (c + r) % 2 == 0 else 2
                    cells.append((bx, by, cell_s, cell_s, cidx))

        year_txt.append(f"""
  <g class="edp-txt reveal-static" font-family="{FONT_MONO}">
    <text x="{yx}" y="{y_grid_top - 8}" font-size="11" font-weight="700" fill="{ycol}">{ylbl} <tspan font-weight="400" fill="{TEXT_MUTED}">{yspan}</tspan></text>
    <text x="{yx + 18 * cstep - 2}" y="{y_grid_top - 8}" text-anchor="end" font-size="9.5" fill="{RED_5 if yi == 0 else TEXT_MUTED}">{ystat}</text>
  </g>""")

    cl_map = {len(cells) - 10 + i: 0 for i in range(5)}
    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="edp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.07, n_shimmer=6,
        draw_outlines=False, cluster_indices=cl_map
    )
    # Add outlines for border cells separately
    border_outlines = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#160206" fill-opacity="0.22" '
        f'stroke="{RED_5}" stroke-width="0.6" stroke-opacity="0.065"/>'
        for x, y, w, h, _ in cells if w == 4
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Education: B.Tech CSE AI and ML at Lovely Professional University 2025-2029, Year 1 of 4">
  <defs>
    {crt_defs("edu", include_noise=False)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {cl_css}
    {txt_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("edu", W, H, border=True, noise=False)}
  <g>{border_outlines}{"".join(year_outlines)}</g>
  {px_markup}

  <!-- Degree header -->
  <g class="edp-txt reveal-static" font-family="{FONT_MONO}">
    <text x="28" y="36" font-size="14.5" font-weight="700" fill="{TEXT_WHITE}">B.Tech CSE (AI &amp; ML)  <tspan fill="{RED_5}">@</tspan>  <tspan fill="{GOLD}">Lovely Professional University</tspan></text>
    <text x="892" y="36" text-anchor="end" font-size="12" font-weight="700" fill="{GOLD_BRIGHT}">2025 - 2029  [YR 1/4]</text>
    <line x1="28" y1="48" x2="892" y2="48" stroke="{BORDER_DIM}" stroke-width="1"/>
  </g>

  {"".join(year_txt)}

  <!-- Coursework / Interests TODO placeholders -->
  <g class="edp-txt reveal-static" font-family="{FONT_MONO}" font-size="11.5">
    <line x1="28" y1="142" x2="892" y2="142" stroke="{BORDER_DIM}" stroke-width="1"/>
    <text x="28" y="166"><tspan fill="{RED_5}" font-weight="700">COURSEWORK </tspan><tspan fill="{TEXT_MUTED}">[{esc(EDUCATION_COURSEWORK_TODO)}]</tspan></text>
    <text x="28" y="190"><tspan fill="{GOLD}" font-weight="700">INTERESTS  </tspan><tspan fill="{TEXT_MUTED}">[{esc(EDUCATION_INTERESTS_TODO)}]</tspan></text>
  </g>
</svg>"""


# ============================================================================
# 7. STACK GRID — ls ~/stack | wc -l (920x284, pixel-boot frames + CRISP vector icons fading in LAST)
# ============================================================================
def build_stack() -> str:
    W, H = 920, 284
    rng = random.Random(517)
    items = [
        ("Python", GOLD),
        ("JavaScript", GOLD_BRIGHT),
        ("TypeScript", RED_5),
        ("React", RED_5),
        ("Vite", GOLD),
        ("Three.js", TEXT_WHITE),
        ("Node.js", RED_4),
        ("Tailwind", RED_5),
        ("Git", RED_5),
        ("PyTorch", RED_5),
        ("TensorFlow", GOLD),
        ("Hugging Face", GOLD_BRIGHT),
    ]

    pal = [RED_1, RED_3, RED_5, GOLD]
    num_buckets = 56
    # Tile frame pixels boot across 0.15s..4.65s (settling by ~5.3s)
    boot_css = pixel_boot_css("stp", pal, num_buckets=num_buckets, t_start=0.15, t_span=4.50, cell_dur=0.62)
    sh_css = shimmer_groups_css("stp", post_boot_t=6.4, n_groups=6)
    cl_css = cluster_glitch_css("stp", step_x=8, post_boot_t=7.9, n_clusters=2)

    cols = 6
    tile_w = 136
    tile_h = 116
    gap_x = 13
    gap_y = 16
    start_x = 20
    start_y = 18

    cells: list[tuple[int, int, int, int, int]] = []
    icon_groups: list[str] = []
    icon_delay_css: list[str] = []

    # Crisp vector icons fade in LAST (4.9s .. 5.9s, AFTER their tile frame pixels have booted!)
    icon_delay_css.append(
        ".st-icon-wrap { opacity: 0; animation: st-ic-in 0.80s cubic-bezier(0.22, 0.61, 0.36, 1) forwards; }\n    "
        "@keyframes st-ic-in { 0% { opacity: 0; } 100% { opacity: 1; } }"
    )
    icon_order = list(range(len(items)))
    rng.shuffle(icon_order)

    for idx, (label, accent) in enumerate(items):
        c = idx % cols
        r = idx // cols
        x = start_x + c * (tile_w + gap_x)
        y = start_y + r * (tile_h + gap_y)

        # Perimeter square pixels for this tile frame
        for px, py, role in pixel_border_coords(x, y, tile_w, tile_h, cell=4, step=12):
            cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))
        # Bottom pixel bar (5 micro blocks under the label)
        for bi in range(5):
            cells.append((x + 42 + bi * 11, y + 101, 7, 3, 2 if bi == 2 else 1))

        ix = x + (tile_w - 36) // 2
        iy = y + 23
        path_d = ICON_PATHS[label]
        ic_delay = round(4.85 + (icon_order[idx] / max(1, len(items) - 1)) * 0.95, 2)
        icon_delay_css.append(f".st-ic-{idx}{{animation-delay:{ic_delay:.2f}s}}")

        icon_groups.append(f"""
  <g class="st-icon-wrap st-ic-{idx} reveal-static">
    <rect x="{x + 5}" y="{y + 5}" width="{tile_w - 10}" height="{tile_h - 10}" fill="{BG_TILE}" fill-opacity="0.72"/>
    <g transform="translate({ix}, {iy}) scale(1.5)">
      <path d="{path_d}" fill="{accent}"/>
    </g>
    <text x="{x + tile_w // 2}" y="{y + 88}" text-anchor="middle" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{TEXT_WHITE}">{esc(label)}</text>
  </g>""")

    cl_map = {i: 0 for i in range(18, 23)}
    cl_map.update({i: 1 for i in range(len(cells) - 24, len(cells) - 19)})
    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="stp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.06, n_shimmer=6, cluster_indices=cl_map
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Tech stack grid: Python, JavaScript, TypeScript, React, Vite, Three.js, Node.js, Tailwind, Git, PyTorch, TensorFlow, Hugging Face">
  <defs>
    {crt_defs("st", include_noise=False)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {cl_css}
    {chr(10).join("    " + s for s in icon_delay_css)}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("st", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}
  {"".join(icon_groups)}
</svg>"""


# ============================================================================
# 8. BUILDS / HACKATHONS — ls ~/builds (920x326, NEW — 2x2 honest terminal cards)
# ============================================================================
def build_builds() -> str:
    W, H = 920, 326
    rng = random.Random(621)
    pal = [RED_1, RED_3, RED_5, GOLD, GOLD_BRIGHT]
    num_buckets = 56
    boot_css = pixel_boot_css("bdp", pal, num_buckets=num_buckets, t_start=0.15, t_span=5.55, cell_dur=0.68)
    sh_css = shimmer_groups_css("bdp", post_boot_t=6.7, n_groups=6)
    cl_css = cluster_glitch_css("bdp", step_x=8, post_boot_t=8.1, n_clusters=2)
    txt_css = fade_reveal_css("bdp", delay=2.4, dur=1.05, cls="txt")

    builds = [
        (
            "ORCA",
            "SECURITY ENGINE",
            "Autonomous variant-analysis zero-day hunt engine with Vite/React frontend and Python backend.",
            ["Vite", "React", "Python"],
            RED_5,
        ),
        (
            "ACS",
            "COLLEGE PROJECT",
            'Academic Communication System — college project built around "Heard in Class, Lost After".',
            ["Systems", "Academic"],
            GOLD,
        ),
        (
            "SCHEMORA AI",
            "SIH 2026",
            "Smart India Hackathon 2026 project: AI-driven government scheme matching for marginalized entrepreneurs.",
            ["AI/ML", "SIH 2026"],
            GOLD_BRIGHT,
        ),
        (
            "CampVion",
            "AGENTIC WORKFLOW",
            "Agentic AI assistant for multi-step campus service workflows.",
            ["Agents", "Workflows"],
            RED_5,
        ),
    ]

    card_w = 434
    card_h = 138
    gap_x = 16
    gap_y = 16
    x0 = 18
    y0 = 17

    cells: list[tuple[int, int, int, int, int]] = []
    cards_txt: list[str] = []

    for idx, (name, badge, desc, tags, accent) in enumerate(builds):
        col = idx % 2
        row = idx // 2
        cx = x0 + col * (card_w + gap_x)
        cy = y0 + row * (card_h + gap_y)

        for px, py, role in pixel_border_coords(cx, cy, card_w, card_h, cell=4, step=12):
            cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))

        # 4 accent indicator squares in top-left of card
        for bi in range(4):
            cells.append((cx + 16 + bi * 7, cy + 16, 4, 4, 4 if bi == 0 else (2 if bi < 3 else 1)))

        lines = wrap_lines(desc, max_chars=54, max_lines=3)
        desc_svg = "".join(
            f'<text x="{cx + 16}" y="{cy + 64 + li * 16}" font-family="{FONT_MONO}" font-size="11" '
            f'fill="{TEXT_WHITE if li == 0 else TEXT_SOFT}">{esc(ln)}</text>'
            for li, ln in enumerate(lines)
        )
        tag_svg_parts: list[str] = []
        tx = cx + 16
        for t in tags:
            tw = len(t) * 7 + 16
            tag_svg_parts.append(
                f'<rect x="{tx}" y="{cy + 109}" width="{tw}" height="18" fill="{BG_TILE}" stroke="{BORDER_MID}" stroke-width="1"/>'
                f'<text x="{tx + tw // 2}" y="{cy + 122}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{TEXT_SOFT}">{esc(t)}</text>'
            )
            tx += tw + 8

        cards_txt.append(f"""
  <g class="bdp-txt reveal-static" font-family="{FONT_MONO}">
    <text x="{cx + 52}" y="{cy + 23}" font-size="14.5" font-weight="700" fill="{accent}">{esc(name)}</text>
    <text x="{cx + card_w - 14}" y="{cy + 23}" text-anchor="end" font-size="10" fill="{TEXT_MUTED}">[{esc(badge)}]</text>
    <line x1="{cx + 16}" y1="{cy + 42}" x2="{cx + card_w - 16}" y2="{cy + 42}" stroke="{BORDER_DIM}" stroke-width="1"/>
    {desc_svg}
    {"".join(tag_svg_parts)}
  </g>""")

    cl_map = {i: 0 for i in range(12, 17)}
    cl_map.update({i: 1 for i in range(len(cells) - 18, len(cells) - 13)})
    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="bdp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.06, n_shimmer=6, cluster_indices=cl_map
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Builds and hackathons: ORCA, ACS, SCHEMORA AI, and CampVion">
  <defs>
    {crt_defs("bld", include_noise=False)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {cl_css}
    {txt_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("bld", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}
  {"".join(cards_txt)}
</svg>"""


# ============================================================================
# 9. FOCUS — cat ~/focus.md (920x168, NEW — non-numeric pixel-block tags ONLY)
# ============================================================================
def build_focus() -> str:
    W, H = 920, 168
    rng = random.Random(733)
    pal = [RED_1, RED_3, RED_5, GOLD, GOLD_BRIGHT]
    num_buckets = 52
    boot_css = pixel_boot_css("fcp", pal, num_buckets=num_buckets, t_start=0.15, t_span=5.35, cell_dur=0.66)
    sh_css = shimmer_groups_css("fcp", post_boot_t=6.5, n_groups=6)
    cl_css = cluster_glitch_css("fcp", step_x=8, post_boot_t=8.0, n_clusters=1)
    txt_css = fade_reveal_css("fcp", delay=2.4, dur=1.0, cls="txt")

    domains = [
        ("AI / ML", "CORE", "Models & Pipelines", ["010", "111", "010"], GOLD),
        ("Generative AI", "PLATFORM", "LLM Workflows", ["101", "010", "101"], RED_5),
        ("Backend Infra", "SERVICES", "APIs & Runtime", ["111", "000", "111"], GOLD_BRIGHT),
        ("Systems", "ENGINEERING", "Core Architecture", ["110", "101", "011"], RED_5),
        ("3D Web", "VISUALS", "WebGL & Shaders", ["010", "101", "111"], GOLD),
    ]

    card_w = 166
    card_h = 132
    gap = 13
    x0 = 19
    y0 = 18

    cells: list[tuple[int, int, int, int, int]] = []
    labels_svg: list[str] = []

    for idx, (title, tag, sub, glyph, accent) in enumerate(domains):
        cx = x0 + idx * (card_w + gap)
        for px, py, role in pixel_border_coords(cx, y0, card_w, card_h, cell=4, step=11):
            cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))

        # Small 3x3 pixel emblem per domain
        gx0 = cx + 16
        gy0 = y0 + 20
        for gr, grow in enumerate(glyph):
            for gc, bit in enumerate(grow):
                if bit == "1":
                    cells.append((gx0 + gc * 7, gy0 + gr * 7, 5, 5, 4 if accent != RED_5 else 2))

        labels_svg.append(f"""
  <g class="fcp-txt reveal-static" font-family="{FONT_MONO}">
    <text x="{cx + card_w - 14}" y="{y0 + 30}" text-anchor="end" font-size="9.5" fill="{TEXT_MUTED}">[{esc(tag)}]</text>
    <text x="{cx + 16}" y="{y0 + 74}" font-size="13.5" font-weight="700" fill="{accent}">{esc(title)}</text>
    <line x1="{cx + 16}" y1="{y0 + 86}" x2="{cx + card_w - 16}" y2="{y0 + 86}" stroke="{BORDER_DIM}" stroke-width="1"/>
    <text x="{cx + 16}" y="{y0 + 108}" font-size="10.5" fill="{TEXT_SOFT}">{esc(sub)}</text>
  </g>""")

    cl_map = {i: 0 for i in range(8, 13)}
    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="fcp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.06, n_shimmer=6, cluster_indices=cl_map
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Focus areas: AI/ML, Generative AI, Backend Infrastructure, Systems, and 3D Web">
  <defs>
    {crt_defs("foc", include_noise=False)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {cl_css}
    {txt_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("foc", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}
  {"".join(labels_svg)}
</svg>"""


# ============================================================================
# 10. NOW — date && cat ~/now.txt (920x178, NEW — editable TODO list)
# ============================================================================
def build_now() -> str:
    W, H = 920, 178
    rng = random.Random(841)
    pal = [RED_1, RED_3, RED_5, GOLD]
    num_buckets = 48
    boot_css = pixel_boot_css("nwp", pal, num_buckets=num_buckets, t_start=0.15, t_span=5.15, cell_dur=0.65)
    sh_css = shimmer_groups_css("nwp", post_boot_t=6.3, n_groups=4)
    txt_css = fade_reveal_css("nwp", delay=2.1, dur=0.95, cls="txt")

    cells: list[tuple[int, int, int, int, int]] = []
    for px, py, role in pixel_border_coords(6, 6, W - 12, H - 12, cell=4, step=14):
        cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))

    rows_svg: list[str] = []
    for idx, (num, text) in enumerate(NOW_ITEMS_TODO):
        ry = 78 + idx * 34
        # 2x2 pixel bullet per line
        cells.append((28, ry - 10, 4, 4, 2))
        cells.append((34, ry - 10, 4, 4, 3))
        cells.append((28, ry - 4, 4, 4, 1))
        cells.append((34, ry - 4, 4, 4, 2))
        rows_svg.append(
            f'<text x="52" y="{ry}" font-family="{FONT_MONO}" font-size="13">'
            f'<tspan fill="{GOLD}" font-weight="700">[{num}]</tspan>  '
            f'<tspan fill="{TEXT_SOFT}">{esc(text)}</tspan></text>'
        )

    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="nwp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.06, n_shimmer=4
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Currently building now list with editable TODO items">
  <defs>
    {crt_defs("now", include_noise=False)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {txt_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("now", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}

  <g class="nwp-txt reveal-static" font-family="{FONT_MONO}">
    <text x="28" y="38" font-size="12" fill="{TEXT_MUTED}">$ currently_building  //  <tspan fill="{RED_5}">ACTIVE LOG</tspan></text>
    <text x="892" y="38" text-anchor="end" font-size="11" fill="{GOLD}">edit in scripts/build_static.py</text>
    <line x1="28" y1="50" x2="892" y2="50" stroke="{BORDER_DIM}" stroke-width="1"/>
    {"".join(rows_svg)}
  </g>
</svg>"""


# ============================================================================
# 11. CONTACT PIXEL BADGES (210x58, pixel-boot frame + crisp vector icon)
# ============================================================================
def build_contact_badge(key: str, title: str, sub: str, accent: str, seed: int) -> str:
    W, H = 210, 58
    rng = random.Random(seed)
    pal = [RED_1, RED_3, RED_5, GOLD]
    p = f"c{key}"
    boot_css = pixel_boot_css(p, pal, num_buckets=48, t_start=0.15, t_span=4.55, cell_dur=0.60)
    sh_css = shimmer_groups_css(p, post_boot_t=5.8, n_groups=3)
    ic_css = fade_reveal_css(p, delay=4.2, dur=0.75, cls="ic")

    cells: list[tuple[int, int, int, int, int]] = []
    for px, py, role in pixel_border_coords(3, 3, W - 6, H - 6, cell=3, step=10):
        cells.append((px, py, 3, 3, 3 if role == 2 else (2 if role == 1 else 0)))

    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix=p, rng=rng, num_buckets=48, shimmer_ratio=0.07, n_shimmer=3
    )
    path_d = ICON_PATHS[title]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{esc(title)} — {esc(sub)}">
  <defs>
    {crt_defs(f"ct-{key}", include_noise=False)}
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {ic_css}
    {reduced_motion_css()}
  </style>
  {crt_backdrop(f"ct-{key}", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}
  <g class="{p}-ic reveal-static">
    <rect x="12" y="12" width="34" height="34" fill="{BG_TILE}" stroke="{BORDER_MID}" stroke-width="1"/>
    <g transform="translate(19, 19) scale(0.833)">
      <path d="{path_d}" fill="{accent}"/>
    </g>
    <text x="58" y="28" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="{TEXT_WHITE}">{esc(title)}</text>
    <text x="58" y="44" font-family="{FONT_MONO}" font-size="10.5" fill="{GOLD if accent == RED_5 else RED_5}">{esc(sub)}</text>
  </g>
</svg>"""


# ============================================================================
# 12. FOOTER TERMINAL (920x132) — PIXEL-BOOT FIRST, THEN LOOPING PUSH TO 100% DONE
# ============================================================================
def build_footer_terminal() -> str:
    W, H = 920, 132
    rng = random.Random(919)
    pal = [RED_1, RED_3, RED_5, GOLD]
    num_buckets = 52
    # Frame pixels boot randomly over 0.15s..4.8s
    boot_css = pixel_boot_css("ftp", pal, num_buckets=num_buckets, t_start=0.15, t_span=4.65, cell_dur=0.62)
    sh_css = shimmer_groups_css("ftp", post_boot_t=5.8, n_groups=4)
    hdr_css = fade_reveal_css("ftp", delay=1.4, dur=0.9, cls="hdr")

    cells: list[tuple[int, int, int, int, int]] = []
    for px, py, role in pixel_border_coords(6, 6, W - 12, H - 12, cell=4, step=14):
        cells.append((px, py, 4, 4, 3 if role == 2 else (2 if role == 1 else 0)))

    outlines, px_markup = _render_scattered_cells(
        cells, pal, prefix="ftp", rng=rng, num_buckets=num_buckets, shimmer_ratio=0.06, n_shimmer=4
    )

    # 46 discrete progress blocks:
    # Phase 1 (0s..4.8s): faint 5% empty outlines on black; boxes randomly boot as dim crimson slots
    # Phase 2 (starts t=4.8s, loops every 8.0s): smooth git push fill to 100% (12/12), done.
    blocks = 46
    bw = 15
    bgap = 4
    bstep = bw + bgap  # 19px -> 870px (x=24..894)
    start_x = 24
    bar_y = 86
    loop_begin = 4.6
    cycle = 8.0

    # Random scatter boot order for the 46 empty progress boxes
    slot_order = list(range(blocks))
    rng.shuffle(slot_order)

    bar_rects: list[str] = []
    for i in range(blocks):
        bx = start_x + i * bstep
        # Scatter boot time during 0.4s..4.2s
        b_delay = round(0.40 + (slot_order[i] / max(1, blocks - 1)) * 3.60, 2)

        # Progress fill window inside the 8.0s loop (fills between t=1.2s and t=4.6s of each loop)
        t_on = (1.2 + (i / blocks) * 3.4) / cycle
        t_spark = min(0.94, t_on + 0.025)
        t_settle = min(0.95, t_spark + 0.025)
        t_reset = 0.94
        if i >= blocks - 3:
            fill_done = GOLD
        elif i >= blocks // 2:
            fill_done = RED_5
        else:
            fill_done = RED_3 if i % 2 == 0 else RED_4

        bar_rects.append(f"""
    <rect class="reveal-static" x="{bx}" y="{bar_y}" width="{bw}" height="16" fill="{RED_0}" opacity="0">
      <animate attributeName="opacity" from="0" to="1" dur="0.45s" begin="{b_delay}s" fill="freeze"/>
      <animate attributeName="fill"
        values="{EMBER_DARK};{RED_5};{FLASH_GOLD};{RED_2};{RED_0}"
        keyTimes="0;0.28;0.50;0.75;1" dur="0.58s" begin="{b_delay}s" fill="freeze"/>
      <animate attributeName="fill"
        values="{RED_0};{RED_0};{FLASH_GOLD};{fill_done};{fill_done};{RED_0}"
        keyTimes="0;{t_on:.4f};{t_spark:.4f};{t_settle:.4f};{t_reset:.4f};1"
        dur="{cycle}s" begin="{loop_begin}s" repeatCount="indefinite"/>
    </rect>""")

    # Non-overlapping discrete SMIL stages for "Writing objects" -> 100% (12/12), done.
    stages = [
        (0.00, 0.16, "Enumerating objects: 12, waiting..."),
        (0.16, 0.30, "Writing objects:  25% (3/12)"),
        (0.30, 0.44, "Writing objects:  66% (8/12)"),
        (0.44, 0.58, "Writing objects:  91% (11/12)"),
        (0.58, 0.94, "Writing objects: 100% (12/12), done."),
        (0.94, 1.00, "Enumerating objects: 12, waiting..."),
    ]
    stage_texts: list[str] = []
    for t0, t1, label in stages:
        is_done = "100%" in label
        color = GOLD_BRIGHT if is_done else TEXT_SOFT
        if t0 == 0.0:
            vals, kts = "1;0", f"0;{t1:.4f}"
        elif t1 >= 1.0:
            vals, kts = "0;1", f"0;{t0:.4f}"
        else:
            vals, kts = "0;1;0", f"0;{t0:.4f};{t1:.4f}"
        cls = "ft-done-rm" if is_done else "ft-stage-rm"
        stage_texts.append(
            f'<text class="{cls}" x="24" y="66" font-family="{FONT_MONO}" font-size="13" fill="{color}" opacity="0">'
            f"{esc(label)}"
            f'<animate attributeName="opacity" calcMode="discrete" values="{vals}" keyTimes="{kts}" dur="{cycle}s" begin="{loop_begin}s" repeatCount="indefinite"/>'
            f"</text>"
        )

    bar_pat = pixel_grid_pattern_def("ft-grid", start_x, bar_y, bw, 16, bstep, 18, stroke_opacity=0.07)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Terminal animation: git push origin main — Writing objects 100% (12/12), done.">
  <defs>
    {crt_defs("ft", include_noise=False)}
    {bar_pat}
    <clipPath id="ft-cmd-clip">
      <rect x="42" y="18" width="0" height="24">
        <animate attributeName="width" values="0;220;220;0" keyTimes="0;0.15;0.94;1" dur="{cycle}s" begin="{loop_begin}s" repeatCount="indefinite"/>
      </rect>
    </clipPath>
  </defs>
  <style>
    {boot_css}
    {sh_css}
    {hdr_css}
    .ft-cur {{ animation: ft-b 0.95s steps(1, end) infinite; }}
    @keyframes ft-b {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .ft-stage-rm {{ display: none !important; }}
      .ft-done-rm {{ opacity: 1 !important; }}
      #ft-cmd-clip rect {{ width: 220px !important; }}
    }}
    {reduced_motion_css()}
  </style>
  {crt_backdrop("ft", W, H, border=True, noise=False)}
  <g>{outlines}</g>
  {px_markup}

  <!-- Faint ~5% empty progress box outlines at t=0s -->
  <rect x="{start_x}" y="{bar_y}" width="{blocks * bstep - bgap}" height="16" fill="url(#ft-grid)"/>

  <g class="ftp-hdr reveal-static">
    <text x="24" y="36" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{RED_5}">$</text>
    <g clip-path="url(#ft-cmd-clip)">
      <text x="44" y="36" font-family="{FONT_MONO}" font-size="15" font-weight="700" fill="{TEXT_WHITE}">git push origin main</text>
    </g>
    <rect class="ft-cur" x="44" y="23" width="8" height="15" fill="{GOLD}">
      <animate attributeName="x" values="44;230;230;44" keyTimes="0;0.15;0.94;1" dur="{cycle}s" begin="{loop_begin}s" repeatCount="indefinite"/>
    </rect>
    <text x="896" y="36" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{TEXT_MUTED}">branch: <tspan fill="{GOLD}">main</tspan></text>
  </g>

  <!-- Boot status message before first push loop starts -->
  <text class="ft-stage-rm" x="24" y="66" font-family="{FONT_MONO}" font-size="12.5" fill="{TEXT_MUTED}" opacity="0">
    Booting push buffer...
    <animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;0.25;1" dur="{loop_begin}s" begin="0s" fill="freeze"/>
  </text>

  {"".join(stage_texts)}

  <!-- Segmented crimson/gold pixel progress blocks -->
  <g>
    {"".join(bar_rects)}
  </g>
</svg>"""


def main() -> None:
    write_svg("hero.svg", build_hero())
    write_svg("header-about.svg", build_header("hab", "about", "git log --graph", dur=7.2, delay=2.4))
    write_svg("header-startup.svg", build_header("hsu", "startup", "cat ~/singularity-horizon/README", dur=7.8, delay=3.1))
    write_svg("header-products.svg", build_header("hpd", "products", "ls ~/products", dur=8.1, delay=2.7))
    write_svg("header-education.svg", build_header("hed", "education", "git log --oneline education", dur=7.5, delay=3.5))
    write_svg("header-stack.svg", build_header("hst", "stack", "ls ~/stack | wc -l", dur=8.4, delay=2.9, count_tag="12"))
    write_svg("header-builds.svg", build_header("hbd", "builds", "ls ~/builds", dur=7.9, delay=3.3))
    write_svg("header-focus.svg", build_header("hfc", "focus", "cat ~/focus.md", dur=8.2, delay=2.6))
    write_svg("header-projects.svg", build_header("hpr", "projects", "gh repo list --pinned", dur=7.6, delay=3.8))
    write_svg("header-now.svg", build_header("hnw", "now", "date && cat ~/now.txt", dur=8.5, delay=3.0))
    write_svg("header-contact.svg", build_header("hct", "contact", "./connect.sh --all", dur=8.0, delay=2.5))

    write_svg("about.svg", build_about())
    write_svg("startup.svg", build_startup())
    write_svg("products.svg", build_products())
    write_svg("education.svg", build_education())
    write_svg("stack.svg", build_stack())
    write_svg("builds.svg", build_builds())
    write_svg("focus.svg", build_focus())
    write_svg("now.svg", build_now())

    write_svg("contact-github.svg", build_contact_badge("gh", "GitHub", "@debajit-ai", TEXT_WHITE, seed=901))
    write_svg("contact-linkedin.svg", build_contact_badge("li", "LinkedIn", "connect", GOLD, seed=902))
    write_svg("contact-instagram.svg", build_contact_badge("ig", "Instagram", "profile", RED_5, seed=903))
    write_svg("contact-email.svg", build_contact_badge("em", "Email", "proton.me", GOLD_BRIGHT, seed=904))
    write_svg("footer-terminal.svg", build_footer_terminal())
    print("All Stage B static crimson pixel-boot SVGs built and audited successfully.")


if __name__ == "__main__":
    main()
