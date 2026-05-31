# Auditoría de estructura y datos: `resoluciones_urcdp`

Fecha de auditoría: 2026-05-29  
Base consultada: PostgreSQL local en contenedor `cfo_db`, base `cfo_inteligente`  
Modo de consulta: solo lectura (`SELECT` y metacomando `\d+`)

## 1. Fuentes revisadas

### Archivos de código

- `backend/app/models/resolucion_urcdp.py`
- `backend/alembic/versions/07eb838af6dd_crear_tabla_resoluciones_urcdp.py`
- `backend/alembic/versions/urcdp_clasificacion_cols.py`
- `backend/alembic/versions/d4e5f6a7b8c9_urcdp_embedding_vector.py`

### Lectura del modelo SQLAlchemy

El modelo `ResolucionURCDP` declara `__tablename__ = "resoluciones_urcdp"` y define 21 columnas base más `embedding` si `pgvector.sqlalchemy.Vector` está disponible. En la base local, la columna `embedding vector(768)` existe.

## 2. Estructura real de la tabla

Consulta de verificación:

```sql
SELECT ordinal_position, column_name, data_type, udt_name,
       character_maximum_length, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema='public'
  AND table_name='resoluciones_urcdp'
ORDER BY ordinal_position;
```

| # | columna | tipo PostgreSQL | udt | longitud | nullable | default |
|---:|---|---|---|---:|---|---|
| 1 | id | uuid | uuid |  | NO |  |
| 2 | numero | character varying | varchar | 50 | YES |  |
| 3 | anio | integer | int4 |  | YES |  |
| 4 | fecha | date | date |  | YES |  |
| 5 | tipo | character varying | varchar | 20 | NO |  |
| 6 | subtipo | character varying | varchar | 50 | YES |  |
| 7 | organismo_denunciado | character varying | varchar | 300 | YES |  |
| 8 | tema | character varying | varchar | 200 | YES |  |
| 9 | resultado | character varying | varchar | 100 | YES |  |
| 10 | texto_completo | text | text |  | NO |  |
| 11 | fuente_url | character varying | varchar | 500 | YES |  |
| 12 | archivo_origen | character varying | varchar | 200 | NO |  |
| 13 | created_at | timestamp with time zone | timestamptz |  | NO | now() |
| 14 | updated_at | timestamp with time zone | timestamptz |  | NO | now() |
| 15 | deleted_at | timestamp with time zone | timestamptz |  | YES |  |
| 16 | tema_detalle | character varying | varchar | 300 | YES |  |
| 17 | resultado_detalle | character varying | varchar | 300 | YES |  |
| 18 | normas_citadas | text | text |  | YES |  |
| 19 | clasificado_por_ia | boolean | bool |  | YES | false |
| 20 | clasificado_at | timestamp without time zone | timestamp |  | YES |  |
| 21 | rescrapeado | boolean | bool |  | YES | false |
| 22 | embedding | USER-DEFINED | vector |  | YES |  |

### Índices y constraints

Consulta:

```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname='public'
  AND tablename='resoluciones_urcdp'
ORDER BY indexname;
```

| índice | definición |
|---|---|
| resoluciones_urcdp_pkey | CREATE UNIQUE INDEX resoluciones_urcdp_pkey ON public.resoluciones_urcdp USING btree (id) |

Consulta:

```sql
SELECT conname, contype, pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE conrelid='public.resoluciones_urcdp'::regclass
ORDER BY conname;
```

| constraint | tipo | definición |
|---|---|---|
| resoluciones_urcdp_pkey | p | PRIMARY KEY (id) |

Hallazgo técnico: no hay índice sobre `tema`, `resultado`, `anio`, `texto_completo`, `embedding` ni `deleted_at`. Para RAG filtrado por tema, PostgreSQL solo tiene PK btree por `id`.

## 3. Migraciones relevantes

| migración | efecto |
|---|---|
| `07eb838af6dd_crear_tabla_resoluciones_urcdp.py` | Crea tabla base con columnas `id`, `numero`, `anio`, `fecha`, `tipo`, `subtipo`, `organismo_denunciado`, `tema`, `resultado`, `texto_completo`, `fuente_url`, `archivo_origen`, timestamps y soft delete. |
| `urcdp_clasificacion_cols.py` | Agrega `tema_detalle`, `resultado_detalle`, `normas_citadas`, `clasificado_por_ia`, `clasificado_at`, `rescrapeado`. |
| `d4e5f6a7b8c9_urcdp_embedding_vector.py` | Crea extensión `vector` si falta y agrega `embedding vector(768)`. |

## 4. Totales

Consulta:

```sql
SELECT COUNT(*) AS total,
       COUNT(*) FILTER (WHERE deleted_at IS NULL) AS activos,
       COUNT(*) FILTER (WHERE deleted_at IS NOT NULL) AS soft_deleted
FROM resoluciones_urcdp;
```

| total | activos | soft_deleted |
|---:|---:|---:|
| 1132 | 1132 | 0 |

## 5. Campos categóricos: cardinalidad y nulos

