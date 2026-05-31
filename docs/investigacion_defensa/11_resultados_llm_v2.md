# Resultados por dispositivo con LLM local v2

Alcance: los 66 PDFs de `expedientes_estudio/`, clasificados variante por variante y luego consolidados por expediente.

Privacidad: la clasificación se hizo con el modelo local de Atlas/Ollama. Este reporte no incluye texto crudo extraído ni datos personales.

Criterio: por cada archivo se envió al modelo local la zona resolutiva aproximada, definida como los últimos 12.000 caracteres del documento o el documento completo si era más corto.

Consolidación: cualquier resultado distinto de `sin_resolucion` manda sobre variantes sin resolución. Si hay resultados finales distintos entre variantes del mismo expediente, se marca `conflicto = sí` y no se elige uno.

## Tabla A — Por archivo

| nombre | expediente_id | resultado | fundamento |
|---|---|---|---|
| EVACUA VISTA. 2021.0000309.pdf | 2021-2-10-0000309 | sin_resolucion | El texto corresponde a un escrito de evacuación de vista presentado por un interviniente, no a la resolución final del expediente. |
| Expediente VISTA. 29.11.22 copia.pdf | sin_id | archivo | Se ordena el archivo del expediente por haberse cumplido la medida cautelar o extinguida la accion. |
| Expediente-2021-2-10-0000204.pdf | 2021-2-10-0000204 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera de constancia, sin resolución final emitida. |
| Expediente-2021-2-10-0000309. not.pdf | 2021-2-10-0000309 | sin_resolucion | El expediente se encuentra en etapa de instrucción, con notificaciones pendientes y vistas en trámite, sin haberse emitido resolución final. |
| Expediente-2021-2-10-0000309.pdf | 2021-2-10-0000309 | sin_resolucion | El expediente se encuentra en trámite administrativo, con vistas otorgadas y notificaciones realizadas, sin que se haya emitido una resolución final definitiva. |
| Expediente-2021-2-10-0000426.pdf | 2021-2-10-0000426 | sin_resolucion | El expediente se encuentra en etapa de tramitación inicial, habiéndose recibido la denuncia y ordenado dar vista al denunciado para aclaraciones, sin resolución final. |
| Expediente-2021-2-10-0000430.pdf | 2021-2-10-0000430 | sin_resolucion | El texto proporcionado corresponde a la fase de inicio del expediente y notificación al denunciado, sin contener una resolución final ni parte dispositiva. |
| Expediente-2022-2-10-0000170.pdf | 2022-2-10-0000170 | sin_resolucion | El expediente se encuentra en trámite, con notificaciones pendientes y sin resolución final dictada. |
| Expediente-2022-2-10-0000178 copia.pdf | 2022-2-10-0000178 | sin_resolucion | El expediente se encuentra en trámite administrativo, solicitando aclaraciones a la parte denunciada y sin haber emitido resolución final. |
| Expediente-2022-2-10-0000329 (1).pdf | 2022-2-10-0000329 | sin_resolucion | El expediente se encuentra en etapa de instrucción, con vistas otorgadas y notificaciones pendientes, sin haberse dictado resolución final. |
| Expediente-2022-2-10-0000329 copia.pdf | 2022-2-10-0000329 | sin_resolucion | El texto proporcionado contiene caracteres corruptos e ilegibles, impidiendo la lectura de la parte dispositiva. |
| Expediente-2022-2-10-0000329.pdf | 2022-2-10-0000329 | archivo | Se solicita el archivo del expediente sin perjuicio de ulterioridades, tras considerar las aclaraciones presentadas y otorgar vista previa a las partes. |
| Expediente-2022-2-10-0000369.pdf | 2022-2-10-0000369 | sin_resolucion | El expediente se encuentra en etapa de notificación al denunciado para que realice aclaraciones, sin resolución final emitida. |
| Expediente-2022-2-10-0000413.pdf | 2022-2-10-0000413 | archivo | Se recomienda el archivo sin perjuicio al no poder determinar la procedencia de los mensajes denunciados ni comprobar que la gestión fuera realizada por las empresas implicadas. |
| Expediente-2022-2-10-0000452 (1).pdf | 2022-2-10-0000452 | sin_resolucion | El expediente se encuentra en etapa de notificación a la parte denunciada para que presente aclaraciones, sin haber emitido resolución final. |
| Expediente-2022-2-10-0000452.pdf | 2022-2-10-0000452 | sin_resolucion | El expediente se encuentra en etapa de notificación a la parte denunciada para que presente aclaraciones, sin haber emitido resolución final. |
| Expediente-2022-2-10-0000500 copia.pdf | 2022-2-10-0000500 | archivo | El expediente fue archivado sin perjuicio de ulterioridades debido a la falta de respuesta de la denunciante ante los requerimientos de aclaración. |
| Expediente-2022-2-10-0000500.pdf | 2022-2-10-0000500 | sin_resolucion | El expediente se encuentra en etapa de notificación al denunciado para que rinda aclaraciones, sin resolución final emitida. |
| Expediente-2022-2-10-0000549.pdf | 2022-2-10-0000549 | sin_resolucion | El expediente se encuentra en etapa de notificación a terceros para evacuación de vista, sin resolución final dictada. |
| Expediente-2023-2-10-0000069.pdf | 2023-2-10-0000069 | sin_resolucion | El texto proporcionado corresponde a la fase de recepción de la denuncia y notificación a los denunciados, sin contener una resolución final ni parte dispositiva. |
| Expediente-2023-2-10-0000182 copia.pdf | 2023-2-10-0000182 | sin_resolucion | El expediente se encuentra en etapa de notificación de vista a las partes conforme al informe jurídico, sin haber emitido resolución final. |
| Expediente-2023-2-10-0000182.pdf | 2023-2-10-0000182 | archivo | El Consejo Ejecutivo ordenó el archivo del expediente sin perjuicio, tras verificar que las partes adoptaron medidas para ajustar sus procedimientos y cumplir con la resolución previa. |
| Expediente-2023-2-10-0000222 (2).pdf | 2023-2-10-0000222 | sin_resolucion | El expediente se encuentra en trámite, habiéndose ordenado dar vista a la parte denunciada para que presente medios probatorios sobre la eliminación de datos, sin haberse emitido resolución final. |
| Expediente-2023-2-10-0000222 copia.pdf | 2023-2-10-0000222 | archivo | Se recomienda y ordena el archivo de las actuaciones por falta de méritos para continuar, conforme al art. 75 del Decreto N° [dato]. |
| Expediente-2023-2-10-0000222.VF.pdf | 2023-2-10-0000222 | sancion_apercibimiento | El Consejo Ejecutivo ordenó intimar a la parte denunciada a cumplir con la presentación de pruebas bajo apercibimiento de ulteriores sanciones por falta de respuesta previa. |
| Expediente-2023-2-10-0000254.pdf | 2023-2-10-0000254 | sin_resolucion | El expediente se encuentra en trámite, con notificación reciente a un nuevo interesado y sin resolución final dictada. |
| Expediente-2023-2-10-0000482 (1).pdf | 2023-2-10-0000482 | sancion_apercibimiento | Se intimó a los denunciados a finalizar la inscripción y actualización de las bases de datos en un plazo de 15 días, bajo apercibimiento de sanción por haber vencido el plazo anterior. |
| Expediente-2023-2-10-0000482.pdf | 2023-2-10-0000482 | sin_resolucion | El expediente se encuentra en etapa de informe jurídico que sugiere dar vista a los denunciados para aclaraciones sobre el estado de sus bases de datos, sin haber emitido resolución final. |
| Expediente-2023-2-10-0000484.pdf | 2023-2-10-0000484 | sin_resolucion | El expediente se encuentra en trámite, con vistas pendientes y aclaraciones solicitadas a las partes, sin haberse dictado resolución final. |
| Expediente-2023-2-10-0000512 copia.pdf | 2023-2-10-0000512 | archivo | No existen elementos que ameriten la imposición de sanción, por lo que se recomienda el archivo de las presentes actuaciones. |
| Expediente-2023-2-10-0000512.pdf | 2023-2-10-0000512 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera, sin resolución final dictada. |
| Expediente-2023-2-10-0000569 (1).pdf | 2023-2-10-0000569 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera, sin resolución final emitida. |
| Expediente-2023-2-10-0000569.pdf | 2023-2-10-0000569 | archivo | Se recomienda y ordena el archivo sin perjuicio por falta de méritos para continuar con la denuncia, dado que la denunciante no aportó pruebas tras ser requerida. |
| Expediente-2024-2-10-0000007-2.pdf | 2024-2-10-0000007 | sin_resolucion | El expediente se encuentra en trámite, habiéndose otorgado vista a los denunciados para que presenten documentación y aclaraciones, sin haberse emitido resolución final. |
| Expediente-2024-2-10-0000007.pdf | 2024-2-10-0000007 | sin_resolucion | El expediente se encuentra en estado de espera tras notificar al denunciado y reiterar la notificación por falta de respuesta, sin haber emitido resolución final. |
| Expediente-2024-2-10-0000172.pdf | 2024-2-10-0000172 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera de aclaraciones del denunciado, sin resolución final emitida. |
| Expediente-2025-2-10-0000028.pdf | 2025-2-10-0000028 | sin_resolucion | El expediente se encuentra en trámite administrativo, requiriéndose la regularización de timbres profesionales antes de continuar con el análisis del caso. |
| Expediente-2025-2-10-0000264 (1).pdf | 2025-2-10-0000264 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera de respuesta del denunciado, sin resolución final emitida. |
| Expediente-2025-2-10-0000264 (2).pdf | 2025-2-10-0000264 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera de respuesta del denunciado, sin resolución final emitida. |
| Expediente-2025-2-10-0000264.pdf | 2025-2-10-0000264 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera de respuesta del denunciado, sin resolución final emitida. |
| Expediente-2025-2-10-0000608.pdf | 2025-2-10-0000608 | sin_resolucion | El expediente se encuentra en trámite, con vista otorgada a la denunciada para aportar pruebas documentales y no se ha emitido resolución final. |
| Expediente-2025-2-10-0000609 (1).pdf | 2025-2-10-0000609 | sin_resolucion | El expediente se encuentra en trámite, con vista concedida a la parte denunciada para aclarar datos y firma financiera, sin resolución final. |
| Expediente-2025-2-10-0000609.pdf | 2025-2-10-0000609 | sin_resolucion | El expediente se encuentra en trámite, con vista concedida a la parte denunciada para aclarar datos y firma financiera, sin resolución final. |
| Expediente-2025-2-10-0000613.pdf | 2025-2-10-0000613 | sin_resolucion | El expediente se encuentra en trámite, habiéndose ordenado dar vista a las partes para que realicen descargos y aporten pruebas ante contradicciones detectadas. |
| Expediente-2025-2-10-0000704.pdf | 2025-2-10-0000704 | sin_resolucion | El expediente se encuentra en trámite, con vista otorgada a la parte denunciada para acreditar el origen de los datos personales. |
| Expediente-2025-2-10-0000816.pdf | 2025-2-10-0000816 | sin_resolucion | El texto proporcionado corresponde a la evacuación de vista y requerimientos probatorios, no a la resolución final del expediente. |
| Expediente-2026-2-10-0000046.pdf | 2026-2-10-0000046 | sin_resolucion | El expediente se encuentra en trámite, con vista conferida a la parte denunciada para que se pronuncie sobre las alegaciones de la denunciante, sin haberse emitido resolución final. |
| Expediente-2026-2-10-0000168 (1).pdf | 2026-2-10-0000168 | sin_resolucion | El expediente se encuentra en trámite, habiéndose ordenado dar vista a la parte denunciada para su descargo, sin que exista una resolución final. |
| Expediente-2026-2-10-0000168 (2).pdf | 2026-2-10-0000168 | sin_resolucion | El expediente se encuentra en trámite, habiéndose ordenado dar vista a la parte denunciada para su descargo, sin que exista una resolución final. |
| Expediente-2026-2-10-0000168.pdf | 2026-2-10-0000168 | sin_resolucion | El expediente se encuentra en trámite, habiéndose ordenado dar vista a la parte denunciada para su descargo, sin que exista una resolución final. |
| Expediente-2026-2-10-0000184.pdf | 2026-2-10-0000184 | sin_resolucion | El expediente se encuentra en trámite, habiéndose ordenado dar vista al denunciado para que presente aclaraciones, sin haberse emitido resolución final. |
| Expediente-2026-2-10-0000199.pdf | 2026-2-10-0000199 | sin_resolucion | El expediente se encuentra en etapa inicial de tramitación, con vista solicitada al denunciado y sin resolución final emitida. |
| Expediente-2026-2-10-0000277 (1).pdf | 2026-2-10-0000277 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera de respuesta del denunciado, sin resolución final emitida. |
| Expediente-2026-2-10-0000277.pdf | 2026-2-10-0000277 | sin_resolucion | El expediente se encuentra en etapa de notificación y espera de respuesta del denunciado, sin resolución final emitida. |
| Expediente-2026-2-10-0000330.pdf | 2026-2-10-0000330 | sin_resolucion | El expediente se encuentra en etapa de notificación y vista al denunciado, sin resolución final emitida. |
| Expediente-2026-2-10-0000380.pdf | 2026-2-10-0000380 | sin_resolucion | El expediente se encuentra en etapa de instrucción, habiéndose ordenado dar vista al responsable para que emita su posición antes de dictarse resolución final. |
| Expediente-VISTA.29.11.2022. copia 2.pdf | 2022-2-10-0000329 | sin_resolucion | El expediente se encuentra en etapa de tramitación administrativa, solicitando a la parte denunciante que proporcione nuevos medios de contacto para notificar al denunciado, sin haberse emitido resolución final. |
| Expediente. Final-2022-2-10-0000178.pdf | 2022-2-10-0000178 | sin_resolucion | El expediente se encuentra en trámite, con vistas pendientes por evacuar por parte de las partes denunciadas. |
| Expediente.3-2023-2-10-0000182 copia 2.pdf | 2023-2-10-0000182 | sin_resolucion | El expediente se encuentra en trámite administrativo pendiente de intimación al interesado por falta de respuesta oportuna, sin haberse dictado resolución final. |
| informe bimestral.pdf | sin_id | sin_resolucion | El texto proporcionado no contiene una parte dispositiva ni resolución judicial. |
| Informe Juridico Nº 15.pdf | 2022-2-10-0000178 | sancion_apercibimiento | Se ordena a las empresas ajustar sus procesos para garantizar la eliminación de datos personales de sus bases, conforme a la Ley de Protección de Datos Personales. |
| Informe Juridico. Expediente-2021-2-10-0000430-2.pdf | 2021-2-10-0000430 | sin_resolucion | El texto proporcionado contiene caracteres corruptos e ilegibles, impidiendo la identificación de la parte dispositiva. |
| Informe Jurídico. Exp.2021-2-10-0000204 2.pdf | 2021-2-10-0000204 | archivo | Se considera informe y se archiva sin perjuicio previa vista a las partes, al no existir reparos respecto al registro realizado. |
| informe Jurídico.pdf | 2022-2-10-0000369 | archivo | Se dispuso el archivo del expediente tras notificar al denunciado la indicación de realizar ajustes en sus procesos para evitar la reiteración del hecho. |
| Informe_Auditoria_Expediente_381-199-2021.pdf | sin_id | sin_resolucion | El documento es un informe de auditoría procesal que analiza la duración y carga de trabajo del expediente, indicando que el proceso se encuentra en estudio ante el Tribunal de Apelaciones y que la sentencia definitiva aún no ha sido dictad |
| Resolución final.pdf | sin_id | archivo | Se archiva el expediente por no cumplir con los artículos de la ley de responsabilidad civil y por falta de cumplimiento de requisitos formales. |

