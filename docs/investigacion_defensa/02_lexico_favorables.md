# Investigación: léxico de favorabilidad en resoluciones URCDP de cobranza

Fecha de relevamiento: 2026-05-29

Fuente: `resoluciones_urcdp`, Postgres local vía `docker compose exec db psql`.

Alcance: solo resoluciones con `deleted_at IS NULL` y `tema = 'cobranza'`.

Tamaño del subconjunto: 35 resoluciones. Es un corpus chico; las conclusiones son heurísticas iniciales y deben validarse con revisión manual antes de usarse como clasificación automática fuerte.

## Distribución macro de `resultado`

| resultado | resoluciones |
|---|---:|
| observacion | 9 |
| archivo | 8 |
| sancion_multa | 6 |
| sancion_apercibimiento | 4 |
| otro | 3 |
| absolucion | 2 |
| dictamen | 2 |
| vista_previa | 1 |

## Patrones candidatos pedidos

Los patrones esperados casi no aparecen de forma literal. En particular, `interés legítimo`, `buena fe`, `diligencia debida`, `principio de proporcionalidad` y `absuelve/absolver/absuelto` no matchearon en cobranza.

| patrón candidato | regex usado | resoluciones cobranza |
|---|---|---:|
| conforme a la normativa | `conforme a la normativa` | 1 |
| se archiva | `se archiva` | 0 |
| se archivan las actuaciones | `se archivan las actuaciones` | 0 |
| se desestima la denuncia | `se desestima la denuncia` | 0 |
| infundada | `infundad[ao]` | 0 |
| no constituye infracción | `no constituye infracci[oó]n` | 0 |
| el tratamiento se ajusta | `tratamiento se ajusta` | 0 |
| interés legítimo | `inter[eé]s leg[ií]timo` | 0 |
| evaluación de riesgo crediticio | `evaluaci[oó]n de riesgo crediticio` | 0 |
| principio de proporcionalidad | `principio de proporcionalidad` | 0 |
| buena fe | `buena fe` | 0 |
| diligencia debida | `diligencia debida` | 0 |
| absuelve / absolver / absuelto | `absuel\|absolver\|absuelt` | 0 |

## Patrones favorables descubiertos en el corpus

La favorabilidad real aparece redactada como ausencia de infracción, encuadre legal del tratamiento crediticio, falta de prueba del denunciante, regularización, archivo o baja de datos.

| patrón léxico | interpretación defensiva | resoluciones cobranza |
|---|---|---:|
| cumplido con art. 22 / establecido en art. 22 | encuadre en régimen legal de información comercial/crediticia; puede ser favorable, pero no siempre concluyente | 5 |
| proceder/procede archivo | cierre de actuaciones; favorable si no viene acompañado de intimaciones u observaciones sustantivas | 5 |
| se ha eliminado / dio de baja / dados de baja | remedio o regularización; favorable parcial, especialmente para reducir sanción o mostrar cooperación | 5 |
| legítima / legitimidad | aparece como raíz amplia, no como “interés legítimo”; requiere contexto | 5 |
| encuadre art. 22 / informes crediticios | tratamiento de datos crediticios como informes objetivos autorizados | 4 |
| informes objetivos de carácter comercial | defensa de licitud por finalidad crediticia objetiva | 4 |
| base debidamente inscripta / bases inscritas | cumplimiento formal del deber registral | 3 |
| no ha existido conducta violatoria | ausencia expresa de conducta sancionable | 2 |
| no surge acreditada vulneración | falta de acreditación de infracción | 2 |
| no aportó/probó dato erróneo o falso | defensa por carga probatoria incumplida por denunciante | 2 |
| datos responden a la realidad objetiva | defensa por veracidad del dato | 1 |
| denunciante dio por satisfecha pretensión | cierre por satisfacción del reclamo | 1 |
| no existen elementos / presunción de inocencia | falta de mérito sancionatorio | 1 |
| no existió violación al régimen | negación expresa de infracción | 1 |
| no procede imposición de sanción | ausencia expresa de sanción | 1 |
| no se constató incumplimiento | ausencia expresa de incumplimiento | 1 |
| no se negó ejercicio de derechos | ausencia de afectación al titular | 1 |
| no transgredieron disposiciones | licitud expresa de la conducta | 1 |

