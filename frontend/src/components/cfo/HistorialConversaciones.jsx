import PropTypes from 'prop-types';
import { Plus, Trash2 } from 'lucide-react';
import { agruparPorFecha, cuandoCorto } from '../../utils/conversaciones';

/** Columna izquierda del CFO AI: nueva conversación + historial agrupado por fecha. */
export function HistorialConversaciones({ conversaciones, loading, actualId, onAbrir, onNueva, onEliminar, deshabilitado }) {
  const grupos = agruparPorFecha(conversaciones);
  return (
    <nav aria-label="Conversaciones" className="flex flex-col gap-4 min-h-0">
      <button type="button" onClick={onNueva} disabled={deshabilitado}
        className="inline-flex items-center justify-center gap-2 min-h-[40px] px-3 rounded-lg bg-accent text-white font-semibold text-sm hover:bg-accent-hover disabled:opacity-60">
        <Plus className="w-4 h-4" strokeWidth={2.5} />Nueva conversación
      </button>
      <div className="flex flex-col gap-4 overflow-y-auto min-h-0 -mx-1 px-1">
        {loading ? <p className="text-sm text-text-muted px-2">Cargando…</p> : null}
        {!loading && grupos.length === 0 ? (
          <p className="text-sm text-text-muted px-2 leading-relaxed">Todavía no hay conversaciones. Las que hagas quedan guardadas acá.</p>
        ) : null}
        {grupos.map((g) => (
          <div key={g.nombre} className="flex flex-col gap-0.5">
            <span className="text-[11px] font-semibold uppercase tracking-wider text-text-muted px-2 pb-1.5">{g.nombre}</span>
            {g.items.map((c) => {
              const actual = c.id === actualId;
              return (
                <div key={c.id} className={`group relative flex items-center rounded-md ${actual ? 'bg-accent-soft' : 'hover:bg-surface-alt'}`}>
                  <button type="button" onClick={() => onAbrir(c.id)} disabled={deshabilitado} aria-current={actual ? 'page' : undefined}
                    className="flex-1 min-w-0 text-left px-2 py-2 disabled:cursor-not-allowed">
                    <span className={`block truncate text-[13px] ${actual ? 'text-accent font-semibold' : 'text-text-primary font-medium'}`}>{c.titulo || 'Conversación'}</span>
                    <span className="block text-xs text-text-muted tabular-nums mt-0.5">{cuandoCorto(c.updated_at)}</span>
                  </button>
                  <button type="button" onClick={() => onEliminar(c.id)} disabled={deshabilitado} aria-label={`Borrar “${c.titulo || 'conversación'}”`}
                    className="shrink-0 mr-1 p-1.5 rounded text-text-muted hover:text-danger hover:bg-danger/10 lg:opacity-0 lg:group-hover:opacity-100 focus:opacity-100">
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              );
            })}
          </div>
        ))}
      </div>
      <p className="mt-auto text-xs text-text-muted px-1 leading-relaxed">Cada socio ve solo sus conversaciones.</p>
    </nav>
  );
}

HistorialConversaciones.propTypes = {
  conversaciones: PropTypes.array, loading: PropTypes.bool, actualId: PropTypes.string,
  onAbrir: PropTypes.func, onNueva: PropTypes.func, onEliminar: PropTypes.func, deshabilitado: PropTypes.bool,
};
export default HistorialConversaciones;
