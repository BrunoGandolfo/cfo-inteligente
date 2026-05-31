# Criterios jurídicos de favorabilidad para defensa de empresas de cobranza

## Nota de fuentes

Los PDFs del corpus `corpus_defensa/` fueron accesibles y parseables con `pdfplumber`. Esta definición usa como fuentes primarias locales: `WP217_Interes_Legitimo_ES.pdf`, `EDPB_Guidelines_2024_Legitimate_Interest.pdf`, `FENCA_BDIU_White_Paper_GDPR_Debt_Collection.pdf`, `FENCA_Code_of_Conduct_GDPR.pdf`, `GDPR_ES_Reglamento_2016_679.pdf`, `Ley_18331_Uruguay.pdf` y `Convenio_108_Plus_Uruguay_IMPO.html`.

## Definición operativa

Una resolución URCDP es **favorable a la defensa de una empresa de cobranza** cuando, total o parcialmente, reduce el riesgo jurídico de la actividad de cobranza porque:

1. rechaza, archiva o minimiza la imputación;
2. acepta argumentos jurídicos trasladables a otros casos de cobranza;
3. reconoce bases de licitud para tratar datos vinculados a deuda, solvencia, cumplimiento, localización o gestión de cobro;
4. encuadra el eventual incumplimiento como formal, subsanable o de baja gravedad;
5. preserva la legitimidad general del modelo de cobranza, aun si sanciona una práctica concreta.

El punto central no es solo el resultado. Una resolución con sanción puede ser útil si contiene razonamientos citables: por ejemplo, que el tratamiento crediticio está autorizado por el art. 22 de la Ley 18.331, que la comunicación de datos puede apoyarse en interés legítimo bajo condiciones del art. 17, que la cobranza de una deuda cierta responde a una finalidad legítima, o que la discusión se limita a proporcionalidad, actualización o información al titular.

## Criterios de favorabilidad

### C1. Resultado final exoneratorio o de cierre sin sanción

**Definición.** Archivo, desestimación, clausura de actuaciones, declaración de inexistencia de infracción, o cierre por corrección suficiente sin sanción.

**Relevancia defensiva.** Es el criterio de mayor valor forense porque permite sostener que, ante hechos análogos, la URCDP no considera que la conducta configure infracción sancionable. Sirve para pedir archivo temprano o para mostrar consistencia administrativa.

**Sustento.** La Ley 18.331 art. 35 prevé una escala sancionatoria, no una obligación automática de sancionar. Los principios del art. 5 son criterios interpretativos para resolver casos. El Convenio 108+ art. 12 exige sanciones y remedios apropiados, lo que presupone proporcionalidad. EDPB 2024, párrs. 31-33, indica que el balance no busca eliminar todo impacto sino evitar un impacto desproporcionado.

**Indicadores.** `resultado_archivo`, `sin_infraccion`, `denuncia_desestimada`, `cumplimiento_suficiente`.

### C2. Sanción mínima o no pecuniaria

**Definición.** Observación o apercibimiento, o multa baja respecto del máximo legal, especialmente cuando la URCDP reconoce cooperación, ausencia de daño, corrección posterior o duda interpretativa razonable.

**Relevancia defensiva.** Aunque no absuelve, ayuda a discutir quantum, proporcionalidad y ausencia de gravedad. También permite construir una defensa subsidiaria: si la URCDP entiende que hubo incumplimiento, que aplique el tramo menor.

**Sustento.** Ley 18.331 art. 35: las sanciones se gradúan por gravedad, reiteración o reincidencia; la escala incluye observación, apercibimiento, multa, suspensión y clausura. Convenio 108+ art. 12 exige sanciones apropiadas. GDPR art. 35.7 y Convenio 108+ art. 10 reflejan una lógica de evaluación de riesgos, medidas y garantías, útil para graduar consecuencias.

**Indicadores.** `sancion_observacion`, `sancion_apercibimiento`, `multa_baja`, `sin_reincidencia`, `subsanacion_valorada`.

### C3. Reconocimiento de finalidad legítima de cobranza o recupero de crédito

