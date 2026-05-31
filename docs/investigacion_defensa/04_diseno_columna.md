# Diseno de columna para favorabilidad defensiva en `resoluciones_urcdp`

## Contexto y criterios

Objetivo: representar el grado o tipo de favorabilidad de una resolucion URCDP para la defensa de empresas de cobranza, sin bloquear evolucion futura de criterios juridicos ni degradar el RAG actual.

Contexto observado en el proyecto:

- `resoluciones_urcdp` usa columnas simples (`String`, `Text`, `Boolean`, fechas) y ya tiene `embedding vector(768)` para retrieval semantico.
- Las migraciones recientes usan Alembic con `op.add_column`, checks/idempotencia en algunos casos y tipos PostgreSQL cuando aportan valor (`JSONB`, `vector`).
- Hay `Enum` SQLAlchemy en otros modelos (`casos`, `operaciones`), pero no en `resoluciones_urcdp`.
- El reporte de integracion RAG (`03_integracion_rag.md`) recomienda filtrar en SQL antes de `ORDER BY` y `LIMIT`, al mismo nivel que `deleted_at IS NULL` y `tema`.
- Los criterios juridicos (`05_criterios_juridicos.md`) ya proponen una escala F1-F5 y un puntaje 0-100 con umbrales de interpretacion.

## Alternativas

| Alternativa | Consulta SQL: filtro + ordenamiento | Mantenimiento | Performance | Expresividad juridica | Compatibilidad con RAG actual | Reversibilidad |
| --- | --- | --- | --- | --- | --- | --- |
| A. `BOOLEAN favorable_defensa` | Excelente para filtro (`IS TRUE`), mala para ordenamiento porque solo separa favorable/no favorable. | Facil al inicio, pero rigida si luego hay que distinguir favorable alta, mixta o adversa. Refinar criterios obliga a agregar columnas o cambiar semantica historica del booleano. | Muy buena. B-tree parcial sobre `WHERE favorable_defensa IS TRUE AND deleted_at IS NULL` es chico y barato. | Baja. No captura sancion minima, utilidad parcial, ratio trasladable ni casos mixtos. Puede ocultar falsos positivos juridicos. | Muy alta para el diseno conceptual del agente 3: `AND (:modo <> 'defensa' OR favorable_defensa IS TRUE)`. Pero empobrece ranking defensivo. | Alta para migrar a score/enum: `true -> 60/80`, `false -> 0/20`, aunque la perdida de matices no se recupera. |
| B. `ENUM grado_favorabilidad` (`alta`, `media`, `baja`, `neutra`, `adversa`) | Buena para filtro por categorias. Ordenar requiere `CASE`, orden custom del enum o un mapping auxiliar; no es tan natural como numerico. | Media. Agregar o renombrar valores en un enum PostgreSQL es mas pesado que cambiar un check o recalcular un score. Ademas la frontera entre `media` y `baja` puede cambiar. | Buena con B-tree. La cardinalidad baja permite indices chicos, aunque algunos filtros pueden ser poco selectivos. | Media-alta. Captura niveles juridicos legibles, pero no diferencia dentro de cada nivel ni permite desempatar precedentes. | Buena. RAG podria usar `grado_favorabilidad IN ('alta', 'media')`; para ranking defensivo se necesita `CASE`. | Media. Migrar a `SMALLINT` es facil si se define mapping; migrar desde enum a JSONB tambien, pero los matices finos no existen. |
| C. `SMALLINT score_favorabilidad` (`0`-`100`) | Excelente. Filtro por umbral (`>= 60`, `>= 80`) y ordenamiento directo (`ORDER BY score_favorabilidad DESC`). | Alta. Si cambian criterios, se recalculan valores sin migrar esquema. Si cambian umbrales, cambia la query o una constante de aplicacion, no el tipo. | Muy buena. `SMALLINT` es compacto, indexable con B-tree y util en indices compuestos/parciales junto con `tema` y `deleted_at`. | Media-alta. Captura intensidad y ranking fino. No guarda por si solo los motivos juridicos, pero el detalle puede vivir en criterios/documentacion, logs de clasificacion o una metadata futura. | Muy alta. Reemplaza el booleano del agente 3 por un umbral: `AND (:modo <> 'defensa' OR score_favorabilidad >= 60)`. Tambien permite ordenar/boostear precedentes defensivos. | Alta. Se puede convertir a boolean, enum o F1-F5 por umbrales. Es dificil recuperar motivos no almacenados, pero no peor que boolean/enum. |
| D. `JSONB metadata_defensa` (`resultado_defensor`, `argumentos_aceptados[]`, `multa_uyu`, etc.) | Regular para filtros simples; buena para exploracion ad hoc. Ordenar por subcampos requiere expresiones/casts y convenciones estrictas. | Flexible para agregar campos sin migracion, pero dificil de gobernar si no hay schema de aplicacion y validaciones. Riesgo de claves inconsistentes. | Variable. GIN ayuda para containment y existencia; subcampos numericos ordenables necesitan indices de expresion. Mas costo de almacenamiento y queries mas complejas. | Muy alta. Permite capturar razones, argumentos, sanciones, mitigantes y trazabilidad. | Media. Para el RAG se puede filtrar por `metadata_defensa->>'resultado_defensor'`, pero es mas complejo que una columna escalar y mas fragil para SQL hot paths. | Media-alta. Se puede extraer score/enum desde JSONB si los campos estan normalizados; si no, la migracion requiere limpieza. |
| E. `VARCHAR grado_favorabilidad` con `CHECK` (`alta_favorabilidad`, `favorable`, `mixta_util`, `baja_utilidad`, `adversa`) | Buena para filtros por etiqueta; ordenamiento necesita `CASE` o columna derivada. | Mejor que enum PostgreSQL para evolucionar valores porque cambiar el `CHECK` es mas simple que operar un tipo enum, pero sigue siendo categorico. | Buena con B-tree y parciales. | Alta para abogados porque las etiquetas son explicitas y coinciden con la taxonomia F1-F5/umbrales. Menor granularidad que score. | Buena: `grado_favorabilidad IN (...)`. Menos apta para ranking fino en RAG. | Alta hacia score si se define mapping por etiqueta; baja para recuperar variacion interna dentro de cada etiqueta. |

