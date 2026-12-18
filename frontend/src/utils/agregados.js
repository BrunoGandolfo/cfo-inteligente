/**
 * Agregados del Dashboard, calculados a partir de las operaciones que ya
 * devuelve /api/metricas/operaciones-grafico (no hay cálculo en el backend).
 *
 * Funciones puras: reciben operaciones y devuelven números listos para
 * mostrar. Se prueban con `npm test` (src/utils/agregados.test.js).
 */

const tipoDe = (op) => (op.tipo || op.tipo_operacion || '').toUpperCase();
const montoDe = (op, moneda) => Number((moneda === 'USD' ? op.monto_usd : op.monto_uyu) || 0);
const claveMes = (fecha) => fecha.slice(0, 7); // "2026-12-05" -> "2026-12"

const MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'];

/** Lista de los últimos `n` meses terminando en `hasta`: [{clave:"2026-12", etiqueta:"Dic"}…] */
export function ultimosMeses(hasta, n = 12) {
  const meses = [];
  for (let i = n - 1; i >= 0; i -= 1) {
    const d = new Date(hasta.getFullYear(), hasta.getMonth() - i, 1);
    meses.push({
      clave: `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`,
      etiqueta: MESES[d.getMonth()],
    });
  }
  return meses;
}

/** Ingresos y gastos por mes, con todos los meses presentes aunque no tengan operaciones. */
export function porMes(operaciones, meses, moneda = 'UYU') {
  const acumulado = Object.fromEntries(meses.map((m) => [m.clave, { ingresos: 0, gastos: 0 }]));
  (operaciones || []).forEach((op) => {
    if (!op.fecha) return;
    const fila = acumulado[claveMes(op.fecha)];
    if (!fila) return;
    const tipo = tipoDe(op);
    if (tipo === 'INGRESO') fila.ingresos += montoDe(op, moneda);
    if (tipo === 'GASTO') fila.gastos += montoDe(op, moneda);
  });
  return meses.map((m) => ({ mes: m.etiqueta, clave: m.clave, ...acumulado[m.clave] }));
}

/** Variación porcentual de `actual` respecto de `anterior`; null si no hay base para comparar. */
export function variacion(actual, anterior) {
  if (!anterior) return null;
  return ((actual - anterior) / anterior) * 100;
}

/** Ingresos por área, de mayor a menor, con su porcentaje del total. */
export function porArea(operaciones, moneda = 'UYU') {
  const areas = {};
  (operaciones || []).filter((op) => tipoDe(op) === 'INGRESO').forEach((op) => {
    const nombre = op.area || 'Sin área';
    areas[nombre] = (areas[nombre] || 0) + montoDe(op, moneda);
  });
  const total = Object.values(areas).reduce((a, b) => a + b, 0);
  return Object.entries(areas)
    .map(([nombre, valor]) => ({ nombre, valor, porcentaje: total > 0 ? (valor / total) * 100 : 0 }))
    .sort((a, b) => b.valor - a.valor);
}

/** Ingresos y gastos por localidad. */
export function porLocalidad(operaciones, moneda = 'UYU') {
  const base = { MONTEVIDEO: { ingresos: 0, gastos: 0 }, MERCEDES: { ingresos: 0, gastos: 0 } };
  (operaciones || []).forEach((op) => {
    const loc = base[(op.localidad || '').toUpperCase()];
    if (!loc) return;
    const tipo = tipoDe(op);
    if (tipo === 'INGRESO') loc.ingresos += montoDe(op, moneda);
    if (tipo === 'GASTO') loc.gastos += montoDe(op, moneda);
  });
  return [
    { localidad: 'Montevideo', ...base.MONTEVIDEO },
    { localidad: 'Mercedes', ...base.MERCEDES },
  ];
}

/** "Francisco Algorta" -> "FA"; vacío -> "—". */
export function iniciales(nombre) {
  if (!nombre) return '—';
  return nombre.trim().split(/\s+/).slice(0, 2).map((p) => p[0].toUpperCase()).join('');
}

const isoDia = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

/** Ingresos y gastos de las operaciones con fecha entre `desde` y `hasta` (inclusive). */
export function totalesEntre(operaciones, desde, hasta, moneda = 'UYU') {
  const a = isoDia(desde);
  const b = isoDia(hasta);
  const total = { ingresos: 0, gastos: 0 };
  (operaciones || []).forEach((op) => {
    if (!op.fecha) return;
    const dia = op.fecha.slice(0, 10);
    if (dia < a || dia > b) return;
    const tipo = tipoDe(op);
    if (tipo === 'INGRESO') total.ingresos += montoDe(op, moneda);
    if (tipo === 'GASTO') total.gastos += montoDe(op, moneda);
  });
  return total;
}

/**
 * El mismo tramo de días, un mes antes (15–18 dic -> 15–18 nov).
 * Si el mes anterior es más corto, el día se ajusta a su último día (31 mar -> 28/29 feb).
 * Devuelve null si el rango no cae dentro de un único mes: ahí no hay comparación justa.
 */
export function mismoPeriodoMesAnterior(desde, hasta) {
  if (desde.getFullYear() !== hasta.getFullYear() || desde.getMonth() !== hasta.getMonth()) return null;
  const ultimoDia = new Date(desde.getFullYear(), desde.getMonth(), 0).getDate();
  const mes = (dia) => new Date(desde.getFullYear(), desde.getMonth() - 1, Math.min(dia, ultimoDia));
  return { desde: mes(desde.getDate()), hasta: mes(hasta.getDate()) };
}
