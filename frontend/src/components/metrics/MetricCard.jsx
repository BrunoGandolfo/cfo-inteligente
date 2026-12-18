import PropTypes from 'prop-types';
import { useMemo } from 'react';
import { motion } from 'framer-motion';
import Card from '../ui/Card';

function valueSizeClass(value) {
  const len = String(value ?? '').length;
  if (len >= 12) return 'text-lg xl:text-xl';
  if (len >= 9) return 'text-xl xl:text-2xl';
  return 'text-[26px] xl:text-[30px] leading-tight';
}

export function MetricCard({ title, value, icon: Icon, colorClass, iconBgClass }) {
  const sizeClass = useMemo(() => valueSizeClass(value), [value]);

  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
      <Card className="p-5 xl:p-6">
        {/* Patrón de KPI moderno: etiqueta arriba, cifra protagonista abajo,
            ícono chico como pista de color (el número se lee primero). */}
        <div className="flex items-center justify-between gap-3 mb-3">
          <p className="text-[13px] font-medium text-text-secondary truncate">{title}</p>
          {Icon ? (
            <div className={`flex-shrink-0 w-8 h-8 rounded-lg flex items-center justify-center ${iconBgClass || 'bg-surface-alt'}`}>
              <Icon className={`w-4 h-4 ${colorClass}`} strokeWidth={2} />
            </div>
          ) : null}
        </div>
        <p className={`${sizeClass} font-semibold tabular-nums tracking-tight text-text-primary truncate`}>
          {value}
        </p>
      </Card>
    </motion.div>
  );
}
MetricCard.propTypes = {
  title: PropTypes.string,
  value: PropTypes.node,
  icon: PropTypes.elementType,
  colorClass: PropTypes.string,
  iconBgClass: PropTypes.string,
};
export default MetricCard;
