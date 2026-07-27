# Especificación de Plantillas Estéticas (GenPDF)

## 📌 Gestión de Estilos mediante Plantillas Reutilizables

### 1. Ubicación y Estructura
Todas las plantillas de estética y estilo visual residen en la carpeta **`templates/`** en formato JSON:

```text
templates/
├── editorial_clean.json   # Estilo editorial clásico y limpio (Azul marino / Gris / Ámbar)
├── executive_dark.json    # Estilo ejecutivo elegante (Slate oscuro / Azul real)
├── modern_tech.json       # Estilo tecnológico moderno (Índigo / Esmeralda / Violeta)
└── warm_academic.json     # Estilo académico cálido (Guinda / Borgoña / Ámbar)
```

### 2. Formato de una Plantilla (`templates/<nombre>.json`)
```json
{
  "style_name": "nombre_plantilla",
  "description": "Descripción breve del estilo visual",
  "page_size": "A4",
  "orientation": "portrait",
  "density": "media",
  "palette": {
    "primary": "#...",
    "secondary": "#...",
    "accent": "#...",
    "background": "#...",
    "surface": "#...",
    "text": "#...",
    "muted_text": "#..."
  }
}
```

### 3. Selección y Aplicación de Plantillas
- **Vía `layout.json`**: Se especifica `"style_name": "executive_dark"` en el objeto `"theme"`.
- **Vía CLI**: Se puede forzar o sobrescribir mediante el flag `--template`:
  ```bash
  python -m genpdf.cli --source tests/modelo.docx --layout tests/test1/modelo.layout.json --markdown tests/test1/modelo.md --template modern_tech --output output/salida.pdf
  ```
