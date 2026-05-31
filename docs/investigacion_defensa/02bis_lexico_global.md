# Re-búsqueda léxica global tolerante en `resoluciones_urcdp`

Fecha de auditoría: 2026-05-29

Alcance: las 1132 resoluciones activas (`deleted_at IS NULL`) de `resoluciones_urcdp`, sin filtro de `tema`.

Método: búsquedas `~*` de PostgreSQL con patrones tolerantes a mayúsculas/minúsculas y, cuando aplica, a tildes. Antes de extraer snippets, el texto se normaliza reemplazando saltos de línea y tabs por espacios para reducir falsos negativos por corte de PDF.

Limitación técnica explícita: los patrones pedidos usan `\s+`, lo que tolera saltos de línea si se consulta el texto crudo. Para snippets usé texto normalizado. No apliqué unaccent global porque la extensión no fue verificada y porque los patrones ya cubren variantes principales con `[eé]`, `[ií]`, `[oó]`, etc.

## Fase 1 — Búsquedas léxicas globales

## Grupo A — Interés legítimo y sus variantes

### `inter[eé]s\s+leg[ií]timo`

Etiqueta operativa: `interes legitimo`

Total de resoluciones: **108**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 53 |
| salud | 8 |
| comunicacion_datos | 7 |
| datos_sensibles | 6 |
| dictamen_general | 6 |
| transferencia_internacional | 5 |
| derecho_acceso | 4 |
| laboral | 3 |
| clearing | 2 |
| marketing | 2 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| dictamen | 30 |
| observacion | 22 |
| vista_previa | 18 |
| archivo | 16 |
| absolucion | 8 |
| sancion_multa | 5 |
| otro | 4 |
| derivacion | 2 |
| aprobacion | 1 |
| autorizacion | 1 |
| sancion_apercibimiento | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1/009 | 2009 | transparencia | observacion | anteproyecto de Ley,  no vulnera la LPDP, en tanto se cumplen acumulativamente los requisitos que  reclama la norma, esto es, el interés legítimo del emisor y del destinatario y la  excepción del previo consentimiento informado (artículos 9° y 17).   III- Que el interés legítimo del emisor y del de |
| 14/009 | 2009 | consentimiento | absolucion | sión al item inmediato anterior)  contiene también otros deberes y previsiones que no se compadecen con la  pretendida solicitud: interés legítimo del emisor y del destinatario (remisión a  Considerandos II a V de este Dictamen); cumplimiento de fines relacionados a  esos intereses, no a otros (remi |
| 15/009 | 2009 | consentimiento | absolucion | personales  objeto de tratamiento solo podrán ser comunicados para el cumplimiento de  los fines directamente relacionados con el interés legítimo del emisor y del  destinatario y con el previo consentimiento del titular de los Datos, al que se  le debe informar sobre la finalidad de la comunicación |
| 2/009 | 2009 | laboral | vista_previa | ación de datos de acuerdo a lo  previsto en el art. 17 de la Ley N°  18.331 y por tanto es  necesario analizar la   existencia de interés legítimo. Que respecto al interés del emisor se podría  inferir que podría ser necesario  a efectos de lograr la mayor transparencia en  la gestión del Ministerio |
| 63/009 | 2009 | inscripcion_bd | vista_previa | 8-2008); y su comunicación a terceros  procede exclusivamente para el cumplimiento de los fines directamente relacionados con  el interés legítimo del emisor y el destinatario, con previo consentimiento del titular de los  datos, al que se debe informar la finalidad apuntada, identificando al destin |

### `inter[eé]s\s+del\s+emisor`

Etiqueta operativa: `interes del emisor`

Total de resoluciones: **5**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 2 |
| datos_sensibles | 2 |
| laboral | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| vista_previa | 3 |
| archivo | 1 |
| dictamen | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 2/009 | 2009 | laboral | vista_previa | evisto en el art. 17 de la Ley N°  18.331 y por tanto es  necesario analizar la   existencia de interés legítimo. Que respecto al interés del emisor se podría  inferir que podría ser necesario  a efectos de lograr la mayor transparencia en  la gestión del Ministerio.   ATENTO:  A lo precedentemente |
| 11/013 | 2013 | consentimiento | archivo | ue los datos personales objeto de tratamiento  sólo podrán ser comunicados para el cumplimiento de los fines relacionados  con el interés del emisor y del destinatario, y el consentimiento no será  necesario cuando así lo disponga una Ley de interés general y en los  supuestos del art. 9.        IV- |
| 11/023 | 2023 | consentimiento | vista_previa | n ese marco, la comunicación de datos regulada por el artículo 17 de la Ley N° 18.331, de 11 de Agosto de 2008 se justifica en el interés del emisor y el destinatario, en base a un previo consentimiento otorgado por el titular mediante la suscripción de la documentación necesaria para la obtención d |
| 10/009 | 2024 | datos_sensibles | vista_previa | tículo 17 de la Ley N° 18.331, corresponde estar a los presupuestos que esta indica, es decir, consentimiento o excepciones, y un interés del emisor y el destinatario del dato para su comunicación. ATENTO: A lo expuesto e informado, El Consejo Ejecutivo de la Unidad de la Unidad Reguladora y de Cont |
| 89/2016 | 2025 | datos_sensibles | dictamen | es. En el caso de la consulta existe una comunicación de datos personales sin encontrarse justificado o legitimado debidamente el interés del emisor y del destinatario, en el caso de la Intendencia descarta la necesidad de su acreditación y en el caso de Family Search lo funda en su propio interés d |

### `inter[eé]s\s+del\s+destinatario`

Etiqueta operativa: `interes del destinatario`

Total de resoluciones: **2**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 1 |
| transferencia_internacional | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| dictamen | 1 |
| observacion | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 7/012 | 2012 | consentimiento | observacion | anto al interés legítimo del emisor éste se verifica en que el  trabajador desea acceder al subsidio por enfermedad. A su vez, el interés del  destinatario radica en cumplir las funciones asignadas por Ley. Atento a ello, se  considera que la comunicación de datos es legítima, cumpliéndose con todos |
| 4/2019 | 2020 | transferencia_internacional | dictamen | rio, además del consentimiento o alguna de sus excepciones. En el caso de la consulta no se encuentra justificado o legitimado el interés del destinatario, que publicaría y pondría a disposición de terceros, determinados datos personales de ciudadanos uruguayos. IV. Que la transferencia internaciona |

### `inter[eé]s\s+del\s+acreedor`

Etiqueta operativa: `interes del acreedor`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `emisor\s+y\s+(?:del\s+)?destinatario`

Etiqueta operativa: `emisor y destinatario`

Total de resoluciones: **90**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 44 |
| comunicacion_datos | 8 |
| datos_sensibles | 8 |
| dictamen_general | 6 |
| transferencia_internacional | 6 |
| salud | 5 |
| clearing | 2 |
| laboral | 2 |
| normativa_general | 2 |
| transparencia | 2 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| dictamen | 27 |
| vista_previa | 16 |
| observacion | 15 |
| archivo | 14 |
| absolucion | 7 |
| otro | 5 |
| derivacion | 3 |
| sancion_multa | 2 |
| autorizacion | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1/009 | 2009 | transparencia | observacion | no vulnera la LPDP, en tanto se cumplen acumulativamente los requisitos que  reclama la norma, esto es, el interés legítimo del emisor y del destinatario y la  excepción del previo consentimiento informado (artículos 9° y 17).   III- Que el interés legítimo del emisor y del destinatario surgen de |
| 14/009 | 2009 | consentimiento | absolucion | o anterior)  contiene también otros deberes y previsiones que no se compadecen con la  pretendida solicitud: interés legítimo del emisor y del destinatario (remisión a  Considerandos II a V de este Dictamen); cumplimiento de fines relacionados a  esos intereses, no a otros (remisión al principio de |
| 15/009 | 2009 | consentimiento | absolucion | tratamiento solo podrán ser comunicados para el cumplimiento de  los fines directamente relacionados con el interés legítimo del emisor y del  destinatario y con el previo consentimiento del titular de los Datos, al que se  le debe informar sobre la finalidad de la comunicación e identificar al  de |
| 8/009 | 2009 | seguridad_informatica | absolucion | de  tratamiento solo podrán ser comunicados para el cumplimiento de fines directamente  relacionados con el interés legítimo del emisor y del destinatario y con el previo  consentimiento del titular de los datos, al que se le debe informar sobre la finalidad  de la comunicación e identificar al des |
| 9/009 | 2009 | consentimiento | observacion | tratamiento solo podrán ser comunicados para el cumplimiento de los fines  directamente relacionados con el interés legítimo del emisor y del destinatario y con  el previo consentimiento del titular de los datos, al que se le debe informar sobre la  finalidad de la comunicación e identificar al des |

### `inter[eé]s\s+leg[ií]timo\s+superior`

Etiqueta operativa: `interes legitimo superior`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `inter[eé]s\s+vital`

Etiqueta operativa: `interes vital`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

## Grupo B — Referencias normativas clave para defensa

### `art[íi]culo\s+17|art\.\s*17\b`

Etiqueta operativa: `articulo 17`

Total de resoluciones: **159**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 71 |
| datos_sensibles | 14 |
| comunicacion_datos | 11 |
| inscripcion_bd | 9 |
| transferencia_internacional | 9 |
| salud | 8 |
| dictamen_general | 5 |
| clearing | 4 |
| seguridad_publica | 4 |
| financiero | 3 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| dictamen | 37 |
| archivo | 35 |
| observacion | 30 |
| vista_previa | 24 |
| otro | 10 |
| absolucion | 6 |
| sancion_multa | 5 |
| derivacion | 3 |
| rechazo_recurso | 3 |
| sancion_apercibimiento | 3 |
| autorizacion | 2 |
| <NULL> | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 104/009 | 2009 | inscripcion_bd | rechazo_recurso | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la pu |
| 105/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la pu |
| 121/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la pu |
| 122/009 | 2009 | inscripcion_bd | rechazo_recurso | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la pu |
| 123/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la pu |

### `art[íi]culo\s+22|art\.\s*22\b`

Etiqueta operativa: `articulo 22`

Total de resoluciones: **19**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| cobranza | 9 |
| comunicacion_datos | 2 |
| marketing | 2 |
| clearing | 1 |
| datos_sensibles | 1 |
| financiero | 1 |
| inscripcion_bd | 1 |
| normativa_general | 1 |
| salud | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 5 |
| dictamen | 4 |
| observacion | 3 |
| sancion_apercibimiento | 2 |
| sancion_multa | 2 |
| absolucion | 1 |
| aprobacion | 1 |
| vista_previa | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 28/009 | 2009 | datos_sensibles | absolucion | revocación, confirmándose el acto impugnado por resultar ajustado a derecho y  debidamente motivado.    CONSIDERANDO: I) Que el Artículo 22 de la Ley Nº 18.331 del 11 de Agosto de  2008 regula todo lo concerniente a “datos relativos a la actividad comercial o  crediticia”, objeto de registro y tra |
| 71/009 | 2009 | cobranza | archivo | con la  denunciante que se le explicó el procedimiento de ingreso al Registro que su  actuación se ajustó a lo preceptuado en el artículo 22 de la Ley Nº 18.331, de  11 de agosto de 2008, de Protección de Datos y Acción de Habeas Data  (LPDP), que se le solicitó a la empresa documentación probatori |
| 1212/010 | 2010 | cobranza | archivo | formalizar informes objetivos de  carácter comercial,  quedando inserta tal actividad, dentro de los cometidos establecidos en el artículo 22  de la Ley N° 18.331.          IV) En la especie, no existió  violación al régimen de protección  de datos, al amparo de las previsiones contenidas en la Ley |
| 1176/011 | 2011 | cobranza | archivo | denunciada y a CC a fin de que se expidan sobre la legitimidad del registro de  la deuda y su plazo, conforme lo previsto por el artículo 22 de la Ley No.  18.331, de 11 de agosto de 2011, de Protección de Datos Personales y Acción  de Habeas Data (LPDP), evacuándolas en tiempo y forma.          II |
| 5/011 | 2011 | clearing | archivo | NDO: I.- La Ley N° 18.331, de Protección de Datos Personales y  Acción de Habeas Data, de 11 de agosto de 2008 (LPDP) prevé en el artículo  22 que "Los datos personales relativos a obligaciones de carácter comercial de  personas físicas solo podrán estar registrados por un plazo de cinco años  conta |

