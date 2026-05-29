import { useState } from 'react';
import PropTypes from 'prop-types';
import { Calendar, ChevronDown, ChevronUp, FileText } from 'lucide-react';

const RESULTADO_STYLES = {
  sancion_multa: {
    label: 'Sanción · multa',
    cls: 'bg-red-100 text-red-700 dark:bg-red-500/15 dark:text-red-300',
  },
  sancion_apercibimiento: {
    label: 'Sanción · apercibimiento',
    cls: 'bg-orange-100 text-orange-700 dark:bg-orange-500/15 dark:text-orange-300',
  },
  observacion: {
    label: 'Observación',
    cls: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-500/15 dark:text-yellow-300',
  },
  archivo: {
    label: 'Archivo',
    cls: 'bg-gray-200 text-gray-700 dark:bg-gray-500/20 dark:text-gray-300',
  },
  otro: {
    label: 'Otro',
    cls: 'bg-blue-100 text-blue-700 dark:bg-blue-500/15 dark:text-blue-300',
  },
};

function ResultadoBadge({ resultado }) {
  if (!resultado) return null;
  const key = String(resultado).toLowerCase().trim();
  const conf = RESULTADO_STYLES[key] || RESULTADO_STYLES.otro;
  // Si no matchea ninguno conocido, mostrar el valor crudo como "otro"
  const label = RESULTADO_STYLES[key] ? conf.label : resultado;
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold ${conf.cls}`}>
      {label}
    </span>
  );
}
ResultadoBadge.propTypes = { resultado: PropTypes.string };

function formatearFecha(fecha) {
  if (!fecha) return null;
  try {
    const [y, m, d] = String(fecha).split('T')[0].split('-').map(Number);
    if (!y || !m || !d) return String(fecha);
    return `${String(d).padStart(2, '0')}/${String(m).padStart(2, '0')}/${y}`;
  } catch {
    return String(fecha);
  }
}

// Piso mínimo para que el documento de menor relevancia no muestre 0%,
// que visualmente leeríamos como "no relevante" cuando en realidad sí lo es
// (igual está en los resultados devueltos).
const RELEVANCIA_MIN_PCT = 10;

/**
 * Normalización min-max relativa al conjunto de resultados devueltos.
 * El documento con score_rrf máximo muestra 100%; el resto se escala
 * proporcionalmente con un piso del 10%.
 *
 * Los scores RRF reales están muy comprimidos (~0.016), por eso una escala
 * absoluta a "0.1 → 100%" devolvía siempre ~16% y no diferenciaba nada.
 *
 * Si `maxScore` no se proporciona o es 0 (caso del primer render o un único
 * documento), caemos a una escala absoluta conservadora para que la barra
 * no quede vacía.
 */
function porcentajeRelevancia(score, maxScore) {
  const s = Number(score) || 0;
  const max = Number(maxScore) || 0;
  if (max > 0) {
    const ratio = s / max;
    const pct = Math.round(ratio * 100);
    return Math.max(RELEVANCIA_MIN_PCT, Math.min(100, pct));
  }
  // Fallback absoluto cuando no hay contexto del conjunto
  const pct = Math.round((s / 0.1) * 100);
  return Math.max(RELEVANCIA_MIN_PCT, Math.min(100, pct));
}

function claseBarra(pct) {
  if (pct >= 70) return 'bg-green-500 dark:bg-green-400';
  if (pct >= 40) return 'bg-yellow-500 dark:bg-yellow-400';
  return 'bg-red-500 dark:bg-red-400';
}

/**
 * Card compacta para un DocumentoRecuperado del RAG.
 * El id en el DOM (`doc-{id}`) sirve como anchor para CitaInline.
 */
function DocumentoCard({ documento, maxScore }) {
  const [expandido, setExpandido] = useState(false);
  if (!documento) return null;

  const {
    id,
    numero,
    anio,
    fecha,
    tema,
    resultado,
    score_rrf,
    extracto,
    texto_completo,
  } = documento;

  const titulo = numero
    ? `Res. URCDP ${numero}${anio ? `/${anio}` : ''}`
    : anio
      ? `Resolución ${anio}`
      : 'Resolución URCDP';

  const fechaFmt = formatearFecha(fecha);
  const pct = porcentajeRelevancia(score_rrf, maxScore);
  const barraCls = claseBarra(pct);
  const extractoTexto = extracto || '';
  const textoExpandido = texto_completo || extractoTexto;
  const necesitaToggle = textoExpandido.length > 200;
  const extractoVisible = !necesitaToggle || expandido
    ? textoExpandido
    : `${extractoTexto.slice(0, 200).trimEnd()}…`;

  return (
    <div
      id={`doc-${id}`}
      className="bg-surface border border-border/70 rounded-xl p-4 transition-shadow hover:shadow-md scroll-mt-24"
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-3 mb-2">
        <div className="flex items-start gap-2 min-w-0">
          <FileText className="w-4 h-4 text-accent shrink-0 mt-0.5" />
          <div className="min-w-0">
            <h3 className="text-sm font-semibold text-text-primary truncate">{titulo}</h3>
            {fechaFmt ? (
              <p className="text-[11px] text-text-muted inline-flex items-center gap-1 mt-0.5">
                <Calendar className="w-3 h-3" />
                {fechaFmt}
              </p>
            ) : null}
          </div>
        </div>
        <ResultadoBadge resultado={resultado} />
      </div>

      {/* Tema */}
      {tema ? (
        <p className="text-sm text-text-secondary mb-2 leading-snug">{tema}</p>
      ) : null}

      {/* Extracto */}
      {extractoTexto ? (
        <div className="text-xs text-text-secondary bg-surface-alt/60 rounded-md p-2.5 mb-3 leading-relaxed">
          <p className="whitespace-pre-wrap break-words">{extractoVisible}</p>
          {necesitaToggle ? (
            <button
              type="button"
              onClick={() => setExpandido(v => !v)}
              className="mt-1.5 inline-flex items-center gap-0.5 text-[11px] text-accent hover:underline font-medium"
            >
              {expandido ? (
                <>Ver menos <ChevronUp className="w-3 h-3" /></>
              ) : (
                <>Ver más <ChevronDown className="w-3 h-3" /></>
              )}
            </button>
          ) : null}
        </div>
      ) : null}

      {/* Score / relevancia */}
      <div>
        <div className="flex items-center justify-between mb-1">
          <span className="text-[10px] uppercase tracking-wide font-semibold text-text-muted">
            Relevancia
          </span>
          <span className="text-[11px] font-medium text-text-secondary tabular-nums">{pct}%</span>
        </div>
        <div className="h-1.5 w-full bg-surface-alt rounded-full overflow-hidden">
          <div
            className={`h-full ${barraCls} rounded-full transition-all`}
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>
    </div>
  );
}

DocumentoCard.propTypes = {
  documento: PropTypes.shape({
    id: PropTypes.string,
    numero: PropTypes.string,
    anio: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
    fecha: PropTypes.string,
    tema: PropTypes.string,
    resultado: PropTypes.string,
    score_rrf: PropTypes.number,
    extracto: PropTypes.string,
    texto_completo: PropTypes.string,
  }),
  // Score máximo del conjunto de resultados — base de la normalización
  // min-max. Si no se provee, la barra cae a una escala absoluta conservadora.
  maxScore: PropTypes.number,
};

export default DocumentoCard;
