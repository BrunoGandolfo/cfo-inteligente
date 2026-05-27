import PropTypes from 'prop-types';
import { ExternalLink, FileText } from 'lucide-react';
import Modal from '../ui/Modal';

const formatearFecha = (valor) => {
  if (!valor) return '—';
  try {
    return new Date(valor).toLocaleDateString('es-UY', {
      day: '2-digit',
      month: 'long',
      year: 'numeric',
    });
  } catch {
    return valor;
  }
};

const Campo = ({ label, value, mono = false }) => {
  if (value === null || value === undefined || value === '') return null;
  return (
    <div>
      <div className="text-[10px] font-semibold uppercase tracking-wider text-text-secondary mb-0.5">
        {label}
      </div>
      <div className={`text-sm text-text-primary ${mono ? 'font-mono' : ''}`}>{value}</div>
    </div>
  );
};
Campo.propTypes = { label: PropTypes.string, value: PropTypes.node, mono: PropTypes.bool };

function ResolucionDetalleModal({ open, onClose, resolucion, loading }) {
  const identificador = resolucion?.numero && resolucion?.anio
    ? `Resolución ${resolucion.numero}/${resolucion.anio}`
    : resolucion?.numero
      ? `Resolución ${resolucion.numero}`
      : 'Resolución URCDP';

  return (
    <Modal open={open} onClose={onClose} title={identificador} maxWidth="max-w-4xl">
      {loading && !resolucion ? (
        <div className="py-12 text-center text-sm text-text-secondary">
          Cargando resolución…
        </div>
      ) : !resolucion ? (
        <div className="py-12 text-center text-sm text-text-muted">
          No se pudo cargar el detalle.
        </div>
      ) : (
        <div className="space-y-6">
          {/* Metadata estructurada */}
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4 pb-4 border-b border-border">
            <Campo label="Fecha" value={formatearFecha(resolucion.fecha)} />
            <Campo label="Tipo" value={resolucion.tipo} />
            <Campo label="Subtipo" value={resolucion.subtipo} />
            <Campo label="Tema" value={resolucion.tema} />
            <Campo label="Resultado" value={resolucion.resultado} />
            <Campo
              label="Clasificado por IA"
              value={resolucion.clasificado_por_ia ? 'Sí' : 'No'}
            />
          </div>

          {/* Organismo y detalles */}
          {(resolucion.organismo_denunciado || resolucion.tema_detalle || resolucion.resultado_detalle) && (
            <div className="space-y-3">
              <Campo label="Organismo denunciado" value={resolucion.organismo_denunciado} />
              {resolucion.tema_detalle && (
                <div>
                  <div className="text-[10px] font-semibold uppercase tracking-wider text-text-secondary mb-0.5">
                    Detalle del tema
                  </div>
                  <p className="text-sm text-text-primary leading-relaxed">
                    {resolucion.tema_detalle}
                  </p>
                </div>
              )}
              {resolucion.resultado_detalle && (
                <div>
                  <div className="text-[10px] font-semibold uppercase tracking-wider text-text-secondary mb-0.5">
                    Detalle del resultado
                  </div>
                  <p className="text-sm text-text-primary leading-relaxed">
                    {resolucion.resultado_detalle}
                  </p>
                </div>
              )}
            </div>
          )}

          {/* Normas citadas */}
          {resolucion.normas_citadas && (
            <div className="rounded-lg border border-border bg-surface-alt/40 p-4">
              <div className="text-xs font-semibold uppercase tracking-wider text-text-secondary mb-2">
                Normas citadas
              </div>
              <p className="text-sm text-text-primary whitespace-pre-line">
                {resolucion.normas_citadas}
              </p>
            </div>
          )}

          {/* Fuente */}
          {(resolucion.fuente_url || resolucion.archivo_origen) && (
            <div className="flex flex-wrap gap-3 text-xs text-text-secondary">
              {resolucion.fuente_url && (
                <a
                  href={resolucion.fuente_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-accent hover:underline"
                >
                  <ExternalLink className="w-3 h-3" />
                  Fuente original
                </a>
              )}
              {resolucion.archivo_origen && (
                <span className="inline-flex items-center gap-1">
                  <FileText className="w-3 h-3" />
                  {resolucion.archivo_origen}
                </span>
              )}
            </div>
          )}

          {/* Texto completo */}
          {resolucion.texto_completo && (
            <details className="rounded-lg border border-border" open>
              <summary className="px-4 py-2.5 cursor-pointer text-sm font-semibold text-text-primary bg-surface-alt/60 rounded-t-lg">
                Texto completo
              </summary>
              <div className="px-4 py-3 max-h-[40vh] overflow-y-auto">
                <pre className="text-xs text-text-primary whitespace-pre-wrap font-sans leading-relaxed">
                  {resolucion.texto_completo}
                </pre>
              </div>
            </details>
          )}
        </div>
      )}
    </Modal>
  );
}

ResolucionDetalleModal.propTypes = {
  open: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
  resolucion: PropTypes.object,
  loading: PropTypes.bool,
};

export default ResolucionDetalleModal;
