# GenPDF - Motor de Renderizado PDF Editorial

GenPDF es un motor de renderizado de alto rendimiento para generar documentos PDF de calidad editorial y corporativa a partir de documentos origen (**DOCX**, **PDF** o **Markdown**) coordinados mediante especificaciones de diseño en **Layout JSON** y plantillas de estilo reutilizables.

---

## 🎨 Sistema de Plantillas Estéticas (`templates/`)

La estética visual (paleta de colores, fuentes, orientación y densidad) se organiza en plantillas JSON dentro del directorio **`templates/`**:

- **[`templates/editorial_clean.json`](file:///y:/Desarrollo/GenPDF/templates/editorial_clean.json)**: Estilo editorial limpio en azul marino, pizarra y acento ámbar.
- **[`templates/executive_dark.json`](file:///y:/Desarrollo/GenPDF/templates/executive_dark.json)**: Estilo ejecutivo elegante en azul noche y slate profundo.
- **[`templates/modern_tech.json`](file:///y:/Desarrollo/GenPDF/templates/modern_tech.json)**: Estilo tecnológico moderno en tonos índigo, esmeralda y violeta.
- **[`templates/warm_academic.json`](file:///y:/Desarrollo/GenPDF/templates/warm_academic.json)**: Estilo académico cálido en tonos borgoña, ámbar y crema.

---

## 🏗️ Estructura del Proyecto

```text
GenPDF/
├── templates/           # Plantillas estéticas reutilizables (editorial_clean, executive_dark, etc.)
├── openspec/            # Especificaciones y configuración OpenSpec
├── docs/                # Documentación de arquitectura e instrucciones
│   ├── ARCHITECTURE.md  # Detalle de arquitectura del sistema
│   ├── INSTRUCCIONES_CODEX_RENDERER_PDF.md
│   └── PROMPTS.md
├── genpdf/              # Paquete Python principal
│   ├── cli.py           # CLI principal del paquete con soporte --template
│   └── renderer/        # Motor de renderizado (ReportLab + Pydantic)
├── tests/               # Suite de pruebas aisladas
│   ├── modelo.docx      # Documento base modelo para pruebas
│   ├── test1/
│   └── test2/
├── pyproject.toml       # Configuración de empaquetado Python
├── requirements.txt     # Dependencias de producción
└── requirements-dev.txt # Dependencias de desarrollo/testing
```

---

## 🚀 Uso del Sistema

### Selección de plantillas vía CLI

```bash
python -m genpdf.cli --source tests/modelo.docx --layout tests/test1/modelo.layout.json --markdown tests/test1/modelo.md --template modern_tech --output output/salida.pdf
```

### Selección de plantillas en `layout.json`

En el archivo `layout.json`, simplemente especifica la plantilla en `"style_name"`:

```json
"theme": {
  "style_name": "executive_dark"
}
```

---

## 🧪 Suite de Pruebas

Para ejecutar todas las pruebas y regenerar los PDFs resultantes:

```bash
py tests/test_runner.py
```