Consulta:

```sql
SELECT 'tipo' AS campo, COUNT(DISTINCT tipo) AS valores_distintos,
       COUNT(*) FILTER (WHERE tipo IS NULL) AS nulos
FROM resoluciones_urcdp
UNION ALL
SELECT 'subtipo', COUNT(DISTINCT subtipo), COUNT(*) FILTER (WHERE subtipo IS NULL)
FROM resoluciones_urcdp
UNION ALL
SELECT 'tema', COUNT(DISTINCT tema), COUNT(*) FILTER (WHERE tema IS NULL)
FROM resoluciones_urcdp
UNION ALL
SELECT 'resultado', COUNT(DISTINCT resultado), COUNT(*) FILTER (WHERE resultado IS NULL)
FROM resoluciones_urcdp
UNION ALL
SELECT 'tema_detalle', COUNT(DISTINCT tema_detalle), COUNT(*) FILTER (WHERE tema_detalle IS NULL)
FROM resoluciones_urcdp
UNION ALL
SELECT 'resultado_detalle', COUNT(DISTINCT resultado_detalle), COUNT(*) FILTER (WHERE resultado_detalle IS NULL)
FROM resoluciones_urcdp
UNION ALL
SELECT 'clasificado_por_ia', COUNT(DISTINCT clasificado_por_ia),
       COUNT(*) FILTER (WHERE clasificado_por_ia IS NULL)
FROM resoluciones_urcdp
UNION ALL
SELECT 'rescrapeado', COUNT(DISTINCT rescrapeado),
       COUNT(*) FILTER (WHERE rescrapeado IS NULL)
FROM resoluciones_urcdp;
```

| campo | valores_distintos | nulos |
|---|---:|---:|
| tipo | 2 | 0 |
| rescrapeado | 2 | 0 |
| clasificado_por_ia | 2 | 0 |
| resultado_detalle | 988 | 9 |
| tema_detalle | 981 | 9 |
| tema | 28 | 9 |
| subtipo | 4 | 1055 |
| resultado | 23 | 9 |

Interpretación: `tema_detalle` y `resultado_detalle` no se comportan como categorías cerradas; son texto semi-libre con altísima cardinalidad.

## 6. Distribución de `tipo`

| tipo | cantidad |
|---|---:|
| RESOLUCION | 772 |
| DICTAMEN | 360 |

## 7. Distribución de `subtipo`

| subtipo | cantidad |
|---|---:|
| `<NULL>` | 1055 |
| denuncia | 45 |
| consulta | 21 |
| transferencia | 10 |
| recurso | 1 |

## 8. Distribución completa de `resultado`

Consulta:

```sql
SELECT COALESCE(resultado, '<NULL>') AS resultado, COUNT(*) AS cantidad
FROM resoluciones_urcdp
GROUP BY resultado
ORDER BY COUNT(*) DESC, resultado;
```

| resultado | cantidad |
|---|---:|
| observacion | 213 |
| archivo | 205 |
| dictamen | 123 |
| otro | 99 |
| vista_previa | 97 |
| sancion_apercibimiento | 96 |
| designacion | 82 |
| sancion_multa | 53 |
| autorizacion | 42 |
| absolucion | 31 |
| derivacion | 22 |
| aprobacion | 12 |
| toma_conocimiento | 11 |
| `<NULL>` | 9 |
| intimacion | 8 |
| inscripcion | 7 |
| rechazo_recurso | 6 |
| establecimiento_requisitos | 5 |
| recomendacion | 3 |
| desistimiento | 2 |
| rectificacion | 2 |
| sancion_observacion | 2 |
| anulacion | 1 |
| sancion_clausura | 1 |

## 9. Distribución completa de `tema`

Consulta:

```sql
SELECT COALESCE(tema, '<NULL>') AS tema, COUNT(*) AS cantidad
FROM resoluciones_urcdp
GROUP BY tema
ORDER BY COUNT(*) DESC, tema;
```

| tema | cantidad |
|---|---:|
| consentimiento | 262 |
| inscripcion_bd | 105 |
| transferencia_internacional | 105 |
| marketing | 90 |
| actividad_institucional | 73 |
| videovigilancia | 70 |
| datos_sensibles | 49 |
| otro | 46 |
| cobranza | 35 |
| salud | 33 |
| dictamen_general | 31 |
| normativa_general | 24 |
| transparencia | 17 |
| laboral | 16 |
| recurso_administrativo | 16 |
| comunicacion_datos | 15 |
| derecho_acceso | 15 |
| designacion_institucional | 14 |
| publicacion_internet | 14 |
| clearing | 13 |
| financiero | 13 |
| seguridad_publica | 13 |
| derecho_supresion | 12 |
| seguridad_informatica | 12 |
| derecho_rectificacion | 9 |
| `<NULL>` | 9 |
| educacion | 8 |
| telecomunicaciones | 8 |
| delegado_proteccion | 5 |

Nota: hay 28 valores no nulos y 29 filas en esta distribución contando `<NULL>`.