### `art[íi]culo\s+9|art\.\s*9\b`

Etiqueta operativa: `articulo 9`

Total de resoluciones: **184**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 83 |
| marketing | 21 |
| datos_sensibles | 10 |
| comunicacion_datos | 9 |
| dictamen_general | 8 |
| videovigilancia | 8 |
| laboral | 6 |
| clearing | 4 |
| cobranza | 4 |
| normativa_general | 4 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| observacion | 47 |
| dictamen | 41 |
| vista_previa | 23 |
| archivo | 22 |
| sancion_apercibimiento | 18 |
| otro | 12 |
| absolucion | 8 |
| sancion_multa | 5 |
| derivacion | 4 |
| autorizacion | 1 |
| intimacion | 1 |
| <NULL> | 1 |
| recomendacion | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 11/009 | 2009 | dictamen_general | dictamen | iento del titular (nombres y apellidos, documento de identidad,  nacionalidad y fecha de nacimiento).  IV)  Que el literal b) del artículo 9 establece que no es necesario recabar el  previo consentimiento informado cuando se está ante el “ejercicio de funciones      propias de los Poderes del Estado |
| 15/009 | 2009 | consentimiento | absolucion | los datos, puesto que  la conjunción copulativa “y” así lo indica. Dicha disposición se ve  complementada, por lo previsto en el artículo 9°de la LPDP que excepciona  del previo consentimiento al titular cuando “se recaban para el ejercicio de  funciones propias de los poderes del Estado o en virtu |
| 16/009 | 2009 | telecomunicaciones | vista_previa | titular del servicio, no así en el  caso de las personas jurídicas, que está incluido expresamente dentro de las  excepciones del artículo 9°, literal C) de la LPDP.    III)  Que hasta la sanción de la LPDP consuetudinariamente  las guías telefónicas fueron consideradas fuentes públicas de informaci |
| 18/009 | 2009 | consentimiento | dictamen | se deberá recabar el previo  consentimiento de los titulares de los servicios telefónicos, de acuerdo con lo  preceptuado por el artículo 9° de la LPDP.            ATENTO: A lo expuesto, al informe incorporado a fs. 7 y a lo previsto por las  disposiciones legales citadas,     LA UNIDAD REGULADORA |
| 20/009 | 2009 | consentimiento | absolucion | s o jurídicas determinadas o  determinables”, incluyéndose por ende la cédula de identidad como dato personal.         II) Que el artículo 9° de la LPDP que regula el principio del previo  consentimiento informado, dispone que el tratamiento de datos personales será lícito  cuando el titular hubiere |

### `art[íi]culo\s+7|art\.\s*7\b`

Etiqueta operativa: `articulo 7`

Total de resoluciones: **76**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 23 |
| cobranza | 9 |
| datos_sensibles | 5 |
| videovigilancia | 5 |
| otro | 4 |
| clearing | 3 |
| derecho_rectificacion | 3 |
| inscripcion_bd | 3 |
| salud | 3 |
| transferencia_internacional | 3 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 17 |
| observacion | 16 |
| sancion_apercibimiento | 12 |
| vista_previa | 8 |
| dictamen | 7 |
| otro | 5 |
| sancion_multa | 5 |
| <NULL> | 2 |
| absolucion | 1 |
| aprobacion | 1 |
| autorizacion | 1 |
| establecimiento_requisitos | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 130/009 | 2009 | datos_sensibles | observacion | ciante, dato que a la luz de las disposiciones de la LPDP, resulta  excesivo en relación con la finalidad para la cual se obtuvo (artículo 7º LPDP)  IV) Que no obstante lo anterior, una vez denunciada la situación, la  CJPPU tomó las medidas correspondientes, procediendo a la inmediata supresión  de |
| 169/009 | 2009 | inscripcion_bd | otro | ro de la cantidad de personas o titulares que  hayan ejercido el derecho de acceso.  ATENTO:  A lo expuesto y lo dispuesto por el artículo 72 de la Constitución de la República,  artículos 28, 29 y 31 de la Ley N° 18.331 y del Decreto N° 414/009.    El Consejo Ejecutivo de la Unidad Reguladora y de |
| 67/009 | 2009 | clearing | sancion_apercibimiento | a aceptación tácita del error que cometieron.    IV) Otorgada nueva vista al Clearing de Informes, en mérito a lo previsto  en el artículo 76 del Decreto 500/991 (fs. 32 vto.), fue evacuada en tiempo y forma.    En lo medular, reiteró argumentos expresados en la anterior evacuación  de vista, adujo |
| 10/010 | 2010 | videovigilancia | archivo | ponderación resulte de mayor relevancia la seguridad pública.        d. De acuerdo con el principio de veracidad  contenido en el artículo 7° de la  LPDP, los sistemas de videovigilancia deben ser subsidiarios y sólo pueden ser  utilizados cuando no exista otro medio menos lesivo de la intimidad de |
| 1650/010 | 2010 | inscripcion_bd | archivo | o de acceso de acuerdo con lo  previsto en el artículo 14 de la Ley N° 18.331.      ATENTO: A lo expuesto y lo establecido por el artículo 72 de la Constitución de la  República, artículos 28, 29 y 31 de la Ley N° 18.331.      El Consejo Ejecutivo de la Unidad Reguladora y de Control de Datos |

### `Ley\s+(?:N[º°]?\s*)?18[.\s]?331`

Etiqueta operativa: `Ley 18.331`

Total de resoluciones: **970**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 250 |
| inscripcion_bd | 103 |
| transferencia_internacional | 91 |
| marketing | 86 |
| videovigilancia | 69 |
| datos_sensibles | 48 |
| otro | 36 |
| cobranza | 34 |
| salud | 29 |
| dictamen_general | 25 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| observacion | 206 |
| archivo | 178 |
| dictamen | 118 |
| sancion_apercibimiento | 94 |
| vista_previa | 91 |
| otro | 80 |
| sancion_multa | 51 |
| autorizacion | 38 |
| absolucion | 29 |
| derivacion | 15 |
| designacion | 14 |
| toma_conocimiento | 11 |
| <NULL> | 9 |
| aprobacion | 7 |
| intimacion | 7 |
| inscripcion | 6 |
| rechazo_recurso | 5 |
| establecimiento_requisitos | 4 |
| recomendacion | 3 |
| sancion_observacion | 2 |
| rectificacion | 1 |
| sancion_clausura | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 2023/01 |  | delegado_proteccion | observacion | 020, de 17 de febrero de 2020, en una serie de casos que presenta ante esta Unidad. II. Que se debe recordar que el art. 12 de la Ley N° 18.331, de 11 de agosto de 2008, fue modificado por el art. 39 de la Ley N° 19.670, de 15 de octubre de 2018, reconociendo el principio de “responsabilidad proacti |
| 10/009 | 2009 | inscripcion_bd | vista_previa | sicas en el ejercicio de  actividades  exclusivamente  personales o domésticas. Bases de  Datos comprendidas en el art. 22 de  la Ley N° 18.331.  VISTO: estos obrados en los cuales  UNION CAPITAL AFAP S.A formula consulta.   RESULTANDO:  Que, en efecto, en oportunidad de evacuar las observaciones co |
| 1/009 | 2009 | transparencia | observacion | ue están al día con sus  obligaciones.   ATENTO:  A lo expuesto y lo dispuesto por los artículos 8º, 9º, 17, 34 literal g)  de la Ley Nº 18.331; artículo 663 de la Ley Nº 16.170 y artículo 47 del Código  Tributario,   LA UNIDAD REGULADORA Y DE CONTROL DE DATOS PERSONALES  DICTAMINA:          1) Expe |
| 104/009 | 2009 | inscripcion_bd | rechazo_recurso | e inscripción de Bases de Datos formulada por el  Centro Comercial e Industrial de Rosario  .    CONSIDERANDO:          I) Que la Ley N° 18.331 de Protección de Datos Personales y  Acción de Habeas Data, de 11 de agosto de 2008, establece en el artículo 29 que   “Toda base de datos pública o privada |
| 105/009 | 2009 | inscripcion_bd | archivo | de inscripción de Bases de Datos formulada por el  Centro Comercial e Industrial de Soriano.    CONSIDERANDO:          I) Que la Ley N° 18.331 de Protección de Datos Personales y  Acción de Habeas Data, de 11 de agosto de 2008, establece en el artículo 29 que   “Toda base de datos pública o privada |

### `Decreto\s+414`

Etiqueta operativa: `Decreto 414`

Total de resoluciones: **15**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| inscripcion_bd | 5 |
| transferencia_internacional | 2 |
| datos_sensibles | 1 |
| dictamen_general | 1 |
| financiero | 1 |
| normativa_general | 1 |
| recurso_administrativo | 1 |
| seguridad_publica | 1 |
| telecomunicaciones | 1 |
| videovigilancia | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 4 |
| dictamen | 3 |
| otro | 3 |
| aprobacion | 1 |
| observacion | 1 |
| sancion_apercibimiento | 1 |
| sancion_multa | 1 |
| vista_previa | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 130/009 | 2009 | datos_sensibles | observacion | que personas físicas, empresas y  organismos públicos inscriban sus bases de datos, conforme lo dispuesto en el  artículo 17 del Decreto 414/009 -oportunidad en la cual la Unidad procederá a  realizar un control exhaustivo de la observancia de las disposiciones de la LPDP- no  resulta procedente la |
| 10/010 | 2010 | videovigilancia | archivo | u ámbito personal o doméstico de acuerdo con lo establecido en el artículo  3° literal a  de la LPDP y  artículo 15 literal b del Decreto 414/009, de 31 de  agosto de 2009.             c) Cuando se utilicen con fines periodísticos o de expresión artística o literaria,  realizándose un juicio de  pon |
| 1/010 | 2010 | inscripcion_bd | archivo | , de acuerdo con los criterios reglamentarios que se  establezcan.         III) Que en el ámbito reglamentario, el título III del Decreto  414/009, de 31 de agosto de 2009 que refiere al Régimen Registral establece como  documentos inscribibles en el Registro de Bases de Datos Personales de la URCDP |
| 4/010 | 2010 | dictamen_general | otro | Exp. 114/2009  Ref.  Consulta  sobre  si  procede  recabar  consentimiento  informado  de  clientes  anteriores a la Ley 18331 y Decreto 414/009      VISTO:  La consulta formulada con relación a si procede recabar el consentimiento informado  de personas físicas y jurídicas clientes de una Instituc |
| 5/010 | 2010 | inscripcion_bd | dictamen | , de acuerdo con los criterios reglamentarios que se  establezcan.         III) Que en el ámbito reglamentario, el título III del Decreto  414/009, de 31 de agosto de 2009 que refiere al Régimen Registral establece como  documentos inscribibles en el Registro de Bases de Datos Personales de la URCDP |