**Definición.** La resolución acepta que cobrar una deuda, gestionar incumplimientos, recuperar crédito, reclamar obligaciones o informar solvencia patrimonial son finalidades legítimas si se respetan los límites de la ley.

**Relevancia defensiva.** Es el argumento troncal para empresas de cobranza. Desplaza el caso desde "tratamiento ilegítimo por cobrar" hacia una discusión técnica sobre necesidad, proporcionalidad, exactitud, información y seguridad.

**Sustento.** Ley 18.331 art. 22 autoriza expresamente el tratamiento destinado a informar solvencia patrimonial o crediticia, incluyendo cumplimiento o incumplimiento de obligaciones comerciales o crediticias, conducta comercial y capacidad de pago, con fuentes públicas, información del acreedor o supuestos de la ley. FENCA BDIU White Paper, secs. 3.1.2 y 3.1.3, sostiene que la ejecución de créditos es un interés justificado y que la recolección de datos de cobranza puede justificarse por GDPR art. 6(1)(b) o 6(1)(f). GDPR art. 6(1)(f) admite intereses legítimos del responsable o de terceros si no prevalecen los derechos del titular.

**Indicadores.** `finalidad_cobranza_legitima`, `credito_art22`, `recupero_deuda`, `interes_acreedor_reconocido`.

### C4. Aceptación de interés legítimo o interés del tercero acreedor

**Definición.** La resolución razona que la empresa, el acreedor o ambos tienen un interés real, lícito y actual en tratar datos para cobrar, negociar, evaluar recupero, evitar costos o ejercer derechos.

**Relevancia defensiva.** Permite defender tratamientos no basados exclusivamente en consentimiento, especialmente comunicaciones desde el acreedor, gestión por mandatarios, cesionarios, estudios jurídicos o agencias de cobranza.

**Sustento.** GDPR art. 6(1)(f) y considerando 47: el interés legítimo puede ser base jurídica si no prevalecen derechos del titular y deben considerarse expectativas razonables. EDPB 2024, párrs. 6-7 y 17, exige tres condiciones acumulativas: interés legítimo, necesidad y balance; el interés debe ser lícito, preciso, real y actual. WP217, sección III.3.1, usa los mismos criterios: licitud, especificidad y actualidad. Ley 18.331 art. 17 admite comunicación para fines directamente relacionados con el interés legítimo del emisor y destinatario, con consentimiento salvo excepciones del art. 9.

**Indicadores.** `interes_legitimo_aceptado`, `interes_tercero_acreedor`, `art17_comunicacion`, `base_no_consentimiento`.

### C5. Necesidad y minimización del dato tratado

**Definición.** La resolución reconoce que los datos tratados eran adecuados, relevantes y no excesivos para el fin de cobranza: identidad, domicilio, contacto, monto, estado de la deuda, documentación de origen, historial necesario o información de pago.

**Relevancia defensiva.** Es el principal criterio para distinguir cobranza legítima de prácticas abusivas. Si el universo de datos se limita a lo necesario para cobrar, ubicar al deudor, verificar deuda o evitar reclamos improcedentes, la defensa gana fuerza.

**Sustento.** Ley 18.331 art. 7: datos veraces, adecuados, ecuánimes y no excesivos; art. 8: prohibición de finalidades distintas o incompatibles. Convenio 108+ art. 5.4.c exige datos adecuados, relevantes y no excesivos; art. 5.4.e exige conservación no mayor a la necesaria. EDPB 2024, párrs. 28-29, aclara que "necesario" no significa meramente útil y exige considerar alternativas menos intrusivas. WP217, fase 3 del test, exige analizar medios menos invasivos.

**Indicadores.** `datos_minimos`, `datos_adecuados`, `no_excesivo`, `alternativas_menos_intrusivas_analizadas`.

### C6. Veracidad, exactitud y actualización como eje de cumplimiento

**Definición.** La resolución valora que la empresa trató datos ciertos, documentados, actualizados o corregidos oportunamente; o que el problema fue un error puntual de actualización, no ilegitimidad estructural del tratamiento.

**Relevancia defensiva.** En cobranzas, la defensa suele depender de demostrar deuda existente, origen lícito de datos y trazabilidad de pagos/cancelaciones. Si la URCDP encuadra la discusión en exactitud y actualización, permite acotar el caso.

