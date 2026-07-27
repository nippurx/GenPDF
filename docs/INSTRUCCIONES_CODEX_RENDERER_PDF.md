# Instrucciones para Codex: Renderizador PDF para GenPDF

## Objetivo

Crear un programa Python para el sistema **GenPDF** que renderice un PDF editorial profesional usando únicamente estos tres archivos de entrada:

```bash
documento_original.docx | documento_original.pdf | documento_original.md
layout.json
editorial.md
```

El programa NO debe llamar a ninguna IA.
El análisis editorial ya fue realizado previamente y está contenido en `layout.json` y `editorial.md`.

El objetivo del Python es convertir esa especificación intermedia en un PDF visual, claro, escaneable y profesional.

---

# 1. Concepto general del sistema

GenPDF funciona en tres etapas:

```text
1. Documento fuente
   DOCX / PDF / Markdown plano

2. IA editorial
   Analiza el documento y genera:
   - layout.json
   - editorial.md

3. Render Python
   Toma:
   - documento original
   - layout.json
   - editorial.md

   Produce:
   - output.pdf
```

Este proyecto corresponde solo a la etapa 3.

---

# 2. Regla principal

`layout.json` es la fuente principal para el render.

`editorial.md` es la fuente secundaria de revisión humana y fallback de contenido.

`documento_original` se conserva como referencia, trazabilidad o posible anexo, pero el render principal debe basarse en `layout.json`.

No se debe volver a interpretar el documento original para decidir diseño, jerarquías ni componentes.

---

# 3. Entradas esperadas

El programa debe aceptar argumentos CLI:

```bash
python genpdf_render.py \
  --source documento_original.docx \
  --layout layout.json \
  --markdown editorial.md \
  --output salida.pdf
```

También debe funcionar con:

```bash
python genpdf_render.py \
  --source documento_original.pdf \
  --layout layout.json \
  --markdown editorial.md \
  --output salida.pdf
```

y:

```bash
python genpdf_render.py \
  --source documento_original.md \
  --layout layout.json \
  --markdown editorial.md \
  --output salida.pdf
```

---

# 4. Salidas esperadas

El programa debe generar:

```text
salida.pdf
```

Opcionalmente puede generar una carpeta temporal:

```text
_build/
  assets/
  mermaid/
  debug/
```

Pero el entregable principal debe ser el PDF final.

---

# 5. Librerías sugeridas

Usar preferentemente:

```bash
pip install reportlab pydantic markdown beautifulsoup4 python-frontmatter pypdf pymupdf pillow
```

Librerías principales:

* `reportlab`: generación del PDF.
* `pydantic`: validación de `layout.json`.
* `markdown` o `mistune`: parseo básico de `editorial.md` si hace falta.
* `python-frontmatter`: lectura de YAML front matter.
* `pillow`: manejo de imágenes placeholder o assets.
* `pypdf` / `pymupdf`: inspección opcional del documento original.

No usar servicios online.

---

# 6. Arquitectura recomendada

Crear esta estructura:

```text
genpdf/
  genpdf_render.py

  renderer/
    __init__.py
    models.py
    theme.py
    pdf_builder.py
    components.py
    markdown_reader.py
    mermaid.py
    utils.py

  examples/
    documento_original.docx
    layout.json
    editorial.md

  output/
    salida.pdf
```

---

# 7. Responsabilidades de cada archivo

## `genpdf_render.py`

Debe ser el punto de entrada CLI.

Responsabilidades:

* Leer argumentos.
* Cargar `layout.json`.
* Cargar `editorial.md`.
* Validar la estructura.
* Crear el PDF.
* Guardar la salida.

Ejemplo de uso:

```bash
python genpdf_render.py --source cap2.docx --layout layout.json --markdown editorial.md --output cap2_render.pdf
```

---

## `renderer/models.py`

Definir modelos Pydantic para validar:

* Document
* Theme
* Section
* Component
* Asset
* QA

Debe aceptar la estructura completa del `layout.json`.

Importante: si aparece un campo desconocido, no debe romper.
Debe ignorarlo o conservarlo.

---

