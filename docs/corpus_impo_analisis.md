# Análisis del Corpus IMPO

Fecha de corte: 2026-04-24

## Propósito

Este documento resume qué contiene hoy el corpus normativo descargado desde IMPO, qué faltantes son normales, qué faltantes son técnicos, y qué conclusiones deben preservarse para evitar diagnósticos equivocados en el futuro.

El objetivo no es solo describir cuántas normas hay, sino también documentar cómo interpretar correctamente el contenido descargado. En particular:

- `ok` no significa necesariamente "texto denso y completo"; significa que el endpoint respondió y pudo persistirse.
- `not_found` no siempre significó "la norma no existe" en el pasado; hubo un bug ya corregido.
- La ausencia de ciertos textos o códigos consolidados no es un bug local si IMPO no los expone por el endpoint usado.

## Resumen Ejecutivo

El corpus legal descargado desde IMPO está en un estado operativo sólido para leyes y decretos-ley, con cobertura completa de la numeración reciente y con una separación clara entre ausencias reales y fallos técnicos reintentables.

Hallazgos clave:

- Hay `17.472` leyes en estado `ok`, `2.981` en `not_found` y `5` en `descarga_fallida`.
- Hay `1.589` decretos-ley en estado `ok` y `83` en `not_found`.
- Entre las leyes post-2000 ya no quedan `not_found`: hoy el universo reciente está en `ok` o `descarga_fallida`.
- Las leyes pre-1910 con texto vacío no son un bug del scraper: IMPO no las tiene digitalizadas de forma útil en ese endpoint.
- Aproximadamente `66%` de los artículos del corpus tienen contenido sustancial.
- Los códigos consolidados centrales no están disponibles vía el endpoint de leyes usado por el scraper; requieren una fuente alternativa todavía no definida.

## Snapshot Operativo del Corpus

### Conteo por tipo y estado

Verificado contra la base local al cierre de la sesión:

| Tipo | Estado | Cantidad |
| --- | --- | ---: |
| LEY | ok | 17.472 |
| LEY | not_found | 2.981 |
| LEY | descarga_fallida | 5 |
| DECRETO_LEY | ok | 1.589 |
| DECRETO_LEY | not_found | 83 |

Totales útiles para interpretación:

- Leyes totales dentro del alcance del scraper: `20.458`
- Decretos-ley totales dentro del alcance del scraper: `1.672`
- Total de normas del corpus IMPO bajo este pipeline: `22.130`

### Artículos

Conteos verificados:

- Artículos de leyes: `81.125`
- Artículos de decretos-ley: `10.405`
- Total de artículos: `91.530`
- Artículos con texto sustancial (`>100` caracteres): `60.353`
- Proporción de artículos sustanciales: `65,94%`

Conclusión práctica:

- El corpus no es un cascarón vacío.
- Tampoco es razonable asumir que todos los artículos tienen texto útil.
- Para ranking, búsqueda semántica, embeddings o análisis doctrinario conviene tratar como "texto sustancial" a partir de umbrales de longitud, no solo por existencia de artículo.

## Qué Está Bien y No Debe "Arreglarse"

### 1. Numeración continua de leyes recientes

La auditoría mostró continuidad total en la numeración de leyes del período reciente. En términos prácticos, entre 2000 y 2026 el corpus de leyes no exhibe "huecos raros" atribuibles a mala descarga masiva.

Eso importa porque descarta la hipótesis de que el scraper estuviera perdiendo leyes recientes de forma sistemática. El problema real detectado no era de cobertura general, sino de clasificación errónea de algunos casos problemáticos.

### 2. Leyes pre-1910 vacías

Se verificó que `3.576` leyes pre-1910 carecen de texto utilizable en IMPO bajo este canal.

Esto es normal y esperado. No debe leerse como:

- corrupción local de la base
- parseo roto
- artículos mal almacenados
- error de persistencia

La lectura correcta es: IMPO no expone texto digital útil para ese subconjunto histórico a través del endpoint que usa el scraper.

Implicancia operativa:

- No vale la pena relanzar reintentos masivos sobre ese universo esperando "recuperar" texto.
- Si en algún momento se desea completar ese período, hay que cambiar de fuente o de estrategia de captura.

### 3. El marcador `(*)` en artículos

El marcador `(*)` en texto de artículos no es un bug del corpus.

Es una convención editorial de IMPO que indica, en términos prácticos, que el artículo es modificatorio o remite a texto consolidado en otra norma. Es decir:

- el artículo existe
- el artículo tiene efecto jurídico
- pero el "texto vivo" o consolidado puede residir en la norma modificada

Implicancia operativa:

- No conviene tratar `(*)` como texto dañado.
- No conviene filtrar esos artículos como basura.
- Si el objetivo es reconstrucción normativa consolidada, hay que resolver relaciones entre normas, no "limpiar" el marcador.

## Qué Falta de Forma Real

### Códigos consolidados

Los códigos consolidados más relevantes para uso jurídico cotidiano no están disponibles por el endpoint de leyes usado en este pipeline. Entre ellos:

- Código Civil
- Código Penal
- Código General del Proceso
- NCPP
- Código de la Niñez y la Adolescencia

Esto no es un bug del scraper actual. El scraper está consumiendo correctamente lo que ese endpoint expone; el problema es de fuente.

Consecuencia:

- Si el producto jurídico necesita trabajar sobre códigos consolidados como objetos de primera clase, hace falta decidir una fuente alternativa.
- Esa decisión sigue pendiente y es un problema distinto del bug ya corregido en el scraper.