### `Convenio\s+108`

Etiqueta operativa: `Convenio 108`

Total de resoluciones: **6**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| actividad_institucional | 3 |
| consentimiento | 1 |
| seguridad_informatica | 1 |
| transferencia_internacional | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| designacion | 5 |
| archivo | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 17/018 | 2018 | actividad_institucional | designacion | n materia de protección de datos personales, y se  presentarán  las  consideraciones  generales  de  la  versión  modernizada del Convenio 108 y su Protocolo Adicional en un evento  especial a realizarse al finalizar la jornada del día 21 de junio.    II.  Que resulta altamente conveniente la presen |
| 31/022 | 2022 | seguridad_informatica | designacion | ado por el ex relator de privacidad de la ONU, Sr. Joe Canatacci, en el cual se discutirá sobre la aplicación del artículo 11 del Convenio 108 y aspectos de seguridad nacional, junto a otros representantes de los países miembros, academia y sociedad civil. RESULTANDO: I. Que en los eventos mencionad |
| 11/024 | 2024 | transferencia_internacional | designacion | nacional y regional. II.- Que en el caso de la conferencia “Computers, Privacy & Data Protection 2024”, el Comité Consultivo del Convenio 108 del Consejo de Europa ha organizado un panel vinculado a la aplicación de las cláusulas contractuales modelo como base para transferencias internacionales de |
| 2/024 | 2024 | actividad_institucional | designacion | tas a consideración del plenario, entre los que se encuentra la consideración del documento sobre excepciones a la aplicación del Convenio 108+, del que es relator el Dr. Gonzalo Sosa Barreto. 3. que la organización toma a su cargo los pasajes de ida y vuelta y viáticos para los miembros del Bureau. |
| 29/024 | 2024 | consentimiento | archivo | ha dicho, este derecho tiene reconocimiento constitucional y legal a nivel nacional, así como también internacional a través del Convenio 108 del Consejo de Europa, incorporado a nuestro ordenamiento jurídico por la Ley N° 19.030, de 27 de diciembre de 2012. III. Que lo antedicho no implica descono |

### `responsabilidad\s+proactiva`

Etiqueta operativa: `responsabilidad proactiva`

Total de resoluciones: **48**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 17 |
| datos_sensibles | 6 |
| salud | 5 |
| otro | 4 |
| transferencia_internacional | 3 |
| delegado_proteccion | 2 |
| derecho_acceso | 2 |
| financiero | 2 |
| laboral | 2 |
| videovigilancia | 2 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| observacion | 15 |
| dictamen | 9 |
| vista_previa | 8 |
| archivo | 6 |
| sancion_apercibimiento | 5 |
| otro | 2 |
| absolucion | 1 |
| inscripcion | 1 |
| sancion_multa | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 2023/01 |  | delegado_proteccion | observacion | 11 de agosto de 2008, fue modificado por el art. 39 de la Ley N° 19.670, de 15 de octubre de 2018, reconociendo el principio de “responsabilidad proactiva”, y medidas que deben adoptar los responsables y encargados de tratamiento. El artículo 40 de la Ley N° 19.670 establece la obligación de design |
| 2018/0448 | 2020 | financiero | dictamen | a información obtenida debe realizarse en todos los casos de conformidad con la Ley N° 18.331, considerando además las medidas de responsabilidad proactiva establecidas en el decreto N° 64/020, y en particular el artículo 17 de la ley indicada. ATENTO : a lo expuesto e informado, El Consejo Ejecutiv |
| 2/020 | 2020 | otro | archivo | veracidad (artículo 7°), finalidad (artículo 8°), consentimiento informado (artículo 9°) seguridad de los datos (artículo 10), y responsabilidad proactiva (artículo 12). También garantizarse el ejercicio de los derechos de los titulares de los datos (artículos 13 a 17, y cumplir las medidas previst |
| 2/020 | 2020 | salud | archivo | te, los restantes principios en materia de protección de datos, en especial los de veracidad, finalidad, seguridad de los datos y responsabilidad proactiva (artículos 7, 8, 10 y 12 de la Ley Nº 18.331). 4°. Publíquese y oportunamente archívese. Firmado por: Mag. Federico Monteverde Presidente del Co |
| 2/2019 | 2020 | comunicacion_datos | otro | e la Ley N° 18.438 (literal A del artículo 17 de la Ley N° 18.331). II. Que, no obstante lo indicado, se deben adoptar medidas de responsabilidad proactiva en aplicación del artículo 12 de la Ley N° 18.331, en la redacción dada por el artículo 39 de Ley N° 19.670, de 15 de octubre de 2018. En ese se |

## Grupo C — Conceptos sustantivos del régimen

### `proporcional\w*`

Etiqueta operativa: `proporcional`

Total de resoluciones: **62**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 19 |
| videovigilancia | 9 |
| normativa_general | 5 |
| datos_sensibles | 4 |
| dictamen_general | 4 |
| inscripcion_bd | 3 |
| marketing | 3 |
| salud | 3 |
| seguridad_publica | 3 |
| educacion | 2 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| observacion | 17 |
| dictamen | 11 |
| archivo | 9 |
| sancion_multa | 5 |
| vista_previa | 5 |
| otro | 4 |
| sancion_apercibimiento | 3 |
| establecimiento_requisitos | 2 |
| absolucion | 1 |
| aprobacion | 1 |
| desistimiento | 1 |
| inscripcion | 1 |
| intimacion | 1 |
| sancion_clausura | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 11/009 | 2009 | dictamen_general | dictamen | que se le darán a los datos personales.  VI)  Que por cierto en la ejecución del Convenio se deberán aplicar los  principios de proporcionalidad, reserva y seguridad.    ATENTO: A lo establecido en la LPDP y a  lo precedentemente expuesto,    El Consejo Ejecutivo de la Unidad Reguladora y de Contr |
| 36/009 | 2009 | normativa_general | archivo | tes en los ambientes digitales.     2. Toda medida que implique control de las comunicaciones tiene que respetar el  principio de proporcionalidad por tanto se debe determinar que la misma tiene como  fin la protección y garantía de derechos que es adecuada al fin perseguido y que no  existe otra me |
| 7/009 | 2009 | consentimiento | vista_previa | onstando en dichos expedientes ninguna referencia a la  publicación en la web de éstos.      III)  Que de acuerdo al principio de proporcionalidad se considera  desproporcionado publicar in totum los expedientes llevados por la Junta.  IV)  Que se debe considerar la necesidad de recabar el previo  c |
| 10/010 | 2010 | videovigilancia | observacion | imiento de todos los principios de la protección de datos personales, y entre ellos, el principio de veracidad en su vertiente de proporcionalidad, por el cual los datos personales no deben ser excesivos en su tratamiento (art. 7° de la Ley). VI . Que se debe agregar que en este ámbito estamos ante |
| 16/010 | 2010 | datos_sensibles | dictamen | a normativamente por una serie  de principios y criterios jurídicos de obligatorio respeto, entre otros el de finalidad, y  el de proporcionalidad (adecuación, ecuanimidad, ponderación). II) Que tratándose de datos relativos a experiencia y referencias laborales para el  cargo,  estamos  ante  datos |

### `(?:adecuad\w+).{0,40}no\s+excesiv\w+`

Etiqueta operativa: `adecuados no excesivos`

Total de resoluciones: **13**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 4 |
| salud | 2 |
| comunicacion_datos | 1 |
| dictamen_general | 1 |
| educacion | 1 |
| <NULL> | 1 |
| otro | 1 |
| seguridad_informatica | 1 |
| videovigilancia | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 3 |
| dictamen | 2 |
| vista_previa | 2 |
| absolucion | 1 |
| <NULL> | 1 |
| observacion | 1 |
| otro | 1 |
| sancion_apercibimiento | 1 |
| sancion_multa | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 8/009 | 2009 | seguridad_informatica | absolucion | te los principios de finalidad, veracidad, seguridad y reserva consagrados en  la LPDP. Así, los datos que se recojan deberán ser adecuados, ecuánimes y no  excesivos en relación con la finalidad; no podrán ser utilizados para finalidades  distintas o incompatibles con las que motivaron su recolecci |
| 11/010 | 2010 | consentimiento | vista_previa | la recolección y en el  tratamiento de los datos deberá observarse el principio de veracidad, permitiendo  que  los  datos  sean  adecuados,  ecuánimes  y  no  excesivos  en  relación  con  la  finalidad para la cual se obtuvieron; que se cumpla con el resto de los principios  generales expuestos de |
| 726/010 | 2010 | otro | otro | able a los concursos. En ese sentido, el artículo 14  regula el derecho de acceso. Además prevé que los datos deben ser veraces,  adecuados, ecuánimes y no excesivos en relación con la finalidad para la cual  se hubieren obtenido. Asimismo, no podrán ser utilizados para finalidades  incompatibles pa |
| 182/012 | 2012 | salud | sancion_multa | sos, y la  recurrente aduce que el acto atacado lesiona el interés directo, personal y  legítimo, pues los datos recabados fueron adecuados y no excesivos, que no  se incumplió con el deber de informar y que la sanción impuesta vulnera el  principio de proporcionalidad.   CONSIDERANDO: I.  Que la UR |
| 36/012 | 2012 | consentimiento | observacion | a parte el art. 7° establece, entre otros, que los  datos personales que se obtienen a los efectos de su tratamiento deberán ser  adecuados y no excesivos en relación con la finalidad para la cual se hubieren  obtenido.              V. Que la Ley establece que para que una base de datos se  consider |

### `ecu[aá]nimes?`

Etiqueta operativa: `ecuanime`

Total de resoluciones: **11**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 3 |
| educacion | 2 |
| dictamen_general | 1 |
| laboral | 1 |
| otro | 1 |
| salud | 1 |
| seguridad_informatica | 1 |
| videovigilancia | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 4 |
| dictamen | 3 |
| vista_previa | 2 |
| absolucion | 1 |
| otro | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 8/009 | 2009 | seguridad_informatica | absolucion | cipios de finalidad, veracidad, seguridad y reserva consagrados en  la LPDP. Así, los datos que se recojan deberán ser adecuados, ecuánimes y no  excesivos en relación con la finalidad; no podrán ser utilizados para finalidades  distintas o incompatibles con las que motivaron su recolección; deberán |
| 11/010 | 2010 | consentimiento | vista_previa | ón y en el  tratamiento de los datos deberá observarse el principio de veracidad, permitiendo  que  los  datos  sean  adecuados,  ecuánimes  y  no  excesivos  en  relación  con  la  finalidad para la cual se obtuvieron; que se cumpla con el resto de los principios  generales expuestos detalladamente |
| 726/010 | 2010 | otro | otro | concursos. En ese sentido, el artículo 14  regula el derecho de acceso. Además prevé que los datos deben ser veraces,  adecuados, ecuánimes y no excesivos en relación con la finalidad para la cual  se hubieren obtenido. Asimismo, no podrán ser utilizados para finalidades  incompatibles para los cual |
| 30/011 | 2011 | educacion | archivo | ada con arreglo a los principios y previsiones que emanan del  régimen en la materia, entre otros que se publiquen datos veraces, ecuánimes  y no excesivos, debiendo ser eliminados cuando se  entienda cumplida la  finalidad de este tipo de difusión.         3) Que sin perjuicio de la legalidad de es |
| 19/012 | 2012 | videovigilancia | dictamen | pios  generales  se  señala  que  el  tratamiento  de  datos  personales  de  los  trabajadores  debería  efectuarse  de  manera  ecuánime  y  lícita  y  limitarse  exclusivamente a asuntos directamente pertinentes para la relación de empleo del  trabajador.            III)  Que por otra parte la Gu |

