# Especificación de Contenido Editorial (GenPDF)

## 📌 Modelo Híbrido Editorial: Texto Íntegro + Agregados Sinópticos

### 1. Definición
GenPDF adopta un **enfoque híbrido**:
1. **Integridad Textual 100%**: Conserva la totalidad de los párrafos y explicaciones del documento fuente original sin omitir información ni reemplazar el texto narrativo por resúmenes.
2. **Agregados Sinópticos y Didácticos**: Intercala componentes visuales (resúmenes visuales, tiras métricas, cuadrículas de tarjetas, tablas comparativas, listas de verificación y callouts) para sintetizar y destacar visualmente los aspectos clave a la par del texto original.

### 2. Estructura de Enriquecimiento
- **Sección Narrativa**: Contiene todos los párrafos completos del texto original.
- **Bloques Sinópticos de Complemento**:
  - **`visual_summary`**: Síntesis del recorrido metodológico al inicio o cierre de sección.
  - **`callout_*`**: Cajas destacadas de ideas principales, advertencias y consejos prácticos insertadas junto al párrafo correspondiente.
  - **`card_grid`**: Agrupación visual de conceptos clave para lectura rápida.
  - **`comparison_table`**: Cuadros comparativos de escenarios y decisiones.
  - **`metric_strip`**: Cifras e indicadores extraídos para impacto visual.
  - **`checklist`**: Listas de verificación de acciones recomendadas.

---

## 📌 Regla Estricta: Exclusión de Análisis Internos y Metadatos de QA

### 1. Definición
El documento PDF final generado por GenPDF está destinado a la lectura pública/final. En consecuencia, **está estrictamente prohibido incluir en las secciones, párrafos o componentes visuales del PDF notas de análisis interno, comentarios de verificación de datos o dudas de QA**.
❌ Ejemplo prohibido: *"Dato a verificar: La cifra exacta de la venta..."*