Nota: los patrones de art. 22 deben tratarse con cautela. En algunas resoluciones el art. 22 aparece para describir el régimen incumplido, no para exonerar. La señal es más fuerte cuando aparece cerca de `cumplido`, `informes objetivos`, `queda expresamente autorizado`, `no transgredieron` o `no se constató incumplimiento`.

## Ejemplos reales de los 3 patrones más prevalentes

Los siguientes ejemplos son verificables con:

```sql
SELECT numero, anio, texto_completo
FROM resoluciones_urcdp
WHERE tema = 'cobranza'
  AND numero = '<numero>'
  AND anio = <anio>;
```

### 1. `cumplido con art. 22 / establecido en art. 22` (5 resoluciones)

| numero | anio | resultado | snippet |
|---|---:|---|---|
| 137/012 | 2012 | archivo | todo de la información adicional aportada a instancia de la solicitud de la URCDP, surge que se ha cumplido con lo establecido en el art. 22 de la Ley. V- Que además corresponde tener presente que el denunciante no ha presentado o |
| 77/017 | 2017 | observacion | ida a la no cancelación en la base de datos del CC, de una obligación cumplida, de acuerdo con lo establecido en el artículo 22 de la Ley Nº 18.331, de 11 de agosto de 2008. RESULTANDO: I.- Que conferido traslado a la denunciada, ésta ma |

Lectura: el ejemplo 137/012 es favorable claro por cumplimiento del art. 22 y archivo. El ejemplo 77/017 muestra el riesgo de falso positivo: el art. 22 aparece como marco de una obligación cuyo incumplimiento termina en observación.

### 2. `proceder/procede archivo` (5 resoluciones)

| numero | anio | resultado | snippet |
|---|---:|---|---|
| 71/009 | 2009 | archivo | sten elementos que permitan enervar el principio de presunción de inocencia que le cabe por lo que procede el archivo de las actuaciones. ATENTO: A lo expuesto, al informe glosado a fs. 40-41 y a lo previsto en las normas legales citad |
| 1212/010 | 2010 | archivo | El Consejo Ejecutivo de la Unidad Reguladora y de Control de Datos Personales RESUELVE: 1° Proceder al archivo de las presentes actuaciones. 2° Notifíquese y publíquese. Fdo. Dr. Felipe Rotondo Consejo Ejecutivo URCDP |

Lectura: `archivo` es favorable si está asociado a falta de infracción, presunción de inocencia, ausencia de vulneración o encuadre legal. Puede ser menos favorable si dice `sin perjuicio` y además ordena ajustes o intimaciones.

### 3. `se ha eliminado / dio de baja / dados de baja` (5 resoluciones)

| numero | anio | resultado | snippet |
|---|---:|---|---|
| 71/009 | 2009 | archivo | o que posee las facturas correspondientes, que está bien ingresado en el CC pero que igualmente se dio de baja en el mencionado registro. IV. Que en tiempo y forma se presentó CC, alegando que se comunicaron con la denunciante que se le |
| 1657/010 | 2010 | archivo | a denunciante del comprobante que certifique que los datos relativos a la deuda contraída por ésta fueron dados de baja. ATENTO: A lo expuesto y lo establecido por el artículo 72 de la Constitución de la República, artículos |

Lectura: la baja/eliminación es favorable como regularización y mitigación, pero no equivale por sí sola a inexistencia de infracción. Puede convivir con observación o intimación si la corrección fue tardía.

## Patrones adversos

Estos patrones no deberían taggearse como favorables salvo que estén dentro de una negación explícita muy cercana. Funcionan como señales de sanción, reproche, incumplimiento o medidas correctivas.

