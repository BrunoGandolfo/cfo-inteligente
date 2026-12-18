import PropTypes from 'prop-types';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { formatMoney } from '../../utils/formatters';

const compacto = (v) => {
  if (v >= 1_000_000) return `${(v / 1_000_000).toLocaleString('es-UY', { maximumFractionDigits: 1 })} M`;
  if (v >= 1_000) return `${Math.round(v / 1_000)} k`;
  return `${v}`;
};

function Detalle({ active, payload, label, moneda }) {
  if (!active || !payload?.length) return null;
  const ing = payload.find((p) => p.dataKey === 'ingresos')?.value || 0;
  const gas = payload.find((p) => p.dataKey === 'gastos')?.value || 0;
  return (
    <div className="bg-surface border border-border rounded-lg shadow-elevated px-3 py-2.5 text-sm min-w-[170px]">
      <p className="font-semibold text-text-primary mb-1.5">{label}</p>
      <p className="flex justify-between gap-4"><span className="text-text-secondary">Ingresos</span><span className="tabular-nums text-success font-medium">{formatMoney(ing, moneda)}</span></p>
      <p className="flex justify-between gap-4"><span className="text-text-secondary">Gastos</span><span className="tabular-nums text-danger font-medium">{formatMoney(gas, moneda)}</span></p>
    </div>
  );
}
Detalle.propTypes = { active: PropTypes.bool, payload: PropTypes.array, label: PropTypes.string, moneda: PropTypes.string };

export function EvolucionChart({ serie, moneda, colores, loading }) {
  return (
    <section aria-labelledby="t-evolucion" className="bg-surface border border-border rounded-xl shadow-card p-5 min-w-0">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1 mb-4">
        <h2 id="t-evolucion" className="text-[15px] font-semibold text-text-primary">Ingresos y gastos</h2>
        <span className="text-[13px] text-text-muted">últimos 12 meses</span>
        <div className="ml-auto flex gap-4 text-xs text-text-secondary">
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-[3px] rounded-full bg-success" />Ingresos</span>
          <span className="flex items-center gap-1.5"><span className="w-2.5 h-[3px] rounded-full bg-danger" />Gastos</span>
        </div>
      </div>
      <div className="h-[260px]" aria-busy={loading}>
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={serie} margin={{ top: 6, right: 6, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id="relleno-ingresos" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={colores.ingresos} stopOpacity={0.22} />
                <stop offset="100%" stopColor={colores.ingresos} stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid vertical={false} stroke={colores.grilla} />
            <XAxis dataKey="mes" tick={{ fill: colores.texto, fontSize: 11 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: colores.texto, fontSize: 11 }} axisLine={false} tickLine={false} tickFormatter={compacto} width={48} />
            <Tooltip content={<Detalle moneda={moneda} />} cursor={{ stroke: colores.grilla }} />
            <Area type="monotone" dataKey="ingresos" stroke={colores.ingresos} strokeWidth={2.25} fill="url(#relleno-ingresos)" dot={false} activeDot={{ r: 4 }} />
            <Area type="monotone" dataKey="gastos" stroke={colores.gastos} strokeWidth={2.25} fill="none" dot={false} activeDot={{ r: 4 }} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}
EvolucionChart.propTypes = { serie: PropTypes.array, moneda: PropTypes.string, colores: PropTypes.object, loading: PropTypes.bool };
export default EvolucionChart;
