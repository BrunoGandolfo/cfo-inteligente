import PropTypes from 'prop-types';

/** Mini-tendencia sin ejes: solo la forma de la serie. */
export function Sparkline({ valores, color, etiqueta }) {
  const datos = (valores || []).filter((v) => Number.isFinite(v));
  if (datos.length < 2) return null;
  const ancho = 96;
  const alto = 28;
  const min = Math.min(...datos);
  const max = Math.max(...datos);
  const rango = max - min || 1;
  const puntos = datos
    .map((v, i) => `${((i / (datos.length - 1)) * ancho).toFixed(1)},${(alto - 3 - ((v - min) / rango) * (alto - 6)).toFixed(1)}`)
    .join(' ');
  return (
    <svg role="img" aria-label={etiqueta} width={ancho} height={alto} viewBox={`0 0 ${ancho} ${alto}`} className="shrink-0">
      <polyline fill="none" stroke={color} strokeWidth="1.75" strokeLinejoin="round" strokeLinecap="round" points={puntos} />
    </svg>
  );
}
Sparkline.propTypes = { valores: PropTypes.arrayOf(PropTypes.number), color: PropTypes.string, etiqueta: PropTypes.string };
export default Sparkline;
