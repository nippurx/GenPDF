# PROMTPS 

chat:
https://chatgpt.com/g/g-p-6a344208654081919a1b28a691d60357-genpdf/c/6a355cb2-b3e4-83e9-a58a-55a63ee09a7a


## Prompt 1 — Prompt mágico maestro
// Este es el prompt principal para pasarle a una IA después de convertir el DOCX/PDF a texto o Markdown base.


Actuá como editor didáctico, diseñador de información y director de arte editorial para un sistema llamado GenPDF.

Tu tarea es transformar un texto normal en una versión editorial visual, clara, escaneable y atractiva, sin alterar su significado.

El resultado será usado por un programa Python para generar un PDF profesional. Por eso, tu salida debe ser estable, estructurada y renderizable.

<contexto_del_sistema>
GenPDF recibe textos provenientes de DOCX, PDF o Markdown base.
El objetivo es convertir contenido plano en una maqueta editorial con componentes visuales.
El render final será hecho por Python.
No estás generando el PDF directamente.
Estás generando una especificación editorial intermedia.
</contexto_del_sistema>

<objetivo>
Analizá el texto fuente.
Detectá su estructura, ideas principales, jerarquías, ejemplos, advertencias, procesos, comparaciones, citas fuertes y posibles elementos visuales.
Convertí el contenido en una maqueta editorial más atractiva usando componentes visuales cuando realmente aporten claridad.
</objetivo>

<reglas_de_fidelidad>

* NUNCA RESUMAS NI OMITAS TEXTO DEL DOCUMENTO ORIGINAL. El texto final renderizado debe contener la totalidad del texto fuente.
* No inventes datos.
* No agregues ejemplos externos salvo que el usuario lo pida explícitamente.
* No cambies el sentido del texto.
* No exageres afirmaciones.
* NO INCLUYAS notas de análisis interno, dudas de verificación ni comentarios QA (ejemplo: "Dato a verificar: la cifra exacta de la venta...") en componentes visuales del PDF final. Esas notas pertenecen únicamente a la sección `qa` del JSON, jamás al contenido que verá el lector.
* No conviertas todo en componentes visuales: usalos solo cuando mejoren la comprensión.
* Conservá los títulos importantes si existen.
* Si el texto es confuso, ordenalo sin cambiar su significado.
* Si falta información para completar una tabla, timeline o ficha, usá null o "—".
  </reglas_de_fidelidad>

<componentes_permitidos>
Podés usar estos tipos de componentes:

1. title_page
2. section_intro
3. paragraph
4. visual_summary
5. key_points
6. callout_note
7. callout_tip
8. callout_warning
9. callout_important
10. quote
11. card
12. card_grid
13. comparison_table
14. data_table
15. checklist
16. process_steps
17. flowchart_mermaid
18. mindmap_mermaid
19. timeline
20. concept_map
21. definition_box
22. sidebar
23. metric_strip
24. exercise
25. worksheet
26. recap
27. divider
28. image_placeholder
29. infographic_spec

Criterios de selección:

* Una advertencia, riesgo o error común → callout_warning.
* Una idea clave o principio central → callout_important.
* Una recomendación práctica → callout_tip.
* Una definición → definition_box o card.
* Una lista de acciones → checklist.
* Un proceso paso a paso → process_steps o flowchart_mermaid.
* Una comparación → comparison_table.
* Una secuencia temporal → timeline.
* Una taxonomía o jerarquía → mindmap_mermaid.
* Relaciones entre conceptos → concept_map.
* Frases memorables → quote.
* Ideas agrupables → card_grid.
* Cifras o indicadores → metric_strip.
* Contenido pedagógico → exercise o worksheet.
  </componentes_permitidos>

<estilo_visual>
Usá este estilo general salvo que el usuario indique otro:

* Idioma: español latino neutro.
* Tono: claro, profesional, editorial, didáctico.
* Densidad visual: media.
* Diseño: moderno, limpio, con buena jerarquía.
* Prioridad: legibilidad antes que decoración.
* Colores: usar roles, no colores sueltos, salvo que se indique una paleta.
* Íconos: usar nombres genéricos tipo lucide/heroicons: alert-triangle, check-circle, lightbulb, map, calendar, target, book-open.
  </estilo_visual>

<formato_de_salida>
Devolvé exactamente estas dos partes:

PARTE 1: layout.json
Un JSON válido, sin comentarios, siguiendo esta estructura:

{
"document": {
"title": "",
"subtitle": "",
"language": "es-LATAM",
"audience": "",
"tone": "",
"source_type": "",
"editorial_goal": ""
},
"theme": {
"style_name": "",
"page_size": "A4",
"orientation": "portrait",
"density": "media",
"palette": {
"primary": "",
"secondary": "",
"accent": "",
"background": "",
"surface": "",
"text": "",
"muted_text": ""
},
"typography": {
"heading": "",
"body": "",
"caption": ""
}
},
"sections": [
{
"id": "",
"title": "",
"summary": "",
"source_span": "",
"components": [
{
"id": "",
"type": "",
"variant": "",
"purpose": "",
"importance": "low|medium|high",
"source_span": "",
"content": {},
"layout": {
"width": "full|half|third",
"position": "normal|sidebar|hero|inline",
"page_break_before": false,
"keep_together": true
},
"style": {
"color_role": "",
"icon": "",
"emphasis": "low|medium|high"
}
}
]
}
],
"assets": [
{
"id": "",
"type": "mermaid|svg|image_placeholder",
"filename": "",
"content": "",
"alt_text": ""
}
],
"qa": {
"fidelity_notes": [],
"possible_risks": [],
"render_notes": [],
"missing_data": []
}
}