## 10. Cruce `tema` × `resultado`

Consulta:

```sql
SELECT COALESCE(tema, '<NULL>') AS tema,
       COALESCE(resultado, '<NULL>') AS resultado,
       COUNT(*) AS cantidad
FROM resoluciones_urcdp
GROUP BY tema, resultado
ORDER BY tema, cantidad DESC, resultado;
```

Matriz dispersa: solo se listan combinaciones con conteo mayor a cero.

| tema | resultado | cantidad |
|---|---|---:|
| actividad_institucional | designacion | 56 |
| actividad_institucional | archivo | 5 |
| actividad_institucional | otro | 5 |
| actividad_institucional | derivacion | 3 |
| actividad_institucional | aprobacion | 2 |
| actividad_institucional | vista_previa | 2 |
| clearing | archivo | 5 |
| clearing | observacion | 3 |
| clearing | sancion_apercibimiento | 2 |
| clearing | dictamen | 1 |
| clearing | inscripcion | 1 |
| clearing | sancion_clausura | 1 |
| cobranza | observacion | 9 |
| cobranza | archivo | 8 |
| cobranza | sancion_multa | 6 |
| cobranza | sancion_apercibimiento | 4 |
| cobranza | otro | 3 |
| cobranza | absolucion | 2 |
| cobranza | dictamen | 2 |
| cobranza | vista_previa | 1 |
| comunicacion_datos | dictamen | 5 |
| comunicacion_datos | vista_previa | 4 |
| comunicacion_datos | observacion | 3 |
| comunicacion_datos | archivo | 2 |
| comunicacion_datos | otro | 1 |
| consentimiento | observacion | 83 |
| consentimiento | archivo | 50 |
| consentimiento | vista_previa | 30 |
| consentimiento | dictamen | 28 |
| consentimiento | sancion_apercibimiento | 28 |
| consentimiento | absolucion | 15 |
| consentimiento | otro | 10 |
| consentimiento | sancion_multa | 10 |
| consentimiento | derivacion | 5 |
| consentimiento | intimacion | 2 |
| consentimiento | establecimiento_requisitos | 1 |
| datos_sensibles | dictamen | 12 |
| datos_sensibles | observacion | 10 |
| datos_sensibles | archivo | 7 |
| datos_sensibles | vista_previa | 6 |
| datos_sensibles | absolucion | 5 |
| datos_sensibles | sancion_apercibimiento | 3 |
| datos_sensibles | otro | 2 |
| datos_sensibles | derivacion | 1 |
| datos_sensibles | establecimiento_requisitos | 1 |
| datos_sensibles | rechazo_recurso | 1 |
| datos_sensibles | sancion_multa | 1 |
| delegado_proteccion | archivo | 1 |
| delegado_proteccion | establecimiento_requisitos | 1 |
| delegado_proteccion | inscripcion | 1 |
| delegado_proteccion | observacion | 1 |
| delegado_proteccion | otro | 1 |
| derecho_acceso | observacion | 9 |
| derecho_acceso | archivo | 2 |
| derecho_acceso | dictamen | 1 |
| derecho_acceso | otro | 1 |
| derecho_acceso | rechazo_recurso | 1 |
| derecho_acceso | sancion_multa | 1 |
| derecho_rectificacion | observacion | 3 |
| derecho_rectificacion | sancion_apercibimiento | 3 |
| derecho_rectificacion | archivo | 1 |
| derecho_rectificacion | rectificacion | 1 |
| derecho_rectificacion | sancion_multa | 1 |
| derecho_supresion | observacion | 6 |
| derecho_supresion | dictamen | 2 |
| derecho_supresion | archivo | 1 |
| derecho_supresion | otro | 1 |
| derecho_supresion | sancion_observacion | 1 |
| derecho_supresion | vista_previa | 1 |
| designacion_institucional | designacion | 13 |
| designacion_institucional | derivacion | 1 |
| dictamen_general | dictamen | 16 |
| dictamen_general | archivo | 7 |
| dictamen_general | otro | 7 |
| dictamen_general | vista_previa | 1 |
| educacion | archivo | 3 |
| educacion | observacion | 2 |
| educacion | otro | 2 |
| educacion | derivacion | 1 |
| financiero | archivo | 5 |
| financiero | otro | 3 |
| financiero | sancion_apercibimiento | 3 |
| financiero | dictamen | 2 |
| inscripcion_bd | archivo | 59 |
| inscripcion_bd | toma_conocimiento | 11 |
| inscripcion_bd | observacion | 6 |
| inscripcion_bd | otro | 6 |
| inscripcion_bd | sancion_apercibimiento | 5 |
| inscripcion_bd | dictamen | 4 |
| inscripcion_bd | inscripcion | 4 |
| inscripcion_bd | vista_previa | 4 |
| inscripcion_bd | rechazo_recurso | 2 |
| inscripcion_bd | derivacion | 1 |
| inscripcion_bd | intimacion | 1 |
| inscripcion_bd | rectificacion | 1 |
| inscripcion_bd | sancion_multa | 1 |
| laboral | dictamen | 7 |
| laboral | derivacion | 3 |
| laboral | archivo | 2 |
| laboral | observacion | 2 |
| laboral | absolucion | 1 |
| laboral | vista_previa | 1 |
| marketing | observacion | 38 |
| marketing | sancion_apercibimiento | 19 |
| marketing | sancion_multa | 15 |
| marketing | archivo | 7 |
| marketing | otro | 3 |
| marketing | intimacion | 2 |
| marketing | absolucion | 1 |
| marketing | derivacion | 1 |
| marketing | dictamen | 1 |
| marketing | inscripcion | 1 |
| marketing | recomendacion | 1 |
| marketing | sancion_observacion | 1 |
| normativa_general | archivo | 6 |
| normativa_general | dictamen | 5 |
| normativa_general | otro | 4 |
| normativa_general | aprobacion | 3 |
| normativa_general | designacion | 2 |
| normativa_general | vista_previa | 2 |
| normativa_general | absolucion | 1 |
| normativa_general | establecimiento_requisitos | 1 |
| `<NULL>` | `<NULL>` | 9 |
| otro | otro | 22 |
| otro | archivo | 8 |
| otro | dictamen | 4 |
| otro | vista_previa | 4 |
| otro | observacion | 3 |
| otro | sancion_apercibimiento | 3 |
| otro | aprobacion | 1 |
| otro | intimacion | 1 |
| publicacion_internet | observacion | 4 |
| publicacion_internet | archivo | 3 |
| publicacion_internet | otro | 2 |
| publicacion_internet | absolucion | 1 |
| publicacion_internet | aprobacion | 1 |
| publicacion_internet | derivacion | 1 |
| publicacion_internet | dictamen | 1 |
| publicacion_internet | establecimiento_requisitos | 1 |
| recurso_administrativo | otro | 5 |
| recurso_administrativo | archivo | 2 |
| recurso_administrativo | desistimiento | 2 |
| recurso_administrativo | rechazo_recurso | 2 |
| recurso_administrativo | anulacion | 1 |
| recurso_administrativo | derivacion | 1 |
| recurso_administrativo | sancion_apercibimiento | 1 |
| recurso_administrativo | sancion_multa | 1 |
| recurso_administrativo | vista_previa | 1 |
| salud | dictamen | 9 |
| salud | vista_previa | 6 |
| salud | observacion | 5 |
| salud | archivo | 4 |
| salud | absolucion | 3 |
| salud | sancion_multa | 2 |
| salud | derivacion | 1 |
| salud | designacion | 1 |
| salud | otro | 1 |
| salud | sancion_apercibimiento | 1 |
| seguridad_informatica | otro | 4 |
| seguridad_informatica | sancion_apercibimiento | 4 |
| seguridad_informatica | absolucion | 1 |
| seguridad_informatica | archivo | 1 |
| seguridad_informatica | designacion | 1 |
| seguridad_informatica | sancion_multa | 1 |
| seguridad_publica | vista_previa | 3 |
| seguridad_publica | designacion | 2 |
| seguridad_publica | dictamen | 2 |
| seguridad_publica | observacion | 2 |
| seguridad_publica | archivo | 1 |
| seguridad_publica | otro | 1 |
| seguridad_publica | sancion_apercibimiento | 1 |
| seguridad_publica | sancion_multa | 1 |
| telecomunicaciones | vista_previa | 3 |
| telecomunicaciones | archivo | 1 |
| telecomunicaciones | observacion | 1 |
| telecomunicaciones | otro | 1 |
| telecomunicaciones | sancion_apercibimiento | 1 |
| telecomunicaciones | sancion_multa | 1 |
| transferencia_internacional | autorizacion | 42 |
| transferencia_internacional | vista_previa | 21 |
| transferencia_internacional | dictamen | 15 |
| transferencia_internacional | otro | 7 |
| transferencia_internacional | archivo | 5 |
| transferencia_internacional | aprobacion | 4 |
| transferencia_internacional | observacion | 4 |
| transferencia_internacional | designacion | 3 |
| transferencia_internacional | derivacion | 2 |
| transferencia_internacional | recomendacion | 2 |
| transparencia | designacion | 4 |
| transparencia | observacion | 4 |
| transparencia | otro | 4 |
| transparencia | archivo | 3 |
| transparencia | dictamen | 1 |
| transparencia | vista_previa | 1 |
| videovigilancia | sancion_apercibimiento | 18 |
| videovigilancia | observacion | 15 |
| videovigilancia | sancion_multa | 12 |
| videovigilancia | archivo | 6 |
| videovigilancia | vista_previa | 6 |
| videovigilancia | dictamen | 5 |
| videovigilancia | otro | 3 |
| videovigilancia | intimacion | 2 |
| videovigilancia | absolucion | 1 |
| videovigilancia | aprobacion | 1 |
| videovigilancia | derivacion | 1 |

