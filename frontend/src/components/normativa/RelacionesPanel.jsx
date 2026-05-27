import { ArrowRightLeft, ChevronRight, ExternalLink } from 'lucide-react'

function RelationGroup({ items, title }) {
  if (!items?.length) {
    return (
      <div className="rounded-2xl border border-border bg-surface p-4">
        <div className="text-xs font-semibold uppercase tracking-[0.18em] text-text-secondary">
          {title}
        </div>
        <div className="mt-2 text-sm text-text-secondary">
          Sin relaciones registradas.
        </div>
      </div>
    )
  }

  return (
    <div className="rounded-2xl border border-border bg-surface p-4">
      <div className="text-xs font-semibold uppercase tracking-[0.18em] text-text-secondary">
        {title}
      </div>
      <div className="mt-3 space-y-2">
        {items.map((item) => {
          const tieneNorma = !!item.norma
          const tipo = (item.tipo || '').replaceAll('_', ' ')
          const referencia = item.norma_referencia
          return (
            <div
              key={item.id}
              className="rounded-xl border border-border bg-surface-alt p-3"
            >
              <div className="flex items-center gap-2 text-[10px] uppercase tracking-[0.18em] text-text-secondary">
                <span>{tipo}</span>
                <ChevronRight className="h-3 w-3" />
                {tieneNorma ? (
                  <span className="font-medium text-text-primary">
                    {item.norma.tipo_norma} {item.norma.numero}/{item.norma.anio}
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 italic text-text-muted">
                    <ExternalLink className="h-3 w-3" />
                    Norma externa no indexada
                  </span>
                )}
              </div>
              {tieneNorma && item.norma.nombre ? (
                <div className="mt-1 text-sm font-semibold text-text-primary">
                  {item.norma.nombre}
                </div>
              ) : null}
              {!tieneNorma && referencia ? (
                <div className="mt-1 text-sm text-text-secondary">{referencia}</div>
              ) : null}
              {item.descripcion ? (
                <div className="mt-1.5 text-xs leading-5 text-text-secondary">
                  {item.descripcion}
                </div>
              ) : null}
            </div>
          )
        })}
      </div>
    </div>
  )
}

function RelacionesPanel({ relacionesEntrantes, relacionesSalientes }) {
  return (
    <section className="space-y-3">
      <div className="flex items-center gap-2">
        <div className="rounded-lg border border-border bg-surface-alt p-2">
          <ArrowRightLeft className="h-4 w-4 text-text-secondary" />
        </div>
        <div className="text-sm font-semibold text-text-primary">
          Relaciones modificatorias
        </div>
      </div>

      <div className="grid gap-3 xl:grid-cols-2">
        <RelationGroup items={relacionesEntrantes} title="La modifican o complementan" />
        <RelationGroup items={relacionesSalientes} title="Modifica o sustituye" />
      </div>
    </section>
  )
}

export default RelacionesPanel
