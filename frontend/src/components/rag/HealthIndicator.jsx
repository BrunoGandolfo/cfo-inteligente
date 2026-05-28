import PropTypes from 'prop-types';

const STATUS_CONF = {
  ok: {
    label: 'Operativo',
    dot: 'bg-success',
    text: 'text-success',
    bg: 'bg-success/10 border-success/20',
  },
  degraded: {
    label: 'Degradado',
    dot: 'bg-yellow-500',
    text: 'text-yellow-700 dark:text-yellow-300',
    bg: 'bg-yellow-500/10 border-yellow-500/20',
  },
  offline: {
    label: 'Offline',
    dot: 'bg-danger',
    text: 'text-danger',
    bg: 'bg-danger/10 border-danger/20',
  },
  unknown: {
    label: 'Sin datos',
    dot: 'bg-text-muted',
    text: 'text-text-muted',
    bg: 'bg-surface-alt border-border',
  },
};

function dotClass(value) {
  if (value === true) return 'bg-success';
  if (value === false) return 'bg-danger';
  return 'bg-text-muted';
}

function Servicio({ label, value }) {
  const titulo = value === true ? 'OK' : value === false ? 'Caído' : 'Sin datos';
  return (
    <span
      className="inline-flex items-center gap-1 text-[11px] text-text-secondary"
      title={`${label}: ${titulo}`}
    >
      <span
        aria-hidden="true"
        className={`inline-block w-2 h-2 rounded-full ${dotClass(value)}`}
      />
      <span>{label}</span>
    </span>
  );
}
Servicio.propTypes = {
  label: PropTypes.string.isRequired,
  value: PropTypes.bool,
};

/**
 * Indicador compacto del estado del sistema RAG.
 * health: { bd, ollama, vllm, status } | null
 */
function HealthIndicator({ health }) {
  const statusKey = (health?.status || 'unknown').toLowerCase();
  const conf = STATUS_CONF[statusKey] || STATUS_CONF.unknown;

  return (
    <div
      className={`inline-flex items-center gap-3 px-3 py-1.5 rounded-full border ${conf.bg}`}
      role="status"
      aria-label={`Estado del sistema: ${conf.label}`}
    >
      <div className="flex items-center gap-1.5">
        <span aria-hidden="true" className={`inline-block w-2.5 h-2.5 rounded-full ${conf.dot}`} />
        <span className={`text-xs font-semibold ${conf.text}`}>{conf.label}</span>
      </div>
      <span className="w-px h-3 bg-border" aria-hidden="true" />
      <div className="flex items-center gap-2.5">
        <Servicio label="BD" value={health?.bd} />
        <Servicio label="Ollama" value={health?.ollama} />
        <Servicio label="vLLM" value={health?.vllm} />
      </div>
    </div>
  );
}

HealthIndicator.propTypes = {
  health: PropTypes.shape({
    bd: PropTypes.bool,
    ollama: PropTypes.bool,
    vllm: PropTypes.bool,
    status: PropTypes.string,
  }),
};

export default HealthIndicator;