## 11. Distribución por año

Consulta:

```sql
SELECT COALESCE(anio::text, '<NULL>') AS anio, COUNT(*) AS cantidad
FROM resoluciones_urcdp
GROUP BY anio
ORDER BY CASE WHEN anio IS NULL THEN 9999 ELSE anio END;
```

| año | cantidad |
|---|---:|
| 2009 | 74 |
| 2010 | 149 |
| 2011 | 72 |
| 2012 | 55 |
| 2013 | 82 |
| 2014 | 84 |
| 2015 | 53 |
| 2016 | 60 |
| 2017 | 58 |
| 2018 | 39 |
| 2019 | 50 |
| 2020 | 55 |
| 2021 | 98 |
| 2022 | 74 |
| 2023 | 51 |
| 2024 | 47 |
| 2025 | 30 |
| `<NULL>` | 1 |

## 12. Calidad de `texto_completo`

Consulta:

```sql
SELECT COUNT(*) AS total,
       COUNT(*) FILTER (WHERE texto_completo IS NULL) AS texto_null,
       COUNT(*) FILTER (WHERE texto_completo IS NOT NULL AND length(texto_completo) < 500) AS texto_menor_500,
       ROUND(100.0 * COUNT(*) FILTER (WHERE texto_completo IS NULL OR length(texto_completo) < 500) / COUNT(*), 2) AS pct_null_o_menor_500,
       MIN(length(texto_completo)) AS min_chars,
       ROUND(AVG(length(texto_completo)), 1) AS avg_chars,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY length(texto_completo)) AS median_chars,
       MAX(length(texto_completo)) AS max_chars
FROM resoluciones_urcdp;
```

