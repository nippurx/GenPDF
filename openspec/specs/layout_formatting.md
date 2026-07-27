# Especificación de Diagramación y Paginación (GenPDF)

## 📌 Regla Estricta: Prevención de Títulos Huérfanos al Final de Página

### 1. Definición
Un **título huérfano** ocurre cuando un título o encabezado (H1, H2, H3, título de componente o sección) queda al final de una página sin el contenido o párrafo que le sigue.

### 2. Comportamiento Requerido
1. **ReportLab Level**: Todas las clases de estilos de párrafo para títulos (`SectionTitle`, `SectionIntroTitle`, `ComponentTitle`, `CalloutTitle`, `CardTitle`) DEBEN incluir la propiedad `keepWithNext=True`.
2. **Layout Level**: Si un título se encuentra en el margen inferior de la página (menos de 2-3 líneas disponibles), el motor de renderizado debe trasladar el título completo al comienzo de la página siguiente.

### 3. Criterio de Aceptación
Ningún PDF generado por GenPDF debe contener un título como última línea de una página sin al menos las dos primeras líneas de su texto/contenido asociado en esa misma página.
