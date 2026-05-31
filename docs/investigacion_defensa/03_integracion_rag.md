# Integracion RAG: uso actual de `tema` y `resultado`

Fecha de auditoria: 2026-05-29.

Alcance leido:
- `backend/app/services/urcdp_rag_service.py`
- `backend/app/services/rag_orchestrator.py`
- `backend/app/core/legal_prompts.py`
- `backend/app/schemas/rag.py`
- `backend/app/api/rag.py`

Nota de estado del checkout: el codigo actual ya usa `tema_db` del clasificador y lo propaga como `tema` a `buscar_hibrido`. No usa `area` directamente como filtro de BD.

## 1. Referencias actuales a `tema` y `resultado`

### `backend/app/services/urcdp_rag_service.py`

- `backend/app/services/urcdp_rag_service.py:133` y `backend/app/services/urcdp_rag_service.py:134`
  Snippet: `SELECT ... tema, resultado, ...` en `_SQL_FTS`.
  Uso: ambos campos se recuperan desde `resoluciones_urcdp` para que viajen al resultado del retriever.

- `backend/app/services/urcdp_rag_service.py:143`
  Snippet: `AND (:tema IS NULL OR tema = :tema)`.
  Uso: filtro SQL exacto por `tema` en el branch FTS, antes de ordenar por `rank` y antes de `LIMIT`.

- `backend/app/services/urcdp_rag_service.py:158` y `backend/app/services/urcdp_rag_service.py:159`
  Snippet: `SELECT ... tema, resultado, ...` en `_SQL_VECTOR`.
  Uso: ambos campos se recuperan tambien para resultados por embedding.

- `backend/app/services/urcdp_rag_service.py:165`
  Snippet: `AND (:tema IS NULL OR tema = :tema)`.
  Uso: filtro SQL exacto por `tema` en el branch vectorial, antes de ordenar por distancia de embedding y antes de `LIMIT`.

- `backend/app/services/urcdp_rag_service.py:178`
  Snippet: `def _ejecutar_fts(db: Session, query: str, tema: Optional[str] = None)`.
  Uso: entrada interna del filtro tematico para FTS.

- `backend/app/services/urcdp_rag_service.py:181`
  Snippet: `{"q": query, "lim": FTS_LIMIT, "tema": tema}`.
  Uso: bind parameter que alimenta el predicado SQL de FTS.

- `backend/app/services/urcdp_rag_service.py:192`
  Snippet: `def _ejecutar_vector(db: Session, embedding: List[float], tema: Optional[str] = None)`.
  Uso: entrada interna del filtro tematico para busqueda vectorial.

- `backend/app/services/urcdp_rag_service.py:197`
  Snippet: `{"q_vec": _vector_literal(embedding), "lim": VECTOR_LIMIT, "tema": tema}`.
  Uso: bind parameter que alimenta el predicado SQL vectorial.

- `backend/app/services/urcdp_rag_service.py:264`
  Snippet: `async def buscar_hibrido(..., tema: Optional[str] = None)`.
  Uso: API publica del retriever para recibir el filtro tematico.

- `backend/app/services/urcdp_rag_service.py:277`
  Snippet: `tema: filtro opcional por tema exacto de resolución`.
  Uso: contrato documentado de `buscar_hibrido`.

- `backend/app/services/urcdp_rag_service.py:281`
  Snippet: `id, numero, anio, tema, resultado, fecha_emision`.
  Uso: contrato documentado de las claves devueltas.

- `backend/app/services/urcdp_rag_service.py:291`
  Snippet: `_ejecutar_fts, db, q_limpio, tema`.
  Uso: `buscar_hibrido` propaga `tema` al branch FTS.

- `backend/app/services/urcdp_rag_service.py:310`
  Snippet: `_ejecutar_vector, db, embedding, tema`.
  Uso: `buscar_hibrido` propaga `tema` al branch vectorial.