| total | texto_null | texto_menor_500 | pct_null_o_menor_500 | min_chars | avg_chars | median_chars | max_chars |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1132 | 0 | 3 | 0.27 | 80 | 3016.0 | 2596 | 54684 |

Filas con `texto_completo` nulo o menor a 500 caracteres:

| archivo_origen | numero | año | tema | resultado | chars |
|---|---|---:|---|---|---:|
| resolucion-n-23021.txt | 23/021 | 2021 | otro | otro | 80 |
| dictamen-n-8019.txt | 8/019 | 2019 | dictamen_general | archivo | 143 |
| dictamen-n-9019.txt | 9/019 | 2019 | dictamen_general | archivo | 143 |

## 13. Cobertura de embeddings

Consulta:

```sql
SELECT COUNT(*) AS total,
       COUNT(*) FILTER (WHERE embedding IS NOT NULL) AS con_embedding,
       COUNT(*) FILTER (WHERE embedding IS NULL) AS sin_embedding,
       ROUND(100.0 * COUNT(*) FILTER (WHERE embedding IS NOT NULL) / COUNT(*), 2) AS pct_con_embedding
FROM resoluciones_urcdp;
```

| total | con_embedding | sin_embedding | pct_con_embedding |
|---:|---:|---:|---:|
| 1132 | 1132 | 0 | 100.00 |

## 14. Cobertura de clasificación y rescrapeo

### `clasificado_por_ia`

| clasificado_por_ia | cantidad |
|---|---:|
| false | 93 |
| true | 1039 |

### `rescrapeado`

| rescrapeado | cantidad |
|---|---:|
| false | 395 |
| true | 737 |

## 15. Normalización de valores categóricos

Consulta:

```sql
SELECT campo, distintos_raw, distintos_normalizados, con_espacios
FROM (
  SELECT 'tema' AS campo,
         COUNT(DISTINCT tema) AS distintos_raw,
         COUNT(DISTINCT lower(trim(tema))) AS distintos_normalizados,
         COUNT(*) FILTER (WHERE tema IS NOT NULL AND tema <> trim(tema)) AS con_espacios
  FROM resoluciones_urcdp
  UNION ALL
  SELECT 'resultado',
         COUNT(DISTINCT resultado),
         COUNT(DISTINCT lower(trim(resultado))),
         COUNT(*) FILTER (WHERE resultado IS NOT NULL AND resultado <> trim(resultado))
  FROM resoluciones_urcdp
  UNION ALL
  SELECT 'tipo',
         COUNT(DISTINCT tipo),
         COUNT(DISTINCT lower(trim(tipo))),
         COUNT(*) FILTER (WHERE tipo IS NOT NULL AND tipo <> trim(tipo))
  FROM resoluciones_urcdp
  UNION ALL
  SELECT 'subtipo',
         COUNT(DISTINCT subtipo),
         COUNT(DISTINCT lower(trim(subtipo))),
         COUNT(*) FILTER (WHERE subtipo IS NOT NULL AND subtipo <> trim(subtipo))
  FROM resoluciones_urcdp
) s
ORDER BY campo;
```

| campo | distintos_raw | distintos_normalizados | con_espacios |
|---|---:|---:|---:|
| resultado | 23 | 23 | 0 |
| subtipo | 4 | 4 | 0 |
| tema | 28 | 28 | 0 |
| tipo | 2 | 2 | 0 |

No se detectaron variantes por mayúsculas/minúsculas ni espacios al inicio/final en los campos categóricos principales.

