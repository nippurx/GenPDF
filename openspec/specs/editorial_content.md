# Especificación de Contenido Editorial (GenPDF)

## 📌 Regla Estricta 1: Prohibición Absoluta de Resumir el Texto Original

### 1. Definición
Está **estrictamente prohibido resumir, condensar o sintetizar** el contenido del documento fuente. 

### 2. Requisito de Integridad Textual
- Todo el texto final renderizado en el PDF debe **conservar íntegramente el texto original**.
- La función del maquetado y los componentes visuales (cajas destacadas, tablas, listas, tarjetas) es **enriquecer la jerarquía visual y la legibilidad**, NUNCA recortar, sustituir ni omitir párrafos o explicaciones del texto fuente.

---

## 📌 Regla Estricta 2: Exclusión de Análisis Internos y Metadatos de QA

### 1. Definición
El documento PDF final generado por GenPDF está destinado a la lectura pública/final. En consecuencia, **está estrictamente prohibido incluir en las secciones, párrafos o componentes visuales del PDF notas de análisis interno, comentarios de verificación de datos o dudas de QA**.

### 2. Ejemplos Prohibidos en el PDF Final
❌ **Ejemplo prohibido**:
> "Dato a verificar: La cifra exacta de la venta de los neumáticos necesita verificación: el texto menciona una referencia a 100 dólares y otra a 1.600 dólares."

❌ **Ejemplo prohibido**:
> "Nota para el editor: falta confirmar la fuente original de esta sección."

### 3. Tratamiento de Inconsistencias
Cualquier inconsistencia en el texto fuente debe registrarse en la sección de QA del `layout.json` (`qa.fidelity_notes` / `qa.possible_risks`) o en archivos de trabajo del editor, pero **JAMÁS renderizarse como un componente visual (`callout_warning`, `callout_note`, etc.) en el PDF final**.
