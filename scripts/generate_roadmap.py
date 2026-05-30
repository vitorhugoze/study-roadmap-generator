#!/usr/bin/env python3
"""
Generate study roadmap as PDF from graph-structured data.
Nordic/Swiss clean design — sophisticated colors, elegant cards,
numbered section badges, smooth bezier arrows.

Usage:
    python generate_roadmap.py <data.json> -o <output_prefix>

Data format:
{
  "topic": "Docker",
  "description": "...",
  "sections": [
    {"name": "Introdução"},
    ...
  ],
  "nodes": [
    {"id": 1, "title": "O que é Docker?", "section": 0},
    ...
  ],
  "edges": [
    {"from": 1, "to": 2},
    ...
  ],
  "resources": [
    {"title": "...", "url": "..."},
    ...
  ]
}
"""

import json
import sys
import os
import argparse
import math
from datetime import datetime

# ── Layout constants ──
PAGE_W = 2480   # A4 portrait at 300 DPI
PAGE_H = 3508
MARGIN = 130
NODE_W = 310
NODE_H = 72
NODE_GAP_X = 36
NODE_GAP_Y = 32
SECTION_GAP_Y = 64
SECTION_HEADER_H = 52

# ── Nordic/Swiss color palette ──
NORDIC_BG = "#f7f8fa"
NORDIC_TEXT = "#1e1e2e"
NORDIC_MUTED = "#6b7280"
NORDIC_LIGHT = "#e5e7eb"
NORDIC_WHITE = "#ffffff"

SECTION_ACCENT = [
    {"name": "azul", "hex": "#2563eb"},
    {"name": "verde", "hex": "#059669"},
    {"name": "violeta", "hex": "#7c3aed"},
    {"name": "âmbar", "hex": "#d97706"},
    {"name": "rubi",  "hex": "#dc2626"},
    {"name": "laranja","hex": "#ea580c"},
    {"name": "ciano", "hex": "#0891b2"},
    {"name": "grafite","hex": "#4b5563"},
]