## Tabla B — Por expediente único

| expediente_id | n_variantes | resultado_consolidado | favorable | tiene_contestacion | conflicto | variante_que_aporto_resolucion |
|---|---|---|---|---|---|---|
| 2021-2-10-0000204 | 2 | archivo | sí | no | no | Informe Jurídico. Exp.2021-2-10-0000204 2.pdf |
| 2021-2-10-0000309 | 3 | sin_resolucion | no | sí | no |  |
| 2021-2-10-0000426 | 1 | sin_resolucion | no | no | no |  |
| 2021-2-10-0000430 | 2 | sin_resolucion | no | no | no |  |
| 2022-2-10-0000170 | 1 | sin_resolucion | no | no | no |  |
| 2022-2-10-0000178 | 3 | sancion_apercibimiento | no | sí | no | Informe Juridico Nº 15.pdf |
| 2022-2-10-0000329 | 4 | archivo | sí | sí | no | Expediente-2022-2-10-0000329.pdf |
| 2022-2-10-0000369 | 2 | archivo | sí | no | no | informe Jurídico.pdf |
| 2022-2-10-0000413 | 1 | archivo | sí | sí | no | Expediente-2022-2-10-0000413.pdf |
| 2022-2-10-0000452 | 2 | sin_resolucion | no | no | no |  |
| 2022-2-10-0000500 | 2 | archivo | sí | no | no | Expediente-2022-2-10-0000500 copia.pdf |
| 2022-2-10-0000549 | 1 | sin_resolucion | no | no | no |  |
| 2023-2-10-0000069 | 1 | sin_resolucion | no | no | no |  |
| 2023-2-10-0000182 | 3 | archivo | sí | sí | no | Expediente-2023-2-10-0000182.pdf |
| 2023-2-10-0000222 | 3 | conflicto: archivo, sancion_apercibimiento | no | sí | sí | Expediente-2023-2-10-0000222 copia.pdf, Expediente-2023-2-10-0000222.VF.pdf |
| 2023-2-10-0000254 | 1 | sin_resolucion | no | no | no |  |
| 2023-2-10-0000482 | 2 | sancion_apercibimiento | no | sí | no | Expediente-2023-2-10-0000482 (1).pdf |
| 2023-2-10-0000484 | 1 | sin_resolucion | no | sí | no |  |
| 2023-2-10-0000512 | 2 | archivo | sí | no | no | Expediente-2023-2-10-0000512 copia.pdf |
| 2023-2-10-0000569 | 2 | archivo | sí | no | no | Expediente-2023-2-10-0000569.pdf |
| 2024-2-10-0000007 | 2 | sin_resolucion | no | sí | no |  |
| 2024-2-10-0000172 | 1 | sin_resolucion | no | no | no |  |
| 2025-2-10-0000028 | 1 | sin_resolucion | no | sí | no |  |
| 2025-2-10-0000264 | 3 | sin_resolucion | no | no | no |  |
| 2025-2-10-0000608 | 1 | sin_resolucion | no | sí | no |  |
| 2025-2-10-0000609 | 2 | sin_resolucion | no | sí | no |  |
| 2025-2-10-0000613 | 1 | sin_resolucion | no | sí | no |  |
| 2025-2-10-0000704 | 1 | sin_resolucion | no | sí | no |  |
| 2025-2-10-0000816 | 1 | sin_resolucion | no | sí | no |  |
| 2026-2-10-0000046 | 1 | sin_resolucion | no | sí | no |  |
| 2026-2-10-0000168 | 3 | sin_resolucion | no | no | no |  |
| 2026-2-10-0000184 | 1 | sin_resolucion | no | no | no |  |
| 2026-2-10-0000199 | 1 | sin_resolucion | no | no | no |  |
| 2026-2-10-0000277 | 2 | sin_resolucion | no | no | no |  |
| 2026-2-10-0000330 | 1 | sin_resolucion | no | no | no |  |
| 2026-2-10-0000380 | 1 | sin_resolucion | no | no | no |  |

## Sin ID

| nombre | resultado | identificadores_hallados |
|---|---|---|
| Expediente VISTA. 29.11.22 copia.pdf | archivo | tipo: vista |
| informe bimestral.pdf | sin_resolucion | tipo: informe bimestral |
| Informe_Auditoria_Expediente_381-199-2021.pdf | sin_resolucion | tipo: informe auditoria, 381-199-2021, 381-199/2021 |
| Resolución final.pdf | archivo | tipo: resolucion final |

## Resumen

| métrica | valor |
|---|---|
| archivos físicos | 66 |
| expedientes únicos identificados | 36 |
| favorables totales | 8 |
| favorables con contestación | 3 |
| con conflicto | 1 |
| archivos sin_id | 4 |
| expedientes sin_resolucion | 25 |
| resultado absolucion | 0 |
| resultado archivo | 8 |
| resultado desestimacion | 0 |
| resultado observacion | 0 |
| resultado otro | 0 |
| resultado sancion_apercibimiento | 2 |
| resultado sancion_multa | 0 |
| resultado sin_resolucion | 25 |
