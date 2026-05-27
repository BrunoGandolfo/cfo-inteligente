import { useEffect } from 'react';
import { format } from 'date-fns';
import { es } from 'date-fns/locale';
import { Sparkles, Trash2, X } from 'lucide-react';
import Button from '../ui/Button';

function Campo({ label, children }) {
  return (
    <div>
      <p className="text-[11px] uppercase tracking-wide font-semibold text-text-muted mb-0.5">
        {label}
      </p>
      <div className="text-sm text-text-primary">{children}</div>
    </div>
  );
}

function Chips({ items }) {
  if (!items || items.length === 0) return <span className="text-text-muted">-</span>;
  return (
    <div className="flex flex-wrap gap-1">
      {items.map((item, idx) => (
        <span
          key={`${item}-${idx}`}
          className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium bg-accent-soft text-accent"
        >
          {item}
        </span>
      ))}
    </div>
  );
}

function formatearFecha(fechaStr) {
  if (!fechaStr) return '-';
  try {
    const [y, m, d] = fechaStr.split('-').map(Number);
    if (!y || !m || !d) return fechaStr;
    return format(new Date(y, m - 1, d), "dd 'de' MMMM 'de' yyyy", { locale: es });
  } catch {
    return fechaStr;
  }
}

function formatearDateTime(dt) {
  if (!dt) return '-';
  try {
    return format(new Date(dt), "dd/MM/yyyy HH:mm", { locale: es });
  } catch {
    return dt;
  }
}

function SentenciaDetalleModal({
  sentencia,
  open,
  onClose,
  loading,
  esSocio,
  onEliminar,
}) {
  // Bloquear scroll de la página y cerrar con Escape.
  useEffect(() => {
    if (!open) return undefined;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const onKey = (e) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onKey);
    return () => {
      document.body.style.overflow = prevOverflow;
      document.removeEventListener('keydown', onKey);
    };
  }, [open, onClose]);

  if (!open) return null;

  const titulo = sentencia?.numero ? `Sentencia ${sentencia.numero}` : 'Sentencia';

  return (
    <div
      className="fixed inset-0 z-50 bg-black/50 backdrop-blur-sm flex items-center justify-center p-2 sm:p-4"
      role="dialog"
      aria-modal="true"
      onClick={onClose}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="bg-surface rounded-xl shadow-xl w-full max-w-6xl h-[90vh] flex flex-col overflow-hidden"
      >
        {/* HEADER FIJO */}
        <div className="shrink-0 border-b border-border">
          <div className="px-6 py-4 flex items-start justify-between gap-4">
            <div className="min-w-0">
              <h2 className="text-lg font-semibold text-text-primary truncate">{titulo}</h2>
              {sentencia ? (
                <p className="text-xs text-text-secondary mt-0.5 truncate">
                  {sentencia.sede || 'Sede s/d'} · {formatearFecha(sentencia.fecha)} · {sentencia.tipo || 'tipo s/d'}
                </p>
              ) : null}
            </div>
            <button
              onClick={onClose}
              className="text-text-muted hover:text-text-secondary shrink-0"
              aria-label="Cerrar"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {sentencia ? (
            <div className="px-6 pb-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs">
              {sentencia.importancia ? (
                <span className="text-text-secondary">
                  <span className="font-semibold uppercase tracking-wide text-text-muted">Importancia: </span>
                  {sentencia.importancia}
                </span>
              ) : null}
              {sentencia.bjn_id ? (
                <span className="text-text-secondary">
                  <span className="font-semibold uppercase tracking-wide text-text-muted">BJN: </span>
                  <span className="font-mono">{sentencia.bjn_id}</span>
                </span>
              ) : null}
              {sentencia.materias?.length ? (
                <div className="flex items-center gap-1.5">
                  <span className="font-semibold uppercase tracking-wide text-text-muted">Materias:</span>
                  <Chips items={sentencia.materias} />
                </div>
              ) : null}
            </div>
          ) : null}
        </div>

        {/* BODY SCROLLABLE */}
        <div className="flex-1 overflow-y-auto px-6 py-5 space-y-6">
          {loading || !sentencia ? (
            <div className="py-12 text-center text-text-secondary">
              {loading ? 'Cargando sentencia...' : 'Sin datos'}
            </div>
          ) : (
            <>
              {/* Metadata adicional */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <Campo label="Firmantes"><Chips items={sentencia.firmantes} /></Campo>
                <Campo label="Descriptores"><Chips items={sentencia.descriptores} /></Campo>
              </div>

              {sentencia.abstract ? (
                <Campo label="Abstract">
                  <div className="text-sm bg-surface-alt rounded-md p-3 whitespace-pre-wrap leading-relaxed">
                    {sentencia.abstract}
                  </div>
                </Campo>
              ) : null}

              {sentencia.resumen_ia ? (
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <Sparkles className="w-4 h-4 text-success" />
                    <span className="text-[11px] uppercase tracking-wide font-semibold text-success">
                      Resumen IA
                    </span>
                    {sentencia.resumen_generado_at ? (
                      <span className="text-[11px] text-text-muted">
                        ({formatearDateTime(sentencia.resumen_generado_at)})
                      </span>
                    ) : null}
                  </div>
                  <div className="text-sm bg-success/10 border border-success/20 rounded-md p-3 whitespace-pre-wrap leading-relaxed">
                    {sentencia.resumen_ia}
                  </div>
                </div>
              ) : null}

              {/* Texto completo — tipografía cómoda para lectura larga */}
              <div>
                <p className="text-[11px] uppercase tracking-wide font-semibold text-text-muted mb-2">
                  Texto completo
                </p>
                {sentencia.texto_completo ? (
                  <article className="bg-surface-alt rounded-md border border-border px-5 py-4 text-base leading-relaxed text-text-primary whitespace-pre-wrap font-serif">
                    {sentencia.texto_completo}
                  </article>
                ) : (
                  <span className="text-text-muted text-sm">No disponible</span>
                )}
              </div>
            </>
          )}
        </div>

        {/* FOOTER FIJO */}
        {sentencia ? (
          <div className="shrink-0 border-t border-border px-6 py-3 flex items-center justify-between gap-3 flex-wrap bg-surface">
            <div className="text-[11px] text-text-muted">
              Registro creado: {formatearDateTime(sentencia.created_at)}
              {sentencia.query_origen ? (
                <> · Query origen: <span className="italic">{sentencia.query_origen}</span></>
              ) : null}
            </div>
            <div className="flex items-center gap-2">
              {esSocio && onEliminar ? (
                <Button
                  variant="danger"
                  onClick={() => onEliminar(sentencia.id)}
                  className="flex items-center gap-1.5"
                >
                  <Trash2 className="w-4 h-4" />
                  Eliminar
                </Button>
              ) : null}
              <Button variant="ghost" onClick={onClose}>
                Cerrar
              </Button>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}

export default SentenciaDetalleModal;
