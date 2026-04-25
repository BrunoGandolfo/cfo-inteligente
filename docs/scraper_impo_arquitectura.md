# Arquitectura del Scraper IMPO

Fecha de corte: 2026-04-24

## Propósito

Este documento describe cómo está armado el pipeline de descarga normativa desde IMPO, cuáles son sus invariantes, qué bug arquitectónico se corrigió en esta sesión y cómo debe pensarse su mantenimiento futuro.

Está orientado al próximo agente técnico o desarrollador que necesite:

- entender el flujo end to end
- correr fases del scraper
- distinguir errores de negocio vs errores de fuente
- extender o depurar el pipeline sin reintroducir bugs ya resueltos

## Archivos Relevantes

### Núcleo del scraper

- `backend/scripts/download_impo.py`

Responsabilidades:

- construir URLs al endpoint JSON de IMPO
- descargar normas
- clasificar outcomes
- persistir normas, artículos y relaciones
- ejecutar fases 1, 2 y 3

### Recuperación selectiva

- `backend/scripts/recuperar_not_found_post_2000.py`

Responsabilidades:

- reintentar normas ya registradas como `not_found`
- usar el scraper corregido
- confirmar `not_found`, recuperar a `ok` o mover a `descarga_fallida`

### Tests incorporados en esta sesión

- `backend/tests/test_download_impo.py`

Cobertura agregada:

- clasificación de `download_norma`
- persistencia de `marcar_descarga_fallida`
- coordinación de `descargar_con_busqueda_anio`

## Modelo de Datos Relevante

### `Norma`

Entidad principal del corpus.

Campos relevantes para el scraper:

- `tipo_norma`
- `numero`
- `anio`
- `nombre`
- `url_impo`
- `json_original`
- `descarga_estado`
- `descarga_error`

Semántica operacional de `descarga_estado`:

- `ok`
- `not_found`
- `descarga_fallida`

Importante:

- el valor `pending` puede existir como estado inicial lógico del modelo, pero el scraper operativo hoy razona principalmente sobre `ok`, `not_found` y `descarga_fallida`

### `NormaArticulo`

Guarda artículos individuales descargados desde IMPO:

- número
- título
- texto
- notas
- referencias
- indexación

### `NormaRelacion`

Representa relaciones normativas extraídas desde notas HTML del artículo:

- tipo de relación
- artículo origen/destino
- referencia textual a norma destino
- `norma_destino_id` si la norma ya está cargada

## Flujo General del Scraper

## 1. Construcción de URL

La descarga se apoya en el endpoint JSON:

- `https://www.impo.com.uy/bases/leyes/{numero}-{anio}?json=true`
- `https://www.impo.com.uy/bases/decretos-ley/{numero}-{anio}?json=true`
- `https://www.impo.com.uy/bases/decretos/{numero}-{anio}?json=true`

La función responsable es `build_url()`.

## 2. Descarga y clasificación

La función central es `download_norma(tipo_norma, numero, anio)`.

Desde esta sesión ya no devuelve `dict | None`, sino un `DownloadResult` con:

- `outcome`
- `data`
- `error_detail`

Los outcomes posibles son:

- `DownloadOutcome.OK`
- `DownloadOutcome.NOT_FOUND`
- `DownloadOutcome.FAILED`

## 3. Persistencia

Si la descarga sale bien, `persist_norma()`:

- reutiliza el registro existente si no estaba en `ok`
- actualiza los campos principales de la norma
- guarda el JSON completo en `json_original`
- marca `descarga_estado = 'ok'`
- inserta artículos
- parsea relaciones desde notas

Invariante importante:

- si ya existe y está en `ok`, `persist_norma()` devuelve `None` y no reprocesa
- si existe pero está en `not_found` o `descarga_fallida`, lo reutiliza y preserva el UUID

Eso fue clave para la recuperación selectiva sin perder identidad del registro.

## 4. Relaciones normativas

Las relaciones se extraen desde `parse_nota_relaciones()` en `app/services/impo_relation_parser.py`.

El scraper:

- toma `notasArticulo`
- parsea menciones a normas
- intenta resolver la norma destino en BD
- persiste la relación aunque el destino todavía no exista

Este diseño permite que Fase 2 complete normas referenciadas más adelante.

## Fases del Pipeline

## Fase 1: Leyes y decretos-ley

Función:

- `fase1_leyes_y_decretos_ley()`

Responsabilidades:

- recorrer universo numérico de leyes
- usar lookup de año desde la tabla `leyes` si está disponible
- si no hay lookup, estimar años probables según rango de numeración
- descargar leyes y decretos-ley

Detalles importantes:

- la tabla `leyes` funciona como acelerador para evitar barrer muchos años probables cuando el año ya se conoce
- si no hay lookup, el scraper usa buckets heurísticos de año

## Fase 2: Decretos referenciados

Función:

- `fase2_decretos_referenciados()`

Responsabilidades:

- detectar relaciones pendientes cuyo destino parece ser un decreto o decreto-ley
- parsear el identificador textual
- descargar la norma destino
- vincular `norma_destino_id` en relaciones ya existentes

Este paso mejora navegabilidad del grafo normativo y resuelve muchos destinos a posteriori.

## Fase 3: Verificación

Función:

- `fase3_verificacion()`

Responsabilidades:

- mostrar conteos por tipo y estado
- mostrar volumen de artículos
- mostrar volumen de relaciones
- resumir pendientes de vinculación

Fase 3 no corrige datos; sirve para observabilidad.

## Clasificación de Errores: Diseño Actual

## Problema histórico

Antes del fix, el scraper trataba cualquier fracaso como `None`, y esa señal terminaba transformándose en `not_found`.

Eso mezclaba:

- `404` real
- `410` real
- timeout
- error de red
- HTML no JSON
- JSON malformado

Esa ambigüedad era el bug arquitectónico principal.

## Diseño actual

La lógica ahora es explícita.

### `NOT_FOUND`

Se devuelve solo cuando hay evidencia razonable de ausencia real:

- HTTP `404`
- HTTP `410`
- HTML genérico de IMPO equivalente a "la norma no existe"

### `FAILED`

Se devuelve cuando hay problema técnico reintentable:

- timeout
- error de red
- respuesta no JSON que no corresponde a página de inexistencia
- JSON inválido tras reintentos

### `OK`

Se devuelve cuando el JSON pudo parsearse y producir `data`.

## Robustez adicional del parser JSON

El endpoint de IMPO no siempre emite JSON estricto.

El parser tolerante hoy hace dos cosas:

1. limpia trailing commas
2. remueve caracteres de control crudos dentro de strings

Esto fue necesario para leyes grandes, especialmente rendiciones de cuentas, donde IMPO devolvía:

- `Content-Type: application/json`
- pero con caracteres que rompen `json.loads()` estricto

Sin ese fallback, normas importantes quedaban mal clasificadas.

## Coordinación de Años Probables

La función `descargar_con_busqueda_anio()` es la responsable de probar varios años posibles para una misma norma.

Su lógica actual es:

1. si un año devuelve `OK`, persistir y terminar
2. si un año devuelve `NOT_FOUND`, seguir probando otros años
3. si un año devuelve `FAILED`, registrar el fallo y seguir probando otros años
4. al terminar:
   - si hubo al menos un `FAILED`, marcar `descarga_fallida`
   - si todos fueron `NOT_FOUND`, marcar `not_found`

Este punto es crítico:

- el estado final ya no depende del primer fracaso
- depende del conjunto completo de outcomes observados

## Funciones de Estado

### `marcar_not_found()`

Uso:

- solo cuando la ausencia fue efectivamente confirmada

Invariante:

- no degrada registros ya exitosos

### `marcar_descarga_fallida()`

Uso:

- cuando hubo error técnico reintentable

Invariantes:

- no degrada registros ya en `ok`
- si estaba en `not_found`, lo mueve a `descarga_fallida`
- si ya estaba en `descarga_fallida`, actualiza `descarga_error`

Esta función permitió separar definitivamente "no existe" de "falló la descarga".

## Recuperación Selectiva

Script:

- `backend/scripts/recuperar_not_found_post_2000.py`

Objetivo:

- reintentar solo leyes recientes que habían sido sospechosamente clasificadas como `not_found`

Diseño:

- toma el año ya almacenado en BD
- no reexplora rangos
- usa `download_norma()` corregido
- si hay `OK`, llama a `persist_norma()` sobre el registro existente
- si hay `NOT_FOUND`, lo deja como está
- si hay `FAILED`, mueve a `descarga_fallida`

Observación importante:

- `persist_norma()` ya preserva el UUID del registro preexistente mientras no esté en `ok`
- por eso no fue necesario recrear filas ni reasignar relaciones

## Estado Actual del Sistema

Verificado al cierre:

