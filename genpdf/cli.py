from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

from genpdf.renderer.markdown_reader import read_markdown
from genpdf.renderer.models import Document
from genpdf.renderer.pdf_builder import PDFBuilder
from genpdf.renderer.theme import build_theme
from genpdf.renderer.utils import assert_file_exists


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Renderiza PDFs editoriales desde layout.json y editorial.md.")
    parser.add_argument("--source", required=True, help="Documento original DOCX, PDF o Markdown.")
    parser.add_argument("--layout", required=True, help="Archivo layout.json.")
    parser.add_argument("--markdown", required=True, help="Archivo editorial.md.")
    parser.add_argument("--template", required=False, help="Plantilla estética predefinida (ej: editorial_clean, executive_dark, modern_tech).")
    parser.add_argument("--output", required=True, help="Ruta del PDF de salida.")
    return parser.parse_args(args)


def load_layout(path: Path) -> Document:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"ERROR: layout.json invalido en linea {exc.lineno}, columna {exc.colno}: {exc.msg}") from exc
    try:
        return Document.model_validate(data)
    except ValidationError as exc:
        details = exc.errors()[0]
        loc = ".".join(str(part) for part in details.get("loc", []))
        raise SystemExit(f"ERROR: layout.json invalido. {loc}: {details.get('msg')}") from exc


def main(cli_args: list[str] | None = None) -> int:
    args = parse_args(cli_args)
    source_path = assert_file_exists(args.source, "source")
    layout_path = assert_file_exists(args.layout, "layout")
    markdown_path = assert_file_exists(args.markdown, "markdown")

    layout = load_layout(layout_path)
    markdown = read_markdown(str(markdown_path))

    if not layout.document.title and markdown.metadata.get("title"):
        layout.document.title = str(markdown.metadata["title"])
    if not layout.document.subtitle and markdown.metadata.get("subtitle"):
        layout.document.subtitle = str(markdown.metadata["subtitle"])

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    theme_instance = build_theme(layout.theme, template_override=args.template)

    builder = PDFBuilder(
        output_path=output_path,
        theme=theme_instance,
        document_meta=layout.document,
        assets=layout.assets,
        markdown=markdown,
        source_path=source_path,
    )
    builder.build(layout.sections)
    print(f"PDF generado: {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