## `renderer/theme.py`

Convertir roles visuales en estilos concretos.

Ejemplo:

```python
DEFAULT_PALETTE = {
    "role.brand.primary": "#1F3A5F",
    "role.brand.secondary": "#6B7280",
    "role.brand.accent": "#D97706",
    "role.page.background": "#FFFFFF",
    "role.card.surface": "#F8FAFC",
    "role.text.primary": "#111827",
    "role.text.muted": "#6B7280",
    "warning": "#B45309",
    "primary": "#1F3A5F",
    "secondary": "#475569",
    "accent": "#D97706",
    "surface": "#F8FAFC"
}
```

También definir tipografías:

```python
heading = "Helvetica-Bold"
body = "Helvetica"
caption = "Helvetica-Oblique"
```

Luego puede evolucionar a fuentes externas, pero el MVP debe funcionar con fuentes estándar de ReportLab.

---

## `renderer/pdf_builder.py`

Debe crear el documento PDF usando ReportLab Platypus.

Usar:

* `SimpleDocTemplate` o `BaseDocTemplate`.
* Márgenes profesionales.
* Header y footer.
* Numeración de páginas.
* Estilos de párrafo.
* Page breaks.
* Separadores.
* Tablas.
* Cards.
* Callouts.
* Diagramas Mermaid como texto o imagen.

Tamaño por defecto:

```python
A4 portrait
```

Debe leer del theme:

```json
"page_size": "A4",
"orientation": "portrait",
"density": "media"
```

---

# 8. Componentes que debe renderizar el MVP

El sistema debe implementar un registro de componentes.

Cada componente de `layout.json` tiene:

```json
{
  "id": "",
  "type": "",
  "variant": "",
  "purpose": "",
  "importance": "",
  "source_span": "",
  "content": {},
  "layout": {},
  "style": {}
}
```

Crear un dispatch:

```python
COMPONENT_RENDERERS = {
    "title_page": render_title_page,
    "section_intro": render_section_intro,
    "paragraph": render_paragraph,
    "visual_summary": render_visual_summary,
    "key_points": render_key_points,
    "callout_note": render_callout,
    "callout_tip": render_callout,
    "callout_warning": render_callout,
    "callout_important": render_callout,
    "quote": render_quote,
    "card": render_card,
    "card_grid": render_card_grid,
    "comparison_table": render_comparison_table,
    "data_table": render_data_table,
    "checklist": render_checklist,
    "process_steps": render_process_steps,
    "flowchart_mermaid": render_mermaid,
    "mindmap_mermaid": render_mermaid,
    "timeline": render_timeline,
    "concept_map": render_concept_map,
    "definition_box": render_definition_box,
    "sidebar": render_sidebar,
    "metric_strip": render_metric_strip,
    "exercise": render_exercise,
    "worksheet": render_worksheet,
    "recap": render_recap,
    "divider": render_divider,
    "image_placeholder": render_image_placeholder,
    "infographic_spec": render_infographic_spec
}
```

Si un componente no está implementado, usar fallback:

```python
render_unknown_component(component)
```

El fallback debe mostrar:

* tipo del componente
* título si existe
* contenido textual posible
* una nota visual discreta: “Componente no implementado”

No debe romper el PDF.

---

# 9. Componentes prioritarios para implementar primero

El MVP debe implementar bien estos componentes:

## 1. `title_page`

Renderizar:

* eyebrow
* title
* subtitle
* visual_motif
* keywords

Debe ocupar una página completa o media página según el layout.

---

## 2. `section_intro`

Renderizar bloque introductorio con:

* title
* body
* context

---

## 3. `callout_note`, `callout_tip`, `callout_warning`, `callout_important`

Renderizar caja con:

* borde lateral
* fondo suave
* icono textual opcional
* título
* cuerpo

Mapeo visual:

```text
callout_note       -> gris / informativo
callout_tip        -> acento / idea práctica
callout_warning    -> advertencia
callout_important  -> destacado fuerte
```

---

## 4. `quote`

Renderizar cita destacada:

* comillas grandes o estilo visual
* texto principal
* attribution si existe

---