## 16. Nulos en `tema` / `resultado`

Consulta:

```sql
SELECT archivo_origen, numero, anio, tipo, subtipo
FROM resoluciones_urcdp
WHERE tema IS NULL OR resultado IS NULL
ORDER BY archivo_origen;
```

| archivo_origen | numero | año | tipo | subtipo |
|---|---|---:|---|---|
| dictamen-n-19021.txt | 19/021 | 2021 | DICTAMEN |  |
| resolucion-n-22022.txt | 22/022 | 2022 | RESOLUCION |  |
| resolucion-n-2267010.txt | 2267/010 | 2010 | RESOLUCION |  |
| resolucion-n-29022.txt | 29/022 | 2022 | RESOLUCION |  |
| resolucion-n-33020.txt | 33/020 | 2020 | RESOLUCION |  |
| resolucion-n-5020.txt | 5/020 | 2020 | RESOLUCION |  |
| resolucion-n-568010.txt | 568/010 | 2010 | RESOLUCION |  |
| resolucion-n-65023.txt | 105/015 | 2015 | RESOLUCION |  |
| resolucion-n-9022.txt | 9/022 | 2022 | RESOLUCION |  |

## 17. Campos detalle: valores repetidos relevantes

`tema_detalle` y `resultado_detalle` son de alta cardinalidad y parecen generados o normalizados de forma semilibre. No conviene tratarlos como enum sin depuración previa.

### `tema_detalle` repetidos / nulos, top 30

| tema_detalle | cantidad |
|---|---:|
| Autorización de transferencia internacional de datos | 12 |
| `<NULL>` | 9 |
| Designación de Presidente del Consejo Ejecutivo | 8 |
| No inscripción de bases de datos bajo artículo 28 | 8 |
| No inscripción de bases de datos según art. 28 ley 18.331 | 8 |
| comunicación de datos sin consentimiento | 7 |
| No inscripción de bases de datos según art. 28 Ley 18.331 | 7 |
| Autorización de transferencia internacional de datos a Estados Unidos | 6 |
| Participación en conferencia internacional sobre protección de datos | 6 |
| Exención de inscripción de bases de datos según art. 28 Ley 18.331 | 5 |
| Participación en evento internacional de protección de datos | 5 |
| Autorización de transferencia internacional de datos personales | 4 |
| Dictamen de oficio sobre consulta general | 4 |
| No inscripción de bases de datos bajo artículo 28 de la ley 18.331 | 4 |
| No inscripción de bases de datos por artículo 28 de la ley 18.331 | 4 |
| No se identifica tema específico en el texto proporcionado | 4 |
| publicación de datos personales sin consentimiento | 4 |
| Autorización de transferencia de datos a Estados Unidos | 3 |
| Dictamen de oficio sobre protección de datos personales | 3 |
| Dictamen sobre protección de datos personales | 3 |
| envío de correos no solicitados (spam) | 3 |
| envío de publicidad no solicitada vía correo electrónico | 3 |
| No inscripción de bases de datos bajo art. 28 Ley 18.331 | 3 |
| No inscripción de bases de datos bajo artículo 28 Ley 18.331 | 3 |
| Participación en conferencia internacional sobre protección de datos y privacidad | 3 |
| prórroga de inscripción de bases de datos | 3 |
| Recurso de revocación y jerárquico contra resolución | 3 |
| Acceso a prueba psicotécnica en concurso público | 2 |
| actualización de países adecuados para transferencias internacionales de datos | 2 |
| ampliación de autorización de transferencia internacional de datos | 2 |

### `resultado_detalle` repetidos / nulos, top 30

| resultado_detalle | cantidad |
|---|---:|
| Autorización de transferencia internacional de datos | 17 |
| Tomar conocimiento de la nota presentada | 15 |
| Tomar conocimiento sin compromiso de criterio | 10 |
| `<NULL>` | 9 |
| Tomar conocimiento sin comprometer criterio | 8 |
| Tomar conocimiento sin compromiso | 8 |
| Autorización de transferencia internacional | 6 |
| Designación de representante oficial | 6 |
| Dictamen emitido y archivo del expediente | 5 |
| multa de 12.001 UI | 5 |
| Tomar conocimiento sin comprometer criterio de la URCDP | 5 |
| Autorización otorgada para transferencia internacional de datos | 4 |
| Designación de Presidente del Consejo Ejecutivo | 4 |
| Multa de 12.001 UI | 4 |
| multa de 3001 UI | 4 |
| Archivo sin perjuicio de las actuaciones | 3 |
| Designación de representante oficial para asistir a reunión internacional | 3 |
| Designación de representante oficial para conferencia | 3 |
| Designación de representante oficial para conferencia internacional | 3 |
| Designación de representante para conferencia internacional | 3 |
| Designación de representante para evento internacional | 3 |
| Dictamen emitido por la URCDP | 3 |
| Dictamen sobre transferencia internacional de datos | 3 |
| intimación a inscribir bases de datos en 30 días | 3 |
| multa de 12.001 Unidades Indexadas | 3 |
| Multa de 12.001 Unidades Indexadas | 3 |
| archivo del expediente | 2 |
| archivo sin perjuicio de las actuaciones | 2 |
| Autorización otorgada | 2 |
| Autorización otorgada para transferencia internacional | 2 |