## Bug Detectado Durante la Auditoría

### Problema original

El bug arquitectónico central del scraper era que colapsaba situaciones semánticamente distintas dentro del mismo estado `not_found`.

Antes del fix, una norma podía quedar marcada como `not_found` en cualquiera de estos casos:

- IMPO devolvía `404`
- timeout tras reintentos
- error de red
- HTML en vez de JSON
- JSON malformado o corrupto

Eso contaminaba la interpretación del corpus porque mezclaba:

- ausencia real de norma
- fallo técnico reintentable

### Caso emblemático

La Ley `20.212/2023` (Rendición de Cuentas, ejercicio 2022) existe y responde desde IMPO, pero su JSON es grande y contenía caracteres de control que rompían el parseo estricto.

Bajo la lógica vieja, eso terminaba en `not_found`.

Bajo la lógica nueva:

- primero se distingue `FAILED` de `NOT_FOUND`
- luego se limpia el JSON en el fallback tolerante
- y finalmente la ley se descarga y persiste correctamente

## Fix Aplicado

### Nuevo estado lógico

Se introdujo un tercer estado lógico:

- `ok`
- `not_found`
- `descarga_fallida`

La semántica correcta ahora es:

- `ok`: la norma se descargó y persistió
- `not_found`: IMPO indicó de forma consistente que la norma no existe en ese endpoint
- `descarga_fallida`: hubo un error técnico reintentable

### Resultado observable del fix

Sobre el universo de leyes recientes que habían quedado sospechosamente mal clasificadas, el fix permitió separar:

- leyes recuperadas a `ok`
- leyes que siguen fallando por problemas técnicos del origen y quedaron en `descarga_fallida`

Leyes relevantes recuperadas a `ok`:

- `20.003/2021` — Protocolo de modificación del convenio de seguridad social con Países Bajos
- `20.075/2022` — Rendición de Cuentas, ejercicio 2021
- `20.130/2023` — Reforma de la Seguridad Social
- `20.212/2023` — Rendición de Cuentas, ejercicio 2022
- `20.292/2024` — Modificación de la Ley de Partidos Políticos

Leyes que hoy siguen en `descarga_fallida` y continúan siendo reintentables:

- `17.774/2004` — `json invalido`
- `17.930/2005` — `json invalido`
- `18.716/2010` — `json invalido`
- `18.719/2010` — `json invalido`
- `19.938/2021` — `respuesta no-json`

## Qué Significan los Estados para Usuarios del Corpus

### `ok`

Significa que el endpoint respondió de forma parseable y la norma quedó persistida.

No garantiza por sí solo:

- texto consolidado
- completitud histórica perfecta
- densidad textual alta

### `not_found`

Debe interpretarse como ausencia real dentro de ese endpoint y ese modelo de descarga.

En el corpus actual, este estado está concentrado en:

- leyes históricas no digitalizadas
- algunos decretos-ley no disponibles

No debe asumirse automáticamente que "la norma no existe en el mundo"; significa que no está disponible por esta fuente.

### `descarga_fallida`

Es el estado más importante para operación futura. Significa:

- la norma probablemente existe
- hubo fallo técnico de red, formato o respuesta
- amerita reintento automático o estrategia especial

Este estado evita que normas valiosas desaparezcan silenciosamente del radar operativo.

## Implicancias para Producto y Uso Jurídico

### Lo que ya puede hacerse con confianza

- búsqueda sobre leyes y decretos-ley descargados
- análisis sobre artículos sustanciales
- parsing de relaciones normativas desde notas IMPO
- auditoría de cobertura reciente
- priorización de normas relevantes por año/número

### Lo que todavía requiere cautela

- inferir que un `not_found` histórico equivale a inexistencia jurídica
- asumir que todos los artículos contienen texto denso
- usar el corpus como fuente única de códigos consolidados
- construir consolidación normativa sin recorrer relaciones entre normas

## Estado Operativo al Cierre de la Sesión

Estado verificado:

- Git HEAD local: `46c6689`
- Alembic HEAD: `fb490083a709`
- Tests: `774 passed, 6 skipped`

Snapshot legal:

- Leyes `ok`: `17.472`
- Leyes `not_found`: `2.981`
- Leyes `descarga_fallida`: `5`
- Decretos-ley `ok`: `1.589`
- Decretos-ley `not_found`: `83`

## Recomendaciones para Futuras Iteraciones

### No hacer

- No relanzar reintentos masivos sobre todo el universo `not_found` histórico.
- No tratar el marcador `(*)` como corrupción de datos.
- No intentar "corregir" leyes pre-1910 vacías con más retries sobre el mismo endpoint.

### Sí hacer

- Reintentar de manera focalizada el subconjunto `descarga_fallida`.
- Definir fuente alternativa para códigos consolidados.
- Priorizar observabilidad y reportes separados para `not_found` vs `descarga_fallida`.
- Si se construye recuperación futura, operar por lotes chicos y con trazabilidad por norma.

## Decisión de Lectura Recomendada

Si alguien retoma este trabajo más adelante, la interpretación correcta del corpus es:

1. La cobertura de leyes recientes está básicamente resuelta.
2. El gran faltante histórico pre-1910 es estructural de fuente, no de scraper.
3. El riesgo principal ya no es "no descargamos", sino distinguir bien entre fuente incompleta, texto consolidado ausente y fallos técnicos reintentables.
4. El siguiente problema de producto no es scraping masivo ciego, sino curación de fuentes complementarias y consolidación jurídica.