| patrón adverso | regex usado | resoluciones cobranza |
|---|---|---:|
| incumplimiento / incumplir | `incumplimiento\|incumplir` | 22 |
| vulnera / vulneración | `vulnera\|vulneraci[oó]n` | 12 |
| intimar a | `intimar a` | 8 |
| sancionar a | `sancionar a` | 8 |
| observar a | `observar a` | 5 |
| exhortar a | `exhortar a` | 4 |
| debe/deben ajustar procedimientos | `debe[n]? ajustar sus procedimientos\|ajustar sus procedimientos` | 3 |
| no se exime de responsabilidad | `no lo exime\|no le exime` | 2 |
| sin que surja el consentimiento | `sin que surja el consentimiento` | 1 |
| tratamiento indebido | `tratamiento indebido` | 1 |
| se sanciona con multa | `se sanciona con multa` | 0 |
| se confirma la sanción | `se confirma la sanci[oó]n` | 0 |
| se impone una multa | `se impone una multa` | 0 |
| multa de X UR | `multa de [0-9]+([,.][0-9]+)?[[:space:]]*UR` | 0 |

Hallazgo: en cobranza, las sanciones no aparecen mayormente con la fórmula “se impone una multa de X UR”. La redacción adversa local más útil es `Sancionar a`, `Observar a`, `Intimar a`, `incumplimiento`, `vulnera` y `ajustar procedimientos`.

## Heurística inicial propuesta

### Favorabilidad alta

Marcar como probablemente favorable si se cumple al menos una de estas condiciones:

1. Aparece una fórmula fuerte de ausencia de infracción:
   - `no surge acreditada vulneración`
   - `no ha existido conducta violatoria`
   - `no existió violación al régimen`
   - `no se constató incumplimiento`
   - `no procede la imposición de sanción`

2. Aparece `archivo` o `archivar` cerca de una razón exoneratoria:
   - `presunción de inocencia`
   - `no existen elementos`
   - `no surge acreditada vulneración`
   - `no ha existido conducta violatoria`
   - `no se constató incumplimiento`
   - `no transgredieron disposiciones`

3. Aparece encuadre positivo en art. 22 con lenguaje de licitud:
   - `informes objetivos`
   - `queda expresamente autorizado`
   - `dentro de los cometidos establecidos en el artículo 22`
   - `cumplido con lo establecido en el art. 22`
   - `datos responden a la realidad objetiva`

### Favorabilidad media o mitigante

Marcar como favorable parcial, no exoneratoria, si aparecen:

- `se ha eliminado`
- `dio de baja`
- `fueron dados de baja`
- `denunciante dio por satisfecha su pretensión`
- `base debidamente inscripta`
- `bases de datos inscritas`

Fundamento: estos patrones prueban cooperación, corrección o cumplimiento formal. Sirven para defensa y mitigación, pero pueden coexistir con una observación, intimación o sanción si la regularización fue tardía.

### Bloqueo adverso

No marcar como favorable alta si en la parte resolutiva o en proximidad cercana aparecen:

- `Sancionar a`
- `Observar a`
- `Intimar a`
- `incumplimiento`
- `vulnera`
- `tratamiento indebido`
- `sin que surja el consentimiento`
- `debe ajustar sus procedimientos`
- `no lo/le exime`

Excepción: permitir favorabilidad parcial si también hay `dio de baja`, `se ha eliminado`, `pretensión satisfecha` o `bases inscritas`, pero etiquetarla como mitigante, no como exoneratoria.

## Conclusión operativa

La mejor primera heurística no debería depender de una sola palabra. Para cobranza, la señal más sólida es una combinación:

`ausencia explícita de infracción` + `archivo/no sanción` + `ausencia de verbos resolutivos adversos`.

La segunda señal útil para defensa es:

`art. 22 / informes objetivos / datos veraces` + `no prueba de error o falsedad` + `sin intimación/sanción`.

La tercera señal, de menor fuerza, es:

`regularización o baja de datos` + `pretensión satisfecha` + `archivo`, siempre verificando que no haya `observar`, `intimar` o `sancionar`.
