import { BookOpen, FileText, Scale, Sparkles } from 'lucide-react'
import BusquedaInput from '../components/normativa/BusquedaInput'
import NormaDetalle from '../components/normativa/NormaDetalle'
import ResultadosList from '../components/normativa/ResultadosList'
import useBusquedaNormas from '../hooks/useBusquedaNormas'

function StatCard({ label, value }) {
  return (
    <div className="rounded-3xl border border-border bg-surface p-4">
      <div className="text-xs uppercase tracking-[0.24em] text-text-secondary">{label}</div>
      <div className="mt-2 text-2xl font-semibold text-text-primary">{value}</div>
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
    <div className="min-h-[calc(100vh-5rem)] bg-surface-alt px-4 py-6 text-text-primary lg:px-6">
      <div className="mx-auto max-w-[1600px] space-y-6">
        <section className="overflow-visible rounded-[2rem] border border-border bg-gradient-to-b from-surface to-surface-alt p-6 lg:p-8">
          <div className="grid gap-6 xl:grid-cols-[minmax(0,1.3fr)_minmax(22rem,0.7fr)]">
            <div>
              <div className="flex flex-wrap items-center gap-3 text-sm text-text-secondary">
                <div className="rounded-2xl border border-border bg-surface px-3 py-2">Corpus IMPO indexado</div>
                <div className="rounded-2xl border border-border bg-surface px-3 py-2">Full-text en español</div>
                <div className="rounded-2xl border border-border bg-surface px-3 py-2">Aliases coloquiales</div>
              </div>

              <h1 className="mt-5 max-w-4xl text-4xl font-semibold leading-tight text-text-primary lg:text-5xl">
                Búsqueda jurídica para explorar artículos, alias y relaciones entre normas.
              </h1>

              <p className="mt-4 max-w-3xl text-base leading-7 text-text-secondary">
                La interfaz mezcla acceso directo por alias conocidos, búsqueda conceptual y lectura artículo por artículo en un flujo continuo pensado para abogados.
              </p>

              <div className="mt-6">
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
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-2">
              <StatCard label="Artículos indexados" value="91.530" />
              <StatCard label="Normas destacadas" value="4" />
              <StatCard label="Resultados actuales" value={stats.totalResultados} />
              <StatCard label="Relaciones en detalle" value={stats.relaciones} />
            </div>
          </div>
        </section>

        <div className="grid gap-6 xl:grid-cols-[minmax(24rem,30rem)_minmax(0,1fr)]">
          <section className="space-y-6 xl:sticky xl:top-6 xl:self-start">
            <div className="grid gap-4 sm:grid-cols-3 xl:grid-cols-1">
              <div className="rounded-3xl border border-border bg-surface p-5">
                <div className="flex items-center gap-3">
                  <div className="rounded-2xl border border-border bg-surface-alt p-3">
                    <Sparkles className="h-5 w-5 text-text-secondary" />
                  </div>
                  <div>
                    <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
                      Autocomplete
                    </div>
                    <div className="mt-1 text-sm text-text-primary">
                      “LUC”, “Ley Antilavado”, “Ley de Sociedades”
                    </div>
                  </div>
                </div>
              </div>
              <div className="rounded-3xl border border-border bg-surface p-5">
                <div className="flex items-center gap-3">
                  <div className="rounded-2xl border border-border bg-surface-alt p-3">
                    <FileText className="h-5 w-5 text-text-secondary" />
                  </div>
                  <div>
                    <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
                      Snippets
                    </div>
                    <div className="mt-1 text-sm text-text-primary">
                      Contexto textual del match sin abrir la norma completa
                    </div>
                  </div>
                </div>
              </div>
              <div className="rounded-3xl border border-border bg-surface p-5">
                <div className="flex items-center gap-3">
                  <div className="rounded-2xl border border-border bg-surface-alt p-3">
                    <Scale className="h-5 w-5 text-text-secondary" />
                  </div>
                  <div>
                    <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
                      Relaciones
                    </div>
                    <div className="mt-1 text-sm text-text-primary">
                      Qué normas modifican y cuáles fueron modificadas
                    </div>
                  </div>
                </div>
              </div>
            </div>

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

          <section className="space-y-6">
            <div className="rounded-3xl border border-border bg-surface p-5">
              <div className="flex items-center gap-3">
                <div className="rounded-2xl border border-border bg-surface-alt p-3">
                  <BookOpen className="h-5 w-5 text-text-secondary" />
                </div>
                <div>
                  <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
                    Vista de detalle
                  </div>
                  <div className="mt-1 text-sm text-text-primary">
                    {normaSeleccionada
                      ? `${normaSeleccionada.tipo_norma} ${normaSeleccionada.numero}/${normaSeleccionada.anio} · ${stats.articulosEnDetalle} artículos disponibles`
                      : 'Abrí una norma para navegar el texto completo'}
                  </div>
                </div>
              </div>
            </div>

            <NormaDetalle
              articuloSeleccionadoId={articuloSeleccionadoId}
              loading={loadingNorma}
              norma={normaSeleccionada}
              onSelectArticulo={seleccionarArticulo}
              query={query}
            />
          </section>
        </div>
      </div>
    </div>
  )
}

export default Normativa
