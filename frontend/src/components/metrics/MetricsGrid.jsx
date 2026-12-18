import PropTypes from 'prop-types';
import { TrendingUp, TrendingDown, LineChart, Trophy } from 'lucide-react';
import MetricCard from './MetricCard';

export function MetricsGrid({ ingresos, gastos, margenOperativo, areaLider }) {
  return (
    <section className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4 xl:gap-5 mb-8 px-4 xl:px-6">
      <MetricCard
        title="Ingresos del mes"
        value={ingresos}
        icon={TrendingUp}
        colorClass="text-success"
        iconBgClass="bg-success/10"
      />
      <MetricCard
        title="Gastos del mes"
        value={gastos}
        icon={TrendingDown}
        colorClass="text-danger"
        iconBgClass="bg-danger/10"
      />
      <MetricCard
        title="Rentabilidad"
        value={`${margenOperativo}%`}
        icon={LineChart}
        colorClass="text-accent"
        iconBgClass="bg-accent/10"
      />
      <MetricCard
        title="Área líder"
        value={areaLider || '\u2014'}
        icon={Trophy}
        colorClass="text-text-secondary"
        iconBgClass="bg-surface-alt"
      />
    </section>
  );
}
MetricsGrid.propTypes = {
  ingresos: PropTypes.string,
  gastos: PropTypes.string,
  margenOperativo: PropTypes.oneOfType([PropTypes.string, PropTypes.number]),
  areaLider: PropTypes.object,
};
export default MetricsGrid;
