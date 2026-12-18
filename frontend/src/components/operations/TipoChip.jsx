import PropTypes from 'prop-types';
import { TIPOS, claveTipo } from '../../utils/operaciones';

/** Etiqueta de color del tipo de operación (verde ingreso, rojo gasto…). */
export function TipoChip({ op }) {
  const tipo = TIPOS[claveTipo(op)];
  return (
    <span className={`text-xs font-semibold rounded px-1.5 py-0.5 whitespace-nowrap ${tipo?.clase || 'text-text-secondary bg-surface-alt'}`}>
      {tipo?.texto || op?.tipo_operacion || '—'}
    </span>
  );
}
TipoChip.propTypes = { op: PropTypes.object };
export default TipoChip;
