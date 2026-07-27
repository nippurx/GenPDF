from __future__ import annotations

import shutil
import subprocess
import re
from pathlib import Path

from reportlab.platypus import Paragraph, Preformatted, Spacer
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import Table, TableStyle

from .utils import xml


def render_mermaid_asset(asset, build_dir: Path) -> Path | None:
    if not asset or not asset.content:
        return None
    mmdc = shutil.which("mmdc")
    if not mmdc:
        return None
    mermaid_dir = build_dir / "mermaid"
    mermaid_dir.mkdir(parents=True, exist_ok=True)
    input_path = mermaid_dir / (asset.filename or f"{asset.id}.mmd")
    output_path = input_path.with_suffix(".png")
    input_path.write_text(asset.content, encoding="utf-8")
    try:
        subprocess.run([mmdc, "-i", str(input_path), "-o", str(output_path)], check=True, capture_output=True, text=True, timeout=30)
    except Exception:
        return None
    return output_path if output_path.exists() else None


def mermaid_fallback_flowables(asset, title: str | None, styles) -> list:
    flowables = []
    if title:
        flowables.append(Paragraph(xml(title), styles["ComponentTitle"]))
    if asset and asset.alt_text:
        flowables.append(Paragraph(xml(asset.alt_text), styles["Caption"]))
        flowables.append(Spacer(1, 6))
    code = asset.content if asset and asset.content else "Mermaid asset no encontrado."
    flowables.append(Preformatted(code, styles["CodeBlock"]))
    return flowables


_FLOW_EDGE_RE = re.compile(r"([A-Za-z0-9_]+)(?:\[(.*?)\])?\s*-->\s*([A-Za-z0-9_]+)(?:\[(.*?)\])?")


def native_mermaid_flowables(asset, title: str | None, styles, theme) -> list:
    content = asset.content if asset and asset.content else ""
    if content.lstrip().startswith("flowchart"):
        return _flowchart_flowables(content, asset.alt_text if asset else None, title, styles, theme)
    if content.lstrip().startswith("mindmap"):
        return _mindmap_flowables(content, asset.alt_text if asset else None, title, styles, theme)
    return mermaid_fallback_flowables(asset, title, styles)


def _flowchart_flowables(content: str, alt_text: str | None, title: str | None, styles, theme) -> list:
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    direction = "TD"
    if lines:
        parts = lines[0].split()
        if len(parts) > 1:
            direction = parts[1].upper()

    labels: dict[str, str] = {}
    edges: list[tuple[str, str]] = []
    for line in lines[1:]:
        match = _FLOW_EDGE_RE.search(line)
        if not match:
            continue
        source, source_label, target, target_label = match.groups()
        labels.setdefault(source, source_label or source)
        labels.setdefault(target, target_label or target)
        edges.append((source, target))

    order: list[str] = []
    for source, target in edges:
        if source not in order:
            order.append(source)
        if target not in order:
            order.append(target)
    if not order:
        return mermaid_fallback_flowables(type("Asset", (), {"content": "Diagrama Mermaid no compatible.", "alt_text": alt_text})(), title, styles)

    flowables = _diagram_header(title, alt_text, styles)
    node_style = styles["CardTitle"]
    if direction == "LR" and len(order) > 5:
        table = _roadmap_table(order, labels, styles, theme)
    elif direction == "LR":
        cells = []
        widths = []
        for index, node_id in enumerate(order):
            if index:
                cells.append(Paragraph("&rarr;", styles["CaptionCenter"]))
                widths.append(0.55 * cm)
            cells.append(Paragraph(xml(labels[node_id]), node_style))
            widths.append(2.05 * cm)
        table = Table([cells], colWidths=widths, hAlign="LEFT")
    else:
        rows = []
        for index, node_id in enumerate(order):
            if index:
                rows.append([Paragraph("&darr;", styles["CaptionCenter"])])
            rows.append([Paragraph(xml(labels[node_id]), node_style)])
        table = Table(rows, colWidths=[15.2 * cm], hAlign="LEFT")
    table.setStyle(_diagram_table_style(theme))
    return flowables + [table, Spacer(1, 12)]