### `finalidad\s+leg[ií]tima`

Etiqueta operativa: `finalidad legitima`

Total de resoluciones: **2**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| marketing | 1 |
| otro | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| otro | 1 |
| sancion_multa | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1658/010 | 2010 | marketing | sancion_multa | . 35 y ss., 85 y ss.) no enervan el criterio de que para realizar  estos tratamientos ha incurrido en un claro apartamiento de la finalidad legítima y  única para la cual se le comunicaron esos datos. II) Que  los  tratamientos  de  datos  personales  con  fines  promocionales, comerciales o publici |
| 12/011 | 2011 | otro | otro | 10,  corresponde  tener  presente  lo   siguiente: A)  En todos los casos, el tratamiento de datos personales debe   ostentar una finalidad legítima, la que podrá variar y concretarse con   arreglo a los principios que surgen de la Ley Nº 18.331.   B) Cuando legalmente se exija el consentimiento del |

### `fuente\s+l[íi]cita`

Etiqueta operativa: `fuente licita`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `fuentes?\s+p[uú]blicas?`

Etiqueta operativa: `fuentes publicas`

Total de resoluciones: **47**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 19 |
| marketing | 11 |
| cobranza | 3 |
| datos_sensibles | 2 |
| dictamen_general | 2 |
| actividad_institucional | 1 |
| clearing | 1 |
| educacion | 1 |
| financiero | 1 |
| laboral | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| observacion | 12 |
| dictamen | 9 |
| archivo | 7 |
| vista_previa | 6 |
| sancion_apercibimiento | 5 |
| sancion_multa | 3 |
| derivacion | 2 |
| otro | 2 |
| absolucion | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 16/009 | 2009 | telecomunicaciones | vista_previa | 16  009  2009  57      Montevideo, 23 de octubre 2009    VISTO:        La consulta formulada a efectos de analizar el carácter de fuente  pública de las guías telefónicas emitidas con anterioridad y posterioridad a la Ley N°  18.331 de Protección de Datos Personales y Acción de Habeas Data, de 11 de |
| 18/009 | 2009 | consentimiento | dictamen | 8  009  2009  57      Montevideo, 9 de diciembre 2009    VISTO:        La consulta formulada a efectos de analizar el carácter de fuente  pública de las guías telefónicas emitidas con anterioridad y posterioridad a la Ley N°  18.331 de Protección de Datos Personales y Acción de Habeas Data, de 11 de |
| 20/009 | 2009 | consentimiento | absolucion | lar hubiere prestado su consentimiento libre, previo, expreso e  informado, no siendo necesario cuando: A) Los datos provengan de fuentes públicas  de información, tales como registros o publicaciones en medios masivos de  comunicación;  B) Se recaben para el ejercicio de funciones propias de los po |
| 4/009 | 2009 | consentimiento | dictamen | algunas excepciones a la regla, entre las  que figura que los datos objeto de tratamiento o comunicación posterior, provengan  de fuentes públicas de información, fuente que indudablemente existe en materia de  teléfonos fijos a través de la Guía Telefónica  (siempre que el usuario no haya  solicita |
| 9/009 | 2009 | consentimiento | observacion | ificables.          A su vez, el artículo 9° prevé que no será necesario el previo  consentimiento cuando: los datos provengan de fuentes públicas de información; se  recaben para el ejercicio de funciones propias de los poderes del Estado o en virtud  de una obligación legal; se trate de listados c |

### `informes?\s+objetivos?\s+de\s+car[aá]cter\s+comercial`

Etiqueta operativa: `informes objetivos caracter comercial`

Total de resoluciones: **3**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| clearing | 1 |
| cobranza | 1 |
| inscripcion_bd | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 2 |
| vista_previa | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 63/009 | 2009 | inscripcion_bd | vista_previa | CONSIDERANDO: I) Que el art. 22 de la Ley Nº 18.331 de 11-08-2008 autoriza el  tratamiento de datos personales destinados a dar informes objetivos de carácter comercial  y demás previsiones contenidas en el texto legal.                 II) Que el art. 3 del Decreto Nº  664/008 de 22-12-2008 confir |
| 1212/010 | 2010 | cobranza | archivo | 1 de agosto de 2008.          III) Que GG en cuanto registra las consultas que efectúan las  empresas, no hace más que formalizar informes objetivos de  carácter comercial,  quedando inserta tal actividad, dentro de los cometidos establecidos en el artículo 22  de la Ley N° 18.331.          IV) En l |
| 19/010 | 2010 | clearing | archivo | municar los datos por parte de un particular, como en este caso lo es el Clearing de  Informes, cuya  función  es la  de brindar  informes objetivos  de carácter comercial. Las  previsiones legales a las que alude la consultante no son aplicables en la especie, en tanto  atienden o bien a la obligac |

### `solvencia\s+patrimonial`

Etiqueta operativa: `solvencia patrimonial`

Total de resoluciones: **2**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 1 |
| inscripcion_bd | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| dictamen | 1 |
| observacion | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 30/013 | 2013 | inscripcion_bd | dictamen | orma explícita en la Ley N° 18.331, art.22.           II) Que el contenido de dichas bases, debe estar únicamente  referido a la “solvencia patrimonial o crediticia”, de forma tal que se pueda  determinar la solvencia económica actual del interesado, por ello es muy importante  que se ajusten a los |
| 24/023 | 2023 | consentimiento | observacion | gente. III. Que se dio vista a EQUIFAX S.A., quien expreso que los datos del denunciante fueron suministrados para informar sobre solvencia patrimonial o crediticia, en el marco de un acuerdo en donde es el afiliado quien aporta los datos identificatorios de la persona o personas a consultar. CONSID |

## Grupo D — Conducta del responsable

### `buena\s+fe`

Etiqueta operativa: `buena fe`

Total de resoluciones: **1**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| <NULL> | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| <NULL> | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 33/020 | 2020 | <NULL> | <NULL> | jada indebidamente por el encargado de tratamiento y agregan que la empresa ha actuado con especial atención, debida diligencia y buena fe cuando recibió la solicitud de la denunciante. VII. Que se realizó segundo informe jurídico con precisiones sobre los descargos presentados elevándose el expedie |

### `dilig\w+\s+debid\w+`

Etiqueta operativa: `diligencia debida`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `cooperaci[oó]n`

Etiqueta operativa: `cooperacion`

Total de resoluciones: **27**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| actividad_institucional | 10 |
| transferencia_internacional | 8 |
| clearing | 3 |
| consentimiento | 1 |
| datos_sensibles | 1 |
| educacion | 1 |
| normativa_general | 1 |
| seguridad_informatica | 1 |
| seguridad_publica | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| otro | 6 |
| archivo | 5 |
| designacion | 5 |
| dictamen | 3 |
| derivacion | 2 |
| observacion | 2 |
| vista_previa | 2 |
| absolucion | 1 |
| aprobacion | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 12/009 | 2009 | transferencia_internacional | observacion | orporación al  ordenamiento jurídico interno de la Decisión No. 26/06 del Consejo del Mercado  Común, que aprueba el “Convenio de Cooperación, Intercambio de Información,  Consulta de Datos y Asistencia Mutua entre las Administraciones Aduaneras del  MERCOSUR”.  RESULTANDO:  I- Que resulta oportuno |
| 14/009 | 2009 | actividad_institucional | otro | te la segunda semana del mes  de Junio de 2010, aprovechando la creación del nuevo Centro de Formación de la  Agencia Española de Cooperación Inernacional para el Desarrollo en la ciudad de  Montevideo.    RESULTANDO: I) Que se trata de una nueva instancia de capacitación e  intercambio que continúa |
| 2/009 | 2009 | educacion | otro | no de Protección de  Datos: “La Protección de los Menores”, que tendrá lugar en el Centro de Formación  de la Agencia Española de Cooperación Internacional para el Desarrollo (AECID), en  Cartagena de Indias, Colombia, del 26 al 28 mayo de 2009.    RESULTANDO: I) Que el Seminario será presidido por |
| 23/009 | 2009 | consentimiento | derivacion | a que la URCDP no estaría en  condiciones de realizar otras actividades que las ya efectuadas, habiendo cumplido  con su deber de cooperación internacional.  ATENTO:  A lo expuesto y dispuesto por la Ley N° 18.331 de Protección de Datos  Personales y Acción de Habeas Data, arts. 21, 37 y siguientes |
| 36/009 | 2009 | normativa_general | archivo | (donde existan), el sector académico, las organizaciones de la sociedad civil,  el sector privado y, cuando sea necesario, con la cooperación internacional— deben  asistir a los docentes y apoyar el trabajo en las áreas descritas.     5. Las autoridades competentes deben establecer mecanismos para q |

### `subsan\w+`

Etiqueta operativa: `subsanar/subsanacion`

Total de resoluciones: **6**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| normativa_general | 2 |
| consentimiento | 1 |
| inscripcion_bd | 1 |
| marketing | 1 |
| telecomunicaciones | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| sancion_apercibimiento | 2 |
| aprobacion | 1 |
| dictamen | 1 |
| otro | 1 |
| sancion_multa | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 107/015 | 2015 | consentimiento | otro | endo respuesta por parte de AA S.A.  III. Que la empresa comunica a la Unidad, una vez que se  le da vista, que ya ha procedido a subsanar el error en el sitio web y el teléfono  del denunciante ha sido eliminado el 18 de agosto de 2015.     CONSIDERANDO: I. Que la ley Nº 18.331, de Protección de Da |
| 46/016 | 2016 | inscripcion_bd | sancion_apercibimiento | o vista a la denunciada, la que manifestó que  las afirmaciones del denunciante eran correctas, y que la situación ya había  sido subsanada.   III. Que la subsanación de la situación de produjo por  comunicación a CC de fecha 19 de febrero del corriente, siendo que la nota de  solicitud a la denunci |
| 41/017 | 2017 | marketing | sancion_multa | et  generado. BB evacuó la vista expresando que existió un fallo debido a una  omisión administrativa puntual que fue detectada y subsanada gracias al  reclamo del denunciante, pese a lo cual surge probado el envío de publicidad  con fecha posterior a la alegada subsanación.  CONSIDERANDO: I.- Que e |
| 68/017 | 2017 | normativa_general | aprobacion | deben evaluar en diferentes oportunidades    si existe riesgo o no de reidentificación del titular de los datos, para en su caso  subsanar la situación.         Tabla de contenidos    1. Introducción.…………………………………………………………………..2  2. Definiciones……………………………………………………………………6  3. Etapas del proceso de A |
| 35/018 | 2018 | telecomunicaciones | sancion_apercibimiento | isterio de Economía y Finanzas, Área de Defensa del  Consumidor, de las que resulta que se acreditó la situación planteada, y se  subsanó la situación. Se convino además que se analizaría el caso en  Argentina y que en un plazo de entre 60 y 90 días se realizaría un informe  de lo ocurrido, el que n |

### `rectificaci[oó]n\s+oportun\w+`

Etiqueta operativa: `rectificacion oportuna`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `medidas?\s+correctivas?`

Etiqueta operativa: `medidas correctivas`

