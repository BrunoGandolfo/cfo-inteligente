import PropTypes from 'prop-types';
import Sparkline from './Sparkline';

const formatoPct = (n, decimales = 1) => `${n >= 0 ? '▲' : '▼'} ${Math.abs(n).toLocaleString('es-UY', { minimumFractionDigits: decimales, maximumFractionDigits: decimales })}`;

/**
 * Chip de variación. `bueno` dice si subir es bueno (ingresos) o malo (gastos):
 * así un gasto que sube se ve en ámbar aunque la flecha apunte arriba.
 */
function Variacion({ valor, sufijo, unidad = '%', bueno = true }) {
  if (valor === null || valor === undefined || !Number.isFinite(valor)) return <span className="text-xs text-text-muted">sin comparación</span>;
  const positivo = valor >= 0 === bueno;
  return (
    <span className={`tabular-nums text-xs font-semibold whitespace-nowrap rounded px-1.5 py-0.5 ${positivo ? 'text-success bg-success/10' : 'text-warning bg-warning/10'}`}>
      {formatoPct(valor)}{unidad}{sufijo}
    </span>
  );
}
Variacion.propTypes = { valor: PropTypes.number, sufijo: PropTypes.string, unidad: PropTypes.string, bueno: PropTypes.bool };

function Celda({ titulo, children }) {
  return (
    <div className="bg-surface px-5 py-[18px] flex flex-col gap-2.5 min-w-0">
      <span className="text-[13px] font-medium text-text-secondary">{titulo}</span>
      {children}
    </div>
  );
}
Celda.propTypes = { titulo: PropTypes.string, children: PropTypes.node };

const Cifra = ({ children }) => (
  <span className="tabular-nums text-[28px] xl:text-[30px] font-semibold tracking-tight leading-none text-text-primary truncate">{children}</span>
);
Cifra.propTypes = { children: PropTypes.node };

export function KpiStrip({ ingresos, gastos, rentabilidad, areaLider, areaPorcentaje, varIngresos, varGastos, varRentabilidad, comparacion, serieIngresos, serieGastos, colores }) {
  // "vs. 1–18 nov": el mismo tramo de días del mes anterior.
  const vs = comparacion ? ` ${comparacion}` : '';
  return (
    <section aria-label="Indicadores del período" className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-px bg-border border border-border rounded-xl overflow-hidden shadow-card">
      <Celda titulo="Ingresos">
        <Cifra>{ingresos}</Cifra>
        <div className="flex items-center justify-between gap-2">
          <Variacion valor={varIngresos} sufijo={vs} />
          <Sparkline valores={serieIngresos} color={colores.ingresos} etiqueta="Tendencia de ingresos de los últimos meses" />
        </div>
      </Celda>
      <Celda titulo="Gastos">
        <Cifra>{gastos}</Cifra>
        <div className="flex items-center justify-between gap-2">
          <Variacion valor={varGastos} sufijo={vs} bueno={false} />
          <Sparkline valores={serieGastos} color={colores.gastos} etiqueta="Tendencia de gastos de los últimos meses" />
        </div>
      </Celda>
      <Celda titulo="Rentabilidad">
        <Cifra>{rentabilidad}%</Cifra>
        <div className="flex items-center justify-between gap-2">
          <Variacion valor={varRentabilidad} unidad=" pp" sufijo={vs} />
          <span className="text-xs text-text-muted">margen operativo</span>
        </div>
      </Celda>
      <Celda titulo="Área líder">
        <Cifra>{areaLider || '—'}</Cifra>
        <div className="flex items-center gap-2">
          <div className="flex-1 h-1.5 rounded-full bg-surface-alt overflow-hidden">
            <div className="h-full bg-accent rounded-full" style={{ width: `${Math.min(100, areaPorcentaje || 0)}%` }} />
          </div>
          <span className="tabular-nums text-xs text-text-secondary whitespace-nowrap">{Math.round(areaPorcentaje || 0)}% de ingresos</span>
        </div>
      </Celda>
    </section>
  );
}
KpiStrip.propTypes = {
  ingresos: PropTypes.string, gastos: PropTypes.string, rentabilidad: PropTypes.string,
  areaLider: PropTypes.string, areaPorcentaje: PropTypes.number,
  varIngresos: PropTypes.number, varGastos: PropTypes.number, varRentabilidad: PropTypes.number,
  comparacion: PropTypes.string, serieIngresos: PropTypes.arrayOf(PropTypes.number), serieGastos: PropTypes.arrayOf(PropTypes.number),
  colores: PropTypes.object,
};
export default KpiStrip;
