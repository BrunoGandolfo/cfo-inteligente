/**
 * Página Normativa — Búsqueda full-text sobre el corpus de leyes/decretos
 *
 * Backend: /api/normativa/*  (FTS español sobre 91.530 artículos / 22.130 normas).
 */

import { BookOpen, FileText, Scale, Search } from 'lucide-react'
import BusquedaInput from '../components/normativa/BusquedaInput'
import NormaDetalle from '../components/normativa/NormaDetalle'
import ResultadosList from '../components/normativa/ResultadosList'
import useBusquedaNormas from '../hooks/useBusquedaNormas'

// Acceso rápido curado a las leyes más consultadas por abogados uruguayos.
// El query se pasa al hook como una sugerencia: el backend primero intenta
// resolverlo como alias coloquial (normalizado) y, si no, cae a full-text
// sobre los artículos. Para algunas leyes (LUC, Sociedades, Antilavado…) hay
// alias indexado y abre la norma directo; para el resto, el FTS las eleva.
const LEYES_FUNDAMENTALES = [
  {
    categoria: 'Códigos fundamentales',
    leyes: [
      { nombre: 'CGP', numero: '15.982', query: 'Código General del Proceso' },
      { nombre: 'Código Civil', numero: '16.603', query: 'Código Civil' },
      { nombre: 'Código de Comercio', numero: null, query: 'Código de Comercio' },
      { nombre: 'Código Penal', numero: '9.155', query: 'Código Penal' },
      { nombre: 'CPP', numero: '19.293', query: 'Código del Proceso Penal' },
    ],
  },
  {
    categoria: 'Transversales',
    leyes: [
      { nombre: 'Código Tributario', numero: 'DL 14.306', query: 'Código Tributario' },
      { nombre: 'Ley Cristal', numero: '17.060', query: 'Ley Cristal' },
      { nombre: 'Ley Orgánica de la Judicatura', numero: '15.750', query: 'Ley Orgánica de la Judicatura' },
      { nombre: 'LUC', numero: '19.889', query: 'LUC' },
      { nombre: 'Protección de Datos', numero: '18.331', query: 'Protección de Datos Personales' },
      { nombre: 'Relaciones de Consumo', numero: '17.250', query: 'Relaciones de Consumo' },
    ],
  },
  {
    categoria: 'Civil y Familia',
    leyes: [
      { nombre: 'Código de la Niñez', numero: '17.823', query: 'Código de la Niñez y Adolescencia' },
      { nombre: 'Matrimonio igualitario', numero: '19.075', query: 'Matrimonio Igualitario' },
      { nombre: 'Unión concubinaria', numero: '18.246', query: 'Unión Concubinaria' },
      { nombre: 'Violencia de género', numero: '19.580', query: 'Violencia hacia las Mujeres' },
    ],
  },
  {
    categoria: 'Laboral',
    leyes: [
      { nombre: 'Accidentes de trabajo', numero: '16.074', query: 'Accidentes de Trabajo' },
      { nombre: 'Consejos de Salarios', numero: '10.449', query: 'Consejos de Salarios' },
      { nombre: 'Libertad sindical', numero: '17.940', query: 'Libertad Sindical' },
      { nombre: 'Proceso laboral', numero: '18.572', query: 'Proceso Laboral' },
      { nombre: 'Tercerización', numero: '18.251', query: 'Tercerización' },
    ],
  },
  {
    categoria: 'Comercial',
    leyes: [
      { nombre: 'Inversiones', numero: '16.906', query: 'Promoción y Protección de Inversiones' },
      { nombre: 'Sociedades comerciales', numero: '16.060', query: 'Ley de Sociedades Comerciales' },
    ],
  },
  {
    categoria: 'Tributario',
    leyes: [
      { nombre: 'Reforma tributaria', numero: '18.083', query: 'Reforma Tributaria' },
    ],
  },
  {
    categoria: 'Inmobiliario',
    leyes: [
      { nombre: 'Arrendamientos', numero: 'DL 14.219', query: 'Arrendamientos Urbanos' },
      { nombre: 'Propiedad horizontal', numero: '8.733', query: 'Propiedad Horizontal' },
    ],
  },
  {
    categoria: 'Concursal',
    leyes: [
      { nombre: 'Concursos', numero: '18.387', query: 'Concursos y Reorganización Empresarial' },
    ],
  },
]

function StatChip({ icon: Icon, label, value }) {
  return (
    <div className="flex items-center gap-2 rounded-lg border border-border bg-surface px-3 py-2">
      <Icon className="h-4 w-4 text-text-secondary" />
      <div className="flex items-baseline gap-1.5">
        <span className="text-sm font-semibold text-text-primary">{value}</span>
        <span className="text-xs text-text-secondary">{label}</span>
      </div>
    </div>
  )
}

