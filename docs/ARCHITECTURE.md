# Arquitectura del Sistema GenPDF

GenPDF transforma documentos no estructurados o semi-estructurados en publicaciones PDF con tipografía y diagramación editorial precisa.

---

## 🏛️ Flujo de Datos del Motor

```mermaid
flowchart TD
    A[Fuente: DOCX / PDF / MD] --> D[Markdown Reader]
    B[Layout JSON] --> C[Pydantic Models Validation]
    D --> E[PDFBuilder Engine]
    C --> E
    E --> F[ReportLab Flowables & Platypus]
    F --> G[PDF Editorial Final]
```

---

## 🧩 Componentes Principales

1. **`genpdf.cli`**:
   Punto de entrada de línea de comandos que valida argumentos, comprueba la existencia de archivos y coordina el pipeline de renderizado.

2. **`genpdf.renderer.models`**:
   Definición estricta de esquemas de datos utilizando Pydantic `BaseModel` (`Document`, `Theme`, `Section`, `Component`, `Asset`, `LayoutSpec`).

3. **`genpdf.renderer.theme`**:
   Sistema de temas y paletas cromáticas. Administra el registro de fuentes TrueType (`arial.ttf`, `calibri.ttf`, `Helvetica`) y la asignación de roles cromáticos (`primary`, `secondary`, `accent`, `surface`).

4. **`genpdf.renderer.pdf_builder`**:
   Construye la historia de Platypus de ReportLab mezclando encabezados, párrafos, tarjetas, tablas de comparación y diagramas Mermaid.

5. **`genpdf.renderer.components`**:
   Encapsula el comportamiento visual de cada tipo de componente (`title_page`, `section_intro`, `callout_*`, `card_grid`, `comparison_table`, `metric_strip`, `checklist`, `quote`).

---

## 🧪 Suite de Testing Aislada (`tests/`)

Las pruebas utilizan el documento de referencia **`cap2.docx`**. Cada variante probada reside en su propia carpeta en `tests/` con:
- `cap2.docx`, `cap2.layout.json`, `cap2.md`
- Subdirectorio `output/cap2.pdf`
- Documento `feedback.md` para anotación de observaciones.