## 18. Foco defensa: tema `cobranza`

### Distribución de resultados dentro de `tema='cobranza'`

| resultado | cantidad |
|---|---:|
| observacion | 9 |
| archivo | 8 |
| sancion_multa | 6 |
| sancion_apercibimiento | 4 |
| otro | 3 |
| absolucion | 2 |
| dictamen | 2 |
| vista_previa | 1 |

### Resoluciones de `cobranza` por resultado

| resultado | numero | año | archivo_origen | resultado_detalle |
|---|---|---:|---|---|
| absolucion | 128/009 | 2009 | resolucion-n-128009.txt | No surge vulneración por consentimiento otorgado |
| absolucion | 2094/010 | 2010 | resolucion-n-2094010.txt | No se imponen sanciones |
| archivo | 25/009 | 2009 | resolucion-n-25009.txt | Datos corregidos y plazo legal de adecuación en curso |
| archivo | 71/009 | 2009 | resolucion-n-71009.txt | Archivo por falta de mérito |
| archivo | 1212/010 | 2010 | resolucion-n-1212010.txt | archivo de las presentes actuaciones |
| archivo | 1657/010 | 2010 | resolucion-n-1657010.txt | archivo sin perjuicio, considerando II a V |
| archivo | 1176/011 | 2011 | resolucion-n-1176011.txt | Situación resuelta con cancelación de registros |
| archivo | 137/012 | 2012 | resolucion-n-137012.txt | Archivo sin perjuicio |
| archivo | 21/013 | 2013 | resolucion-n-21013.txt | No competencia para verificar inexactitud de datos |
| archivo | 40/020 | 2020 | resolucion-n-40020.txt | No se constató incumplimiento a la Ley 18.331 |
| dictamen | 22/010 | 2010 | dictamen-n-22010.txt | Dictamen sobre consulta de ANEP |
| dictamen | 19/011 | 2011 | dictamen-n-19011.txt | Dictamen emitido sobre consulta de publicación de datos |
| observacion | 77/017 | 2017 | resolucion-n-77017.txt | Incumplimiento art. 22 y no inscripción de bases |
| observacion | 85/017 | 2017 | resolucion-n-85017.txt | Incumplimiento del plazo del art. 22 Ley 18.331 |
| observacion | 18/009 | 2021 | resolucion-n-20021.txt | Observación por incumplimiento art. 9° |
| observacion | 26/022 | 2022 | resolucion-n-26022.txt | sanción con observación por incumplimiento de normas |
| observacion | 67/023 | 2023 | resolucion-n-67023.txt | Observación por incumplimiento del art 7° Ley 18.331 |
| observacion | 17/024 | 2024 | resolucion-n-17024-denuncia.txt | Intimación a ajustar procedimientos |
| observacion | 21/024 | 2024 | resolucion-n-21024-denuncia.txt | Ajuste de procedimientos para cumplir normativa |
| observacion | 8/024 | 2024 | resolucion-n-8024-denuncia.txt | Ajuste de procedimientos y capacitación |
| observacion | 6/025 | 2025 | resolucion-n-6025-denuncia.txt | Observación por incumplimiento art 7° y intimación a actualizar base de datos |
| otro | 1897/010 | 2010 | resolucion-n-1897010.txt | Resolución incompleta |
| otro | 42/016 | 2016 | resolucion-n-42016.txt | no se detalla resolución final en el texto |
| otro | 16/024 | 2024 | resolucion-n-16024-denuncia.txt | Exhortación a ajustar procesos |
| sancion_apercibimiento | 179/013 | 2013 | resolucion-n-179013.txt | confirmación del apercibimiento por incumplimiento |
| sancion_apercibimiento | 108/015 | 2015 | resolucion-n-108015.txt | Apercibir por vulnerar Ley 18.331 |
| sancion_apercibimiento | 87/016 | 2016 | resolucion-n-87016.txt | Apercibimiento por incumplimiento de actualización de datos |
| sancion_apercibimiento | 7/019 | 2019 | resolucion-n-7019.txt | Apercibimiento por incumplimiento de principios de veracidad y supresión |
| sancion_multa | 91/016 | 2016 | resolucion-n-91016.txt | Multa de 3.001 UI por incumplimiento del principio de veracidad |
| sancion_multa | 66/017 | 2017 | resolucion-n-66017.txt | Multa de 12.001 Unidades Indexadas |
| sancion_multa | 76/017 | 2017 | resolucion-n-76017.txt | Multa de 12.001 Unidades Indexadas |
| sancion_multa | 92/017 | 2017 | resolucion-n-92017.txt | multa de 12.001 unidades indexadas |
| sancion_multa | 40/019 | 2019 | resolucion-n-40019-denuncia.txt | Multa de 12.000 UI a EE, DD y FF |
| sancion_multa | 48/019 | 2019 | resolucion-n-48019.txt | Multa de 3001 UI por vulneración de principios de veracidad y consentimiento |
| vista_previa | 27/012 | 2012 | dictamen-n-27012.txt | Dictamen sobre proyecto de ley de tratamiento de datos comerciales |