- `backend/app/services/urcdp_rag_service.py:337` y `backend/app/services/urcdp_rag_service.py:338`
  Snippet: `Tema: {tema}` / `Resultado: {resultado}`.
  Uso: formato documentado del contexto enviado al LLM.

- `backend/app/services/urcdp_rag_service.py:356` y `backend/app/services/urcdp_rag_service.py:357`
  Snippet: `tema = doc.get("tema") or "—"` / `resultado = doc.get("resultado") or "—"`.
  Uso: lectura tolerante desde cada documento recuperado al preparar contexto.

- `backend/app/services/urcdp_rag_service.py:365` y `backend/app/services/urcdp_rag_service.py:366`
  Snippet: `f"Tema: {tema}\n"` / `f"Resultado: {resultado}\n"`.
  Uso: inyeccion textual de ambos campos en el contexto.

### `backend/app/services/rag_orchestrator.py`

- `backend/app/services/rag_orchestrator.py:123`
  Snippet: `# Mapeo de keywords a temas de la BD resoluciones_urcdp.`
  Uso: fallback local para derivar un `tema` de BD si el clasificador no devuelve `tema_db`.

- `backend/app/services/rag_orchestrator.py:125-140`
  Snippet: `_TEMA_KEYWORDS = [("cobranza", ...), ...]`.
  Uso: catalogo local de temas posibles para deteccion por keywords.

- `backend/app/services/rag_orchestrator.py:143-151`
  Snippet: `_detectar_tema_keywords(...)` itera `for tema, keywords` y retorna `tema`.
  Uso: produce el valor que despues se pasa como `tema` a `buscar_hibrido`.

- `backend/app/services/rag_orchestrator.py:365`
  Snippet: `("tipo"|"area"|"tema_db")`.
  Uso: el recuperador de JSON del clasificador reconoce `tema_db`; no toca `resultado`.

- `backend/app/services/rag_orchestrator.py:370-371`
  Snippet: `tema_db=%s`, `parsed.get("tema_db")`.
  Uso: logging de recuperacion del clasificador.

- `backend/app/services/rag_orchestrator.py:397-400`
  Snippet: `area=%s`, `resultado.get("area")`.
  Uso: logging del campo `area` del clasificador. Este `resultado` es una variable local de clasificacion, no la columna `resoluciones_urcdp.resultado`.

- `backend/app/services/rag_orchestrator.py:505-530`
  Snippet: `_to_documento(...)` y `tema=doc.get("tema")`, `resultado=doc.get("resultado")`.
  Uso: convierte el dict del retriever al schema `DocumentoRecuperado` que vuelve al frontend.

- `backend/app/services/rag_orchestrator.py:508`
  Snippet: `tema/resultado pueden venir como None`.
  Uso: contrato defensivo de `_to_documento`.

- `backend/app/services/rag_orchestrator.py:590-603`
  Snippet: `tema_filtro = classification.get("tema_db")`, fallback a `_detectar_tema_keywords`, normalizacion de `general`/`otro`.
  Uso: construye el filtro tematico efectivo.

- `backend/app/services/rag_orchestrator.py:608`
  Snippet: `logger.info("RAG tema_filtro: %s", tema_filtro)`.
  Uso: observabilidad del filtro tematico aplicado.

- `backend/app/services/rag_orchestrator.py:619`
  Snippet: `buscar_hibrido(query=consulta, db=db, top_k=12, tema=tema_filtro)`.
  Uso: branch fallback, una sola busqueda con filtro tematico.

- `backend/app/services/rag_orchestrator.py:626`
  Snippet: `buscar_hibrido(query=sub_query, db=db, top_k=8, tema=tema_filtro)`.
  Uso: branch multi-query, cada subconsulta usa el mismo filtro tematico.

### `backend/app/core/legal_prompts.py`

- `backend/app/core/legal_prompts.py:62-66`
  Snippet: pregunta interna del prompt URCDP: `¿qué resolvió la URCDP? ¿qué sanción aplicó...?`
  Uso: orienta al LLM a interpretar el resultado juridico de cada resolucion.

