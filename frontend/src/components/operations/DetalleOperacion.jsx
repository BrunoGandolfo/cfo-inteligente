import PropTypes from 'prop-types';
import { X } from 'lucide-react';
import { format, parseISO } from 'date-fns';
import { es } from 'date-fns/locale';
import { formatMoney } from '../../utils/formatters';
import { concepto, montoTotal, tienePartes } from '../../utils/operaciones';
import TipoChip from './TipoChip';

const Fila = ({ etiqueta, children, fuerte = false }) => (
  <div className="flex justify-between items-baseline gap-4 text-[13px]">
    <span className={fuerte ? 'text-text-secondary' : 'text-text-muted'}>{etiqueta}</span>
    <span className={`tabular-nums text-right ${fuerte ? 'font-semibold text-text-primary' : 'text-text-primary'}`}>{children}</span>
  </div>
);
Fila.propTypes = { etiqueta: PropTypes.string, children: PropTypes.node, fuerte: PropTypes.bool };

/**
 * Detalle de una operación en un panel lateral: totales convertidos, partes del
 * pago (retiros y distribuciones), datos y quién la cargó; acciones Editar y Anular.
 */
export function DetalleOperacion({ op, onCerrar, onEditar, onAnular, puedeEditar }) {
  if (!op) return null;
  const { titulo, detalle } = concepto(op);
  const localidad = op.localidad ? op.localidad.charAt(0) + op.localidad.slice(1).toLowerCase() : '—';
  const fecha = op.fecha ? format(parseISO(op.fecha), "d 'de' MMMM 'de' yyyy", { locale: es }) : '—';
  const tc = Number(op.tipo_cambio || 0);

  const confirmarAnular = () => {
    if (window.confirm('¿Anular esta operación? No se borra: queda registrada como anulada y deja de sumar en los totales.')) {
      onAnular(op.id);
    }
  };

  return (
    <aside aria-label="Detalle de la operación" className="w-full xl:w-[360px] shrink-0 bg-surface border border-border rounded-xl shadow-card p-5 flex flex-col gap-5 xl:sticky xl:top-[88px] self-start">
      <div className="flex items-start gap-3">
        <div className="flex-1 min-w-0">
          <TipoChip op={op} />
          <h2 className="mt-2.5 text-lg font-semibold text-text-primary break-words">{titulo}</h2>
          {detalle ? <p className="text-[13px] text-text-secondary">{detalle}</p> : null}
        </div>
        <button type="button" onClick={onCerrar} aria-label="Cerrar detalle" className="w-8 h-8 rounded-lg border border-border-strong flex items-center justify-center text-text-secondary hover:bg-surface-alt">
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="bg-surface-alt rounded-lg p-4 flex flex-col gap-2.5">
        <div className="flex justify-between items-baseline gap-4">
          <span className="text-[13px] text-text-secondary">Total en pesos</span>
          <span className="tabular-nums text-[22px] font-semibold text-text-primary">{formatMoney(montoTotal(op, 'UYU'), 'UYU')}</span>
        </div>
        <Fila etiqueta="Total en dólares" fuerte>{formatMoney(montoTotal(op, 'USD'), 'USD')}</Fila>
        <div className="h-px bg-border my-0.5" />
        {tienePartes(op) ? (
          <>
            <Fila etiqueta="Parte en pesos">{formatMoney(op.monto_uyu, 'UYU')}</Fila>
            <Fila etiqueta="Parte en dólares">{formatMoney(op.monto_usd, 'USD')}</Fila>
          </>
        ) : (
          <Fila etiqueta="Monto original">{formatMoney(op.monto_original, op.moneda_original === 'USD' ? 'USD' : 'UYU')}</Fila>
        )}
        <Fila etiqueta="Tipo de cambio">{tc ? tc.toLocaleString('es-UY', { minimumFractionDigits: 2, maximumFractionDigits: 4 }) : '—'}</Fila>
      </div>

      <dl className="grid grid-cols-[96px_1fr] gap-x-3 gap-y-2.5 text-[13px]">
        <dt className="text-text-muted">Fecha</dt><dd className="text-text-primary">{fecha}</dd>
        <dt className="text-text-muted">Área</dt><dd className="text-text-primary">{op.area?.nombre || '—'}</dd>
        <dt className="text-text-muted">Localidad</dt><dd className="text-text-primary">{localidad}</dd>
        <dt className="text-text-muted">Cargó</dt><dd className="text-text-primary">{op.cargado_por || 'Sin registro (anterior a oct. 2026)'}</dd>
      </dl>

      <div className="flex flex-col gap-2 pt-4 border-t border-border">
        <div className="flex gap-2">
          {puedeEditar ? (
            <button type="button" onClick={() => onEditar(op)} className="flex-1 min-h-[40px] rounded-lg border border-border-strong bg-surface text-text-primary text-sm font-medium hover:bg-surface-alt">Editar</button>
          ) : null}
          <button type="button" onClick={confirmarAnular} className="flex-1 min-h-[40px] rounded-lg border border-border-strong bg-surface text-danger text-sm font-medium hover:bg-danger/5">Anular</button>
        </div>
        <p className="text-xs text-text-muted">Anular no borra: la operación queda registrada como anulada.</p>
      </div>
    </aside>
  );
}
DetalleOperacion.propTypes = { op: PropTypes.object, onCerrar: PropTypes.func, onEditar: PropTypes.func, onAnular: PropTypes.func, puedeEditar: PropTypes.bool };
export default DetalleOperacion;