Total de resoluciones: **2**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 2 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 2 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1322/011 | 2011 | consentimiento | archivo | o del usuario-cliente, adecuándose  de al suerte a la finalidad perseguida. VI)  Que  el  Ente  aceptó  el  hecho  y  adoptó  la  medida  correctiva  pertinente,  por  lo  que  corresponderá  dar  por  finalizadas  las  presentes actuaciones, archivándolas. ATENTO:  A lo expuesto, al Informe Letrado |
| 8/021 | 2021 | consentimiento | archivo | ciada, constatado el error, procedió a enviar copia del contrato original donde si figuraban los datos de la solicitante y adoptó medidas correctivas. IV. Que la denunciada tiene múltiples bases de datos inscriptas ante esta Unidad y no se registran sanciones previas. ATENTO: a lo expuesto e informa |

## Grupo E — Fórmulas exoneratorias URCDP

### `no\s+surge\s+acreditada`

Etiqueta operativa: `no surge acreditada`

Total de resoluciones: **6**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| cobranza | 2 |
| consentimiento | 1 |
| marketing | 1 |
| otro | 1 |
| publicacion_internet | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 3 |
| absolucion | 1 |
| derivacion | 1 |
| otro | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 128/009 | 2009 | cobranza | absolucion | rindó su consentimiento para que la  información relativa a la deuda contraída fuera comunicada a terceras  personas.  Por lo que no surge acreditada la existencia de vulneración a la LPDP por  parte de la empresa denunciada, no procediendo sanción alguna.    IV.  Que, no obstante lo mencionado prec |
| 32/009 | 2009 | consentimiento | archivo | De las consideraciones apuntadas cabe concluir que, en el  presente caso, no procede la imposición de sanción alguna, puesto que no surge  acreditada vulneración a las disposiciones de la LPDP. No existen elementos que  permitan enervar el principio de presunción de inocencia que le cabe, en este c |
| 71/009 | 2009 | cobranza | archivo | de las consideraciones apuntadas cabe concluir que, en el presente  caso, no procede la imposición de sanción alguna, puesto que no surge  acreditada vulneración a las disposiciones de la LPDP.  No existen elementos que permitan enervar el principio de presunción de  inocencia que le cabe por lo qu |
| 45/010 | 2010 | marketing | derivacion | an sido facilitados por los propios titulares u obtenidos con su  consentimiento (…)”. De lo consignado en el presente expediente no surge  acreditada ninguna de las tres hipótesis allí contenidas, y por tanto, no resulta  aplicable al caso de marras.    ATENTO: a  la normativa citada y a lo precede |
| 726/010 | 2010 | otro | otro | o en el artículo 16 de la Ley citada no es aplicable al  caso de marras. d. No procede la aplicación de ninguna sanción, en tanto no surge  acreditada la violación a las disposiciones de la LPDP. II. Intímese bajo apercibimiento a CC a informar si posee bases de datos,  debiendo  inscribirlas  en  c |

### `no\s+resulta\s+acreditad\w+`

Etiqueta operativa: `no resulta acreditado`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `no\s+se\s+constat[oó]\s+incumplimient\w+`

Etiqueta operativa: `no se constato incumplimiento`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `no\s+ha\s+existido\s+conducta\s+violatoria`

Etiqueta operativa: `no ha existido conducta violatoria`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `no\s+procede\s+(?:la\s+)?imposici[oó]n\s+de\s+sanci[oó]n`

Etiqueta operativa: `no procede imposicion sancion`

Total de resoluciones: **3**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| cobranza | 1 |
| consentimiento | 1 |
| publicacion_internet | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 3 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 32/009 | 2009 | consentimiento | archivo | de la LPDP, conforme lo prevé el artículo 35.          De las consideraciones apuntadas cabe concluir que, en el  presente caso, no procede la imposición de sanción alguna, puesto que no surge  acreditada vulneración a las disposiciones de la LPDP. No existen elementos que  permitan enervar el prin |
| 71/009 | 2009 | cobranza | archivo | de la LPDP, conforme lo prevé el artículo  35.  V.  Que de las consideraciones apuntadas cabe concluir que, en el presente  caso, no procede la imposición de sanción alguna, puesto que no surge  acreditada vulneración a las disposiciones de la LPDP.  No existen elementos que permitan enervar el prin |
| 891/010 | 2010 | publicacion_internet | archivo | V) Que de las consideraciones apuntadas y de los informes  indicados en el Resultando IV cabe concluir que, en el presente caso, no procede la  imposición  de  sanción  alguna, puesto  que  no  surge  acreditada responsabilidad  imputable a la denunciada por violación a las disposiciones de la LPDP |

### `presunci[oó]n\s+de\s+inocencia`

Etiqueta operativa: `presuncion inocencia`

Total de resoluciones: **2**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| cobranza | 1 |
| consentimiento | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 2 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 32/009 | 2009 | consentimiento | archivo | o que no surge  acreditada vulneración a las disposiciones de la LPDP. No existen elementos que  permitan enervar el principio de presunción de inocencia que le cabe, en este caso,  al Organismo denunciado, por lo que procede el archivo de las actuaciones.           ATENTO: A lo expuesto y a lo prev |
| 71/009 | 2009 | cobranza | archivo | o que no surge  acreditada vulneración a las disposiciones de la LPDP.  No existen elementos que permitan enervar el principio de presunción de  inocencia que le cabe por lo que procede el archivo de las actuaciones.  ATENTO:   A lo expuesto, al informe glosado a fs. 40-41 y a lo previsto en las nor |

### `falta\s+de\s+m[eé]rito`

Etiqueta operativa: `falta de merito`

Total de resoluciones: **1**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| cobranza | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 71/009 | 2009 | cobranza | archivo | e  igualmente se dio de baja de la Base de Datos a solicitud de BB. En definitiva,  se solicita el archivo de las actuaciones por falta de mérito.  V.  Que se dio traslado de los descargos a la denunciante formulados por BB y  CC.  VI.  Que la denunciante evacúa en forma la vista conferida sostenien |

### `no\s+transgred\w+`

Etiqueta operativa: `no transgrede`

Total de resoluciones: **1**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| cobranza | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| archivo | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1212/010 | 2010 | cobranza | archivo | o a la denunciante) en tanto realizaron una evaluación  subjetiva de la conducta patrimonial y crediticia de la eventual cliente, no  transgredieron disposiciones de la Ley N° 18.331, de Protección de Datos  Personales y Acción de Habeas Data, de 11 de agosto de 2008.          III) Que GG en cuanto |

### `queda\s+expresamente\s+autoriz\w+`

Etiqueta operativa: `queda expresamente autorizado`

Total de resoluciones: **4**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| cobranza | 3 |
| otro | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| otro | 2 |
| absolucion | 1 |
| archivo | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1897/010 | 2010 | cobranza | otro | ° 18.331 de 11 de agosto de 2008 y su Decreto reglamentario N° 414/009 de  31 de agosto de 2009. II- Que el art. 22 establece que queda expresamente autorizado  el  tratamiento  de  datos  personales  destinados  a  brindar  informes  objetivos,  incluyendo aquellos relativos al cumplimiento o incum |
| 2094/010 | 2010 | cobranza | absolucion | 2008 y su Decreto reglamentario N° 414/009 de 31 de  agosto de 2009. II- Que  el  art.  22  de  la  citada  Ley  establece  que  queda  expresamente autorizado el tratamiento de datos personales destinados a brindar  informes objetivos, incluyendo aquellos relativos al cumplimiento o incumplimiento |
| 137/012 | 2012 | cobranza | archivo | 1 de 11 de agosto de 2008 y su Decreto reglamentario N° 414/009 de 31 de  agosto de 2009.        II- Que el art. 22 establece que queda expresamente  autorizado el tratamiento de datos personales destinados a brindar informes  objetivos, incluyendo aquellos relativos al cumplimiento o incumplimiento |
| 5/013 | 2013 | otro | otro | presa sobre su deuda con BB, es una  información errónea o falsa.           VI.  Que  el  art.  22  de  la  Ley,  establece  que  queda  expresamente autorizado el tratamiento de datos personales destinados a brindar  informes objetivos, incluyendo aquellos relativos al cumplimiento o incumplimiento |

## Grupo F — Cobranza específica

### `cobranza\s+de\s+deuda`

Etiqueta operativa: `cobranza de deuda`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `recupero\s+de\s+cr[eé]dito`

Etiqueta operativa: `recupero de credito`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `gesti[oó]n\s+de\s+cobro`

Etiqueta operativa: `gestion de cobro`

Total de resoluciones: **8**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| cobranza | 3 |
| consentimiento | 3 |
| derecho_rectificacion | 2 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| observacion | 3 |
| sancion_apercibimiento | 3 |
| archivo | 1 |
| otro | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1176/011 | 2011 | cobranza | archivo | del Banco DD (hoy Banco BB) se le registra como deudor  en CC con fecha 25 de marzo de 2000. Añade que posteriormente se inicia  gestión de cobro por parte de Banco BB y se le incluye nuevamente por la  misma deuda con fecha  6 de noviembre de 2002 y luego una tercera vez, con  fecha 22 de noviembr |
| 108/015 | 2015 | cobranza | sancion_apercibimiento | odas las Bases de Datos que  posea en el Registro que Ileva adelante esta Unidad.  3.- Intimar a BB S.A. a adecuar su política de gestión de cobro a los  parámeetros de la Ley N° 18.331.  4.- Notifíquese, publíquese y oportunamente archívese.    Fdo.: Mag. Federico Monteverde  Consejo Ejecutivo  URC |
| 43/016 | 2016 | consentimiento | otro | ta a las denunciadas, quienes presentaron las  aclaraciones correspondientes. BB informó que contrató el servicio de CC  para  la gestión de cobro de clientes morosos. Esta última por otra parte señaló que  el servicio de cobranzas es independiente del servicio tradicional de la  empresa, y que la c |
| 84/016 | 2016 | derecho_rectificacion | sancion_apercibimiento | r encontrarse en la situación jurídica de  acreedor.        III.- Que surge asimismo de obrados que EE y FF prestan  servicios de gestión de cobros o créditos, revistiendo en consecuencia la  calidad de encargados de tratamiento.  CONSIDERANDO: I.- Que con respecto a BB y CC, no existe legitimación |
| 15/021 | 2021 | derecho_rectificacion | sancion_apercibimiento | de la denuncia presentada, se procedió a dar vista a la denunciada, la que indica que realiza llamadas a los efectos de realizar gestión de cobro de deudas que tiene una morosidad temprana mediante el call center de la propia institución. La cantidad de llamadas varía dependiendo del tipo de situac |

### `agencia\s+de\s+cobranza`

Etiqueta operativa: `agencia de cobranza`

Total de resoluciones: **1**

Distribución por tema (top 10):

| tema | cantidad |
|---|---|
| consentimiento | 1 |

Distribución por resultado:

| resultado | cantidad |
|---|---|
| observacion | 1 |

Top 5 ejemplos:

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 46/021 | 2021 | consentimiento | observacion | e se dio vista a la denunciada, quién realizó un relato de las circunstancias de hecho que motivaron el reclamo realizado ante la agencia de cobranzas, e indicó que, al no haber obtenido resultados positivos por ninguna vía, realizó la publicación en la red social mencionando a la red de cobranzas y |

### `gestor\s+de\s+cobro`

Etiqueta operativa: `gestor de cobro`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `deuda\s+cierta`

Etiqueta operativa: `deuda cierta`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

