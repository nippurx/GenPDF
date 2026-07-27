from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import Image, KeepTogether, Paragraph, Preformatted, Spacer, Table, TableStyle

from .mermaid import native_mermaid_flowables, render_mermaid_asset
from .models import Asset, Component
from .utils import as_list, extract_text_from_content, xml


def p(text: Any, style) -> Paragraph:
    return Paragraph(xml(text), style)


class ComponentRenderer:
    def __init__(self, theme, styles, assets: list[Asset], build_dir: Path):
        self.theme = theme
        self.styles = styles
        self.assets = {asset.id: asset for asset in assets}
        self.build_dir = build_dir

    def render(self, component: Component) -> list:
        renderer = COMPONENT_RENDERERS.get(component.type, render_unknown_component)
        flowables = renderer(self, component)
        if component.layout.keep_together and flowables:
            return [KeepTogether(flowables)]
        return flowables

    def component_title(self, title: str | None) -> list:
        return [p(title, self.styles["ComponentTitle"]), Spacer(1, 6)] if title else []


def render_title_page(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    keywords = content.get("keywords") or []
    motif = content.get("visual_motif")
    data = [
        [p(content.get("eyebrow", ""), ctx.styles["Eyebrow"])],
        [p(content.get("title", ""), ctx.styles["CoverTitle"])],
        [p(content.get("subtitle", ""), ctx.styles["CoverSubtitle"])],
    ]
    if motif:
        data.append([p(motif, ctx.styles["CoverMotif"])])
    if keywords:
        keyword_text = "  /  ".join(str(item) for item in keywords)
        data.append([p(keyword_text, ctx.styles["CaptionCenter"])])
    table = Table(data, colWidths=[16 * cm], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ctx.theme.color("surface")),
        ("BOX", (0, 0), (-1, -1), 1.2, ctx.theme.color("primary")),
        ("LEFTPADDING", (0, 0), (-1, -1), 28),
        ("RIGHTPADDING", (0, 0), (-1, -1), 28),
        ("TOPPADDING", (0, 0), (-1, 0), 36),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 36),
        ("LINEBELOW", (0, 0), (0, 0), 2, ctx.theme.color("accent")),
    ]))
    return [Spacer(1, 3 * cm), table]