- Git HEAD local: `46c6689`
- Alembic HEAD: `fb490083a709`
- Tests: `774 passed, 6 skipped`

Estado del corpus bajo este diseño:

- LEY `ok`: `17.472`
- LEY `not_found`: `2.981`
- LEY `descarga_fallida`: `5`
- DECRETO_LEY `ok`: `1.589`
- DECRETO_LEY `not_found`: `83`

Leyes recientes que hoy continúan en `descarga_fallida`:

- `17.774/2004`
- `17.930/2005`
- `18.716/2010`
- `18.719/2010`
- `19.938/2021`

Leyes recientes recuperadas a `ok` gracias al fix:

- `20.003/2021`
- `20.075/2022`
- `20.130/2023`
- `20.212/2023`
- `20.292/2024`

## Qué No Debe Romperse en Futuras Modificaciones

### 1. No volver a colapsar errores en `not_found`

Este es el error principal que no debe reintroducirse.

Regla:

- ausencia real y fallo técnico deben seguir siendo estados distintos

### 2. No tocar delays, timeouts o retries sin motivo fuerte

IMPO es un servicio público y el scraper ya tiene una política conservadora:

- `DELAY_ENTRE_REQUESTS = 1.0`
- `REQUEST_TIMEOUT = 30`
- `MAX_RETRIES = 3`
- `RETRY_DELAY = 5`

Si se ajusta eso, debe justificarse explícitamente.

### 3. No asumir que `ok` implica texto útil

El corpus tiene cobertura alta, pero no todo `ok` es jurídicamente igual de valioso.

### 4. No asumir que faltantes históricos son un bug local

Especialmente en leyes pre-1910, el problema es de disponibilidad en fuente.

## Riesgos y Edge Cases Pendientes

### 1. JSON corrupto persistente en IMPO

Todavía hay normas que siguen cayendo en `descarga_fallida`.

Eso no invalida el scraper; significa que el origen todavía entrega respuestas problemáticas no resueltas por el fallback actual.

### 2. Reprocesamiento con hijos existentes

`persist_norma()` está pensado para:

- crear una norma nueva
- o reutilizar una norma existente que no estaba en `ok`

Si en el futuro se quisiera "reconstruir desde cero" una norma parcialmente cargada con artículos o relaciones ya existentes, hoy no hay una estrategia explícita de limpieza de hijos previa al reproceso.

Eso no fue problema en esta sesión porque la recuperación operó sobre registros `not_found`, que no eran casos de carga completa previa.

### 3. Códigos consolidados fuera de alcance del endpoint

No es un problema del scraper, pero sí un problema de producto pendiente.

## Recomendaciones para el Próximo Agente Técnico

### Si el objetivo es mejorar cobertura

- enfocar en `descarga_fallida`
- no en `not_found` histórico masivo

### Si el objetivo es mejorar valor jurídico del corpus

- definir fuente alternativa para códigos consolidados
- pensar consolidación normativa a partir de relaciones entre normas

### Si el objetivo es robustecer operación

- agregar métricas o reportes separados para `ok`, `not_found` y `descarga_fallida`
- mantener tests unitarios del scraper actualizados cuando cambie la clasificación

## Comandos de Referencia

### Tests del scraper

```bash
cd backend
.venv/bin/python -m pytest tests/test_download_impo.py -v
```

### Suite completa

```bash
cd backend
.venv/bin/python -m pytest tests/ -q --tb=short
```

### Dry-run de recuperación selectiva

```bash
cd backend
.venv/bin/python scripts/recuperar_not_found_post_2000.py --dry-run
```

### Verificación rápida de estados

```bash
cd backend
.venv/bin/python -c "
from app.core.database import SessionLocal
from app.models.norma import Norma
from sqlalchemy import func
db = SessionLocal()
rows = db.query(Norma.tipo_norma, Norma.descarga_estado, func.count()) \
    .filter(Norma.deleted_at.is_(None)) \
    .group_by(Norma.tipo_norma, Norma.descarga_estado) \
    .all()
print(rows)
db.close()
"
```

## Cierre

El scraper IMPO ya no está en fase de "descarga ingenua". Después de esta sesión pasó a una arquitectura más madura:

- outcome explícito
- separación entre ausencia real y fallo técnico
- recuperación selectiva
- tests específicos de regresión

El próximo salto de calidad no pasa por volver a barrer todo, sino por operar inteligentemente sobre:

- `descarga_fallida`
- fuentes complementarias
- consolidación jurídica encima del corpus ya estabilizado