- `backend/app/core/legal_prompts.py:97-98`
  Snippet: `conducta similar ... tendría el mismo resultado`.
  Uso: mencion semantica de resultado, no referencia tecnica a la columna.

- `backend/app/core/legal_prompts.py:126-129`
  Snippet: `número, año, tema, resultado (sanción/observación/archivo)`.
  Uso: exige que la respuesta final use los metadatos `tema` y `resultado` presentes en el contexto.

- `backend/app/core/legal_prompts.py:313-314`
  Snippet: `"area": ...`, `"tema_db": ...`.
  Uso: define la salida esperada del clasificador. `tema_db` es la categoria que se usa para filtrar `resoluciones_urcdp.tema`.

- `backend/app/core/legal_prompts.py:332`
  Snippet: `"area": elegí UNA`.
  Uso: clasificacion juridica amplia; hoy no es el filtro SQL.

- `backend/app/core/legal_prompts.py:343-351`
  Snippet: `"tema_db": categoría temática EXACTA de la base de datos... Este campo se usa para filtrar las resoluciones por tema`.
  Uso: contrato explicito entre clasificador y orchestrator/retriever.

- `backend/app/core/legal_prompts.py:363`, `backend/app/core/legal_prompts.py:367`, `backend/app/core/legal_prompts.py:371`, `backend/app/core/legal_prompts.py:375`
  Snippet: ejemplos JSON con `"tema_db": null` o `"tema_db":"laboral"`.
  Uso: ejemplos para entrenar al clasificador a emitir el filtro.

### `backend/app/schemas/rag.py`

- `backend/app/schemas/rag.py:58`
  Snippet: `tema: Optional[str] = None`.
  Uso: el campo `tema` forma parte del contrato de respuesta `DocumentoRecuperado`.

- `backend/app/schemas/rag.py:59`
  Snippet: `resultado: Optional[str] = None`.
  Uso: el campo `resultado` forma parte del contrato de respuesta `DocumentoRecuperado`.

### `backend/app/api/rag.py`

- No hay referencia directa a `tema` ni `resultado`.
- `backend/app/api/rag.py:45-50`
  Snippet: `ejecutar_rag(consulta=payload.consulta, db=db, tipo=payload.tipo, modelo=payload.modelo)`.
  Uso relevante para extension: el router no propaga ningun modo/filtro adicional hoy.

## 2. Flujo actual trazable

```text
POST /api/rag/consultar
  backend/app/api/rag.py:32-50
  payload: consulta, tipo, conversation_id, modelo
        |
        v
ejecutar_rag(...)
  backend/app/services/rag_orchestrator.py:537-710
        |
        v
clasificar_consulta(consulta)
  backend/app/services/rag_orchestrator.py:301-403
  prompt exige area, tema_db, corpus, queries
  backend/app/core/legal_prompts.py:306-381
        |
        v
tema_filtro
  backend/app/services/rag_orchestrator.py:588-608
  1) toma classification["tema_db"]
  2) si falta, usa _detectar_tema_keywords(consulta)
  3) normaliza None/"general"/"otro"
        |
        v
buscar_hibrido(..., tema=tema_filtro)
  fallback: backend/app/services/rag_orchestrator.py:617-620
  multi-query: backend/app/services/rag_orchestrator.py:623-627
        |
        v
FTS + vector con filtro SQL por tema
  FTS:    backend/app/services/urcdp_rag_service.py:127-148, 178-181
  Vector: backend/app/services/urcdp_rag_service.py:152-169, 192-198
        |
        v
fusion RRF dentro del retriever
  backend/app/services/urcdp_rag_service.py:209-261
        |
        v
merge final si hubo sub-queries
  backend/app/services/rag_orchestrator.py:635-647
  dedup por id, conserva mayor score_rrf, ordena desc, corta a 15
        |
        v
preparar_contexto(documentos_raw)
  backend/app/services/urcdp_rag_service.py:331-377
  incluye "Tema:" y "Resultado:" por documento
        |
        v
generar_respuesta(...)
  backend/app/services/rag_orchestrator.py:681-687
  prompt URCDP usa el contexto con metadatos
        |
        v
_to_documento(...)
  backend/app/services/rag_orchestrator.py:505-534
  devuelve tema/resultado al frontend via RespuestaRAG
```

