import clsx from 'clsx'
import { FileSearch, Loader2, Scale } from 'lucide-react'

function highlightSnippet(text, query) {
  if (!text || !query?.trim()) {
    return text
  }

  const normalizedQuery = query
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim()
    .toLowerCase()

  if (!normalizedQuery) {
    return text
  }

  const escaped = normalizedQuery.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  const regex = new RegExp(`(${escaped.split(/\s+/).join('|')})`, 'gi')
  const chunks = text.split(regex)

  return chunks.map((chunk, index) =>
    regex.test(chunk) ? (
      <mark
        key={`${chunk}-${index}`}
        className="rounded-md border border-border bg-surface-alt px-1 text-text-primary"
      >
        {chunk}
      </mark>
    ) : (
      <span key={`${chunk}-${index}`}>{chunk}</span>
    )
  )
}

function ResultadosList({
  error,
  hasSearched,
  loading,
  onSelectResult,
  query,
  resultados,
  selectedResultId,
  total,
}) {
  if (loading) {
    return (
      <div className="rounded-3xl border border-border bg-surface p-6">
        <div className="flex items-center gap-3 text-text-secondary">
          <Loader2 className="h-5 w-5 animate-spin" />
          <span>Buscando artículos y normas relacionadas…</span>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="rounded-3xl border border-border bg-surface p-6">
        <div className="text-sm font-medium text-text-primary">No se pudo completar la búsqueda</div>
        <div className="mt-2 text-sm text-text-secondary">{error}</div>
      </div>
    )
  }

  if (!hasSearched) {
    return (
      <div className="rounded-3xl border border-border bg-surface p-6">
        <div className="flex items-start gap-4">
          <div className="rounded-2xl border border-border bg-surface-alt p-3">
            <FileSearch className="h-5 w-5 text-text-secondary" />
          </div>
          <div>
            <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
              Motor jurídico listo
            </div>
            <div className="mt-2 text-xl font-semibold text-text-primary">
              Escribí un concepto, un alias o un número de ley para empezar
            </div>
            <p className="mt-3 max-w-2xl text-sm leading-6 text-text-secondary">
              El listado muestra artículos rankeados por relevancia, con snippets del texto matcheado y acceso directo a la norma completa.
            </p>
          </div>
        </div>
      </div>
    )
  }

  if (!resultados.length) {
    return (
      <div className="rounded-3xl border border-border bg-surface p-6">
        <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
          Sin coincidencias
        </div>
        <div className="mt-2 text-xl font-semibold text-text-primary">
          No encontramos resultados para “{query}”
        </div>
        <p className="mt-3 text-sm leading-6 text-text-secondary">
          Probá con un alias conocido, un artículo puntual o términos más generales.
        </p>
      </div>
    )
  }

  return (
    <div className="rounded-3xl border border-border bg-surface">
      <div className="flex items-center justify-between border-b border-border px-6 py-5">
        <div>
          <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
            Resultados
          </div>
          <div className="mt-1 text-lg font-semibold text-text-primary">
            {total} artículos rankeados
          </div>
        </div>
        <div className="rounded-2xl border border-border bg-surface-alt px-3 py-2 text-sm text-text-secondary">
          Ordenados por relevancia
        </div>
      </div>

      <div className="max-h-[56rem] space-y-3 overflow-y-auto p-4">
        {resultados.map((resultado) => (
          <button
            key={resultado.id}
            onClick={() => onSelectResult(resultado)}
            className={clsx(
              'w-full rounded-2xl border p-4 text-left transition',
              selectedResultId === resultado.id
                ? 'border-border bg-surface-alt'
                : 'border-border bg-surface hover:bg-surface-alt'
            )}
          >
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2 text-xs uppercase tracking-[0.2em] text-text-secondary">
                    <span>{resultado.ley.tipo_norma}</span>
                    <span>{resultado.ley.numero}/{resultado.ley.anio}</span>
                    <span>Art. {resultado.numero_articulo}</span>
                  </div>

                  <h3 className="mt-2 text-lg font-semibold text-text-primary">
                    {resultado.ley.nombre}
                  </h3>
                  <p className="mt-1 text-sm text-text-secondary">{resultado.titulo}</p>
                </div>

                <div className="shrink-0 rounded-2xl border border-border bg-surface px-3 py-2 text-right">
                  <div className="text-[11px] uppercase tracking-[0.24em] text-text-secondary">
                    Rank
                  </div>
                  <div className="mt-1 text-sm font-semibold text-text-primary">
                    {resultado.ranking.toFixed(2)}
                  </div>
                </div>
              </div>

              <div className="mt-4 text-sm leading-6 text-text-secondary">
                {highlightSnippet(resultado.snippet, query)}
              </div>

              <div className="mt-4 flex items-center gap-2 text-sm text-text-secondary">
                <Scale className="h-4 w-4" />
                <span>Ver contexto completo y relaciones modificatorias</span>
              </div>
          </button>
        ))}
      </div>
    </div>
  )
}

export default ResultadosList