### `deuda\s+exigible`

Etiqueta operativa: `deuda exigible`

Total de resoluciones: **0**

Distribución por tema (top 10):

_Sin resultados._

Distribución por resultado:

_Sin resultados._

Top 5 ejemplos:

_Sin ejemplos._

## Fase 2 — Identificación de joyas defensivas

### J1) Art. 17 favorable o con aceptación de interés legítimo

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 105/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la publicación del Decret |
| 121/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la publicación del Decret |
| 123/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la publicación del Decret |
| 125/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la publicación del Decret |
| 126/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la publicación del Decret |
| 127/009 | 2009 | inscripcion_bd | archivo | la inscripción.         II) Que el Decreto N° 414/009, de 31 de agosto de 2009,  reglamentario de la Ley N° 18.331, dispone en su artículo 17 relativo al plazo de  inscripción que las bases de datos de carácter personal existentes, dispondrán de un  plazo máximo de 90 días contados a partir de la publicación del Decret |
| 15/009 | 2009 | consentimiento | absolucion | literal B) de la LPDP como “toda revelación de datos  realizada a una persona distinta del titular de los datos”.              El artículo 17 de la LPDP que regula los derechos  referentes a la comunicación de datos, establece que “Los datos personales  objeto de tratamiento solo podrán ser comunicados para el cumplimi |
| 8/009 | 2009 | seguridad_informatica | absolucion | na persona distinta  del titular de los datos”.          El régimen general de comunicación de datos se encuentra  regulado en el artículo 17 que dispone que  “Los datos personales objeto de  tratamiento solo podrán ser comunicados para el cumplimiento de fines directamente  relacionados con el interés legítimo del emi |
| 1/010 | 2010 | inscripcion_bd | archivo | nas físicas o jurídicas sometidas a tratamiento, razón por  la cual deberán registrarse todas las que se posean.        V) Que el artículo 17 del Decreto reglamentario prevé que las  bases de datos dispondrán de un plazo máximo de 90 días contados a partir de la  publicación del Decreto en el Diario Oficial, para adecu |
| 19/010 | 2010 | clearing | archivo | e agosto de  2010 (fs.  3-4). CONSIDERANDO: I- Que  la  comunicación  de  datos  que  se  pretende  se  encuentra  regulada en el artículo 17 de la Ley N° 18.331, de Protección de Datos Personales y Acción  de Habeas Data, de 11 de agosto de 2008 (LPDP) y exige para su legitimidad la conjunción  simultánea de los sigui |
| 2/010 | 2010 | laboral | dictamen | calificación” como dato personal alcanzado por la definición brindada por el literal D) del artículo 4° de la Ley N° 18.331, y el artículo 17 sobre el derecho a la comunicación de datos, a efectos de valorar el cumplimento de el interés legítimo del emisor y destinatario, y el consentimiento informado de los titulares |
| 2095/010 | 2010 | consentimiento | archivo | e los mismos pretendan ejercer algunos de los derechos que consagra   la Ley N° 18.331.  3° Que también deberá actuar conforme al artículo 17 de la Ley N° 18.331 con   carácter  general,  no  comunicando  datos  a  terceras  personas  sin  el   consentimiento del titular.      II) Notifíquese y publíquese. Fdo. Dr. Fel |
| 11/011 | 2011 | clearing | archivo | , y en la medida que existan razones objetivas de  servicio, procede actuar con arreglo al artículo 9º inciso 3º literal B, y al  artículo 17 literal B de la Ley Nº 18.331 de 11 de agosto de 2008, que  permiten prescindir del consentimiento de los titulares de los datos para    www.datospersonales.gub.uy / Tel:(+598) 2 |
| 11/011 | 2011 | consentimiento | dictamen | 090 de 20 de junio de  2011.    CONSIDERANDO:        I- Que la comunicación de datos que se pretende se  encuentra regulada en el artículo 17 de la Ley N° 18.331, de Protección de  Datos Personales y Acción de Habeas Data, de 11 de agosto de 2008 (LPDP) y  exige para su legitimidad la conjunción simultánea de los sigui |
| 1178/011 | 2011 | consentimiento | archivo | existió divulgación de sus datos personales sin su  consentimiento por parte de BB.    CONSIDERANDO:I) Que la Ley Nº 18.331 en su artículo 17 establece que no  es necesario el previo consentimiento informado del titular de los datos siempre  que lo disponga una ley de interés general. En este caso, es necesaria la  com |
| 20/011 | 2011 | financiero | dictamen | país, por ende no es de aplicación del art. 9° B)  de la Ley N° 18.331.                 IV) Que en definitiva tal como indica el artículo 17 de la Ley, para que  las aseguradoras privadas comuniquen los datos de sus asegurados a efectos de  formar la base, cada una deberá recabar el consentimiento e informar al titula |
| 444/011 | 2011 | consentimiento | absolucion | io N° 414/009, de 31 de agosto de 2009.                       III.- Que se deberá tener presente por la empresa señalada, que el  artículo 17 de la Ley N° 18.331, permite la comunicación de datos personales, sólo  en aquellos casos donde se cumplan de forma acumulativa los requisitos legales  establecidos en esa norma, |
| 15/012 | 2012 | transferencia_internacional | dictamen | e el porqué de cada giro, ante la eventualidad de que el Banco Central les  solicite esa información. CONSIDERANDO:  I)  Que  el  artículo  17  de  la  Ley  establece  que  los  datos  personales objeto de tratamiento sólo podrán ser comunicados para el cumplimiento  de los fines directamente  relacionados con el inter |
| 22/012 | 2012 | consentimiento | dictamen | l principio de finalidad establecido en  el artículo 8 de la LPDP.           IV) Que también debe considerarse lo expresado en el artículo  17 que establece que los datos personales objeto de tratamiento sólo podrán ser  comunicados para el cumplimiento de los fines directamente relacionados con el  interés legítimo de |
| 6/012 | 2012 | dictamen_general | dictamen | omo el que se celebrará próximamente.  CONSIDERANDO: I- Que la comunicación de datos que se pretende se encuentra regulada en el  artículo 17 de la Ley N° 18.331, de Protección de Datos Personales y Acción de Habeas  Data, de 11 de agosto de 2008 (LPDP) y exige para su legitimidad la conjunción  simultánea de los sigui |
| 11/013 | 2013 | consentimiento | dictamen | para  que  esa  comunicación  de  datos sea  legítima  conforme la citada Ley, deben cumplirse los requisitos contemplados en el artículo  17 que refieren con carácter general, al cumplimiento de los fines directamente  relacionados con los intereses legítimos del emisor y destinatario, siempre que se  cuente con el c |
| 16/014 | 2014 | consentimiento | archivo | sponde que la publicación de los datos comerciales  se realice mediante técnicas de disociación u ocultamiento de acuerdo con el  artículo 17 literal D), salvo que las empresas consientan figurar con sus datos  en las publicaciones.                                       III.- Que con fecha 19 de setiembre de 2014 se  p |
| 17/014 | 2014 | consentimiento | archivo | duplicidad de servicios prestados  por éstos en las entidades solicitantes        II.- Que la referida comunicación contempla el interés legítimo  del emisor y del destinatario.          CONSIDERANDO: I.- Que el artículo 17 de la Ley N° 18.331 dispone que los datos  personales objeto de tratamiento solamente podrán se |
| 10/015 | 2015 | consentimiento | archivo | ciones  al previo  consentimiento informado previstas en el artículo 9° literales B) y D) de la  referida ley.      III.-  Que el interés legítimo exigido por el  artículo 17 de la  citada norma para que proceda la comunicación, encuentra fundamento en  velar por el goce y efectivo ejercicio del derecho a la educación. |
| 20/015 | 2015 | consentimiento | archivo | ccedería el investigador. II. Que, en este caso, por tratarse de acceso a datos personales de terceros, resulta de aplicación del artículo 17 de la Ley N° 18.331 por lo que corresponde relevar su cumplimiento, en concreto el interés legítimo de emisor y el del destinatario así como el consentimiento de los titulares de |
| 6/015 | 2015 | transferencia_internacional | archivo | cipios  fundamentales que dicha Ley explicita.          IV) Que de acuerdo con los principios mencionados y a lo  dispuesto en el artículo 17 de la Ley N° 18.331, respecto a la comunicación de  datos, los motivos expresados en la consulta, no justifican la cesión de datos  personales por parte de la Dirección General d |
| 1/016 | 2016 | comunicacion_datos | dictamen | ción de datos personales establecida en el artículo 4° de la Ley N°  18.331, de 11 de agosto de 2008.    CONSIDERANDO: I.- Que el artículo 17° de la Ley N° 18.331, de 11 de  agosto de 2008 establece que la comunicación de datos personales requiere  del requisito de cumplimiento de los fines de emisor y destinatario, as |
| 13/016 | 2016 | consentimiento | archivo | a ANEP en la situación de emisor de  datos, y al peticionante en el rol de su destinatario, siendo aplicable lo  dispuesto por el artículo 17 de la Ley N° 18.331. Dicho artículo requiere la  concurrencia de un interés legítimo y del consentimiento previo del titular, o en  su caso la aplicación de una excepción a dicho |
| 2/016 | 2016 | consentimiento | archivo | ión de datos a terceros sea legítima (art. 9° y 17 de la citada Ley) y en  este caso no se verifican la conjunción simultánea del interés legítimo del emisor  y del destinatario de la comunicación, y el previo consentimiento del titular de los  datos, salvo las excepciones establecidas en la norma.          III) Que ad |
| 1/017 | 2017 | consentimiento | archivo | deo,  Uruguay)          II.- Que dicha comunicación está regida por el art. 17 de la esa  Ley, por lo cual al efecto debe existir interés legítimo del emisor y del  destinatario de los datos, además de contar con el previo consentimiento  informado del titular de estos, sin perjuicio de las excepciones previstas en la |

### J2) Art. 22 favorable / no sancionatorio

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1212/010 | 2010 | cobranza | archivo | o a la denunciante) en tanto realizaron una evaluación  subjetiva de la conducta patrimonial y crediticia de la eventual cliente, no  transgredieron disposiciones de la Ley N° 18.331, de Protección de Datos  Personales y Acción de Habeas Data, de 11 de agosto de 2008.          III) Que GG en cuanto registra las consult |
| 77/017 | 2017 | cobranza | observacion | tra BB referida a la no  cancelación en la base de datos del CC, de una obligación cumplida, de acuerdo  con lo establecido en el artículo 22 de la Ley Nº 18.331, de 11 de agosto de 2008.  RESULTANDO: I.- Que conferido traslado a la denunciada, ésta manifestó que la  denunciante no habría cumplido con el procedimiento |
| 3/024 | 2024 | comunicacion_datos | dictamen | ; II. Que la DGI señala que de relevamientos realizados ha detectado un alto número de contribuyentes personas físicas que no han cumplido con la obligación de constituir domicilio electrónico ante DGI, pese a que dicha obligatoriedad resulta de distintas normas, que reseña; III. Que argumenta la DGI que en general los |

### J3) Interés legítimo con razonamiento positivo aunque el resultado pueda ser mixto

