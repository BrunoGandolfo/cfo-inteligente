import PropTypes from 'prop-types';
import { PieChart, Pie, Cell, ResponsiveContainer } from 'recharts';
import { formatMoney } from '../../utils/formatters';

const pct = (n) => `${Math.round(n)}%`;

export function AreasPanel({ areas, localidades, moneda, colores }) {
  const maximo = Math.max(1, ...localidades.flatMap((l) => [l.ingresos, l.gastos]));
  const hayAreas = areas.length > 0;
  return (
    <section aria-labelledby="t-areas" className="bg-surface border border-border rounded-xl shadow-card p-5 flex flex-col gap-4 min-w-0">
      <h2 id="t-areas" className="text-[15px] font-semibold text-text-primary">Ingresos por área</h2>
      {hayAreas ? (
        <div className="flex items-center gap-5">
          <div className="relative w-[120px] h-[120px] shrink-0" role="img" aria-label={areas.map((a) => `${a.nombre} ${pct(a.porcentaje)}`).join(', ')}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={areas} dataKey="valor" nameKey="nombre" innerRadius={42} outerRadius={58} paddingAngle={areas.length > 1 ? 2 : 0} stroke="none" isAnimationActive={false}>
                  {areas.map((a, i) => <Cell key={a.nombre} fill={colores.series[i % colores.series.length]} />)}
                </Pie>
              </PieChart>
            </ResponsiveContainer>
            <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
              <span className="text-[11px] text-text-muted">{areas.length} {areas.length === 1 ? 'área' : 'áreas'}</span>
            </div>
          </div>
          <ul className="flex-1 min-w-0 flex flex-col gap-2.5 text-[13px]">
            {areas.slice(0, 5).map((a, i) => (
              <li key={a.nombre} className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-sm shrink-0" style={{ background: colores.series[i % colores.series.length] }} />
                <span className="flex-1 truncate text-text-primary">{a.nombre}</span>
                <span className="tabular-nums text-text-secondary">{pct(a.porcentaje)}</span>
              </li>
            ))}
          </ul>
        </div>
      ) : (
        <p className="text-sm text-text-muted">Sin ingresos en el período.</p>
      )}

      <div className="border-t border-border pt-4 flex flex-col gap-3.5">
        <h3 className="text-[13px] font-semibold text-text-secondary">Por localidad</h3>
        {localidades.map((l) => (
          <div key={l.localidad} className="flex flex-col gap-1.5">
            <span className="text-[13px] text-text-primary">{l.localidad}</span>
            <div className="flex items-center gap-3">
              <div className="flex-1 h-2 rounded-full bg-surface-alt overflow-hidden">
                <div className="h-full rounded-full bg-success" style={{ width: `${(l.ingresos / maximo) * 100}%` }} />
              </div>
              <span className="tabular-nums text-xs font-semibold text-success w-[92px] text-right">{formatMoney(l.ingresos, moneda)}</span>
            </div>
            <div className="flex items-center gap-3">
              <div className="flex-1 h-2 rounded-full bg-surface-alt overflow-hidden">
                <div className="h-full rounded-full bg-danger" style={{ width: `${(l.gastos / maximo) * 100}%` }} />
              </div>
              <span className="tabular-nums text-xs font-semibold text-danger w-[92px] text-right">{formatMoney(l.gastos, moneda)}</span>
            </div>
          </div>
        ))}
        <span className="text-xs text-text-muted">Verde: ingresos · rojo: gastos</span>
      </div>
    </section>
  );
}
AreasPanel.propTypes = { areas: PropTypes.array, localidades: PropTypes.array, moneda: PropTypes.string, colores: PropTypes.object };
export default AreasPanel;