**Sustento.** Ley 18.331 art. 7 exige exactitud, actualización y supresión/sustitución/completitud de datos inexactos; art. 22 exige que los responsables de bases crediticias se limiten al tratamiento objetivo y actualicen cancelaciones en plazos específicos. Convenio 108+ art. 5.4.d exige datos precisos y actualizados cuando sea necesario.

**Indicadores.** `deuda_acreditada`, `dato_actualizado`, `error_puntual`, `rectificacion_oportuna`, `tratamiento_objetivo`.

### C7. Fuente lícita y trazabilidad del origen del dato

**Definición.** La resolución acepta que los datos provienen del acreedor, del propio titular, de fuentes públicas, de una relación contractual/profesional, o de una circunstancia autorizada por la ley.

**Relevancia defensiva.** La licitud de origen reduce la exposición por consentimiento y comunicación. En cobranzas, es especialmente relevante cuando la agencia recibe datos del acreedor o de documentación contractual.

**Sustento.** Ley 18.331 art. 9 exceptúa consentimiento cuando los datos provienen de fuentes públicas, obligaciones legales, listados limitados o derivan de una relación contractual, científica o profesional y son necesarios para su desarrollo o cumplimiento. Ley 18.331 art. 22 autoriza datos crediticios obtenidos de fuentes públicas, del acreedor o en circunstancias previstas por la ley. FENCA BDIU, sec. 3.1.1, identifica como datos típicos de cobranza nombre, dirección, contacto, monto y fundamento legal de la deuda transmitidos por el cliente-acreedor.

**Indicadores.** `fuente_acreedor`, `fuente_publica`, `relacion_contractual`, `trazabilidad_documental`.

### C8. Compatibilidad de finalidad en gestión de cobranza

**Definición.** La resolución admite que el uso ulterior de datos para gestionar, priorizar, documentar, negociar o hacer más eficiente la cobranza es compatible con el fin inicial de cumplimiento/recupero de la obligación.

**Relevancia defensiva.** Es clave para defender sistemas internos de gestión de cobranza, scoring de recupero, segmentación operativa, asignación de carteras y prevención de gestiones inútiles o costosas.

**Sustento.** Ley 18.331 art. 8 prohíbe finalidades distintas o incompatibles, lo que permite defender finalidades ulteriores compatibles. GDPR art. 6(4) lista factores de compatibilidad: vínculo entre fines, contexto de recolección, relación titular-responsable, naturaleza de datos, consecuencias y garantías. FENCA BDIU, secs. 4.1 a 4.2.2, sostiene que la gestión de cobranza y optimización de procesos puede ser finalidad paralela o compatible cuando sigue orientada a reclamar deudas impagas y reducir costos para las partes.

**Indicadores.** `finalidad_compatible`, `gestion_cobranza`, `optimizacion_procesos`, `sin_cambio_finalidad_ilicito`.

### C9. Expectativas razonables del titular/deudor

**Definición.** La resolución considera que un titular que mantiene una relación contractual, comercial o crediticia y cae en incumplimiento puede razonablemente prever tratamientos proporcionados para reclamar, verificar, comunicar o gestionar la deuda.

**Relevancia defensiva.** Permite neutralizar denuncias basadas en sorpresa absoluta frente al contacto de cobranza, siempre que no haya hostigamiento, difusión indebida, datos sensibles o tratamiento opaco.

**Sustento.** GDPR considerando 47 exige atender expectativas razonables basadas en la relación con el responsable. EDPB 2024, párr. 53-54, aclara que las expectativas razonables dependen del vínculo, contexto, servicio, tipo de titular y requisitos legales. WP217, sección sobre expectativas razonables, destaca la relación, servicio y obligaciones contractuales como factores relevantes. FENCA BDIU, sec. 4.2.2, vincula la gestión de deuda con la relación obligacional previa.

**Indicadores.** `expectativa_razonable`, `relacion_previa`, `deudor_cliente`, `contacto_previsible`.

### C10. Proporcionalidad, no hostigamiento y medios de contacto adecuados