def render_section_intro(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    flowables = []
    if content.get("title"):
        flowables.append(p(content["title"], ctx.styles["SectionIntroTitle"]))
    if content.get("body"):
        flowables.append(p(content["body"], ctx.styles["Lead"]))
    if content.get("context"):
        flowables.append(Spacer(1, 6))
        flowables.append(p(content["context"], ctx.styles["Body"]))
    flowables.append(Spacer(1, 12))
    return flowables


def render_paragraph(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    text = content.get("body") or content.get("text") or extract_text_from_content(content)
    return ctx.component_title(content.get("title")) + [p(text, ctx.styles["Body"]), Spacer(1, 8)]


def render_callout(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    role_map = {
        "callout_warning": "warning",
        "callout_tip": "accent",
        "callout_important": "primary",
        "callout_note": "secondary",
    }
    role = component.style.get("color_role") or role_map.get(component.type, "secondary")
    rows = []
    if content.get("title"):
        rows.append([p(content["title"], ctx.styles["CalloutTitle"])])
    rows.append([p(content.get("body") or extract_text_from_content(content), ctx.styles["CalloutBody"])])
    table = Table(rows, colWidths=[15.8 * cm], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("ROUNDEDCORNERS", [6, 6, 6, 6]),
        ("BACKGROUND", (0, 0), (-1, -1), ctx.theme.color("surface")),
        ("LINEBEFORE", (0, 0), (0, -1), 5, ctx.theme.color(role, "accent")),
        ("BOX", (0, 0), (-1, -1), 0.25, colors.HexColor("#E5E7EB")),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return [table, Spacer(1, 12)]


def render_quote(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    text = content.get("text") or content.get("quote") or content.get("body") or extract_text_from_content(content)
    attribution = content.get("attribution")
    rows = [[p(f'"{text}"', ctx.styles["Quote"])]]
    if attribution:
        rows.append([p(attribution, ctx.styles["Caption"])])
    table = Table(rows, colWidths=[15.2 * cm], hAlign="CENTER")
    table.setStyle(TableStyle([
        ("LINEBEFORE", (0, 0), (0, -1), 3, ctx.theme.color("accent")),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return [table, Spacer(1, 12)]


def render_card_grid(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    cards = as_list(content.get("cards") or content.get("items"))
    flowables = ctx.component_title(content.get("title"))
    if not cards:
        return flowables + render_unknown_component(ctx, component)
    avg_len = sum(len(str(card.get("body", card))) for card in cards if isinstance(card, dict)) / max(len(cards), 1)
    cols = 3 if len(cards) >= 3 and avg_len < 70 else 2
    width = 15.8 * cm / cols
    rows = []
    for index in range(0, len(cards), cols):
        row = []
        for card in cards[index:index + cols]:
            if isinstance(card, dict):
                inner = []
                if card.get("title") or card.get("label"):
                    inner.append(p(card.get("title") or card.get("label"), ctx.styles["CardTitle"]))
                inner.append(p(card.get("body") or card.get("description") or extract_text_from_content(card), ctx.styles["SmallBody"]))
            else:
                inner = [p(card, ctx.styles["SmallBody"])]
            row.append(inner)
        while len(row) < cols:
            row.append("")
        rows.append(row)
    table = Table(rows, colWidths=[width] * cols, hAlign="LEFT", splitByRow=1)
    table.setStyle(TableStyle([
        ("ROUNDEDCORNERS", [6, 6, 6, 6]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, -1), ctx.theme.color("surface")),
        ("BOX", (0, 0), (-1, -1), 0.25, colors.HexColor("#E5E7EB")),
        ("INNERGRID", (0, 0), (-1, -1), 6, colors.white),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return flowables + [table, Spacer(1, 12)]


def render_table(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    columns = [p(col, ctx.styles["TableHeader"]) for col in as_list(content.get("columns"))]
    rows = as_list(content.get("rows"))
    flowables = ctx.component_title(content.get("title"))
    if not columns or not rows:
        return flowables + render_unknown_component(ctx, component)
    data = [columns]
    for row in rows:
        data.append([p(cell, ctx.styles["TableCell"]) for cell in as_list(row)])
    table = Table(data, repeatRows=1, hAlign="LEFT")
    style = [
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
        ("BACKGROUND", (0, 0), (-1, 0), ctx.theme.color("primary")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]
    for row_index in range(1, len(data), 2):
        style.append(("BACKGROUND", (0, row_index), (-1, row_index), colors.HexColor("#F8FAFC")))
    table.setStyle(TableStyle(style))
    return flowables + [table, Spacer(1, 12)]


def render_checklist(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    items = as_list(content.get("items"))
    flowables = ctx.component_title(content.get("title"))
    data = [[p("[ ]", ctx.styles["ChecklistBox"]), p(item, ctx.styles["Body"])] for item in items]
    table = Table(data, colWidths=[0.8 * cm, 15 * cm], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return flowables + [table, Spacer(1, 12)]


def render_process_steps(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    steps = as_list(content.get("steps"))
    flowables = ctx.component_title(content.get("title"))
    rows = []
    for idx, step in enumerate(steps, start=1):
        number = step.get("number", idx) if isinstance(step, dict) else idx
        title = step.get("title", "") if isinstance(step, dict) else ""
        body = step.get("body", step) if isinstance(step, dict) else step
        rows.append([p(number, ctx.styles["StepNumber"]), [p(title, ctx.styles["CardTitle"]), p(body, ctx.styles["SmallBody"])]])
    table = Table(rows, colWidths=[1.2 * cm, 14.6 * cm], hAlign="LEFT", splitByRow=1)
    table.setStyle(TableStyle([
        ("ROUNDEDCORNERS", [6, 6, 6, 6]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (0, -1), ctx.theme.color("primary")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.white),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, 0), (-1, -1), 4, colors.white),
    ]))
    return flowables + [table, Spacer(1, 12)]


def render_definition_box(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    rows = [[p(content.get("term") or content.get("title") or "Definicion", ctx.styles["CalloutTitle"])]]
    if content.get("definition"):
        rows.append([p(content["definition"], ctx.styles["Body"])])
    pairs = [("No es", content.get("not_this")), ("Es", content.get("this_is")), ("Ejemplos", content.get("examples_from_source"))]
    for label, value in pairs:
        if value:
            rows.append([p(f"<b>{xml(label)}:</b> {xml(extract_text_from_content(value))}", ctx.styles["SmallBody"])])
    table = Table(rows, colWidths=[15.8 * cm], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("ROUNDEDCORNERS", [6, 6, 6, 6]),
        ("BACKGROUND", (0, 0), (-1, -1), ctx.theme.color("surface")),
        ("BOX", (0, 0), (-1, -1), 0.5, ctx.theme.color("secondary")),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    return [table, Spacer(1, 12)]


def render_metric_strip(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    metrics = as_list(content.get("metrics"))
    flowables = ctx.component_title(content.get("title"))
    cols = 4 if len(metrics) <= 4 else 2
    rows = []
    for index in range(0, len(metrics), cols):
        row = []
        for metric in metrics[index:index + cols]:
            row.append([
                p(metric.get("value", ""), ctx.styles["MetricValue"]),
                p(metric.get("label", ""), ctx.styles["MetricLabel"]),
                p(metric.get("note", ""), ctx.styles["Caption"]),
            ])
        while len(row) < cols:
            row.append("")
        rows.append(row)
    table = Table(rows, colWidths=[15.8 * cm / cols] * cols, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ctx.theme.color("surface")),
        ("BOX", (0, 0), (-1, -1), 0.25, colors.HexColor("#E5E7EB")),
        ("INNERGRID", (0, 0), (-1, -1), 5, colors.white),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return flowables + [table, Spacer(1, 12)]


def render_recap(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    flowables = ctx.component_title(content.get("title"))
    if content.get("body"):
        flowables.append(p(content["body"], ctx.styles["Body"]))
    if content.get("central_lesson"):
        flowables.extend(render_callout(ctx, Component(id=component.id + "-lesson", type="callout_important", content={"title": "Leccion central", "body": content["central_lesson"]})))
    return flowables + [Spacer(1, 8)]


def render_mermaid(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    asset = ctx.assets.get(content.get("asset_id"))
    png_path = render_mermaid_asset(asset, ctx.build_dir)
    if png_path:
        flowables = ctx.component_title(content.get("title"))
        image = Image(str(png_path))
        image._restrictSize(15.5 * cm, 10 * cm)
        return flowables + [image, Spacer(1, 12)]
    return native_mermaid_flowables(asset, content.get("title"), ctx.styles, ctx.theme)


def render_worksheet(ctx: ComponentRenderer, component: Component) -> list:
    content = component.content
    flowables = ctx.component_title(content.get("title"))
    rows = []
    for field in as_list(content.get("fields")):
        label = field.get("label", "") if isinstance(field, dict) else str(field)
        placeholder = field.get("placeholder", "") if isinstance(field, dict) else ""
        rows.append([p(label, ctx.styles["CardTitle"])])
        rows.append([p(placeholder + "<br/><br/><br/>", ctx.styles["Caption"])])
    if not rows:
        body = content.get("body") or content.get("placeholder") or extract_text_from_content(content)
        if body:
            flowables.append(p(body, ctx.styles["Body"]))
        else:
            flowables.append(p("Hoja de trabajo sin campos definidos.", ctx.styles["Caption"]))
        return flowables + [Spacer(1, 12)]
    table = Table(rows, colWidths=[15.8 * cm], hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")),
        ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.HexColor("#E5E7EB")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return flowables + [table, Spacer(1, 12)]


def render_unknown_component(ctx: ComponentRenderer, component: Component) -> list:
    title = component.content.get("title") or component.type
    body = extract_text_from_content(component.content) or "Sin contenido textual disponible."
    return [
        p(title, ctx.styles["ComponentTitle"]),
        p("Componente no implementado", ctx.styles["Caption"]),
        Preformatted(body[:2500], ctx.styles["CodeBlock"]),
        Spacer(1, 12),
    ]


COMPONENT_RENDERERS: dict[str, Callable[[ComponentRenderer, Component], list]] = {
    "title_page": render_title_page,
    "section_intro": render_section_intro,
    "paragraph": render_paragraph,
    "visual_summary": render_card_grid,
    "key_points": render_card_grid,
    "callout_note": render_callout,
    "callout_tip": render_callout,
    "callout_warning": render_callout,
    "callout_important": render_callout,
    "quote": render_quote,
    "card": render_card_grid,
    "card_grid": render_card_grid,
    "comparison_table": render_table,
    "data_table": render_table,
    "checklist": render_checklist,
    "process_steps": render_process_steps,
    "flowchart_mermaid": render_mermaid,
    "mindmap_mermaid": render_mermaid,
    "definition_box": render_definition_box,
    "metric_strip": render_metric_strip,
    "worksheet": render_worksheet,
    "recap": render_recap,
    "divider": lambda ctx, comp: [Spacer(1, 14)],
}