## Recomendacion

Recomiendo agregar una columna escalar:

```sql
score_favorabilidad SMALLINT NULL CHECK (score_favorabilidad BETWEEN 0 AND 100)
```

La columna deberia ser nullable al inicio para distinguir tres estados:

- `NULL`: no clasificada o pendiente de revision.
- `0`-`19`: adversa.
- `20`-`39`: baja utilidad defensiva.
- `40`-`59`: mixta util, no apta para hard filter defensivo salvo busquedas exploratorias.
- `60`-`79`: favorable.
- `80`-`100`: alta favorabilidad.

Fundamento profesional:

1. El problema no es binario. Los documentos previos muestran que una resolucion puede ser adversa en resultado pero util por una ratio aislada, o favorable solo como mitigante. Un booleano perderia esa informacion.
2. El RAG necesita filtrar antes del ranking, pero tambien se beneficia de ordenar o priorizar precedentes. Un `SMALLINT` permite ambas cosas: `score_favorabilidad >= 60` para modo defensa y `ORDER BY score_favorabilidad DESC` para listados o reranking futuro.
3. Frente a `ENUM`, el puntaje reduce acoplamiento a etiquetas tempranas. Si los criterios juridicos se ajustan, se recalculan scores o se cambian umbrales sin migrar el tipo.
4. Frente a `JSONB`, mantiene el hot path SQL simple y barato. La metadata juridica detallada es valiosa, pero conviene agregarla despues como columna complementaria o tabla de clasificacion si efectivamente se va a consultar/auditar por argumentos aceptados, multas o flags.
5. Es la opcion mas reversible: desde un score se deriva facilmente `favorable_defensa`, `grado_favorabilidad` o F1-F5. El camino inverso desde booleano o enum hacia score fino requeriria reclasificar todo.

La recomendacion no cambia por el reporte del agente 3 si el objetivo de RAG es un modo defensivo. Cambia solo el predicado:

```sql
AND (:modo <> 'defensa' OR score_favorabilidad >= 60)
```

Si el output final del agente 3 exigiera estrictamente una columna booleana por simplicidad de implementacion, dejaria dos caminos abiertos:

- Camino recomendado: mantener `score_favorabilidad` como dato fuente y adaptar el filtro RAG a umbral.
- Camino de compatibilidad: agregar mas adelante una columna derivada o generada `favorable_defensa` para integraciones que no quieran conocer umbrales. No la usaria como fuente primaria.

## Esqueleto de migracion Alembic propuesto

No ejecutar todavia. El `revision` y `down_revision` deben completarse al crear la migracion real contra el head vigente.