### Temas afines para defensa (`cobranza`, `clearing`, `financiero`)

| resultado | cantidad |
|---|---:|
| archivo | 18 |
| observacion | 12 |
| sancion_apercibimiento | 9 |
| otro | 6 |
| sancion_multa | 6 |
| dictamen | 5 |
| absolucion | 2 |
| inscripcion | 1 |
| sancion_clausura | 1 |
| vista_previa | 1 |

## 19. Inconsistencias y riesgos detectados

1. `resultado` no tiene typo de acento en la base actual: existe `absolucion`, no `absolución`; no hay variante duplicada por tilde.
2. `tema` y `resultado` tienen 9 nulos cada uno, coincidentes con las mismas 9 filas. Esas filas quedan fuera de filtros temáticos y de clasificación por resultado.
3. `subtipo` está casi vacío: 1055/1132 nulos. No sirve como eje de filtro sin backfill.
4. `tema_detalle` y `resultado_detalle` tienen cardinalidad muy alta: 981 y 988 valores distintos. Hay variaciones semánticamente equivalentes por mayúsculas, redacción y formato. Ejemplos:
   - `No inscripción de bases de datos según art. 28 ley 18.331`
   - `No inscripción de bases de datos según art. 28 Ley 18.331`
   - `Tomar conocimiento sin compromiso de criterio`
   - `Tomar conocimiento sin comprometer criterio`
5. Hay 3 documentos con `texto_completo` menor a 500 caracteres. Uno tiene solo 80 caracteres. Para RAG jurídico esos documentos deberían considerarse de baja confiabilidad contextual.
6. No hay índices sobre columnas de filtrado (`tema`, `resultado`, `anio`) ni sobre embeddings. Si el volumen crece o se agregan más corpus, el filtrado previo a retrieval puede degradar.
7. El resultado `otro` aparece 99 veces y el tema `otro` 46 veces. Son categorías ambiguas que mezclan resoluciones incompletas, exhortaciones, tomas de conocimiento no encuadradas y casos no clasificados.
8. En `cobranza`, `observacion` es el resultado más frecuente (9), pero `archivo` + `absolucion` suman 10. Para defensa, no alcanza con buscar solo `absolucion`; hay precedentes favorables o parcialmente favorables bajo `archivo`.

## 20. OBSERVACIONES DEL AGENTE

1. Para tagear resoluciones favorables a empresas de cobranza, conviene partir de una taxonomía nueva independiente de `resultado`. El campo `resultado` sirve como señal inicial, pero no captura bien matices defensivos. Ejemplo: `archivo` puede ser favorable por falta de mérito, por corrección posterior o por falta de competencia; esas situaciones tienen valor jurídico distinto.
2. El grupo relevante no debería limitarse a `tema='cobranza'`. Hay temas vecinos con valor defensivo:
   - `clearing`: reportes crediticios, inexactitud, burós, clausura/sanciones.
   - `financiero`: bancos/tarjetas/datos financieros.
   - `derecho_rectificacion`, `derecho_supresion`, `derecho_acceso`: ejercicios de derechos ARCO vinculados a deuda o datos comerciales.
3. Para defensa, los candidatos favorables iniciales son:
   - `resultado IN ('archivo', 'absolucion')`
   - `resultado='otro'` con `resultado_detalle` tipo `Exhortación`, `no se detalla`, `resolución incompleta` solo como revisión manual, no como favorable automático.
   - `observacion` cuando el detalle indica ajuste de procedimientos, capacitación o intimación sin multa; puede ser útil para argumentar proporcionalidad o medidas correctivas, no necesariamente inexistencia de infracción.
4. La tabla tiene embeddings completos (100%), así que el problema principal no es cobertura vectorial sino calidad de metadatos y ausencia de índices/filtros. El RAG puede recuperar bien semánticamente, pero la defensa necesita metadatos jurídicos más finos.
5. Antes de crear una columna definitiva de “favorable”, sugiero una fase de etiquetado manual/asistido con al menos estos campos:
   - `defensa_sentido`: `favorable`, `parcialmente_favorable`, `desfavorable`, `neutral`, `requiere_revision`.
   - `defensa_motivo`: `archivo_falta_merito`, `no_vulneracion`, `consentimiento_acreditado`, `dato_corregido`, `falta_competencia`, `proporcionalidad_sancion`, `medidas_correctivas`, etc.
   - `defensa_confianza`: `alta`, `media`, `baja`.
6. Para cobranza específicamente, las resoluciones `128/009`, `2094/010`, `71/009`, `40/020`, `21/013`, `1176/011` parecen prioritarias para revisión jurídica manual por su `resultado`/`resultado_detalle` favorable o defensivo.