## 5. `card_grid`

Renderizar cards en grilla.

Debe soportar:

```json
"cards": [
  {
    "title": "",
    "body": ""
  }
]
```

Para A4:

* 2 columnas si hay texto medio/largo.
* 3 columnas solo si los textos son muy breves.
* Si hay muchas cards, continuar automáticamente en la página siguiente.

---

## 6. `comparison_table` y `data_table`

Renderizar tablas con:

* encabezado destacado
* filas alternadas suaves
* texto ajustable
* repeatRows para encabezados largos

Debe soportar:

```json
"columns": [],
"rows": []
```

---

## 7. `checklist`

Renderizar lista con casillas.

Usar símbolo compatible:

```text
☐
```

Si hay problema con Unicode, usar:

```text
[ ]
```

---

## 8. `process_steps`

Renderizar pasos numerados visuales.

Cada paso puede tener:

```json
{
  "number": 1,
  "title": "",
  "body": ""
}
```

Debe verse como una secuencia clara.

---

## 9. `definition_box`

Renderizar:

* term
* definition
* not_this
* this_is
* examples_from_source

---

## 10. `metric_strip`

Renderizar cifras destacadas:

```json
"metrics": [
  {
    "label": "",
    "value": "",
    "note": ""
  }
]
```

En grilla horizontal si caben, o vertical si son muchas.

---

## 11. `recap`

Renderizar resumen con:

* title
* body
* central_lesson

---

# 10. Mermaid

El `layout.json` puede traer assets Mermaid:

```json
{
  "id": "asset-flow-metodo",
  "type": "mermaid",
  "filename": "flow-metodo-capitulo.mmd",
  "content": "flowchart LR ...",
  "alt_text": ""
}
```

Para el MVP:

1. Buscar el asset por `asset_id`.
2. Si existe `mmdc` instalado, renderizar Mermaid a SVG o PNG.
3. Si no existe `mmdc`, renderizar el código Mermaid dentro de una caja monoespaciada, con el `alt_text`.

No usar servicios online.

Implementar detección:

```python
shutil.which("mmdc")
```

Si está disponible:

```bash
mmdc -i input.mmd -o output.svg
```

Si ReportLab no puede insertar SVG directamente, convertir a PNG o renderizar como texto.

El PDF nunca debe fallar porque Mermaid no esté instalado.

---

# 11. Uso de `editorial.md`

`editorial.md` debe usarse como fallback y como referencia humana.

Para el MVP:

* Leer YAML front matter.
* Extraer título, subtítulo y metadata si faltan en `layout.json`.
* No intentar renderizar todo el Markdown si `layout.json` ya tiene componentes suficientes.
* Si `layout.json.sections` está vacío, renderizar `editorial.md` como documento simple.

Regla:

```text
layout.json manda.
editorial.md completa.
documento_original solo referencia.
```

---

# 12. Uso de `documento_original`

El documento original debe usarse solo para:

* metadata
* trazabilidad
* posible página final “Fuente”
* validación de existencia del archivo

No usarlo para decidir componentes visuales.

El render no debe depender del parseo del DOCX o PDF original.

---

# 13. Validación

Antes de renderizar:

* Verificar que `layout.json` sea JSON válido.
* Verificar que tenga `document`, `theme`, `sections`.
* Verificar que cada sección tenga `id`.
* Verificar que cada componente tenga `id`, `type`, `content`, `layout`, `style`.
* Si falta algo no crítico, usar valor por defecto.
* Si falta algo crítico, mostrar error claro.

Ejemplo de error:

```text
ERROR: layout.json inválido. Falta sections[2].components[4].type
```

---

# 14. Estilo visual base

Diseño:

* A4 vertical.
* Márgenes amplios.
* Jerarquía clara.
* Mucho aire.
* Cards suaves.
* Tablas limpias.
* Callouts con borde lateral.
* Evitar decoración excesiva.
* Evitar colores fuertes de fondo.
* Priorizar legibilidad.

Reglas:

```text
Title page: fuerte y limpia.
Secciones: título grande + resumen breve.
Componentes: visuales pero sobrios.
Tablas: legibles antes que decorativas.
Checklist: cómodo para imprimir.
```