Punto exacto recomendado para filtrar por una columna hipotetica `favorable_defensa`: dentro de `_SQL_FTS` y `_SQL_VECTOR`, en el `WHERE`, al mismo nivel que `deleted_at IS NULL` y `(:tema IS NULL OR tema = :tema)`, antes de `ORDER BY` y `LIMIT`.

Ejemplo conceptual a crear:

```sql
AND (:modo <> 'defensa' OR favorable_defensa IS TRUE)
```

Ese punto filtra ambos branches antes de construir rankings parciales y antes de fusionar por RRF.

## 3. Puntos de extension para `modo: 'neutro'|'defensa'`

A crear/modificar en una implementacion futura:

- `backend/app/schemas/rag.py`
  Agregar `modo: Literal["neutro", "defensa"] = "neutro"` o `str` validado en `ConsultaRAG`.
  Motivo: el endpoint necesita recibir la intencion del usuario sin romper clientes actuales. Default `neutro` mantiene compatibilidad.

- `backend/app/api/rag.py`
  Propagar `payload.modo` en `ejecutar_rag(...)`.
  Hoy el router solo pasa `consulta`, `db`, `tipo` y `modelo` en `backend/app/api/rag.py:45-50`.

- `backend/app/services/rag_orchestrator.py`
  Extender `ejecutar_rag(..., modo: str = "neutro")` y pasar `modo=modo` a cada llamada de `buscar_hibrido` en `backend/app/services/rag_orchestrator.py:619` y `backend/app/services/rag_orchestrator.py:626`.
  La fusion multi-query del orchestrator no necesita conocer la columna; solo debe conservar el modo al llamar al retriever.

- `backend/app/services/urcdp_rag_service.py`
  Extender `buscar_hibrido(..., tema: Optional[str] = None, modo: str = "neutro")`.
  Extender `_ejecutar_fts` y `_ejecutar_vector` con `modo`.
  Agregar bind parameter a ambas queries SQL.

- `backend/app/core/legal_prompts.py`
  No es obligatorio para el filtro. Solo conviene tocar prompts si `modo='defensa'` tambien debe cambiar el estilo de la respuesta o pedir explicitamente argumentos defensivos. El filtro de retrieval puede funcionar sin prompt nuevo.

- Respuesta/documentos
  No hace falta exponer `favorable_defensa` al frontend si solo se usa como filtro interno. Si se quiere mostrar trazabilidad ("precedente favorable a defensa"), entonces habria que agregarlo a `DocumentoRecuperado`, `_to_documento`, SELECTs y componentes frontend.

## 4. Riesgos y compatibilidad

### Tests que podrian romperse

- `backend/tests/test_urcdp_rag_service.py`
  Riesgo alto si se cambia la firma de `_ejecutar_fts` o `_ejecutar_vector` sin defaults, porque los tests parchean esas funciones.
  Casos sensibles:
  - `test_buscar_hibrido_fusiona_fts_y_embeddings_con_rrf` valida scores RRF exactos.
  - `test_buscar_hibrido_sin_ollama_degrada_a_solo_fts` valida que vector no se llama si no hay embedding.
  - `test_preparar_contexto_respeta_formato_estructurado` espera `Tema:` y `Resultado:` en contexto.

- `backend/tests/test_rag_orchestrator.py`
  Riesgo medio si `ejecutar_rag` exige un nuevo parametro obligatorio o si `buscar_hibrido` pasa kwargs que los mocks no aceptan.
  Los tests actuales usan `AsyncMock`, por lo que toleran kwargs nuevos, pero una funcion fake con firma estricta podria fallar.