| numero | anio | tema | resultado | snippet |
|---|---|---|---|---|
| 1/009 | 2009 | transparencia | observacion | anteproyecto de Ley,  no vulnera la LPDP, en tanto se cumplen acumulativamente los requisitos que  reclama la norma, esto es, el interés legítimo del emisor y del destinatario y la  excepción del previo consentimiento informado (artículos 9° y 17).   III- Que el interés legítimo del emisor y del destinatario surgen de |
| 14/009 | 2009 | consentimiento | absolucion | sión al item inmediato anterior)  contiene también otros deberes y previsiones que no se compadecen con la  pretendida solicitud: interés legítimo del emisor y del destinatario (remisión a  Considerandos II a V de este Dictamen); cumplimiento de fines relacionados a  esos intereses, no a otros (remisión al principio de |
| 15/009 | 2009 | consentimiento | absolucion | P que regula los derechos  referentes a la comunicación de datos, establece que “Los datos personales  objeto de tratamiento solo podrán ser comunicados para el cumplimiento de  los fines directamente relacionados con el interés legítimo del emisor y del  destinatario y con el previo consentimiento del titular de los D |
| 63/009 | 2009 | inscripcion_bd | vista_previa | ción (art. 8 de la Ley Nº 18.331 de 11-08-2008); y su comunicación a terceros  procede exclusivamente para el cumplimiento de los fines directamente relacionados con  el interés legítimo del emisor y el destinatario, con previo consentimiento del titular de los  datos, al que se debe informar la finalidad apuntada, ide |
| 8/009 | 2009 | seguridad_informatica | absolucion | comunicación de datos se encuentra  regulado en el artículo 17 que dispone que  “Los datos personales objeto de  tratamiento solo podrán ser comunicados para el cumplimiento de fines directamente  relacionados con el interés legítimo del emisor y del destinatario y con el previo  consentimiento del titular de los datos |
| 9/009 | 2009 | consentimiento | observacion | P que regula los derechos referentes a  la comunicación de datos, establece que “Los datos personales objeto de  tratamiento solo podrán ser comunicados para el cumplimiento de los fines  directamente relacionados con el interés legítimo del emisor y del destinatario y con  el previo consentimiento del titular de los d |
| 15/010 | 2010 | consentimiento | dictamen | n de datos realizada a una persona distinta del titular de los  datos  y que sólo puede ser realizada para el cumplimiento de los fines  directamente  relacionados  con  el  interés  legitimo  del  emisor  y  del  destinatario y con su previo consentimiento, al que se le debe informar  sobre la finalidad de la comunica |
| 19/010 | 2010 | clearing | archivo | abeas Data, de 11 de agosto de 2008 (LPDP) y exige para su legitimidad la conjunción  simultánea de los siguientes requisitos, el interés legítimo del emisor y del destinatario de la  comunicación, y el previo consentimiento del titular de los datos, salvo las excepciones  establecidas en la norma.   El interés legítim |
| 2/010 | 2010 | laboral | dictamen | o 4° de la Ley N° 18.331, y el artículo 17 sobre el derecho a la comunicación de datos, a efectos de valorar el cumplimento de el interés legítimo del emisor y destinatario, y el consentimiento informado de los titulares de los datos o alguna excepción al consentimiento. II. Que adicionalmente, corresponde señalar que |
| 45/010 | 2010 | marketing | derivacion | artículo 17 de la misma norma  establece que éstas solo podrán realizarse para el cumplimiento de los fines  relacionados con el interés legítimo del emisor y del destinatario, y con su  consentimiento. Que en ese sentido, la denunciante manifiesta que no brindó sus  datos a la denunciada.  III) Que el artículo 9 lite |
| 11/011 | 2011 | consentimiento | dictamen | beas Data, de 11 de agosto de 2008 (LPDP) y  exige para su legitimidad la conjunción simultánea de los siguientes requisitos,  el interés legítimo del emisor y del destinatario de la comunicación, y el previo  consentimiento del titular de los datos, salvo las excepciones establecidas en la  norma.         El interés l |
| 1365/2011 | 2011 | recurso_administrativo | archivo | ue específicamente esta última consideración se  explicita en los Considerandos III) y IV) del dictamen impugnad, en relación al  interés legítimo del emisor (colegio) y del receptor (Administración Tributaria)  de la cesión de datos que se produce así como el fundamento legal que enerva,  en el caso, la necesidad del |
| 18/011 | 2011 | seguridad_publica | vista_previa | y Pesca y el Ministerio del Interior.  III. Que según el artículo 17 de la LPDP, los datos personales objeto de  tratamiento sólo podrán ser comunicados para el cumplimiento de los fines  directamente relacionados con el interés legítimo del emisor y del destinatario y  con el previo consentimiento del titular de los d |
| 26/011 | 2011 | laboral | observacion | l y la Dirección General de Bomberos.  III. Que según el artículo 17º de la Ley, los datos personales objeto de  tratamiento sólo podrán ser comunicados para el cumplimiento de los fines  directamente relacionados con el interés legítimo del emisor y del destinatario y  con el previo consentimiento del titular de los d |
| 27/011 | 2011 | salud | vista_previa | entido, la  LPDP indica que la comunicación de datos debe ser realizada con el  consentimiento de las partes y en relación con el interés legítimo del emisor y  del destinatario, así como informar sobre la finalidad de la comunicación e  identificar al destinatario.    www.datospersonales.gub.uy / Tel:(+598) 2901 2929 |
| 28/011 | 2011 | dictamen_general | otro | erio de Transporte y Obras  Públicas.  III. Que según el artículo 17º de la Ley, los datos personales objeto de  tratamiento sólo podrán ser comunicados para el cumplimiento de los fines  directamente relacionados con el interés legítimo del emisor y del destinatario y  con el previo consentimiento del titular de los d |
| 33/011 | 2011 | dictamen_general | dictamen | nicos de los socios  se deberá recabar el consentimiento de los titulares.    CONSIDERANDO: I) Que la comunicación de datos exige interés legítimo del  emisor y del destinatario y previo consentimiento del titular de los datos, para  realizarse conforme a la Ley N° 18.331.                           II) Que de acuerdo a |
| 12/012 | 2012 | consentimiento | observacion | nicación de datos personales, el  artículo 17 de la Ley N° 18.331 (LPDP), exige para su legitimidad la conjunción  simultánea del interés legítimo del emisor y del destinatario de la comunicación, y el  previo consentimiento del titular de los datos, salvo las excepciones establecidas en  la norma.           IV) Que en |
| 15/012 | 2012 | transferencia_internacional | dictamen | rmación. CONSIDERANDO:  I)  Que  el  artículo  17  de  la  Ley  establece  que  los  datos  personales objeto de tratamiento sólo podrán ser comunicados para el cumplimiento  de los fines directamente  relacionados con el interés legítimo del emisor y del  destinatario, y en el caso evidentemente existe interés legítim |
| 21/012 | 2012 | consentimiento | observacion | RESULTANDO:  Que en  el presente caso se plantea una comunicación de  datos, la cual es procedente  para el cumplimiento de los fines directamente  relacionados con el interés legítimo del emisor y del destinatario y con el previo  consentimiento del titular de los datos, al que se le debe informar sobre la  finalida |
| 22/012 | 2012 | consentimiento | dictamen | ) Que también debe considerarse lo expresado en el artículo  17 que establece que los datos personales objeto de tratamiento sólo podrán ser  comunicados para el cumplimiento de los fines directamente relacionados con el  interés legítimo del emisor y del destinatario y con el previo consentimiento del titular  de los |
| 6/012 | 2012 | dictamen_general | dictamen | beas  Data, de 11 de agosto de 2008 (LPDP) y exige para su legitimidad la conjunción  simultánea de los siguientes requisitos, el interés legítimo del emisor y del destinatario  de  la  comunicación,  y el  previo  consentimiento  del  titular de  los  datos,  salvo  las  excepciones establecidas en la norma. II-  Que |
| 7/012 | 2012 | consentimiento | observacion | s  electrónicos  mediante  su  suscripción, por lo que se entiende que se está dando cumplimiento a este  requisito. En cuanto al interés legítimo del emisor éste se verifica en que el  trabajador desea acceder al subsidio por enfermedad. A su vez, el interés del  destinatario radica en cumplir las funciones asignadas |
| 11/013 | 2013 | consentimiento | archivo | stado o en virtud de una obligación legal,  y por su parte el art. 17 indica que los datos personales objeto de tratamiento  sólo podrán ser comunicados para el cumplimiento de los fines relacionados  con el interés del emisor y del destinatario, y el consentimiento no será  necesario cuando así lo disponga una Ley de |
| 11/013 | 2013 | consentimiento | dictamen | ada Ley, deben cumplirse los requisitos contemplados en el artículo  17 que refieren con carácter general, al cumplimiento de los fines directamente  relacionados con los intereses legítimos del emisor y destinatario, siempre que se  cuente con el consentimiento de los titulares de los datos.       ATENTO: A lo dispues |
| 16/013 | 2013 | consentimiento | archivo | cionados podrán comunicarse sin el  consentimiento previo del titular del dato, subsistiendo el requisito de cumplimiento  de los fines directamente relacionados con el interés legítimo del emisor y del  destinatario. III) Que el hecho que los datos no requieran el consentimiento  de  su  titular,  no  significa  que |
| 19/013 | 2013 | salud | dictamen | s  y privados de atención integral a la salud. III) Que el art. 17 establece que los datos personales objeto  de tratamiento sólo podrán ser comunicados para el cumplimiento de los fines  directamente relacionados con el interés legítimo del emisor y del destinatario y  con el previo consentimiento del titular de los d |
| 21/013 | 2013 | consentimiento | vista_previa | to  para la consulta. II)  Que  el  art.  17  de  la  Ley  establece  que  los  datos  personales  objeto  de  tratamiento  sólo  podrán  ser  comunicados  para  el  cumplimiento de los fines directamente relacionados con el interés legítimo del  emisor y del destinatario y con el previo consentimiento del titular de l |
| 22/013 | 2013 | dictamen_general | dictamen | de la Ley que indica que la comunicación de datos  personales objeto de tratamiento, sólo podrá realizarse para cumplir con los  fines  directamente  relacionados  con  el  interés  legítimo  del  emisor  y  del  destinatario, con el previo consentimiento del titular, salvo que así lo disponga  una ley de interés gene |
| 15/014 | 2014 | consentimiento | observacion | l artículo 17 de dicha Ley establece que la  comunicación de los datos personales sólo podrá realizarse a efectos de cumplir con  fines directamente relacionados con el interés legítimo del emisor y del destinatario,  y con el previo consentimiento del titular de los datos, salvo que así lo disponga una  ley de interés |

## CONCLUSIONES DEL AGENTE

1. Con una heurística amplia de léxico defensivo global, aparecen **145 resoluciones potencialmente relevantes** sobre 1132. Esta cifra no equivale a 'favorables' automáticas: incluye normas citadas, razonamientos útiles y fórmulas exoneratorias que requieren clasificación jurídica posterior.

2. Temas vecinos con material defensivo fuerte según la heurística amplia:

| tema | resoluciones con señal defensiva |
|---|---|
| consentimiento | 59 |
| cobranza | 13 |
| comunicacion_datos | 10 |
| datos_sensibles | 9 |
| salud | 8 |
| dictamen_general | 7 |
| transferencia_internacional | 6 |
| clearing | 4 |
| derecho_acceso | 4 |
| marketing | 4 |
| laboral | 3 |
| normativa_general | 3 |

3. La conclusión del reporte `02_lexico_favorables.md` era falsa por diseño de búsqueda: al limitar a `tema='cobranza'` se perdieron dictámenes y resoluciones de `comunicacion_datos`, `dictamen_general`, `consentimiento`, `inscripcion_bd`, `clearing` y `financiero`; al usar literales estrictos se perdieron variantes con `art. 17`, `artículo 17`, tildes y fórmulas largas como `interés legítimo del emisor y del destinatario`.

