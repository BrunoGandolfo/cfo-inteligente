import PropTypes from 'prop-types';
import { Eye, Trash2 } from 'lucide-react';

const Chip = ({ children }) => (
  <span className="inline-flex items-center px-2 py-0.5 text-xs font-medium rounded-full bg-accent-soft text-accent">
    {children}
  </span>
);
Chip.propTypes = { children: PropTypes.node };

const formatearFecha = (valor) => {
  if (!valor) return '—';
  try {
    return new Date(valor).toLocaleDateString('es-UY', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
    });
  } catch {
    return valor;
  }
};

const truncar = (texto, limite = 90) => {
  if (!texto) return '—';
  return texto.length > limite ? `${texto.slice(0, limite)}…` : texto;
};

function ResolucionRow({ resolucion, esSocio, onVer, onEliminar, eliminando }) {
  const identificador = resolucion.numero && resolucion.anio
    ? `${resolucion.numero}/${resolucion.anio}`
    : resolucion.numero || `Res. ${resolucion.id.slice(0, 8)}`;

  return (
    <tr className="border-b border-border hover:bg-surface-alt/40 transition-colors">
      <td className="px-4 py-3 text-sm font-medium text-text-primary whitespace-nowrap">
        {identificador}
      </td>
      <td className="px-4 py-3 text-sm text-text-secondary whitespace-nowrap">
        {formatearFecha(resolucion.fecha)}
      </td>
      <td className="px-4 py-3 text-sm">
        {resolucion.tema ? (
          <Chip>{resolucion.tema}</Chip>
        ) : (
          <span className="text-text-muted text-xs">—</span>
        )}
      </td>
      <td className="px-4 py-3 text-sm">
        {resolucion.resultado ? (
          <span className="text-text-primary">{resolucion.resultado}</span>
        ) : (
          <span className="text-text-muted text-xs">—</span>
        )}
      </td>
      <td className="px-4 py-3 text-sm text-text-secondary max-w-md">
        {truncar(resolucion.tema_detalle, 110)}
      </td>
      <td className="px-4 py-3 text-right whitespace-nowrap">
        <button
          type="button"
          onClick={() => onVer?.(resolucion.id)}
          className="inline-flex items-center gap-1 px-2 py-1 text-xs rounded-md text-accent hover:bg-accent-soft/60"
          title="Ver detalle"
        >
          <Eye className="w-4 h-4" />
          Ver
        </button>
        {esSocio && (
          <button
            type="button"
            onClick={() => onEliminar?.(resolucion)}
            disabled={eliminando}
            className="ml-1 inline-flex items-center gap-1 px-2 py-1 text-xs rounded-md text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 disabled:opacity-50"
            title="Eliminar"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        )}
      </td>
    </tr>
  );
}

ResolucionRow.propTypes = {
  resolucion: PropTypes.shape({
    id: PropTypes.string,
    numero: PropTypes.string,
    anio: PropTypes.number,
    fecha: PropTypes.string,
    tema: PropTypes.string,
    tema_detalle: PropTypes.string,
    resultado: PropTypes.string,
  }).isRequired,
  esSocio: PropTypes.bool,
  onVer: PropTypes.func,
  onEliminar: PropTypes.func,
  eliminando: PropTypes.bool,
};

export default ResolucionRow;