**Definición.** La resolución diferencia entre contacto legítimo de cobranza y métodos opresivos, intrusivos, públicos, humillantes, repetitivos o dirigidos a terceros no pertinentes.

**Relevancia defensiva.** Una empresa de cobranza necesita resoluciones que digan no solo qué está prohibido, sino qué modalidad de contacto es tolerable: identificación clara, discreción, reserva, frecuencia razonable, no exposición pública y canales pertinentes.

**Sustento.** Ley 18.331 art. 7 prohíbe recolección por medios desleales, fraudulentos, abusivos o extorsivos; art. 11 exige reserva y uso exclusivo para operaciones habituales del giro. Convenio 108+ art. 5.1 exige proporcionalidad y equilibrio justo. FENCA Code of Conduct, secs. 4 y 6, exige identificación de la agencia, confidencialidad, pasos razonables antes de acción legal, no usar métodos opresivos o intrusivos, no avergonzar públicamente al deudor y actuar con discreción al contactarlo.

**Indicadores.** `contacto_discreto`, `sin_hostigamiento`, `sin_terceros_indebidos`, `frecuencia_razonable`, `identificacion_clara`.

### C11. Transparencia e información al titular

**Definición.** La resolución valora que el titular fue informado de finalidad, responsable, destinatarios, consecuencias y vías de ejercicio de derechos; o que la falta informativa fue acotada y subsanable.

**Relevancia defensiva.** La transparencia convierte una práctica potencialmente discutible en defendible. También ayuda a separar infracciones formales de un supuesto tratamiento materialmente ilícito.

**Sustento.** Ley 18.331 art. 13 exige informar finalidad, destinatarios, existencia de la base, identidad y domicilio del responsable, obligatoriedad/facultatividad, consecuencias y derechos. Convenio 108+ art. 8 exige informar identidad, fundamentos legales, propósitos, categorías, destinatarios y formas de ejercer derechos. GDPR arts. 12-14 imponen información transparente y accesible. EDPB 2024, párrs. 53 y 57, advierte que informar no basta por sí solo para crear expectativa razonable, pero sigue siendo una obligación base.

**Indicadores.** `informacion_suficiente`, `responsable_identificado`, `destinatarios_informados`, `subsanacion_transparencia`.

### C12. Respuesta diligente a derechos del titular

**Definición.** La resolución reconoce que la empresa respondió accesos, rectificaciones, cancelaciones, oposiciones, bloqueos o pedidos de información dentro de plazo razonable o con justificación suficiente.

**Relevancia defensiva.** En expedientes de URCDP, la conducta posterior pesa. La diligencia reduce gravedad, demuestra buena fe y permite pedir archivo o sanción mínima.

**Sustento.** Ley 18.331 arts. 14-16 regulan acceso, rectificación, actualización, inclusión, supresión e impugnación de valoraciones personales. Convenio 108+ art. 9 reconoce derechos de acceso, razonamiento subyacente, oposición, rectificación y eliminación; admite oposición salvo fundamentos legítimos superiores del responsable. EDPB 2024, párr. 61, enfatiza facilitar el ejercicio de derechos y responder sin dilaciones indebidas.

**Indicadores.** `derecho_acceso_contestado`, `rectificacion_realizada`, `oposicion_evaluada`, `bloqueo_o_supresion`, `diligencia_post_denuncia`.

### C13. Responsabilidad proactiva, documentación y buena fe

**Definición.** La resolución pondera contratos, políticas, registros, análisis de legitimidad, controles internos, capacitación, auditorías, canales de reclamo, medidas de seguridad y cooperación con URCDP.

**Relevancia defensiva.** Es un multiplicador de favorabilidad: aun ante un error, permite mostrar diligencia organizacional y baja culpabilidad. También aumenta aplicabilidad transversal porque transforma una resolución en guía de compliance.

**Sustento.** Ley 18.331 art. 12 impone responsabilidad del responsable y encargado e incorpora responsabilidad proactiva. Convenio 108+ art. 10 exige medidas necesarias para cumplir y poder demostrar cumplimiento, evaluar impacto probable y diseñar el tratamiento para prevenir o minimizar riesgos. WP217, sección III.3.5, recomienda documentar suficientemente el test de interés legítimo para verificación por autoridades y tribunales. EDPB 2024, párr. 59, asigna al responsable la carga de demostrar que el balance fue realizado apropiadamente.

