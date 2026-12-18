import PropTypes from 'prop-types';
import { formatDateShort, formatMoney } from '../../utils/formatters';
import { iniciales } from '../../utils/agregados';

const TIPOS = {
  INGRESO: { texto: 'Ingreso', clase: 'text-success bg-success/10', signo: '+' },
  GASTO: { texto: 'Gasto', clase: 'text-danger bg-danger/10', signo: '−' },
  RETIRO: { texto: 'Retiro', clase: 'text-warning bg-warning/10', signo: '−' },
  DISTRIBUCION: { texto: 'Distribución', clase: 'text-distribucion bg-distribucion/10', signo: '−' },
};

const concepto = (op) => op.descripcion || op.cliente || op.proveedor || '—';
const localidadLegible = (l) => (l ? l.charAt(0) + l.slice(1).toLowerCase() : '—');

export function UltimasOperaciones({ operaciones, moneda, onVerTodas }) {
  const filas = (operaciones || []).slice(0, 8);
  return (
    <section aria-labelledby="t-ultimas" className="bg-surface border border-border rounded-xl shadow-card overflow-hidden">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1 px-5 pt-[18px] pb-3.5">
        <h2 id="t-ultimas" className="text-[15px] font-semibold text-text-primary">Últimas operaciones</h2>
        <span className="text-[13px] text-text-muted">quién cargó cada una</span>
        {onVerTodas ? (
          <button type="button" onClick={onVerTodas} className="ml-auto text-[13px] font-medium text-accent hover:text-accent-hover">Ver todas →</button>
        ) : null}
      </div>
      {filas.length === 0 ? (
        <p className="px-5 pb-5 text-sm text-text-muted">Todavía no hay operaciones.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-[13px] border-separate border-spacing-0">
            <thead>
              <tr className="bg-surface-alt">
                <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 pl-5 pr-3 w-[10%]">Fecha</th>
                <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 px-3 w-[12%]">Tipo</th>
                <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 px-3">Concepto</th>
                <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 px-3 w-[13%]">Área</th>
                <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 px-3 w-[12%]">Localidad</th>
                <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 px-3 w-[7%]">Cargó</th>
                <th scope="col" className="text-right font-medium text-xs text-text-muted py-2.5 pr-5 pl-3 w-[14%]">Monto</th>
              </tr>
            </thead>
            <tbody>
              {filas.map((op) => {
                const clave = (op.tipo_operacion || '').toUpperCase();
                const tipo = TIPOS[clave] || { texto: op.tipo_operacion, clase: 'text-text-secondary bg-surface-alt', signo: '' };
                // total_pesificado / total_dolarizado: únicos totales válidos multi-moneda.
                // En retiros y distribuciones, monto_uyu y monto_usd son partes distintas del pago.
                const monto = moneda === 'USD' ? op.total_dolarizado : op.total_pesificado;
                return (
                  <tr key={op.id} className="[&>td]:border-t [&>td]:border-border">
                    <td className="tabular-nums py-3 pl-5 pr-3 text-text-secondary">{op.fecha ? formatDateShort(op.fecha) : '—'}</td>
                    <td className="py-3 px-3"><span className={`text-xs font-semibold rounded px-1.5 py-0.5 ${tipo.clase}`}>{tipo.texto}</span></td>
                    <td className="py-3 px-3 text-text-primary truncate max-w-[280px]" title={concepto(op)}>{concepto(op)}</td>
                    <td className="py-3 px-3 text-text-secondary">{op.area?.nombre || '—'}</td>
                    <td className="py-3 px-3 text-text-secondary">{localidadLegible(op.localidad)}</td>
                    <td className="py-3 px-3 text-text-secondary" title={op.cargado_por || 'Cargada antes del registro de actividad'}>{iniciales(op.cargado_por)}</td>
                    <td className={`tabular-nums py-3 pr-5 pl-3 text-right font-semibold ${clave === 'INGRESO' ? 'text-success' : 'text-text-primary'}`}>
                      {tipo.signo} {formatMoney(monto, moneda)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
UltimasOperaciones.propTypes = { operaciones: PropTypes.array, moneda: PropTypes.string, onVerTodas: PropTypes.func };
export default UltimasOperaciones;
