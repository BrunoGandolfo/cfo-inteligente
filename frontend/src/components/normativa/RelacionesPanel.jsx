import { ArrowRightLeft, ChevronRight } from 'lucide-react'

function RelationGroup({ items, title }) {
  if (!items?.length) {
    return (
      <div className="rounded-3xl border border-border bg-surface p-5">
        <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
          {title}
        </div>
        <div className="mt-3 text-sm text-text-secondary">
          Sin relaciones registradas en este mock.
        </div>
      </div>
    )
  }

  return (
    <div className="rounded-3xl border border-border bg-surface p-5">
      <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
        {title}
      </div>
      <div className="mt-4 space-y-3">
        {items.map((item) => (
          <div key={item.id} className="rounded-2xl border border-border bg-surface-alt p-4">
            <div className="flex items-center gap-2 text-xs uppercase tracking-[0.24em] text-text-secondary">
              <span>{item.tipo.replaceAll('_', ' ')}</span>
              <ChevronRight className="h-3.5 w-3.5" />
              <span>
                {item.norma.tipo_norma} {item.norma.numero}/{item.norma.anio}
              </span>
            </div>
            <div className="mt-2 text-base font-semibold text-text-primary">
              {item.norma.nombre}
            </div>
            <div className="mt-2 text-sm leading-6 text-text-secondary">{item.descripcion}</div>
          </div>
        ))}
      </div>
    </div>
  )
}

function RelacionesPanel({ relacionesEntrantes, relacionesSalientes }) {
  return (
    <section className="space-y-4">
      <div className="flex items-center gap-3">
        <div className="rounded-2xl border border-border bg-surface p-3">
          <ArrowRightLeft className="h-5 w-5 text-text-secondary" />
        </div>
        <div>
          <div className="text-sm font-semibold uppercase tracking-[0.24em] text-text-secondary">
            Red normativa
          </div>
          <div className="mt-1 text-lg font-semibold text-text-primary">
            Relaciones modificatorias
          </div>
        </div>
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <RelationGroup items={relacionesEntrantes} title="La modifican o complementan" />
        <RelationGroup items={relacionesSalientes} title="Modifica o sustituye" />
      </div>
    </section>
  )
}

export default RelacionesPanel