**Indicadores.** `accountability`, `test_documentado`, `contratos_y_politicas`, `cooperacion_urcdp`, `buena_fe`.

### C14. Salvaguardas adicionales y mitigación de impacto

**Definición.** La resolución atribuye valor a medidas que exceden el mínimo: bloqueo preventivo durante disputa, supresión anticipada, reducción de frecuencia de contacto, exclusión de datos sensibles, revisión humana, seudonimización, segmentación por riesgo, canal preferente de contacto o auditoría de proveedores.

**Relevancia defensiva.** Las salvaguardas pueden inclinar el balance de interés legítimo y reducir sanción. Son especialmente útiles cuando el caso involucra scoring, automatización o uso ulterior.

**Sustento.** EDPB 2024, párrs. 57-59, permite considerar medidas mitigadoras adicionales que vayan más allá de obligaciones legales y exige rehacer el balance tras adoptarlas. WP217 enumera garantías como minimización, separación funcional, anonimización, cifrado y medidas organizativas. Convenio 108+ art. 10.2 exige examinar impacto probable y diseñar para prevenir o minimizar riesgo.

**Indicadores.** `salvaguardas_extra`, `revision_humana`, `bloqueo_preventivo`, `seudonimizacion`, `mitigacion_impacto`.

### C15. Automatización, perfilado o scoring limitado a gestión interna

**Definición.** La resolución acepta que el uso de valores de probabilidad, segmentación o scoring para ordenar gestiones de cobro no produce por sí mismo una decisión jurídicamente significativa si no determina automáticamente efectos externos graves para el titular.

**Relevancia defensiva.** Es crítico para empresas que usan modelos de priorización. Una resolución así permite distinguir gestión interna de cobranza de decisiones automatizadas prohibidas o de alto impacto.

**Sustento.** Convenio 108+ art. 9.1.a reconoce el derecho a no estar sujeto a decisiones que afecten significativamente basadas únicamente en tratamiento automatizado sin considerar opiniones. GDPR art. 22 se enfoca en decisiones basadas únicamente en tratamiento automatizado que produzcan efectos jurídicos o afecten significativamente. EDPB 2024, párr. 82, exige evaluar nivel de detalle, amplitud, impacto, combinación futura y garantías de no discriminación y exactitud. FENCA BDIU, sec. 5.1.3, sostiene que el art. 22 GDPR generalmente no aplica cuando las probabilidades se usan para optimizar procesos internos de cobranza y no producen efectos jurídicos directos ni efectos similares.

**Indicadores.** `scoring_interno`, `sin_decision_art22`, `revision_humana`, `no_efecto_juridico_directo`, `perfilado_limitado`.

### C16. Aplicabilidad transversal del razonamiento

**Definición.** La resolución formula reglas generales o criterios abstractos aplicables a cobranzas análogas, no solo una conclusión casuística irrepetible.

**Relevancia defensiva.** Es el criterio de "valor precedencial práctico". Una resolución es altamente útil cuando el abogado puede citar su ratio en otros expedientes: deuda cierta, datos del acreedor, contacto proporcionado, actualización, base crediticia, interés legítimo, falta de daño, buena fe.

**Sustento.** WP217 y EDPB estructuran el interés legítimo como metodología replicable: interés lícito/específico/actual, necesidad, balance, expectativas y garantías. Ley 18.331 art. 5 indica que los principios generales sirven como criterio interpretativo. Convenio 108+ art. 5 formula principios generales de proporcionalidad, finalidad, calidad y equilibrio.

**Indicadores.** `ratio_general`, `criterio_replicable`, `doctrina_administrativa`, `alta_citabilidad`.

## Taxonomía operacionalizable

### 1. Grado final de favorabilidad

Usar una escala de cinco niveles:

| Grado | Etiqueta | Definición breve |
| --- | --- | --- |
| F5 | Altamente favorable | Archivo, desestimación o no infracción, más razonamiento general útil para cobranza. |
| F4 | Favorable | Sanción inexistente o mínima, con aceptación de argumentos centrales de defensa. |
| F3 | Mixta útil | Hay sanción, pero contiene una ratio aislada valiosa y trasladable. |
| F2 | Débilmente útil | Resultado adverso con alguna consideración menor sobre graduación, buena fe o subsanación. |
| F1 | No favorable | Sanción grave o razonamiento contrario a la licitud/proporcionalidad de la cobranza. |

### 2. Componentes de puntaje

Puntaje sugerido: 0 a 100.

| Componente | Máximo | Qué mide |
| --- | ---: | --- |
| Resultado | 25 | Archivo/no infracción/sanción mínima vs sanción grave. |
| Argumentos aceptados | 30 | Interés legítimo, art. 22, finalidad, necesidad, proporcionalidad, fuente lícita. |
| Gravedad/sanción | 15 | Observación/apercibimiento/multa baja/subsanación/reincidencia. |
| Transversalidad | 20 | Ratio general, lenguaje abstracto, analogía con otras carteras/casos. |
| Conducta de cumplimiento | 10 | Buena fe, cooperación, respuesta a derechos, controles y documentación. |

Interpretación:

| Puntaje | Resultado |
| ---: | --- |
| 80-100 | `alta_favorabilidad` |
| 60-79 | `favorable` |
| 40-59 | `mixta_util` |
| 20-39 | `baja_utilidad` |
| 0-19 | `adversa` |

### 3. Flags acumulables para búsqueda jurídica

Estos flags deben poder acumularse independientemente del grado final:

- `resultado_archivo`
- `sin_infraccion`
- `sancion_minima`
- `multa_baja`
- `interes_legitimo_aceptado`
- `art22_crediticio`
- `art17_comunicacion`
- `relacion_contractual_art9`
- `fuente_acreedor`
- `fuente_publica`
- `finalidad_cobranza_legitima`
- `finalidad_compatible`
- `datos_minimos`
- `deuda_acreditada`
- `dato_actualizado`
- `rectificacion_oportuna`
- `contacto_discreto`
- `sin_hostigamiento`
- `transparencia_suficiente`
- `derechos_atendidos`
- `buena_fe`
- `cooperacion_urcdp`
- `accountability`
- `salvaguardas_extra`
- `scoring_interno`
- `no_decision_automatizada_significativa`
- `ratio_general`
- `alta_citabilidad`

### 4. Categorías jurídicas de uso por el abogado

| Categoría | Uso defensivo inmediato |
| --- | --- |
| Licitud de base | Defender que no todo requiere consentimiento: arts. 9, 17 y 22 Ley 18.331; GDPR 6(1)(b)/(f). |
| Proporcionalidad del medio | Defender canales, frecuencia, datos mínimos y reserva. |
| Exactitud y deuda | Probar deuda, origen, actualización y corrección. |
| Gestión interna | Defender scoring, priorización y segmentación sin efecto jurídico externo. |
| Mitigación | Bajar sanción por cooperación, subsanación, controles y ausencia de reincidencia. |
| Precedente transversal | Citar resoluciones con ratio replicable en otros expedientes. |

## Resoluciones paradigmáticas que deberían marcarse como altamente favorables

1. **Archivo por deuda cierta y datos recibidos del acreedor.** Denuncia por contacto de cobranza; URCDP archiva porque la deuda está documentada, los datos provienen del acreedor, el tratamiento se limita a nombre/contacto/monto/origen y la finalidad es reclamar una obligación.

2. **Desestimación por art. 22 Ley 18.331.** Reclamo contra tratamiento de información de incumplimiento comercial; URCDP reconoce autorización legal para datos de actividad comercial o crediticia, con tratamiento objetivo y dentro de plazos.

3. **No infracción por comunicación acreedor-agencia.** El titular cuestiona transferencia a empresa de cobranza; URCDP entiende que la comunicación está directamente relacionada con interés legítimo del acreedor y destinatario, y cae en supuestos legales por relación contractual/necesidad.

4. **Archivo por contacto proporcionado.** Denuncia por llamadas o mensajes; URCDP constata identificación clara de la agencia, frecuencia razonable, ausencia de difusión a terceros y canal de oposición operativo.