- Tests de API/OpenAPI
  Si `ConsultaRAG.modo` se agrega con default, deberia ser compatible. Si se vuelve requerido, rompe clientes y tests que construyan payloads sin `modo`.

### Caches e invalidacion

- No hay cache de retrieval visible en los archivos auditados.
- No hay que regenerar embeddings si `favorable_defensa` es metadato nuevo y no cambia `texto_completo`.
- Si la columna se carga por proceso offline, el riesgo esta en migracion/backfill, no en cache. Hace falta asegurar que todos los registros relevantes tengan valor consistente antes de activar un hard filter.
- Si existen facets/listados URCDP fuera del RAG, no se ven en estos archivos; no deberian invalidarse por el RAG salvo que se exponga la nueva columna en endpoints de listado.

### Frontend/schema

- El hook RAG guarda `data.documentos` sin validar campos extra (`frontend/src/hooks/useRAG.js:100-107`), por lo que agregar un campo opcional no deberia romper.
- La documentacion cliente espera documentos con `id, numero, anio, tema, resultado, score_rrf, extracto` (`frontend/src/services/api/rag.js:11-12`). No conviene renombrar ni quitar `tema`/`resultado`.
- `ResultadoRAG` y `DocumentoCard` usan `tema`, `resultado`, `score_rrf` y `texto_completo` para mostrar citas/documentos. Cambiar esos nombres o tipos rompe UI.
- Agregar `modo` al request es compatible si el frontend no lo manda y el backend default es `neutro`. Para que el usuario lo controle, habria que agregar UI despues.

## 5. Recomendacion tecnica

La forma mas limpia de inyectar el filtro de favorabilidad es en la query SQL del retriever, en ambos branches (`_SQL_FTS` y `_SQL_VECTOR`), usando un parametro derivado de `modo`.

Fundamento:

- Consistencia: FTS y vectorial verian el mismo universo documental. Si se filtra despues de RRF, el top_k puede quedar vacio o sesgado por documentos que ya ocuparon cupos en los rankings parciales.
- Ranking correcto: el filtro antes de `ORDER BY` y `LIMIT` permite que PostgreSQL busque los mejores documentos dentro del subconjunto favorable. Un filtro post-RRF descarta tarde y puede perder documentos favorables que quedaron fuera de los primeros 20 de cada branch.
- Menor complejidad: `tema` ya esta implementado exactamente asi (`AND (:tema IS NULL OR tema = :tema)`). La favorabilidad puede seguir el mismo patron.
- Menor impacto en tests: un hard filter SQL no cambia la formula RRF; solo cambia el conjunto de entrada cuando `modo='defensa'`. Con default `neutro`, los tests existentes deberian mantener comportamiento.
- Mejor grounding: si la intencion es defensa, conviene que el contexto que ve el LLM ya venga filtrado. Un boost o re-ranking puede dejar precedentes no favorables dentro del contexto y empujar al modelo a analizarlos igual.

No recomiendo como primera opcion:

- Re-ranking post-RRF: es facil de implementar, pero filtra demasiado tarde y degrada recall efectivo porque el `LIMIT` ya ocurrio dentro de cada branch.
- Boost en `score_rrf`: sirve si se quiere mezclar precedentes favorables y no favorables, pero introduce una constante de scoring arbitraria, cambia tests de orden/scores y no garantiza que el contexto sea defensivo.

Opcion robusta para produccion:

1. `modo='neutro'`: sin filtro, comportamiento actual.
2. `modo='defensa'`: aplicar `AND favorable_defensa IS TRUE` en FTS y vector.
3. Si `modo='defensa'` devuelve cero documentos, decidir explicitamente si:
   - se responde sin documentos, o
   - se reintenta en `neutro` y se informa en logs que se relajo el filtro.

La opcion 3 es una decision de producto. Tecnica y juridicamente, yo evitaria relajar en silencio: si se reintenta, el prompt o la respuesta deberian dejar claro que no se encontraron precedentes marcados como favorables a defensa y que se usaron precedentes neutrales/contrarios por analogia.
