import { useEffect } from 'react'
import { BookOpen, CalendarDays, FileText, Scale } from 'lucide-react'
import ArticuloCard from './ArticuloCard'
import RelacionesPanel from './RelacionesPanel'

const formatDate = (value) => {
  if (!value) {
    return 'Fecha no disponible'
  }

  return new Date(value).toLocaleDateString('es-UY', {
    day: '2-digit',
    month: 'long',
    year: 'numeric',
  })
}

function NormaDetalle({
  articuloSeleccionadoId,
  loading,
  norma,
  onSelectArticulo,
  query,
}) {
  useEffect(() => {
    if (!articuloSeleccionadoId) {
      return
    }

    window.requestAnimationFrame(() => {
      document
        .getElementById(`articulo-${articuloSeleccionadoId}`)
        ?.scrollIntoView({ behavior: 'smooth', block: 'center' })
    })
  }, [articuloSeleccionadoId])

  if (loading && !norma) {
    return (
      <div className="rounded-3xl border border-border bg-surface p-8 text-text-secondary">
        Cargando detalle normativo…
      </div>
    )
  }

  if (!norma) {
    return (
      <div className="rounded-3xl border border-border bg-surface p-8">
        <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
          Sin norma seleccionada
        </div>
        <div className="mt-2 text-xl font-semibold text-text-primary">
          Elegí un resultado para ver artículos completos, metadata y relaciones.
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <section className="rounded-[2rem] border border-border bg-gradient-to-b from-surface to-surface-alt p-6">
        <div className="flex flex-col gap-6 xl:flex-row xl:items-start xl:justify-between">
          <div className="max-w-3xl">
            <div className="flex flex-wrap items-center gap-2 text-xs uppercase tracking-[0.24em] text-text-secondary">
              <span>{norma.tipo_norma}</span>
              <span>{norma.numero}/{norma.anio}</span>
            </div>
            <h2 className="mt-3 text-3xl font-semibold text-text-primary">{norma.nombre}</h2>
            <p className="mt-4 text-sm leading-7 text-text-secondary">{norma.resumen}</p>
          </div>

          <div className="grid gap-3 sm:grid-cols-3 xl:w-[24rem] xl:grid-cols-1">
            <div className="rounded-3xl border border-border bg-surface p-4">
              <div className="flex items-center gap-2 text-sm text-text-secondary">
                <CalendarDays className="h-4 w-4" />
                <span>Promulgación</span>
              </div>
              <div className="mt-2 text-sm font-semibold text-text-primary">
                {formatDate(norma.fecha_promulgacion)}
              </div>
            </div>
            <div className="rounded-3xl border border-border bg-surface p-4">
              <div className="flex items-center gap-2 text-sm text-text-secondary">
                <BookOpen className="h-4 w-4" />
                <span>Artículos</span>
              </div>
              <div className="mt-2 text-sm font-semibold text-text-primary">
                {norma.articulos.length} navegables
              </div>
            </div>
            <div className="rounded-3xl border border-border bg-surface p-4">
              <div className="flex items-center gap-2 text-sm text-text-secondary">
                <Scale className="h-4 w-4" />
                <span>Relaciones</span>
              </div>
              <div className="mt-2 text-sm font-semibold text-text-primary">
                {(norma.relaciones_entrantes?.length ?? 0) + (norma.relaciones_salientes?.length ?? 0)} conexiones
              </div>
            </div>
          </div>
        </div>

        <div className="mt-6 flex flex-wrap gap-2">
          {norma.articulos.map((articulo) => (
            <button
              key={articulo.id}
              type="button"
              onClick={() => onSelectArticulo(articulo.id)}
              className="rounded-2xl border border-border bg-surface px-3 py-2 text-sm text-text-secondary transition hover:bg-surface-alt"
            >
              Art. {articulo.numero_articulo}
            </button>
          ))}
        </div>
      </section>

      <RelacionesPanel
        relacionesEntrantes={norma.relaciones_entrantes}
        relacionesSalientes={norma.relaciones_salientes}
      />

      <section className="rounded-[2rem] border border-border bg-surface p-5">
        <div className="flex items-center gap-3 border-b border-border pb-4">
          <div className="rounded-2xl border border-border bg-surface-alt p-3">
            <FileText className="h-5 w-5 text-text-secondary" />
          </div>
          <div>
            <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
              Texto articulado
            </div>
            <div className="mt-1 text-lg font-semibold text-text-primary">
              Navegación artículo por artículo
            </div>
          </div>
        </div>

        <div className="mt-5 space-y-4">
          {norma.articulos.map((articulo) => (
            <ArticuloCard
              key={articulo.id}
              active={articuloSeleccionadoId === articulo.id}
              articulo={articulo}
              onSelect={onSelectArticulo}
              query={query}
            />
          ))}
        </div>
      </section>
    </div>
  )
}

export default NormaDetalle
