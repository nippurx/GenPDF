from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

from .components import ComponentRenderer
from .models import Asset, DocumentMeta, Section
from .utils import xml


class PDFBuilder:
    def __init__(self, output_path: Path, theme, document_meta: DocumentMeta, assets: list[Asset], markdown, source_path: Path):
        self.output_path = output_path
        self.theme = theme
        self.document_meta = document_meta
        self.assets = assets
        self.markdown = markdown
        self.source_path = source_path
        self.build_dir = output_path.parent / "_build"
        self.build_dir.mkdir(parents=True, exist_ok=True)
        self.styles = self._build_styles()
        self.component_renderer = ComponentRenderer(theme, self.styles, assets, self.build_dir)

    def _build_styles(self):
        styles = getSampleStyleSheet()
        text = self.theme.color("text")
        muted = self.theme.color("muted_text")
        primary = self.theme.color("primary")
        accent = self.theme.color("accent")
        body_font = self.theme.body_font
        heading_font = self.theme.heading_font
        caption_font = self.theme.caption_font

        styles.add(ParagraphStyle("CoverTitle", fontName=heading_font, fontSize=34, leading=40, textColor=primary, spaceAfter=14))
        styles.add(ParagraphStyle("CoverSubtitle", fontName=body_font, fontSize=15, leading=21, textColor=text, spaceAfter=20))
        styles.add(ParagraphStyle("CoverMotif", fontName=caption_font, fontSize=12, leading=16, textColor=accent, spaceBefore=18, spaceAfter=16))
        styles.add(ParagraphStyle("Eyebrow", fontName=heading_font, fontSize=10, leading=13, textColor=accent, uppercase=True, spaceAfter=18))
        styles.add(ParagraphStyle("SectionTitle", fontName=heading_font, fontSize=22, leading=27, textColor=primary, spaceBefore=8, spaceAfter=8, keepWithNext=True))
        styles.add(ParagraphStyle("SectionSummary", fontName=body_font, fontSize=10.5, leading=15, textColor=muted, spaceAfter=14, keepWithNext=True))
        styles.add(ParagraphStyle("SectionIntroTitle", fontName=heading_font, fontSize=18, leading=23, textColor=primary, spaceAfter=8, keepWithNext=True))
        styles.add(ParagraphStyle("ComponentTitle", fontName=heading_font, fontSize=13.5, leading=17, textColor=primary, spaceBefore=8, spaceAfter=4, keepWithNext=True))
        styles.add(ParagraphStyle("Lead", fontName=body_font, fontSize=12.5, leading=18, textColor=text, spaceAfter=6))
        styles.add(ParagraphStyle("Body", fontName=body_font, fontSize=10.2, leading=14.2, textColor=text, spaceAfter=5))
        styles.add(ParagraphStyle("SmallBody", fontName=body_font, fontSize=9.3, leading=12.5, textColor=text, spaceAfter=3))
        styles.add(ParagraphStyle("Caption", fontName=caption_font, fontSize=8.5, leading=11, textColor=muted))
        styles.add(ParagraphStyle("CaptionCenter", parent=styles["Caption"], alignment=TA_CENTER))
        styles.add(ParagraphStyle("CalloutTitle", fontName=heading_font, fontSize=10.8, leading=14, textColor=primary, spaceAfter=3, keepWithNext=True))
        styles.add(ParagraphStyle("CalloutBody", fontName=body_font, fontSize=10, leading=14, textColor=text))
        styles.add(ParagraphStyle("Quote", fontName=caption_font, fontSize=13, leading=18, textColor=primary, alignment=TA_LEFT))
        styles.add(ParagraphStyle("CardTitle", fontName=heading_font, fontSize=10.5, leading=13.2, textColor=primary, spaceAfter=3, keepWithNext=True))
        styles.add(ParagraphStyle("TableHeader", fontName=heading_font, fontSize=8.6, leading=11, textColor=colors.white))
        styles.add(ParagraphStyle("TableCell", fontName=body_font, fontSize=8.3, leading=10.8, textColor=text))
        styles.add(ParagraphStyle("ChecklistBox", fontName=heading_font, fontSize=10, leading=13, textColor=primary))
        styles.add(ParagraphStyle("StepNumber", fontName=heading_font, fontSize=14, leading=18, textColor=colors.white, alignment=TA_CENTER))
        styles.add(ParagraphStyle("MetricValue", fontName=heading_font, fontSize=15, leading=18, textColor=accent, spaceAfter=2))
        styles.add(ParagraphStyle("MetricLabel", fontName=heading_font, fontSize=8.8, leading=11, textColor=primary, spaceAfter=2))
        styles.add(ParagraphStyle("CodeBlock", fontName="Courier", fontSize=7.8, leading=9.5, textColor=colors.HexColor("#334155"), backColor=colors.HexColor("#F8FAFC"), borderColor=colors.HexColor("#CBD5E1"), borderWidth=0.25, borderPadding=7))
        return styles

    def build(self, sections: list[Section]) -> None:
        doc = SimpleDocTemplate(
            str(self.output_path),
            pagesize=self.theme.page_size,
            rightMargin=2.1 * cm,
            leftMargin=2.1 * cm,
            topMargin=2.0 * cm,
            bottomMargin=1.9 * cm,
            title=self.document_meta.title,
            author="GenPDF",
        )
        story = []
        if sections:
            previous_was_cover = False
            for index, section in enumerate(sections):
                first_component_break = bool(section.components and section.components[0].layout.page_break_before)
                if index and (section.layout.page_break_before or first_component_break or previous_was_cover):
                    story.append(PageBreak())
                if not self._is_cover_section(section):
                    story.extend(self.render_section_header(section))
                for component_index, component in enumerate(section.components):
                    if component.layout.page_break_before and component_index > 0:
                        story.append(PageBreak())
                    story.extend(self.component_renderer.render(component))
                previous_was_cover = self._is_cover_section(section)
        elif self.markdown.body.strip():
            story.extend(self.render_markdown_fallback())
        else:
            story.append(Paragraph("Sin contenido para renderizar.", self.styles["Body"]))

        story.extend(self.render_source_page())
        doc.build(story, onFirstPage=self.first_page, onLaterPages=self.later_pages)

    def _is_cover_section(self, section: Section) -> bool:
        return any(component.type == "title_page" for component in section.components)

    def render_section_header(self, section: Section) -> list:
        flowables = []
        if section.title:
            flowables.append(Paragraph(xml(section.title), self.styles["SectionTitle"]))
        if section.summary:
            flowables.append(Paragraph(xml(section.summary), self.styles["SectionSummary"]))
        return flowables

    def render_markdown_fallback(self) -> list:
        flowables = []
        title = self.markdown.metadata.get("title") or self.document_meta.title
        flowables.append(Paragraph(xml(title), self.styles["SectionTitle"]))
        for block in self.markdown.body.split("\n\n"):
            block = block.strip()
            if not block:
                continue
            if block.startswith("#"):
                flowables.append(Paragraph(xml(block.lstrip("# ")), self.styles["ComponentTitle"]))
            else:
                flowables.append(Paragraph(xml(block), self.styles["Body"]))
        return flowables

    def render_source_page(self) -> list:
        return [
            PageBreak(),
            Paragraph("Fuente", self.styles["SectionTitle"]),
            Paragraph(xml(f"Documento original: {self.source_path.name}"), self.styles["Body"]),
            Paragraph(xml(f"Render basado en layout.json. El documento original se conserva solo para trazabilidad."), self.styles["Caption"]),
        ]

    def first_page(self, canvas, doc):
        canvas.saveState()
        canvas.setFillColor(self.theme.color("background"))
        canvas.rect(0, 0, doc.pagesize[0], doc.pagesize[1], fill=1, stroke=0)
        canvas.restoreState()

    def later_pages(self, canvas, doc):
        canvas.saveState()
        width, height = doc.pagesize
        canvas.setFont(self.theme.caption_font, 8)
        canvas.setFillColor(self.theme.color("muted_text"))
        short_title = self.document_meta.title[:70]
        canvas.drawString(doc.leftMargin, height - 1.1 * cm, short_title)
        canvas.line(doc.leftMargin, height - 1.28 * cm, width - doc.rightMargin, height - 1.28 * cm)
        canvas.drawRightString(width - doc.rightMargin, 1.05 * cm, f"Pagina {doc.page}")
        canvas.restoreState()
