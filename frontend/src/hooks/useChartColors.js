import { useMemo } from 'react';
import { useThemeContext } from '../context/ThemeContext';

/**
 * Colores de los gráficos tomados de los design tokens (index.css).
 *
 * Recharts dibuja en SVG y no entiende las variables CSS en sus
 * atributos, así que se leen los valores reales al cambiar el tema.
 * Así los gráficos y el resto de la interfaz usan exactamente la misma
 * paleta y se adaptan solos al modo claro u oscuro.
 */
const leer = (estilos, nombre) => {
  const valor = estilos.getPropertyValue(`--color-${nombre}`).trim();
  return valor ? `rgb(${valor.split(/\s+/).join(',')})` : undefined;
};

export function useChartColors() {
  const { dark } = useThemeContext();
  return useMemo(() => {
    const estilos = getComputedStyle(document.documentElement);
    const c = (n) => leer(estilos, n);
    return {
      ingresos: c('success'),
      gastos: c('danger'),
      texto: c('text-muted'),
      grilla: c('chart-grid'),
      // Serie categórica: un color por área, sin repetir el verde/rojo
      // de ingresos/gastos para no confundir significado.
      series: [c('accent'), c('retiro'), c('warning'), c('distribucion'), c('chart-neutral')],
    };
    // `dark` fuerza el recálculo cuando cambia el tema.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dark]);
}

export default useChartColors;
