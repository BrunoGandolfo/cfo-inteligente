/**
 * Reglas de presentación de una operación, compartidas por el Resumen y la
 * página de Operaciones. Funciones puras, probadas en operaciones.test.js.
 */

export const TIPOS = {
  INGRESO: { texto: 'Ingreso', plural: 'Ingresos', clase: 'text-success bg-success/10', signo: '+' },
  GASTO: { texto: 'Gasto', plural: 'Gastos', clase: 'text-danger bg-danger/10', signo: '−' },
  RETIRO: { texto: 'Retiro', plural: 'Retiros', clase: 'text-warning bg-warning/10', signo: '−' },
  DISTRIBUCION: { texto: 'Distribución', plural: 'Distribuciones', clase: 'text-distribucion bg-distribucion/10', signo: '−' },
};

export const claveTipo = (op) => (op?.tipo_operacion || op?.tipo || '').toUpperCase();

/**
 * Monto total de la operación en la moneda pedida. total_pesificado y
 * total_dolarizado son los únicos válidos multi-moneda: en retiros y
 * distribuciones monto_uyu y monto_usd son partes distintas del pago.
 */
export const montoTotal = (op, moneda = 'UYU') => Number((moneda === 'USD' ? op?.total_dolarizado : op?.total_pesificado) || 0);

/** ¿El pago tiene dos partes (pesos y dólares) que conviene mostrar por separado? */
export const tienePartes = (op) => ['RETIRO', 'DISTRIBUCION'].includes(claveTipo(op));

/** Texto principal y secundario de una fila: qué fue y con quién. */
export function concepto(op) {
  const tercero = op?.cliente || op?.proveedor || '';
  const titulo = op?.descripcion || tercero || '—';
  const etiqueta = op?.cliente ? 'Cliente' : op?.proveedor ? 'Proveedor' : '';
  const detalle = op?.descripcion && tercero ? `${etiqueta}: ${tercero}` : '';
  return { titulo, detalle };
}

/** Totales del período para la franja de resumen (operaciones del endpoint de gráficos). */
export function resumenPeriodo(operaciones, moneda = 'UYU') {
  const r = { cantidad: 0, ingresos: 0, gastos: 0, retirosDistribuciones: 0 };
  (operaciones || []).forEach((op) => {
    r.cantidad += 1;
    const tipo = claveTipo(op);
    const monto = montoTotal(op, moneda);
    if (tipo === 'INGRESO') r.ingresos += monto;
    else if (tipo === 'GASTO') r.gastos += monto;
    else if (tipo === 'RETIRO' || tipo === 'DISTRIBUCION') r.retirosDistribuciones += monto;
  });
  return r;
}