4. `interés legítimo` no es un patrón masivo, pero sí aparece en el corpus global y debe tratarse como señal de alto valor jurídico. La búsqueda global también muestra que el Art. 22 y las fórmulas de informes objetivos/comerciales son más frecuentes y probablemente más operativas para casos de cobranza, clearing y solvencia.

5. Limitación honesta: esta auditoría es léxica, no semántica. Un match de `artículo 22` puede ser favorable, neutro o adverso según el razonamiento. Por eso J1-J3 son listas de candidatos, no etiquetas finales.

6. Búsquedas adicionales recomendadas: proximidad entre `art. 17` e `interés legítimo`; proximidad entre `art. 22` e `informes objetivos`; detección de parte resolutiva (`RESUELVE`) para separar considerandos favorables de decisiones sancionatorias; y revisión manual de los candidatos J1-J3.

## Anexo A — Universo de 145 candidatos defensivos

Universo reconstruido con la misma heurística amplia que produjo el conteo de 145 en las conclusiones del reporte: interés legítimo/emisor/destinatario, Art. 22, fórmulas de informes objetivos o solvencia patrimonial, y fórmulas exoneratorias.

| numero | anio | tema | resultado | grupos_matcheados |
|---|---|---|---|---|
| 68/017 | 2017 | normativa_general | aprobacion | A, B, C, D |
| 19/010 | 2010 | clearing | archivo | A, B, C, D |
| 45/010 | 2010 | marketing | derivacion | A, B, C, E |
| 8/009 | 2009 | seguridad_informatica | absolucion | A, B, C, D |
| 89/2016 | 2025 | datos_sensibles | dictamen | A, B, C |
| 68/017 | 2022 | dictamen_general | archivo | A, B, C |
| 52/021 | 2021 | consentimiento | sancion_multa | A, B, C |
| 8/021 | 2021 | consentimiento | archivo | A, B, D |
| 10/020 | 2020 | consentimiento | dictamen | A, B, C |
| 2018/0448 | 2020 | financiero | dictamen | A, B, C |
| 15/019 | 2019 | consentimiento | dictamen | A, B, C |
| 4/017 | 2017 | clearing | dictamen | A, B, D |
| 3/016 | 2016 | consentimiento | derivacion | A, B, C |
| 3/014 | 2014 | consentimiento | observacion | A, B, C |
| 79/014 | 2014 | videovigilancia | sancion_multa | A, B, C |
| 22/013 | 2013 | dictamen_general | dictamen | A, B, C |
| 12/012 | 2012 | consentimiento | observacion | A, B, C |
| 1212/010 | 2010 | cobranza | archivo | B, C, E |
| 726/010 | 2010 | otro | otro | B, C, E |
| 63/009 | 2009 | inscripcion_bd | vista_previa | A, B, C |
| 9/009 | 2009 | consentimiento | observacion | A, B, C |
| 10/009 | 2024 | datos_sensibles | vista_previa | A, B |
| 11/023 | 2023 | consentimiento | vista_previa | A, B |
| 21/023 | 2023 | consentimiento | dictamen | A, B |
| 24/023 | 2023 | consentimiento | observacion | B, C |
| 33/023 | 2023 | marketing | observacion | A, B |
| 6/023 | 2023 | consentimiento | dictamen | A, B |
| 16/022 | 2022 | transferencia_internacional | autorizacion | A, B |
| 17/022 | 2022 | consentimiento | dictamen | A, B |
| 17/022 | 2022 | consentimiento | archivo | A, B |
| 20/022 | 2022 | comunicacion_datos | observacion | A, B |
| 20/022 | 2022 | datos_sensibles | otro | A, B |
| 21/022 | 2022 | comunicacion_datos | dictamen | A, B |
| 21/022 | 2022 | comunicacion_datos | vista_previa | A, B |
| 5/022 | 2022 | consentimiento | vista_previa | A, B |
| 8/022 | 2022 | comunicacion_datos | vista_previa | A, B |
| 13/021 | 2021 | salud | dictamen | A, B |
| 15/019 | 2021 | consentimiento | vista_previa | A, B |
| 16/018 | 2021 | datos_sensibles | vista_previa | A, B |
| 2/021 | 2021 | transferencia_internacional | otro | A, B |
| 23/021 | 2021 | consentimiento | observacion | A, B |
| 29/020 | 2021 | transparencia | observacion | A, B |
| 29/020 | 2021 | consentimiento | observacion | A, B |
| 1/020 | 2020 | consentimiento | vista_previa | A, B |
| 14/020 | 2020 | consentimiento | dictamen | A, B |
| 17/020 | 2020 | consentimiento | vista_previa | A, B |
| 18/020 | 2020 | datos_sensibles | vista_previa | A, B |
| 3/017 | 2020 | consentimiento | dictamen | A, B |
| 3/020 | 2020 | clearing | archivo | A, B |
| 31/020 | 2020 | consentimiento | observacion | A, B |
| 34/020 | 2020 | consentimiento | sancion_apercibimiento | A, B |
| 4/2019 | 2020 | transferencia_internacional | dictamen | A, B |
| 5/020 | 2020 | datos_sensibles | archivo | A, B |
| 10/019 | 2019 | comunicacion_datos | vista_previa | A, B |
| 1/019 | 2019 | comunicacion_datos | dictamen | A, B |
| 25/019 | 2019 | datos_sensibles | sancion_multa | A, B |
| 26/019 | 2019 | consentimiento | archivo | A, B |
| 3/019 | 2019 | comunicacion_datos | vista_previa | A, B |
| 11/018 | 2018 | normativa_general | dictamen | A, B |
| 18/018 | 2018 | otro | otro | A, B |
| 34/018 | 2018 | consentimiento | observacion | A, B |
| 6/018 | 2018 | consentimiento | dictamen | A, B |
| 7/018 | 2018 | consentimiento | dictamen | A, B |
| 1/017 | 2017 | consentimiento | archivo | A, B |
| 42/017 | 2017 | consentimiento | absolucion | A, B |
| 59/017 | 2017 | consentimiento | sancion_multa | A, B |
| 10/016 | 2016 | dictamen_general | dictamen | A, B |
| 1/016 | 2016 | comunicacion_datos | dictamen | A, B |
| 13/016 | 2016 | consentimiento | archivo | A, B |
| 14/016 | 2016 | salud | absolucion | A, B |
| 15/016 | 2016 | consentimiento | absolucion | A, B |
| 20/016 | 2016 | salud | observacion | A, B |
| 2/016 | 2016 | consentimiento | archivo | A, B |
| 4/016 | 2016 | salud | vista_previa | A, B |
| 5/016 | 2016 | consentimiento | observacion | A, B |
| 10/015 | 2015 | consentimiento | archivo | A, B |
| 1/015 | 2015 | consentimiento | vista_previa | A, B |
| 11/015 | 2015 | consentimiento | vista_previa | A, B |
| 18/015 | 2015 | transferencia_internacional | derivacion | A, B |
| 20/015 | 2015 | consentimiento | otro | A, B |
| 20/015 | 2015 | consentimiento | archivo | A, B |
| 21/015 | 2015 | consentimiento | archivo | A, B |
| 6/015 | 2015 | transferencia_internacional | archivo | A, B |
| 13/014 | 2014 | derecho_acceso | dictamen | A, B |
| 15/014 | 2014 | consentimiento | observacion | A, B |
| 17/014 | 2014 | consentimiento | archivo | A, B |
| 25/014 | 2014 | derecho_acceso | observacion | A, B |
| 28/014 | 2014 | datos_sensibles | observacion | A, B |
| 4/014 | 2014 | comunicacion_datos | observacion | A, B |
| 5/014 | 2014 | salud | absolucion | A, B |
| 60/014 | 2014 | derecho_acceso | observacion | A, B |
| 11/013 | 2013 | consentimiento | dictamen | A, B |
| 11/013 | 2013 | consentimiento | archivo | A, B |
| 16/013 | 2013 | consentimiento | archivo | A, B |
| 19/013 | 2013 | salud | dictamen | A, B |
| 21/013 | 2013 | consentimiento | vista_previa | A, B |
| 25/013 | 2013 | dictamen_general | dictamen | A, B |
| 30/013 | 2013 | inscripcion_bd | dictamen | B, C |
| 5/013 | 2013 | otro | otro | B, E |
| 6/013 | 2013 | salud | dictamen | A, B |
| 91/013 | 2013 | videovigilancia | sancion_multa | A, B |
| 137/012 | 2012 | cobranza | archivo | B, E |
| 15/012 | 2012 | transferencia_internacional | dictamen | A, B |
| 21/012 | 2012 | consentimiento | observacion | A, B |
| 22/012 | 2012 | consentimiento | dictamen | A, B |
| 25/012 | 2012 | consentimiento | dictamen | A, B |
| 28/012 | 2012 | consentimiento | observacion | A, B |
| 29/012 | 2012 | consentimiento | absolucion | A, B |
| 6/012 | 2012 | dictamen_general | dictamen | A, B |
| 7/012 | 2012 | consentimiento | observacion | A, B |
| 10/011 | 2011 | consentimiento | observacion | A, B |
| 11/011 | 2011 | consentimiento | dictamen | A, B |
| 1176/011 | 2011 | cobranza | archivo | B, F |
| 1365/2011 | 2011 | recurso_administrativo | archivo | A, B |
| 18/011 | 2011 | seguridad_publica | vista_previa | A, B |
| 26/011 | 2011 | laboral | observacion | A, B |
| 27/011 | 2011 | salud | vista_previa | A, B |
| 28/011 | 2011 | dictamen_general | otro | A, B |
| 33/011 | 2011 | dictamen_general | dictamen | A, B |
| 945/011 | 2011 | normativa_general | vista_previa | A, B |
| 15/010 | 2010 | consentimiento | dictamen | A, B |
| 1897/010 | 2010 | cobranza | otro | B, E |
| 2/010 | 2010 | laboral | dictamen | A, B |
| 2094/010 | 2010 | cobranza | absolucion | B, E |
| 750/010 | 2010 | derecho_acceso | archivo | A, B |
| 891/010 | 2010 | publicacion_internet | archivo | B, E |
| 1/009 | 2009 | transparencia | observacion | A, B |
| 128/009 | 2009 | cobranza | absolucion | B, E |
| 14/009 | 2009 | consentimiento | absolucion | A, B |
| 15/009 | 2009 | consentimiento | absolucion | A, B |
| 2/009 | 2009 | laboral | vista_previa | A, B |
| 32/009 | 2009 | consentimiento | archivo | B, E |
| 71/009 | 2009 | cobranza | archivo | B, E |
| 3/024 | 2024 | comunicacion_datos | dictamen | B |
| 14/020 | 2020 | marketing | sancion_apercibimiento | B |
| 40/020 | 2020 | cobranza | archivo | B |
| 12/019 | 2019 | marketing | observacion | B |
| 40/019 | 2019 | cobranza | sancion_multa | B |
| 76/017 | 2017 | cobranza | sancion_multa | B |
| 77/017 | 2017 | cobranza | observacion | B |
| 85/017 | 2017 | cobranza | observacion | B |
| 87/016 | 2016 | cobranza | sancion_apercibimiento | B |
| 35/012 | 2012 | recurso_administrativo | vista_previa | A |
| 5/011 | 2011 | clearing | archivo | B |
| 28/009 | 2009 | datos_sensibles | absolucion | B |
