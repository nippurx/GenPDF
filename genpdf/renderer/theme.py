from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.colors import Color
from reportlab.lib.pagesizes import A4, landscape, portrait
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from .models import Theme


DEFAULT_PALETTE = {
    "role.brand.primary": "#1F3A5F",
    "role.brand.secondary": "#475569",
    "role.brand.accent": "#D97706",
    "role.page.background": "#FFFFFF",
    "role.card.surface": "#F8FAFC",
    "role.text.primary": "#111827",
    "role.text.muted": "#6B7280",
    "warning": "#B45309",
    "primary": "#1F3A5F",
    "secondary": "#475569",
    "accent": "#D97706",
    "surface": "#F8FAFC",
    "background": "#FFFFFF",
    "text": "#111827",
    "muted_text": "#6B7280",
}

FONT_ROLES = {
    "role.font.heading": "GenPDF-Bold",
    "role.font.body": "GenPDF",
    "role.font.caption": "GenPDF-Italic",
}


@dataclass
class RenderTheme:
    page_size: tuple[float, float]
    palette: dict[str, str]
    heading_font: str
    body_font: str
    caption_font: str
    density: str = "media"

    def color(self, role: str | None, fallback: str = "text") -> Color:
        key = role or fallback
        value = self.palette.get(key, self.palette.get(fallback, "#111827"))
        value = self.palette.get(value, value)
        try:
            return colors.HexColor(value)
        except Exception:
            return colors.HexColor(DEFAULT_PALETTE.get(fallback, "#111827"))

    def hex(self, role: str | None, fallback: str = "text") -> str:
        key = role or fallback
        value = self.palette.get(key, self.palette.get(fallback, "#111827"))
        return self.palette.get(value, value)


def register_fonts() -> tuple[str, str, str]:
    candidates = [
        (Path("C:/Windows/Fonts/arial.ttf"), Path("C:/Windows/Fonts/arialbd.ttf"), Path("C:/Windows/Fonts/ariali.ttf")),
        (Path("C:/Windows/Fonts/calibri.ttf"), Path("C:/Windows/Fonts/calibrib.ttf"), Path("C:/Windows/Fonts/calibrii.ttf")),
    ]
    for regular, bold, italic in candidates:
        if regular.exists() and bold.exists() and italic.exists():
            pdfmetrics.registerFont(TTFont("GenPDF", str(regular)))
            pdfmetrics.registerFont(TTFont("GenPDF-Bold", str(bold)))
            pdfmetrics.registerFont(TTFont("GenPDF-Italic", str(italic)))
            return "GenPDF", "GenPDF-Bold", "GenPDF-Italic"
    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"


def load_template_file(template_identifier: str | Path | None) -> dict:
    if not template_identifier:
        return {}
    path = Path(template_identifier)
    if not path.exists():
        root_templates = Path(__file__).resolve().parent.parent.parent / "templates"
        candidate_json = root_templates / f"{template_identifier}.json"
        if candidate_json.exists():
            path = candidate_json
        elif (root_templates / str(template_identifier)).exists():
            path = root_templates / str(template_identifier)

    if path.exists() and path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def build_theme(spec: Theme, template_override: str | None = None) -> RenderTheme:
    body, heading, caption = register_fonts()
    palette = dict(DEFAULT_PALETTE)

    # Load base template if specified or found by style_name
    template_data = load_template_file(template_override or spec.style_name)
    if template_data.get("palette"):
        palette.update(template_data["palette"])

    # Override with inline layout palette if present
    if spec.palette:
        palette.update(spec.palette)

    typography = template_data.get("typography") or spec.typography or {}
    heading_font = FONT_ROLES.get(typography.get("heading"), heading)
    body_font = FONT_ROLES.get(typography.get("body"), body)
    caption_font = FONT_ROLES.get(typography.get("caption"), caption)

    orientation = spec.orientation or template_data.get("orientation") or "portrait"
    size = A4
    if orientation.lower() == "landscape":
        size = landscape(A4)
    else:
        size = portrait(A4)

    density = spec.density or template_data.get("density") or "media"

    return RenderTheme(
        page_size=size,
        palette=palette,
        heading_font=heading_font,
        body_font=body_font,
        caption_font=caption_font,
        density=density,
    )