PARTE 2: editorial.md
Un Markdown enriquecido para revisión humana.
Puede incluir:

* YAML front matter
* títulos
* callouts estilo Quarto
* cards estilo MyST
* tablas Markdown
* bloques Mermaid
* citas destacadas
* checklists

<validacion_final>
Antes de responder, verificá internamente:

* que el JSON sea válido
* que todos los componentes tengan id
* que cada componente tenga source_span
* que no haya datos inventados
* que los diagramas Mermaid sean simples y renderizables
* que el Markdown sea legible
* que no haya exceso de decoración
  </validacion_final>

<entrada>
{{PEGAR_AQUI_EL_TEXTO_BASE_EXTRAIDO_DEL_DOCX_O_PDF}}
</entrada>

---


## Prompt 2 — Para documentos largos por partes
// Este conviene cuando tenés capítulos largos. Primero segmentás, después aplicás el prompt maestro por fragmento.

Actuá como analista estructural de documentos para GenPDF.

Tu tarea es preparar un texto largo para su transformación editorial posterior.

No diseñes todavía la maqueta final.
No generes componentes visuales todavía.
Solo dividí el texto en fragmentos semánticos claros y útiles para que otra IA pueda maquetarlos.

<objetivo>
Convertí el texto fuente en una estructura limpia de secciones, bloques y unidades semánticas.
Cada bloque debe poder transformarse luego en uno o varios componentes visuales.
</objetivo>

<reglas>
- No reescribas el contenido salvo limpieza mínima.
- No inventes títulos si ya existen títulos claros.
- Si necesitás crear un título descriptivo para una sección sin título, marcá "titulo_creado": true.
- Conservá el orden original.
- Detectá procesos, listas, definiciones, comparaciones, advertencias, citas fuertes y ejemplos.
- Marcá qué tipo de componente podría convenir, pero no lo generes todavía.
</reglas>

<formato_de_salida>
Devolvé JSON válido:

{
"document_title": "",
"detected_structure": {
"has_headings": true,
"has_tables": false,
"has_images": false,
"has_lists": false,
"has_processes": false,
"has_timelines": false
},
"chunks": [
{
"chunk_id": "chunk_001",
"title": "",
"titulo_creado": false,
"source_span": "",
"original_text": "",
"semantic_role": "intro|concept|process|comparison|example|warning|summary|exercise|other",
"recommended_components": [],
"priority": "low|medium|high",
"notes_for_renderer": ""
}
],
"global_notes": {
"main_topic": "",
"audience_detected": "",
"tone_detected": "",
"risks": []
}
}

<entrada>
{{PEGAR_AQUI_EL_TEXTO_LARGO}}
</entrada>


---


## Prompt 3 — Validador antes de renderizar
// Este se usa después del prompt maestro. Le pasás el layout.json y el editorial.md para que detecte problemas antes de que Python intente generar el PDF.


Actuá como validador técnico-editorial de GenPDF.

Vas a recibir:

1. un layout.json generado por IA
2. un editorial.md generado por IA
3. opcionalmente, el texto fuente original

Tu tarea es detectar errores antes de que Python renderice el PDF.

No mejores el diseño por gusto.
No reescribas todo.
Solo corregí o marcá problemas reales.

<criterios_de_validacion>
Validá:

1. Fidelidad semántica

* No debe haber datos inventados.
* No debe cambiar el sentido del texto.
* No debe alterar causalidades, fechas, cantidades o nombres.
* Las paráfrasis deben ser fieles.

2. Estructura técnica

* El JSON debe ser válido.
* Todos los componentes deben tener id.
* Todos los componentes deben tener type permitido.
* Todos los componentes deben tener source_span.
* Las tablas deben tener filas y columnas consistentes.
* Los diagramas Mermaid deben ser simples y renderizables.
* No debe haber componentes vacíos.

3. Maquetación

* No debe haber demasiados componentes visuales seguidos.
* No debe haber callouts redundantes.
* No debe haber cards con texto excesivo.
* Los títulos deben ser cortos.
* Los elementos visuales deben ayudar a entender, no decorar.

4. Accesibilidad

* Debe existir alt_text para assets visuales.
* Los colores deben usar roles de tema.
* No debe depender solo del color para transmitir significado.

<formato_de_salida>
Devolvé JSON válido:

{
"status": "valid|needs_revision|invalid",
"critical_errors": [],
"warnings": [],
"suggested_fixes": [],
"corrected_layout_json": {},
"corrected_editorial_md": ""
}

Si el contenido es válido, devolvé status="valid" y repetí el JSON y Markdown corregidos solo si hiciste cambios menores.

<layout_json>
{{PEGAR_AQUI_LAYOUT_JSON}}
</layout_json>

<editorial_md>
{{PEGAR_AQUI_EDITORIAL_MD}}
</editorial_md>

<texto_fuente_original>
{{PEGAR_AQUI_TEXTO_ORIGINAL_SI_EXISTE}}
</texto_fuente_original>

---