5. **Cierre por rectificación oportuna.** Existió dato desactualizado de cancelación, pero la empresa corrigió al recibir documentación, bloqueó gestiones y notificó a bases vinculadas; URCDP archiva o aplica observación.

6. **Sanción mínima con aceptación del modelo de cobranza.** URCDP sanciona por defecto informativo formal, pero declara legítimos la finalidad de cobranza, el origen de datos y el contacto al deudor.

7. **Resolución favorable sobre scoring interno.** Denuncia por perfilado; URCDP concluye que la segmentación solo prioriza gestiones internas, no decide concesión de crédito, no produce efectos jurídicos directos y tiene revisión humana.

8. **Archivo por oposición infundada del deudor.** El titular pide supresión total pese a deuda vigente; URCDP reconoce que la oposición no desplaza fundamentos legítimos superiores vinculados al reclamo documentado y conservación necesaria.

9. **Resolución por buena fe y accountability.** Hubo incidente menor o reclamo individual, pero la empresa acredita políticas, contratos, registros, capacitación, canal de derechos y cooperación; URCDP reduce o descarta sanción.

10. **Desestimación por finalidad compatible.** Uso de datos de cartera previa para evitar gestiones duplicadas o costosas frente al mismo deudor; URCDP acepta compatibilidad porque la finalidad sigue siendo gestión de obligaciones impagas y reduce impacto.

## Patrones de razonamiento aislados valiosos aunque exista sanción

1. **"La cobranza de deuda cierta es finalidad legítima."** Aunque se sancione por exceso de llamadas o falta de información, esta frase permite defender la base material del tratamiento.

2. **"El defecto es de actualización, no de licitud de origen."** Útil para separar errores operativos de una acusación de base ilegítima o tratamiento clandestino.

3. **"La información crediticia está autorizada bajo condiciones del art. 22."** Aunque haya sanción por plazo, subjetividad o falta de actualización, confirma el marco habilitante.

4. **"La comunicación al gestor de cobro puede responder al interés legítimo de emisor y destinatario."** Aunque falte aviso o contrato, sirve para defender la transferencia en casos con mejores hechos.

5. **"La proporcionalidad depende de canal, frecuencia, reserva y destinatario."** Aunque el caso sancione hostigamiento, deja un estándar positivo para diseñar y defender contactos razonables.

6. **"La respuesta posterior y la cooperación inciden en la graduación."** Útil para pedir observación/apercibimiento o reducción de multa cuando hubo subsanación.

7. **"La oposición del titular no es absoluta si hay fundamentos legítimos superiores."** Alineado con Convenio 108+ art. 9.1.d y GDPR art. 21; útil frente a pedidos de supresión de deudas vigentes.

8. **"El scoring interno no equivale necesariamente a decisión automatizada significativa."** Útil si la sanción se debió a transparencia insuficiente pero no a la existencia del modelo.

## Regla práctica de clasificación

Marcar una resolución como `alta_favorabilidad` cuando cumpla al menos una condición fuerte y dos condiciones auxiliares:

Condiciones fuertes:

- archivo, desestimación o inexistencia de infracción;
- aceptación expresa de interés legítimo/finalidad de cobranza;
- aplicación favorable del art. 22 Ley 18.331;
- aceptación de fuente acreedor/relación contractual como origen lícito;
- ratio general sobre proporcionalidad de contacto o gestión de deuda.

Condiciones auxiliares:

- sanción nula, observación o apercibimiento;
- deuda documentada;
- datos mínimos;
- ausencia de datos sensibles;
- ausencia de difusión a terceros;
- respuesta diligente a derechos;
- rectificación/bloqueo oportuno;
- cooperación con URCDP;
- controles internos acreditados;
- lenguaje de la resolución reutilizable en otros casos.

Marcar como `mixta_util` cuando la resolución sancione, pero tenga al menos uno de los patrones aislados valiosos listados arriba.

Marcar como `adversa` cuando la ratio niegue la legitimidad de la cobranza como finalidad, rechace el interés legítimo en abstracto para agencias de cobro, declare ilegítima la comunicación acreedor-agencia aun con deuda cierta, o trate el contacto proporcionado como ilícito por el solo hecho de reclamar una deuda.