---

# 15. Header y footer

Cada página interior debe tener:

Header opcional:

```text
Título corto del documento
```

Footer:

```text
Página X
```

No poner header en portada.

---

# 16. Page breaks

Respetar:

```json
"page_break_before": true
```

Si un componente tiene:

```json
"keep_together": true
```

intentar mantenerlo unido usando `KeepTogether`.

Si es demasiado grande, permitir corte para no romper el PDF.

---

# 17. Control de errores

El programa debe ser robusto.

No debe fallar por:

* componente desconocido
* asset Mermaid faltante
* campo opcional ausente
* markdown incompleto
* icono inexistente
* color role desconocido

En esos casos debe usar fallback.

---

# 18. Comando final esperado

Al terminar, esto debe funcionar:

```bash
python genpdf_render.py \
  --source examples/cap2.docx \
  --layout examples/layout.json \
  --markdown examples/editorial.md \
  --output output/cap2.pdf
```

---

# 19. Criterios de aceptación

El trabajo está terminado cuando:

1. El programa genera un PDF sin errores.
2. Respeta el orden de secciones del `layout.json`.
3. Renderiza portada.
4. Renderiza títulos de sección.
5. Renderiza callouts.
6. Renderiza cards.
7. Renderiza tablas.
8. Renderiza checklists.
9. Renderiza process steps.
10. Renderiza metric strips.
11. Renderiza quotes.
12. Renderiza Mermaid como imagen si es posible o como bloque de código si no.
13. No se corta texto.
14. No hay superposiciones.
15. El PDF es legible en A4.
16. Si un componente no existe, aparece un fallback y el render continúa.
17. No usa IA.
18. No usa internet.
19. Usa solo los tres archivos de entrada más assets temporales generados localmente.
20. El código queda modular para agregar nuevos componentes.

---

# 20. Implementación sugerida del flujo

Pseudocódigo:

```python
def main():
    args = parse_args()

    assert_file_exists(args.source)
    assert_file_exists(args.layout)
    assert_file_exists(args.markdown)

    layout = load_layout_json(args.layout)
    markdown_doc = load_markdown(args.markdown)

    validate_layout(layout)

    theme = build_theme(layout.theme)

    pdf = PDFBuilder(
        output_path=args.output,
        theme=theme,
        document_meta=layout.document,
        assets=layout.assets,
        markdown=markdown_doc,
        source_path=args.source
    )

    pdf.build(layout.sections)
```

---

# 21. Render interno sugerido

```python
class PDFBuilder:
    def build(self, sections):
        story = []

        for section in sections:
            if should_page_break(section):
                story.append(PageBreak())

            story.extend(self.render_section_header(section))

            for component in section.components:
                flowables = self.render_component(component)

                if component.layout.keep_together:
                    story.append(KeepTogether(flowables))
                else:
                    story.extend(flowables)

        doc.build(story, onFirstPage=self.first_page, onLaterPages=self.later_pages)
```

---

# 22. Fallback textual para componentes

Crear una función:

```python
def extract_text_from_content(content):
    """
    Recibe dict/list/string y devuelve texto renderizable.
    Debe poder recorrer estructuras anidadas.
    """
```

Esto permite que cualquier componente no implementado igual se vea en el PDF.

---

# 23. Prioridad de desarrollo

Implementar en este orden:

1. CLI.
2. Validación de JSON.
3. Theme básico.
4. PDF base con portada, secciones, header/footer.
5. Párrafos y títulos.
6. Callouts.
7. Quotes.
8. Tables.
9. Cards y card_grid.
10. Checklist.
11. Process steps.
12. Metric strip.
13. Definition box.
14. Recap.
15. Mermaid fallback.
16. Mermaid render con `mmdc` si está disponible.
17. Tests con un `layout.json` real.

---

# 24. Importante

No construir un conversor genérico de DOCX a PDF.

Construir un renderizador de especificaciones editoriales.

La inteligencia editorial ya está en `layout.json`.

El PDF final debe ser el resultado visual de esa especificación.
