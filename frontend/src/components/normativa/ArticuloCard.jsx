import clsx from 'clsx'
import { BookOpen, ChevronRight } from 'lucide-react'

// 36.247 artículos del scraper tienen HTML crudo en `notas` (<b>, <font>,
// <a class="linkFicha">). Lo strippeamos a texto plano antes de renderizar —
// nunca dangerouslySetInnerHTML, queremos cero superficie de XSS sobre el
// contenido del scraper externo.
const stripHTML = (s) =>
  (s || '')
    .replace(/<[^>]+>/g, '')
    .replace(/\s+/g, ' ')
    .trim()

function highlightText(text, query) {
  if (!text || !query?.trim()) {
    return text
  }

  const normalizedTerms = query
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .split(/\s+/)
    .filter(Boolean)

  if (!normalizedTerms.length) {
    return text
  }

  const escapedTerms = normalizedTerms.map((term) =>
    term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  )
  const regex = new RegExp(`(${escapedTerms.join('|')})`, 'gi')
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

function ArticuloCard({ active, articulo, onSelect, query }) {
  if (!articulo) return null

  const numeroArticulo = articulo.numero_articulo ?? '—'
  const titulo = articulo.titulo || 'Sin título'
  const rankingNum = typeof articulo.ranking === 'number' ? articulo.ranking : null
  const rankingTexto = rankingNum != null ? rankingNum.toFixed(2) : '—'

  return (
    <article
      id={`articulo-${articulo.id}`}
      className={clsx(
        'rounded-3xl border p-5 transition',
        active ? 'border-border bg-surface-alt' : 'border-border bg-surface'
      )}
    >
      <button type="button" onClick={() => onSelect(articulo.id)} className="w-full text-left">
        <div className="flex items-start justify-between gap-4">
          <div className="min-w-0">
            <div className="flex items-center gap-2 text-xs uppercase tracking-[0.24em] text-text-secondary">
              <BookOpen className="h-4 w-4" />
              <span>Artículo {numeroArticulo}</span>
            </div>
            <h4 className="mt-3 text-lg font-semibold text-text-primary">{titulo}</h4>
          </div>

          {rankingNum != null ? (
            <div className="rounded-2xl border border-border bg-surface px-3 py-2 text-sm text-text-secondary">
              <div className="text-[11px] uppercase tracking-[0.24em]">Relevancia</div>
              <div className="mt-1 font-semibold text-text-primary">{rankingTexto}</div>
            </div>
          ) : null}
        </div>

        <div className="mt-4 text-sm leading-7 text-text-secondary">
          {highlightText(articulo.texto, query)}
        </div>

        {(() => {
          const notasLimpias = stripHTML(articulo.notas)
          return notasLimpias ? (
            <div className="mt-4 rounded-2xl border border-border bg-surface px-4 py-3 text-sm text-text-secondary">
              {notasLimpias}
            </div>
          ) : null
        })()}

        <div className="mt-4 flex items-center gap-2 text-sm text-text-secondary">
          <ChevronRight className="h-4 w-4" />
          <span>Snippets, relaciones y referencias integradas al detalle</span>
        </div>
      </button>
    </article>
  )
}

export default ArticuloCard
