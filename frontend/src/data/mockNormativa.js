const buildLeyMeta = (norma) => ({
  numero: norma.numero,
  anio: norma.anio,
  nombre: norma.nombre,
  tipo_norma: norma.tipo_norma,
})

const buildArticulo = (norma, articulo) => ({
  ...articulo,
  norma_id: norma.id,
  ley: buildLeyMeta(norma),
})

const MOCK_NORMAS_BASE = [
  {
    id: 'norma-16060',
    tipo_norma: 'LEY',
    numero: 16060,
    anio: 1989,
    nombre: 'Ley de Sociedades Comerciales',
    fecha_promulgacion: '1989-09-04',
    aliases: [
      'Ley de Sociedades',
      'Sociedades Comerciales',
      'Ley 16.060',
      'LSC',
    ],
    resumen:
      'Marco general de constitución, funcionamiento, transformación, fusión y disolución de las sociedades comerciales en Uruguay.',
    relaciones_entrantes: [
      {
        id: 'rel-16060-entrante-19484',
        tipo: 'modificada_por',
        norma: {
          tipo_norma: 'LEY',
          numero: 19484,
          anio: 2017,
          nombre: 'Ley de inclusión financiera',
        },
        descripcion:
          'Ajusta exigencias de identificación societaria y trazabilidad documental en operaciones corporativas.',
      },
      {
        id: 'rel-16060-entrante-19820',
        tipo: 'modificada_por',
        norma: {
          tipo_norma: 'LEY',
          numero: 19820,
          anio: 2019,
          nombre: 'Ley de fomento del emprendedurismo',
        },
        descripcion:
          'Introduce la SAS como vehículo societario flexible y armoniza reglas de gobierno corporativo.',
      },
    ],
    relaciones_salientes: [
      {
        id: 'rel-16060-saliente-14910',
        tipo: 'modifica',
        norma: {
          tipo_norma: 'LEY',
          numero: 14910,
          anio: 1979,
          nombre: 'Régimen previo de sociedades comerciales',
        },
        descripcion:
          'Sustituye el régimen anterior y consolida un sistema unificado para sociedades comerciales.',
      },
    ],
    articulos: [
      {
        id: 'art-16060-1',
        numero_articulo: '1',
        titulo: 'Concepto y ámbito',
        texto:
          'Habrá sociedad comercial cuando dos o más personas, o una sola en los casos admitidos por la ley, se obliguen a realizar aportes para aplicarlos al ejercicio de una actividad organizada, con el fin de participar en los resultados y soportar las pérdidas según el tipo social adoptado. El contrato social y los actos posteriores deberán interpretarse de buena fe y conforme a la finalidad económica perseguida por las partes.',
        notas:
          'Artículo de apertura utilizado con frecuencia en litigios sobre existencia y prueba del vínculo societario.',
        referencias:
          'Contratos asociativos; personería jurídica; responsabilidad de socios.',
        indexacion:
          'sociedades comerciales, constitución, aportes, socios',
      },
      {
        id: 'art-16060-2',
        numero_articulo: '2',
        titulo: 'Tipicidad societaria',
        texto:
          'Las sociedades comerciales deberán adoptar alguno de los tipos previstos por la presente ley. La inobservancia del tipo no impedirá que las relaciones internas y externas sean apreciadas conforme a la realidad del negocio, a la actuación de los administradores y a la protección de terceros de buena fe. La calificación judicial atenderá a la organización patrimonial, al propósito lucrativo y a la forma de representación asumida.',
        notas:
          'Se usa como base para reencuadre de sociedades irregulares o de hecho.',
        referencias:
          'Irregularidad; nulidad; protección de terceros.',
        indexacion:
          'tipicidad, tipos societarios, sociedades de hecho',
      },
      {
        id: 'art-16060-16',
        numero_articulo: '16',
        titulo: 'Personería jurídica',
        texto:
          'La sociedad regularmente constituida adquiere personería jurídica desde la celebración del contrato o desde la inscripción cuando esta sea exigida para el tipo social correspondiente. La personería habilita a actuar en juicio, adquirir derechos, contraer obligaciones y desarrollar actos necesarios para el giro social, sin perjuicio de la responsabilidad propia de administradores y socios cuando la ley lo disponga.',
        notas:
          'Muy citado en expedientes de ejecución y responsabilidad contractual.',
        referencias:
          'Registro; representación social; patrimonio separado.',
        indexacion:
          'personería jurídica, inscripción, representación',
      },
      {
        id: 'art-16060-87',
        numero_articulo: '87',
        titulo: 'Administración y representación',
        texto:
          'La administración de la sociedad corresponde a las personas designadas por el contrato o por el órgano competente. Los administradores deberán obrar con lealtad y diligencia de un buen hombre de negocios, guardar reserva sobre la información sensible y evitar conflictos de interés que comprometan a la sociedad o a los socios. Los actos realizados dentro del objeto social obligan a la sociedad aun cuando excedan instrucciones internas no oponibles a terceros.',
        notas:
          'Relevante para medidas cautelares y responsabilidad de directores.',
        referencias:
          'Deber de diligencia; abuso de facultades; conflictos de interés.',
        indexacion:
          'administradores, representación, deber fiduciario',
      },
      {
        id: 'art-16060-284',
        numero_articulo: '284',
        titulo: 'Transformación societaria',
        texto:
          'La transformación no disuelve la sociedad ni altera la continuidad de sus derechos y obligaciones. El cambio de tipo deberá resolverse con las mayorías exigidas para la reforma del contrato, documentarse en forma regular y cumplir con la publicidad e inscripción correspondientes. Los acreedores conservarán las garantías y podrán oponerse cuando acrediten un perjuicio actual o inminente derivado de la modificación estructural.',
        notas:
          'Aplicable en reorganizaciones y procesos de due diligence.',
        referencias:
          'Fusión; escisión; oposición de acreedores.',
        indexacion:
          'transformación, reorganización societaria, acreedores',
      },
    ],
  },
  {
    id: 'norma-18083',
    tipo_norma: 'LEY',
    numero: 18083,
    anio: 2006,
    nombre: 'Reforma Tributaria',
    fecha_promulgacion: '2006-12-27',
    aliases: [
      'Reforma Tributaria',
      'Ley 18.083',
      'IRPF',
      'Fuente uruguaya',
    ],
    resumen:
      'Reestructura el sistema tributario uruguayo, crea nuevos impuestos a la renta y redefine el concepto de rentas de fuente uruguaya.',
    relaciones_entrantes: [
      {
        id: 'rel-18083-entrante-18172',
        tipo: 'modificada_por',
        norma: {
          tipo_norma: 'LEY',
          numero: 18172,
          anio: 2007,
          nombre: 'Ajustes a la reforma tributaria',
        },
        descripcion:
          'Introdujo precisiones sobre rentas empresariales y tratamientos diferenciales de determinadas actividades.',
      },
      {
        id: 'rel-18083-entrante-19630',
        tipo: 'modificada_por',
        norma: {
          tipo_norma: 'LEY',
          numero: 19630,
          anio: 2018,
          nombre: 'Rendición de Cuentas 2018',
        },
        descripcion:
          'Recalibra reglas de fuente uruguaya y de deducibilidad en supuestos transfronterizos.',
      },
    ],
    relaciones_salientes: [
      {
        id: 'rel-18083-saliente-16871',
        tipo: 'modifica',
        norma: {
          tipo_norma: 'LEY',
          numero: 16871,
          anio: 1997,
          nombre: 'Texto Ordenado 1996',
        },
        descripcion:
          'Sustituye referencias históricas al IRA y al IRIC por el nuevo esquema de imposición a la renta.',
      },
    ],
    articulos: [
      {
        id: 'art-18083-1',
        numero_articulo: '1',
        titulo: 'Derogaciones iniciales',
        texto:
          'Deróganse los tributos incompatibles con la nueva estructura impositiva y se establece un régimen de transición para la sustitución del IRP, COFIS e impuestos específicos que dejan de responder al diseño general de la reforma. Las referencias legales a los tributos sustituidos se entenderán efectuadas a los nuevos impuestos cuando la naturaleza del hecho generador así lo requiera.',
        notas:
          'Artículo de transición y correspondencia normativa.',
        referencias:
          'IRP; COFIS; remisiones legales.',
        indexacion:
          'derogaciones, transición tributaria, impuestos sustituidos',
      },
      {
        id: 'art-18083-3',
        numero_articulo: '3',
        titulo: 'Rentas empresariales',
        texto:
          'Constituyen rentas empresariales las obtenidas por sujetos que combinen capital y trabajo con organización y permanencia, cualquiera sea la forma jurídica utilizada. Se comprenderán las rentas derivadas de explotaciones agropecuarias, industriales, comerciales y de servicios, así como aquellas actividades que por su volumen, habitualidad o estructura excedan el mero rendimiento del capital. La determinación del resultado atenderá a criterios de devengado y a reglas específicas de valuación y deducción.',
        notas:
          'Suele coexistir con consultas sobre IRAE e hipótesis de habitualidad.',
        referencias:
          'IRAE; habitualidad; devengado.',
        indexacion:
          'rentas empresariales, irae, habitualidad',
      },
      {
        id: 'art-18083-13',
        numero_articulo: '13',
        titulo: 'Rentas de fuente uruguaya',
        texto:
          'Se consideran rentas de fuente uruguaya las provenientes de actividades desarrolladas, bienes situados o derechos utilizados económicamente en territorio nacional. También se tendrán por comprendidas determinadas utilidades empresariales y prestaciones de servicios cuando la explotación económica se verifique en Uruguay o el resultado sea atribuible al mercado uruguayo. La reglamentación podrá establecer criterios complementarios para operaciones complejas y estructuras con componentes locales y extranjeros.',
        notas:
          'Base de múltiples consultas en fiscalidad internacional.',
        referencias:
          'Fuente uruguaya; servicios transfronterizos; explotación económica.',
        indexacion:
          'rentas fuente uruguaya, fiscalidad internacional, servicios',
      },
      {
        id: 'art-18083-48',
        numero_articulo: '48',
        titulo: 'Impuesto a las Rentas de las Personas Físicas',
        texto:
          'Créase el Impuesto a las Rentas de las Personas Físicas, que gravará las rentas obtenidas por personas residentes conforme a categorías que distinguen rendimientos del capital, incrementos patrimoniales y rentas del trabajo. La ley estructura deducciones, retenciones y reglas de liquidación diferenciadas según la naturaleza del ingreso y la capacidad contributiva del sujeto pasivo.',
        notas:
          'Artículo nodal para criterios de residencia y liquidación IRPF.',
        referencias:
          'IRPF; residencia fiscal; categorías de renta.',
        indexacion:
          'irpf, personas físicas, residencia fiscal',
      },
      {
        id: 'art-18083-64',
        numero_articulo: '64',
        titulo: 'Campaña masiva y personalizada',
        texto:
          'Destínase a la Dirección General Impositiva una partida específica para realizar una campaña masiva y personalizada de difusión e información acerca de la nueva estructura tributaria. El objetivo es facilitar la comprensión pública del alcance de la reforma, promover el adecuado cumplimiento voluntario y acompañar la transición de contribuyentes y operadores hacia los nuevos regímenes de rentas, deducciones, retenciones y fuente uruguaya.',
        notas:
          'Aparece en búsquedas amplias por el vocabulario de la reforma.',
        referencias:
          'DGI; difusión; cumplimiento voluntario.',
        indexacion:
          'campaña tributaria, dgi, reforma tributaria',
      },
    ],
  },
  {
    id: 'norma-19574',
    tipo_norma: 'LEY',
    numero: 19574,
    anio: 2017,
    nombre: 'Ley Integral Contra el Lavado de Activos',
    fecha_promulgacion: '2017-12-20',
    aliases: [
      'Ley Antilavado',
      'Ley de Lavado',
      'Ley 19.574',
      'ALA',
      'PEP',
    ],
    resumen:
      'Consolida el régimen uruguayo de prevención del lavado de activos y financiamiento del terrorismo, incluyendo debida diligencia intensificada y reglas para personas políticamente expuestas.',
    relaciones_entrantes: [
      {
        id: 'rel-19574-entrante-19749',
        tipo: 'modificada_por',
        norma: {
          tipo_norma: 'LEY',
          numero: 19749,
          anio: 2019,
          nombre: 'Ajustes al sistema de prevención de lavado',
        },
        descripcion:
          'Reordena obligaciones de información y coordinación institucional para sujetos obligados.',
      },
      {
        id: 'rel-19574-entrante-19889',
        tipo: 'modificada_por',
        norma: {
          tipo_norma: 'LEY',
          numero: 19889,
          anio: 2020,
          nombre: 'Ley de Urgente Consideración',
        },
        descripcion:
          'Introduce ajustes operativos en debida diligencia y coordinación administrativa.',
      },
    ],
    relaciones_salientes: [
      {
        id: 'rel-19574-saliente-17835',
        tipo: 'sustituye_regimen',
        norma: {
          tipo_norma: 'LEY',
          numero: 17835,
          anio: 2004,
          nombre: 'Sistema previo de prevención del lavado de activos',
        },
        descripcion:
          'Sustituye el régimen precedente y sistematiza estándares basados en riesgo.',
      },
    ],
    articulos: [
      {
        id: 'art-19574-13',
        numero_articulo: '13',
        titulo: 'Sujetos obligados no financieros',
        texto:
          'Quedan sujetos a los deberes de prevención, identificación y reporte previstos en la presente ley los casinos, las inmobiliarias, los promotores inmobiliarios, los intermediarios en compraventa de establecimientos comerciales, las asociaciones civiles y fideicomisos en los supuestos definidos por la reglamentación, así como los profesionales y operadores que intervengan habitualmente en operaciones de alto riesgo. La obligación comprende políticas internas, capacitación y conservación documental.',
        notas:
          'Muy consultado por estudios y escribanías sobre alcance subjetivo.',
        referencias:
          'Sujetos obligados; actividades no financieras; debida diligencia.',
        indexacion:
          'sujetos obligados, no financieros, lavado de activos',
      },
      {
        id: 'art-19574-15',
        numero_articulo: '15',
        titulo: 'Medidas de debida diligencia de cliente',
        texto:
          'En la aplicación de las medidas de debida diligencia se deberá identificar y verificar la información sobre clientes, representantes, beneficiarios finales y propósito de la relación de negocios. La intensidad de las medidas dependerá del nivel de riesgo detectado, del perfil transaccional esperado y de la complejidad de la estructura utilizada por el cliente. Los sujetos obligados deberán documentar la evaluación, actualizarla periódicamente y adoptar controles reforzados cuando existan señales de alerta.',
        notas:
          'Base para manuales internos de cumplimiento y matrices de riesgo.',
        referencias:
          'Debida diligencia; beneficiario final; enfoque basado en riesgo.',
        indexacion:
          'debida diligencia, cliente, riesgo, beneficiario final',
      },
      {
        id: 'art-19574-19',
        numero_articulo: '19',
        titulo: 'Medidas de debida diligencia intensificada',
        texto:
          'Los sujetos obligados deberán intensificar el procedimiento de debida diligencia respecto de categorías de clientes, relaciones comerciales u operaciones que presenten un riesgo superior al normal. Entre otras medidas, se requerirá mayor verificación documental, aprobación por niveles jerárquicos superiores, monitoreo reforzado y evaluación específica del origen de los fondos cuando la operación o el perfil del cliente así lo justifiquen. Este estándar se aplica especialmente a estructuras complejas, operaciones internacionales y personas políticamente expuestas.',
        notas:
          'Articulado frecuentemente junto con el régimen de PEP.',
        referencias:
          'Riesgo alto; monitoreo reforzado; origen de fondos.',
        indexacion:
          'debida diligencia intensificada, pep, origen de fondos',
      },
      {
        id: 'art-19574-20',
        numero_articulo: '20',
        titulo: 'Personas políticamente expuestas',
        texto:
          'Se entiende por personas políticamente expuestas aquellas que desempeñan o han desempeñado en los últimos cinco años funciones públicas de importancia en el país o en el extranjero, así como sus familiares cercanos y asociados de notoriedad suficiente. Cuando el cliente o beneficiario final sea una persona políticamente expuesta, los sujetos obligados deberán aplicar medidas reforzadas de identificación, conocer razonablemente el origen de los fondos y mantener un monitoreo continuo de la relación comercial durante toda su vigencia.',
        notas:
          'Artículo central para verificaciones ALA y matrices PEP.',
        referencias:
          'PEP; familiares cercanos; origen de fondos.',
        indexacion:
          'personas políticamente expuestas, pep, debida diligencia',
      },
      {
        id: 'art-19574-35',
        numero_articulo: '35',
        titulo: 'Reporte de operaciones sospechosas',
        texto:
          'Los sujetos obligados deberán reportar a la unidad competente las operaciones realizadas o tentadas que, por su cuantía, modalidad o falta de justificación económica o jurídica, puedan vincularse con lavado de activos o financiamiento del terrorismo. El reporte se formulará de inmediato, sin informar al cliente, y deberá contener antecedentes suficientes para reconstruir el análisis efectuado, la trazabilidad de la operación y la identificación de intervinientes.',
        notas:
          'Norma base para ROS y reserva de la comunicación.',
        referencias:
          'Reporte ROS; reserva; financiamiento del terrorismo.',
        indexacion:
          'operaciones sospechosas, ros, financiamiento del terrorismo',
      },
    ],
  },
  {
    id: 'norma-19889',
    tipo_norma: 'LEY',
    numero: 19889,
    anio: 2020,
    nombre: 'Ley de Urgente Consideración',
    fecha_promulgacion: '2020-07-09',
    aliases: [
      'LUC',
      'Ley de Urgente Consideración',
      'Ley 19.889',
      'Urgente Consideración',
    ],
    resumen:
      'Ley ómnibus con reformas en seguridad, educación, economía, empresas públicas y funcionamiento administrativo.',
    relaciones_entrantes: [
      {
        id: 'rel-19889-entrante-19996',
        tipo: 'modificada_por',
        norma: {
          tipo_norma: 'LEY',
          numero: 19996,
          anio: 2022,
          nombre: 'Ley de Rendición de Cuentas 2022',
        },
        descripcion:
          'Ajusta disposiciones operativas sobre estructura estatal y referencias presupuestales.',
      },
    ],
    relaciones_salientes: [
      {
        id: 'rel-19889-saliente-19574',
        tipo: 'modifica',
        norma: {
          tipo_norma: 'LEY',
          numero: 19574,
          anio: 2017,
          nombre: 'Ley Integral Contra el Lavado de Activos',
        },
        descripcion:
          'Introduce ajustes puntuales en obligaciones de control y coordinación administrativa.',
      },
      {
        id: 'rel-19889-saliente-18437',
        tipo: 'modifica',
        norma: {
          tipo_norma: 'LEY',
          numero: 18437,
          anio: 2008,
          nombre: 'Ley General de Educación',
        },
        descripcion:
          'Reformula competencias y reglas de gobernanza en el sistema educativo.',
      },
    ],
    articulos: [
      {
        id: 'art-19889-1',
        numero_articulo: '1',
        titulo: 'Declaración de urgente consideración',
        texto:
          'Decláranse de urgente consideración las medidas legislativas contenidas en la presente ley, por entenderse vinculadas a la seguridad pública, el funcionamiento institucional, la educación, la protección social, la economía y la gestión administrativa del Estado. La ley se estructura en secciones temáticas y habilita una implementación escalonada por parte del Poder Ejecutivo y los organismos competentes.',
        notas:
          'Artículo de apertura y encuadre material de la ley.',
        referencias:
          'Urgente consideración; secciones temáticas; implementación.',
        indexacion:
          'luc, urgente consideración, ley ómnibus',
      },
      {
        id: 'art-214',
        numero_articulo: '214',
        titulo: 'Portabilidad numérica',
        texto:
          'Declárase de interés general la portabilidad numérica como instrumento para fortalecer la competencia en los servicios de telecomunicaciones. Los usuarios conservarán su número al cambiar de prestador, en las condiciones técnicas y plazos que establezca la reglamentación, asegurando continuidad del servicio, información transparente y mecanismos ágiles de reclamación.',
        notas:
          'Uno de los artículos más citados en debates públicos sobre la LUC.',
        referencias:
          'Telecomunicaciones; competencia; usuarios.',
        indexacion:
          'portabilidad numérica, telecomunicaciones, luc',
      },
      {
        id: 'art-221',
        numero_articulo: '221',
        titulo: 'Gobierno de la educación',
        texto:
          'Reordénase la integración y competencias de los órganos de conducción de la educación pública, procurando una estructura con mayor capacidad de coordinación, responsabilidad jerárquica y alineación con objetivos de política educativa. Las decisiones estratégicas deberán sustentarse en planes de gestión, indicadores de resultados y mecanismos de seguimiento institucional.',
        notas:
          'Usado en discusiones de gobernanza educativa.',
        referencias:
          'ANEP; gobernanza; coordinación institucional.',
        indexacion:
          'educación, gobernanza, luc',
      },
      {
        id: 'art-392',
        numero_articulo: '392',
        titulo: 'Legítima defensa policial',
        texto:
          'A los efectos penales y disciplinarios se considerará especialmente la situación del funcionario policial que, actuando en cumplimiento del deber, emplee la fuerza en escenarios de agresión ilegítima, peligro actual o inminente y necesidad racional del medio utilizado. La valoración deberá atender al contexto operativo, a la urgencia de la decisión y a la protección de la vida e integridad de terceros y del propio funcionario.',
        notas:
          'Artículo ampliamente debatido en materia de seguridad pública.',
        referencias:
          'Seguridad pública; legítima defensa; función policial.',
        indexacion:
          'seguridad pública, legítima defensa, policía',
      },
      {
        id: 'art-457',
        numero_articulo: '457',
        titulo: 'Simplificación administrativa',
        texto:
          'Los organismos públicos promoverán procedimientos más simples, interoperables y orientados a resultados, reduciendo cargas administrativas innecesarias para ciudadanos y empresas. La transformación digital, la circulación electrónica de expedientes y la revisión periódica de trámites serán criterios rectores para la modernización de la gestión pública y la mejora de la calidad regulatoria.',
        notas:
          'Relevante en implementación administrativa y digitalización.',
        referencias:
          'Transformación digital; expedientes electrónicos; simplificación.',
        indexacion:
          'simplificación administrativa, digitalización, trámites',
      },
    ],
  },
]

export const MOCK_NORMAS = MOCK_NORMAS_BASE.map((norma) => ({
  ...norma,
  articulos: norma.articulos.map((articulo) => buildArticulo(norma, articulo)),
}))

export const MOCK_ARTICULOS = MOCK_NORMAS.flatMap((norma) => norma.articulos)

export const MOCK_ALIASES = MOCK_NORMAS.flatMap((norma) =>
  norma.aliases.map((alias) => ({
    id: `${norma.id}-${alias.toLowerCase().replaceAll(' ', '-')}`,
    label: alias,
    type: 'alias',
    norma_id: norma.id,
    subtitle: `${norma.tipo_norma} ${norma.numero}/${norma.anio} · ${norma.nombre}`,
  }))
)

