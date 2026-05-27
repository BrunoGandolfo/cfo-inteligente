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

  // Resumen breve que aparece pegado arriba mientras se hace scroll del texto
  const resumenSticky = [
    resolucion?.tema,
    resolucion?.resultado,
    resolucion?.fecha ? formatearFecha(resolucion.fecha) : null,
  ]
    .filter(Boolean)
    .join(' · ');

  return (
    <Modal open={open} onClose={onClose} title={identificador} maxWidth="max-w-5xl">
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
          {/* Barra sticky de contexto: visible siempre, también al hacer scroll del texto */}
          {resumenSticky && (
            <div className="sticky -top-6 -mx-6 -mt-6 px-6 py-2.5 bg-surface/95 backdrop-blur border-b border-border z-10">
              <p className="text-xs text-text-secondary truncate">
                <span className="font-semibold text-text-primary">{identificador}</span>
                <span className="mx-2 text-text-muted">·</span>
                {resumenSticky}
              </p>
            </div>
          )}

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

          {/* Texto completo: siempre visible, sin colapsable. El modal scrollea. */}
          {resolucion.texto_completo && (
            <div className="rounded-lg border border-border">
              <div className="px-5 py-3 text-sm font-semibold text-text-primary bg-surface-alt/60 rounded-t-lg flex items-center justify-between gap-2">
                <span>Texto completo</span>
                <span className="text-[10px] font-normal text-text-muted uppercase tracking-wider">
                  {resolucion.texto_completo.length.toLocaleString('es-UY')} caracteres
                </span>
              </div>
              <div className="px-6 py-5">
                <article className="text-[15px] leading-7 whitespace-pre-wrap max-w-[70ch] mx-auto text-text-primary">
                  {resolucion.texto_completo}
                </article>
              </div>
            </div>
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