def _roadmap_table(order: list[str], labels: dict[str, str], styles, theme) -> Table:
    cols = 3
    card_width = 15.2 * cm / cols
    rows = []
    for index in range(0, len(order), cols):
        row = []
        for number, node_id in enumerate(order[index:index + cols], start=index + 1):
            row.append([
                Paragraph(f"{number:02d}", styles["MetricValue"]),
                Paragraph(xml(labels[node_id]), styles["CardTitle"]),
            ])
        while len(row) < cols:
            row.append("")
        rows.append(row)
    table = Table(rows, colWidths=[card_width] * cols, hAlign="LEFT", splitByRow=1)
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, -1), theme.color("surface")),
        ("BOX", (0, 0), (-1, -1), 0.5, theme.color("secondary")),
        ("INNERGRID", (0, 0), (-1, -1), 7, colors.white),
        ("LEFTPADDING", (0, 0), (-1, -1), 11),
        ("RIGHTPADDING", (0, 0), (-1, -1), 11),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return table


def _mindmap_flowables(content: str, alt_text: str | None, title: str | None, styles, theme) -> list:
    entries: list[tuple[int, str]] = []
    for raw_line in content.splitlines()[1:]:
        if not raw_line.strip():
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        text = raw_line.strip()
        if text.startswith("root((") and text.endswith("))"):
            text = text[6:-2]
        entries.append((indent, text))
    if not entries:
        return mermaid_fallback_flowables(type("Asset", (), {"content": "Mindmap Mermaid no compatible.", "alt_text": alt_text})(), title, styles)

    root = entries[0][1]
    groups: list[tuple[str, list[str]]] = []
    current: tuple[str, list[str]] | None = None
    root_indent = entries[0][0]
    for indent, text in entries[1:]:
        if indent <= root_indent + 4:
            current = (text, [])
            groups.append(current)
        elif current:
            current[1].append(text)

    cols = 3 if len(groups) >= 3 and max((len(items) for _, items in groups), default=0) <= 4 else 2
    card_width = 15.2 * cm / cols
    card_rows = []
    for index in range(0, len(groups), cols):
        row = []
        for group_title, items in groups[index:index + cols]:
            chips = []
            for item in items:
                chips.append(Paragraph(xml(item), styles["SmallBody"]))
            card = [Paragraph(xml(group_title), styles["CardTitle"])] + chips
            row.append(card)
        while len(row) < cols:
            row.append("")
        card_rows.append(row)

    root_table = Table([[Paragraph(xml(root), styles["SectionIntroTitle"])]], colWidths=[15.2 * cm], hAlign="LEFT")
    root_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), theme.color("primary")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("BOX", (0, 0), (-1, -1), 0.5, theme.color("primary")),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))

    cards_table = Table(card_rows, colWidths=[card_width] * cols, hAlign="LEFT", splitByRow=1)
    cards_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, -1), theme.color("surface")),
        ("BOX", (0, 0), (-1, -1), 0.5, theme.color("secondary")),
        ("INNERGRID", (0, 0), (-1, -1), 7, colors.white),
        ("LEFTPADDING", (0, 0), (-1, -1), 11),
        ("RIGHTPADDING", (0, 0), (-1, -1), 11),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return _diagram_header(title, alt_text, styles) + [root_table, Spacer(1, 8), cards_table, Spacer(1, 12)]


def _diagram_header(title: str | None, alt_text: str | None, styles) -> list:
    flowables = []
    if title:
        flowables.append(Paragraph(xml(title), styles["ComponentTitle"]))
    if alt_text:
        flowables.append(Paragraph(xml(alt_text), styles["Caption"]))
        flowables.append(Spacer(1, 6))
    return flowables


def _diagram_table_style(theme) -> list:
    return [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND", (0, 0), (-1, -1), theme.color("surface")),
        ("BOX", (0, 0), (-1, -1), 0.5, theme.color("secondary")),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#E5E7EB")),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]