```python
"""agregar score_favorabilidad a resoluciones_urcdp

Revision ID: <revision_id>
Revises: <down_revision>
Create Date: <fecha>

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision: str = "<revision_id>"
down_revision: Union[str, None] = "<down_revision>"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLE_NAME = "resoluciones_urcdp"
COLUMN_NAME = "score_favorabilidad"
CHECK_NAME = "ck_resoluciones_urcdp_score_favorabilidad_range"


def _column_exists(inspector: sa.Inspector, table_name: str, column_name: str) -> bool:
    return any(column["name"] == column_name for column in inspector.get_columns(table_name))


def _index_exists(inspector: sa.Inspector, table_name: str, index_name: str) -> bool:
    return any(index["name"] == index_name for index in inspector.get_indexes(table_name))


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if not inspector.has_table(TABLE_NAME):
        return

    if not _column_exists(inspector, TABLE_NAME, COLUMN_NAME):
        op.add_column(
            TABLE_NAME,
            sa.Column(COLUMN_NAME, sa.SmallInteger(), nullable=True),
        )
        op.create_check_constraint(
            CHECK_NAME,
            TABLE_NAME,
            f"{COLUMN_NAME} IS NULL OR ({COLUMN_NAME} BETWEEN 0 AND 100)",
        )

    inspector = inspect(bind)

    if not _index_exists(inspector, TABLE_NAME, "ix_resoluciones_urcdp_score_favorabilidad"):
        op.create_index(
            "ix_resoluciones_urcdp_score_favorabilidad",
            TABLE_NAME,
            [COLUMN_NAME],
            postgresql_where=sa.text(
                "deleted_at IS NULL AND score_favorabilidad IS NOT NULL"
            ),
        )

    if not _index_exists(inspector, TABLE_NAME, "ix_resoluciones_urcdp_tema_score_favorabilidad"):
        op.create_index(
            "ix_resoluciones_urcdp_tema_score_favorabilidad",
            TABLE_NAME,
            ["tema", COLUMN_NAME],
            postgresql_where=sa.text(
                "deleted_at IS NULL AND score_favorabilidad >= 60"
            ),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)

    if not inspector.has_table(TABLE_NAME):
        return

    if _index_exists(inspector, TABLE_NAME, "ix_resoluciones_urcdp_tema_score_favorabilidad"):
        op.drop_index("ix_resoluciones_urcdp_tema_score_favorabilidad", table_name=TABLE_NAME)

    if _index_exists(inspector, TABLE_NAME, "ix_resoluciones_urcdp_score_favorabilidad"):
        op.drop_index("ix_resoluciones_urcdp_score_favorabilidad", table_name=TABLE_NAME)

    if _column_exists(inspector, TABLE_NAME, COLUMN_NAME):
        op.drop_constraint(CHECK_NAME, TABLE_NAME, type_="check")
        op.drop_column(TABLE_NAME, COLUMN_NAME)
```

Notas:

- No incluye backfill. El backfill deberia ser una tarea separada, auditable, idealmente basada en los criterios de `05_criterios_juridicos.md`.
- El modelo SQLAlchemy se modificaria despues, no en esta etapa.
- Si se prefiere una migracion menos defensiva, se puede omitir la introspeccion y usar directamente `op.add_column`, `op.create_check_constraint` y `op.create_index`. Mantengo introspeccion porque ya hay precedentes idempotentes en migraciones URCDP.

## Indices sugeridos

1. `ix_resoluciones_urcdp_score_favorabilidad`

   ```sql
   CREATE INDEX ix_resoluciones_urcdp_score_favorabilidad
   ON resoluciones_urcdp (score_favorabilidad)
   WHERE deleted_at IS NULL AND score_favorabilidad IS NOT NULL;
   ```

   Justificacion: soporta listados, auditorias y filtros generales por rango (`>= 60`, `>= 80`) excluyendo borrados logicos y pendientes de clasificacion.

2. `ix_resoluciones_urcdp_tema_score_favorabilidad`

   ```sql
   CREATE INDEX ix_resoluciones_urcdp_tema_score_favorabilidad
   ON resoluciones_urcdp (tema, score_favorabilidad)
   WHERE deleted_at IS NULL AND score_favorabilidad >= 60;
   ```

   Justificacion: el RAG actual ya filtra por `tema`. En modo defensa, el predicado natural seria `tema = :tema AND score_favorabilidad >= 60`; este indice acota rapido el subconjunto favorable por materia.

3. Opcional para exploracion juridica: `ix_resoluciones_urcdp_resultado_score_favorabilidad`

   ```sql
   CREATE INDEX ix_resoluciones_urcdp_resultado_score_favorabilidad
   ON resoluciones_urcdp (resultado, score_favorabilidad)
   WHERE deleted_at IS NULL AND score_favorabilidad IS NOT NULL;
   ```

   Justificacion: util si se revisan patrones por resultado administrativo (`archivo`, `sancion`, `observacion`, etc.) y se quiere detectar falsos positivos o calibrar criterios. No lo crearia en la primera migracion salvo que ya existan consultas de auditoria por `resultado`.

## Decision final

La mejor primera columna es `score_favorabilidad SMALLINT NULL` con check `0-100`.

Es el equilibrio mas fuerte entre consulta SQL simple, mantenimiento evolutivo, performance, ranking para RAG y reversibilidad. `JSONB metadata_defensa` queda como complemento futuro para trazabilidad juridica fina, no como representacion primaria del grado de favorabilidad.
