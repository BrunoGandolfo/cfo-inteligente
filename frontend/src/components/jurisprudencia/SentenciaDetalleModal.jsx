import { format } from 'date-fns';
import { es } from 'date-fns/locale';
import { Sparkles, Trash2 } from 'lucide-react';
import Modal from '../ui/Modal';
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
  if (loading || !sentencia) {
    return (
      <Modal open={open} onClose={onClose} title="Detalle de sentencia" maxWidth="max-w-4xl">
        <div className="py-8 text-center text-text-secondary">
          {loading ? 'Cargando sentencia...' : 'Sin datos'}
        </div>
      </Modal>
    );
  }

  const titulo = sentencia.numero
    ? `Sentencia ${sentencia.numero}`
    : 'Sentencia';

  return (
    <Modal open={open} onClose={onClose} title={titulo} maxWidth="max-w-4xl">
      <div className="space-y-5">
        {/* Cabecera */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <Campo label="Número">{sentencia.numero || '-'}</Campo>
          <Campo label="Fecha">{formatearFecha(sentencia.fecha)}</Campo>
          <Campo label="Sede">{sentencia.sede || '-'}</Campo>
          <Campo label="Tipo">{sentencia.tipo || '-'}</Campo>
          <Campo label="Importancia">{sentencia.importancia || '-'}</Campo>
          <Campo label="BJN ID">
            <span className="font-mono text-xs">{sentencia.bjn_id || '-'}</span>
          </Campo>
        </div>

        {/* Materias / Firmantes / Descriptores */}
        <div className="space-y-3">
          <Campo label="Materias"><Chips items={sentencia.materias} /></Campo>
          <Campo label="Firmantes"><Chips items={sentencia.firmantes} /></Campo>
          <Campo label="Descriptores"><Chips items={sentencia.descriptores} /></Campo>
        </div>

        {/* Abstract */}
        {sentencia.abstract ? (
          <Campo label="Abstract">
            <div className="text-sm bg-surface-alt rounded-md p-3 whitespace-pre-wrap">
              {sentencia.abstract}
            </div>
          </Campo>
        ) : null}

        {/* Resumen IA */}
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
            <div className="text-sm bg-success/10 border border-success/20 rounded-md p-3 whitespace-pre-wrap">
              {sentencia.resumen_ia}
            </div>
          </div>
        ) : null}

        {/* Texto completo (scrollable) */}
        {sentencia.texto_completo ? (
          <Campo label="Texto completo">
            <div className="text-sm bg-surface-alt rounded-md p-4 max-h-96 overflow-y-auto whitespace-pre-wrap leading-relaxed border border-border">
              {sentencia.texto_completo}
            </div>
          </Campo>
        ) : (
          <Campo label="Texto completo">
            <span className="text-text-muted text-sm">No disponible</span>
          </Campo>
        )}

        {/* Footer: meta + acciones */}
        <div className="pt-4 border-t border-border flex items-center justify-between gap-3 flex-wrap">
          <div className="text-[11px] text-text-muted">
            Registro creado: {formatearDateTime(sentencia.created_at)}
            {sentencia.query_origen ? (
              <> · Query origen: <span className="italic">{sentencia.query_origen}</span></>
            ) : null}
          </div>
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
        </div>
      </div>
    </Modal>
  );
}

export default SentenciaDetalleModal;