function Normativa() {
  const {
    articuloSeleccionadoId,
    error,
    handleSubmit,
    hasSearched,
    loading,
    loadingNorma,
    normaSeleccionada,
    query,
    resetBusqueda,
    resultados,
    seleccionarArticulo,
    seleccionarResultado,
    seleccionarSugerencia,
    setQuery,
    stats,
    sugerencias,
    total,
  } = useBusquedaNormas()

  return (
    <div className="space-y-6">
      {/* Header — patrón consistente con URCDP / Contable */}
      <div className="flex items-start justify-between gap-4 flex-wrap">
        <div className="flex items-start gap-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-accent-soft text-accent shrink-0">
            <BookOpen className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-text-primary">Normativa</h1>
            <p className="text-sm text-text-secondary mt-1 max-w-2xl">
              Búsqueda full-text en español sobre el corpus de leyes y decretos de IMPO.
              Buscá por concepto, número de norma o alias coloquial (LUC, Ley Antilavado…).
            </p>
          </div>
        </div>

        {/* Stats reales — solo cuando hay norma cargada / resultados */}
        <div className="flex flex-wrap items-center gap-2">
          <StatChip
            icon={Search}
            label={stats.totalResultados === 1 ? 'resultado' : 'resultados'}
            value={stats.totalResultados}
          />
          {normaSeleccionada ? (
            <>
              <StatChip
                icon={FileText}
                label={stats.articulosEnDetalle === 1 ? 'artículo' : 'artículos'}
                value={stats.articulosEnDetalle}
              />
              <StatChip icon={Scale} label="relaciones" value={stats.relaciones} />
            </>
          ) : null}
        </div>
      </div>

      {/* Buscador prominente */}
      <div className="rounded-2xl border border-border bg-surface p-4 md:p-5">
        <BusquedaInput
          loading={loading}
          onClear={() => {
            void resetBusqueda()
          }}
          onQueryChange={setQuery}
          onSelectSuggestion={(suggestion) => {
            void seleccionarSugerencia(suggestion)
          }}
          onSubmit={(event) => {
            void handleSubmit(event)
          }}
          query={query}
          suggestions={sugerencias}
        />
        {error ? (
          <div className="mt-3 rounded-lg border border-red-200 bg-red-50 dark:border-red-900/50 dark:bg-red-900/20 px-3 py-2 text-sm text-red-700 dark:text-red-300">
            {error}
          </div>
        ) : null}
      </div>

      {/* Contenido principal */}
      {!hasSearched && !normaSeleccionada ? (
        <div className="space-y-5">
          <div className="rounded-2xl border border-border bg-surface px-6 py-5">
            <div className="flex items-start gap-3">
              <div className="mt-0.5 inline-flex h-9 w-9 items-center justify-center rounded-lg bg-surface-alt shrink-0">
                <Search className="h-4 w-4 text-text-secondary" />
              </div>
              <div>
                <p className="text-sm text-text-primary font-medium">
                  Empezá por una ley fundamental o buscá libremente
                </p>
                <p className="mt-1 text-sm text-text-secondary">
                  Hacé click en cualquier ley de abajo para abrirla, o escribí en el
                  buscador (probá <em>“sociedad anónima”</em>, <em>“usufructo”</em> o un alias
                  como <em>“LUC”</em>).
                </p>
              </div>
            </div>
          </div>

          {LEYES_FUNDAMENTALES.map((grupo) => (
            <section key={grupo.categoria}>
              <h2 className="text-[11px] font-semibold uppercase tracking-[0.18em] text-text-secondary mb-2.5">
                {grupo.categoria}
              </h2>
              <div className="flex flex-wrap gap-2">
                {grupo.leyes.map((ley) => (
                  <button
                    key={`${grupo.categoria}-${ley.nombre}`}
                    type="button"
                    onClick={() => {
                      void seleccionarSugerencia({ label: ley.query })
                    }}
                    disabled={loading}
                    className="group inline-flex items-center gap-2 rounded-xl border border-border bg-surface px-3.5 py-2 text-sm text-text-primary transition hover:border-accent hover:bg-accent-soft/40 disabled:cursor-not-allowed disabled:opacity-60"
                  >
                    <span className="font-medium">{ley.nombre}</span>
                    {ley.numero ? (
                      <span className="text-xs text-text-secondary group-hover:text-accent">
                        {ley.numero}
                      </span>
                    ) : null}
                  </button>
                ))}
              </div>
            </section>
          ))}
        </div>
      ) : (
        <div className="grid gap-4 xl:grid-cols-[minmax(22rem,28rem)_minmax(0,1fr)]">
          {/* Columna izquierda: lista de resultados */}
          <section className="space-y-3 xl:sticky xl:top-6 xl:self-start xl:max-h-[calc(100vh-8rem)] xl:overflow-y-auto xl:pr-1">
            <ResultadosList
              error={error}
              hasSearched={hasSearched}
              loading={loading}
              onSelectResult={(resultado) => {
                void seleccionarResultado(resultado)
              }}
              query={query}
              resultados={resultados}
              selectedResultId={articuloSeleccionadoId}
              total={total}
            />
          </section>

          {/* Columna derecha: detalle de norma */}
          <section className="space-y-3">
            {normaSeleccionada || loadingNorma ? (
              <NormaDetalle
                articuloSeleccionadoId={articuloSeleccionadoId}
                loading={loadingNorma}
                norma={normaSeleccionada}
                onSelectArticulo={seleccionarArticulo}
                query={query}
              />
            ) : (
              <div className="rounded-2xl border border-border bg-surface px-6 py-12 text-center text-sm text-text-secondary">
                Seleccioná un resultado de la izquierda para ver la norma completa.
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  )
}

export default Normativa