def _xml_escape(text):
    return (text
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;"))


def _accent_color(idx):
    """Get accent color for section index (cycles if > 8)."""
    return SECTION_ACCENT[idx % len(SECTION_ACCENT)]["hex"]


def _light_bg(hex_color, factor=0.15):
    """
    Create a very light background tint from a hex color.
    factor: how much of the original to keep (lower = lighter)
    """
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    # Mix with white
    r = int(r * factor + 255 * (1 - factor))
    g = int(g * factor + 255 * (1 - factor))
    b = int(b * factor + 255 * (1 - factor))
    return f"#{r:02x}{g:02x}{b:02x}"


def _darken(hex_color, factor=0.75):
    """Darken a hex color."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    r = int(r * factor)
    g = int(g * factor)
    b = int(b * factor)
    return f"#{r:02x}{g:02x}{b:02x}"


def _optimal_columns(n):
    if n <= 3:
        return n
    if n <= 6:
        return 3
    if n <= 8:
        return 4
    return 5


# ── Layout engine ──

def _compute_layout(data):
    sections = data.get("sections", [])
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])

    # Group nodes by section
    nodes_by_section = {}
    for n in nodes:
        sid = n.get("section", 0)
        nodes_by_section.setdefault(sid, []).append(n)

    positioned = []
    cur_y = MARGIN + 110  # space for title area

    section_header_ys = {}

    for sid in sorted(nodes_by_section.keys()):
        sec_nodes = nodes_by_section[sid]
        sec = sections[sid] if sid < len(sections) else {"name": f"Fase {sid+1}"}
        accent = _accent_color(sid)

        section_header_ys[sid] = cur_y

        # Arrangement
        cols = _optimal_columns(len(sec_nodes))
        rows = math.ceil(len(sec_nodes) / cols)
        row_nodes = []
        for r in range(rows):
            start = r * cols
            end = min(start + cols, len(sec_nodes))
            row_nodes.append(sec_nodes[start:end])

        for r, row in enumerate(row_nodes):
            row_w = len(row) * NODE_W + (len(row) - 1) * NODE_GAP_X
            row_start_x = MARGIN + (PAGE_W - 2 * MARGIN - row_w) // 2
            for c, node in enumerate(row):
                nx = row_start_x + c * (NODE_W + NODE_GAP_X)
                ny = cur_y + SECTION_HEADER_H + 14 + r * (NODE_H + NODE_GAP_Y)
                positioned.append({
                    "id": node["id"],
                    "title": node["title"],
                    "x": nx,
                    "y": ny,
                    "w": NODE_W,
                    "h": NODE_H,
                    "section_idx": sid,
                    "color": accent,
                })

        total_rows = len(row_nodes)
        cur_y += SECTION_HEADER_H + 14 + total_rows * NODE_H + (total_rows - 1) * NODE_GAP_Y + SECTION_GAP_Y

    # Compute the rightmost edge of all section backgrounds
    # (to place the arrow shaft outside all content)
    content_right_edge = MARGIN
    nodes_by_sec_tmp = {}
    for p in positioned:
        nodes_by_sec_tmp.setdefault(p["section_idx"], []).append(p)
    for sid in sorted(nodes_by_sec_tmp.keys()):
        sec_pos = nodes_by_sec_tmp[sid]
        max_x = max(p["x"] + p["w"] for p in sec_pos)
        pad_x = 24
        content_right_edge = max(content_right_edge, max_x + pad_x)
    ARROW_SHAFT_X = content_right_edge + 50

    # Build positioned edges
    node_pos = {p["id"]: p for p in positioned}
    
    # Compute section header centers and background edges
    # (horizontal center and bottom/top of each section's background rect)
    nodes_by_sec_centers = {}
    for p in positioned:
        nodes_by_sec_centers.setdefault(p["section_idx"], []).append(p)
    section_header_centers = {}
    section_bg_bottoms = {}
    section_bg_tops = {}
    for sid in sorted(nodes_by_sec_centers.keys()):
        sec_pos = nodes_by_sec_centers[sid]
        min_x = min(p["x"] for p in sec_pos)
        max_x = max(p["x"] + p["w"] for p in sec_pos)
        section_header_centers[sid] = (min_x + max_x) // 2
        # Background rect: y = header_y - 8, height = last_y - header_y + 24
        last_y = max(p["y"] + p["h"] for p in sec_pos)
        section_bg_bottoms[sid] = last_y + 16  # header_y - 8 + (last_y - header_y + 24)
        section_bg_tops[sid] = section_header_ys[sid] - 8
    
    positioned_edges = []
    for e in edges:
        frm = node_pos.get(e["from"])
        to = node_pos.get(e["to"])
        if frm and to:
            fx, fy, fw, fh = frm["x"], frm["y"], frm["w"], frm["h"]
            tx, ty, tw, th = to["x"], to["y"], to["w"], to["h"]

            fx_center = fx + fw // 2
            fy_bottom = fy + fh
            tx_center = tx + tw // 2
            ty_top = ty
            fx_right = fx + fw
            fy_center = fy + fh // 2
            tx_left = tx
            ty_center = ty + th // 2

            fs = frm["section_idx"]
            ts = to["section_idx"]
            same_row = abs(fy - ty) < 5
            same_section = fs == ts

            if same_row and same_section:
                # Same row, same section: horizontal arrow side-to-side
                if fx_center < tx_center:
                    x1, y1 = fx_right, fy_center
                    x2, y2 = tx_left, ty_center
                else:
                    x1, y1 = fx, fy_center
                    x2, y2 = tx + tw, ty_center
                positioned_edges.append({
                    "from": e["from"], "to": e["to"],
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                    "route": "same_row", "color": _accent_color(fs),
                    "section_idx": fs,
                })

            elif same_section:
                # Same section, different rows: arrow enters target FROM ABOVE (top)
                # ↓ halfway → across at mid_y ↓ to target top-center
                mid_y = (fy_bottom + ty_top) / 2
                positioned_edges.append({
                    "from": e["from"], "to": e["to"],
                    "segments": [
                        (fx_center, fy_bottom),
                        (fx_center, mid_y),
                        (tx_center, mid_y),
                        (tx_center, ty_top),
                    ],
                    "route": "bent_section", "color": _accent_color(fs),
                    "section_idx": fs,
                })

            elif fs != ts:
                # Cross-section edge: connect from BOTTOM of the whole section card
                # to the TOP of the next section's card
                sh_src_x = section_header_centers[fs]
                sh_src_y = section_bg_bottoms[fs]  # bottom of section's background rect
                sh_tgt_x = section_header_centers[ts]
                sh_tgt_y = section_bg_tops[ts]  # top of target section's background rect

                if fs + 1 == ts:
                    # Adjacent sections: direct ↓→↓ path, section color
                    mid_y = (sh_src_y + sh_tgt_y) / 2
                    positioned_edges.append({
                        "from": e["from"], "to": e["to"],
                        "segments": [
                            (sh_src_x, sh_src_y),
                            (sh_src_x, mid_y),
                            (sh_tgt_x, mid_y),
                            (sh_tgt_x, sh_tgt_y),
                        ],
                        "route": "adjacent_section",
                        "color": _accent_color(fs),
                        "section_idx": fs,
                    })
                else:
                    # Non-adjacent sections (fs+1 < ts): route via right shaft, gray
                    shaft_x = ARROW_SHAFT_X
                    # Exit from bottom of source section header, go right to shaft
                    p1x = sh_src_x
                    p1y = sh_src_y
                    # To shaft
                    p2x = shaft_x
                    p2y = sh_src_y
                    # Down the shaft
                    p3x = shaft_x
                    p3y = sh_tgt_y
                    # Into target header center
                    p4x = sh_tgt_x
                    p4y = sh_tgt_y

                    positioned_edges.append({
                        "from": e["from"], "to": e["to"],
                        "segments": [
                            (p1x, p1y),
                            (p2x, p2y),
                            (p3x, p3y),
                            (p4x, p4y),
                        ],
                        "route": "cross_shaft",
                        "color": "#94a3b8",
                        "section_idx": -1,
                    })

    canvas_h = max(cur_y + MARGIN, PAGE_H)
    canvas_w = PAGE_W

    return positioned, positioned_edges, sections, canvas_w, canvas_h, section_header_ys


# ── SVG Renderer ──

def render_svg(data):
    positioned, positioned_edges, sections, cw, ch, sec_header_ys = _compute_layout(data)
    lines = []
    a = lines.append

    # ═══════════════════════════════════════════
    #  SVG header & styles
    # ═══════════════════════════════════════════
    a(f'<svg xmlns="http://www.w3.org/2000/svg" '
      f'width="{cw}" height="{ch}" '
      f'viewBox="0 0 {cw} {ch}">')

    a('<defs>')
    # Drop shadow filter for cards
    a('<filter id="card-shadow" x="-5%" y="-5%" width="115%" height="120%">')
    a('  <feDropShadow dx="0" dy="3" stdDeviation="5" flood-color="#00000018" />')
    a('</filter>')
    # Arrowhead markers — one per color (8 section colors + 1 shaft gray)
    a('<marker id="arrowhead-0" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#2563eb" />')
    a('</marker>')
    a('<marker id="arrowhead-1" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#059669" />')
    a('</marker>')
    a('<marker id="arrowhead-2" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#7c3aed" />')
    a('</marker>')
    a('<marker id="arrowhead-3" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#d97706" />')
    a('</marker>')
    a('<marker id="arrowhead-4" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#dc2626" />')
    a('</marker>')
    a('<marker id="arrowhead-5" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#ea580c" />')
    a('</marker>')
    a('<marker id="arrowhead-6" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#0891b2" />')
    a('</marker>')
    a('<marker id="arrowhead-7" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#4b5563" />')
    a('</marker>')
    a('<marker id="arrowhead-shaft" markerWidth="8" markerHeight="6" '
      'refX="6" refY="3" orient="auto">')
    a('  <polygon points="0 0.5, 6 3, 0 5.5" fill="#94a3b8" />')
    a('</marker>')
    a('</defs>')

    # Background
    a(f'<rect width="{cw}" height="{ch}" fill="{NORDIC_BG}" />')

    # ── Top accent bar ──
    a(f'<rect x="0" y="0" width="{cw}" height="6" fill="#1e1e2e" />')

    # ── Title area ──
    topic = _xml_escape(data["topic"])
    desc = _xml_escape(data.get("description", ""))

    # Topic — large, bold
    a(f'<text x="{cw // 2}" y="{MARGIN}" '
      f'text-anchor="middle" '
      f'style="font-family:system-ui,-apple-system,sans-serif;font-size:46px;font-weight:800;'
      f'fill:{NORDIC_TEXT};letter-spacing:-0.5px;">'
      f'{topic}</text>')

    # Subtitle line
    a(f'<text x="{cw // 2}" y="{MARGIN + 50}" '
      f'text-anchor="middle" '
      f'style="font-family:system-ui,-apple-system,sans-serif;font-size:22px;font-weight:400;'
      f'fill:{NORDIC_MUTED};">'
      f'Roadmap de Estudos{" — " + desc if desc else ""}</text>')

    # Thin divider below title
    title_div_y = MARGIN + 80
    a(f'<line x1="{cw // 2 - 120}" y1="{title_div_y}" '
      f'x2="{cw // 2 + 120}" y2="{title_div_y}" '
      f'stroke="{NORDIC_LIGHT}" stroke-width="2" />')

    # ── Group positioned nodes by section ──
    nodes_by_sec = {}
    for p in positioned:
        nodes_by_sec.setdefault(p["section_idx"], []).append(p)

    # ── Draw section backgrounds & headers ──
    for sid in sorted(nodes_by_sec.keys()):
        sec = sections[sid] if sid < len(sections) else {"name": f"Fase {sid+1}"}
        accent = _accent_color(sid)
        light_bg = _light_bg(accent, 0.08)
        header_y = sec_header_ys[sid]
        sec_pos = nodes_by_sec[sid]
        min_x = min(p["x"] for p in sec_pos)
        max_x = max(p["x"] + p["w"] for p in sec_pos)
        last_y = max(p["y"] + p["h"] for p in sec_pos)

        # Section background — very subtle tinted area
        bg_h = last_y - header_y + 24
        pad_x = 24
        a(f'<rect x="{min_x - pad_x}" y="{header_y - 8}" '
          f'width="{max_x - min_x + pad_x * 2}" height="{bg_h}" '
          f'fill="{light_bg}" rx="16" />')

        # ── Section header row ──
        # Numbered badge (circle)
        badge_r = 18
        badge_cx = min_x - pad_x + badge_r + 8
        badge_cy = header_y + SECTION_HEADER_H // 2
        a(f'<circle cx="{badge_cx}" cy="{badge_cy}" r="{badge_r}" '
          f'fill="{accent}" />')
        a(f'<text x="{badge_cx}" y="{badge_cy + 6}" '
          f'text-anchor="middle" '
          f'style="font-family:system-ui,-apple-system,sans-serif;font-size:20px;font-weight:700;'
          f'fill:white;">{sid + 1}</text>')

        # Section name
        sec_name = _xml_escape(sec.get("name", ""))
        name_x = badge_cx + badge_r + 12
        a(f'<text x="{name_x}" y="{badge_cy + 6}" '
          f'style="font-family:system-ui,-apple-system,sans-serif;font-size:26px;font-weight:700;'
          f'fill:{NORDIC_TEXT};">{sec_name}</text>')

        # Thin horizontal line extending from name to right edge
        line_x = name_x + 20 + len(sec.get("name", "")) * 15
        line_end_x = max_x - pad_x + 20
        if line_x < line_end_x:
            a(f'<line x1="{line_x}" y1="{badge_cy}" '
              f'x2="{line_end_x}" y2="{badge_cy}" '
              f'stroke="{accent}44" stroke-width="2" '
              f'stroke-dasharray="6,4" />')

    # ── Draw edges (arrows) ──
    # CSS for arrow styling
    a('<style>')
    a('  .arrow-smooth { stroke-linejoin: round; stroke-linecap: round; fill: none; }')
    a('</style>')

    for e in positioned_edges:
        color = e["color"]
        route = e["route"]
        sid = e["section_idx"]
        # Pick the right color-matched marker
        if sid >= 0:
            mid = sid % 8
            marker = f'url(#arrowhead-{mid})'
        else:
            marker = 'url(#arrowhead-shaft)'

        stroke = f'stroke="{color}" stroke-width="2.0"'

        if route == "same_row":
            # Horizontal arrow between nodes on same row
            a(f'<line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" '
              f'{stroke} class="arrow-smooth" marker-end="{marker}" />')
        elif route == "vertical_straight":
            # Straight vertical arrow (same section, adjacent rows)
            a(f'<line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" '
              f'{stroke} class="arrow-smooth" marker-end="{marker}" />')
        elif route in ("bent_section", "adjacent_section"):
            # Arrow enters target from above — down, across, down
            segs = e["segments"]
            path = f'M {segs[0][0]} {segs[0][1]}'
            for i in range(1, len(segs)):
                path += f' L {segs[i][0]} {segs[i][1]}'
            a(f'<path d="{path}" {stroke} class="arrow-smooth" marker-end="{marker}" />')
        elif route == "cross_shaft":
            # Non-adjacent sections: path via the right shaft
            segs = e["segments"]
            # Build path: M → L → L → L (with arrowhead on last segment)
            path = f'M {segs[0][0]} {segs[0][1]}'
            for i in range(1, len(segs)):
                path += f' L {segs[i][0]} {segs[i][1]}'

            # Add tiny bezier at last corner for smooth entry into target
            a(f'<path d="{path}" {stroke} class="arrow-smooth" marker-end="{marker}" />')

    # ── Draw nodes ──
    for p in positioned:
        accent = p["color"]
        nx, ny, nw, nh = p["x"], p["y"], p["w"], p["h"]
        title = _xml_escape(p["title"])

        # Card shadow (via filter)
        a(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" '
          f'rx="10" fill="{NORDIC_WHITE}" filter="url(#card-shadow)" />')

        # Left accent strip
        strip_w = 6
        a(f'<rect x="{nx}" y="{ny + 2}" width="{strip_w}" height="{nh - 4}" '
          f'rx="3" fill="{accent}" />')

        # Card border (subtle)
        a(f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" '
          f'rx="10" fill="none" stroke="{NORDIC_LIGHT}" stroke-width="1" />')

        # Node title text
        text_x = nx + nw // 2 + 3  # slight offset for accent strip
        text_y = ny + nh // 2 + 7
        # For long titles, use a slightly smaller font
        font_size = 16 if len(title) <= 40 else 14
        a(f'<text x="{text_x}" y="{text_y}" '
          f'text-anchor="middle" '
          f'style="font-family:system-ui,-apple-system,sans-serif;'
          f'font-size:{font_size}px;font-weight:500;fill:{NORDIC_TEXT};">'
          f'{title}</text>')

    # ── Resources section ──
    if data.get("resources"):
        res_start = ch - MARGIN - len(data["resources"]) * 60 - 80
        res_start = max(res_start, 100)  # safety

        # Resources header with accent line
        a(f'<line x1="{MARGIN}" y1="{res_start - 10}" '
          f'x2="{cw - MARGIN}" y2="{res_start - 10}" '
          f'stroke="{NORDIC_LIGHT}" stroke-width="2" />')

        a(f'<text x="{MARGIN}" y="{res_start + 8}" '
          f'style="font-family:system-ui,-apple-system,sans-serif;font-size:24px;font-weight:700;'
          f'fill:{NORDIC_TEXT};">📚  Recursos Recomendados</text>')

        for ri, res in enumerate(data.get("resources", [])):
            ry = res_start + 44 + ri * 60
            rt = _xml_escape(res.get("title", ""))
            ru = _xml_escape(res.get("url", ""))

            # Colored dot
            dot_color = _accent_color(ri)
            a(f'<circle cx="{MARGIN + 8}" cy="{ry - 6}" r="5" fill="{dot_color}" />')
            a(f'<text x="{MARGIN + 22}" y="{ry}" '
              f'style="font-family:system-ui,-apple-system,sans-serif;'
              f'font-size:18px;font-weight:500;fill:{NORDIC_TEXT};">'
              f'{rt}</text>')
            if ru:
                a(f'<text x="{MARGIN + 22}" y="{ry + 22}" '
                  f'style="font-family:system-ui,-apple-system,sans-serif;'
                  f'font-size:14px;font-weight:400;fill:#9ca3af;">'
                  f'{ru}</text>')

        # Footer
        footer_y = ch - 20
        a(f'<text x="{cw // 2}" y="{footer_y}" '
          f'text-anchor="middle" '
          f'style="font-family:system-ui,-apple-system,sans-serif;'
          f'font-size:12px;fill:#d1d5db;">'
          f'roadmap.sh style · generated {datetime.now().strftime("%d %b %Y")}</text>')

    a('</svg>')
    return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Generate study roadmap PDF")
    parser.add_argument("data_file", help="Path to JSON file with roadmap data")
    parser.add_argument("-o", "--output", default="roadmap",
                        help="Output prefix (without extension). Creates <output>.pdf")
    parser.add_argument("--keep-svg", action="store_true",
                        help="Keep intermediate SVG file for debugging")
    args = parser.parse_args()

    with open(args.data_file) as f:
        data = json.load(f)

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)

    # Render SVG
    svg_content = render_svg(data)
    svg_path = f"{args.output}.svg"
    with open(svg_path, "w") as f:
        f.write(svg_content)
    print(f"✅  {svg_path}")

    # Convert to PDF via cairosvg
    pdf_path = f"{args.output}.pdf"
    try:
        import cairosvg
        cairosvg.svg2pdf(bytestring=svg_content.encode(), write_to=pdf_path)
        print(f"✅  {pdf_path}")
    except ImportError:
        print("⚠️  cairosvg not installed — skipping PDF. Install: pip install cairosvg")
        pdf_path = None
    except Exception as e:
        print(f"⚠️  PDF generation failed: {e}")
        pdf_path = None

    # Clean up temp SVG unless --keep-svg
    if not args.keep_svg:
        try:
            os.remove(svg_path)
        except OSError:
            pass

    if pdf_path:
        print(f"\n📄  {pdf_path}")


if __name__ == "__main__":
    main()