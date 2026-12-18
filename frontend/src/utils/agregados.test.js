// Pruebas de los agregados del Dashboard: `npm test` (node --test, sin dependencias).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ultimosMeses, porMes, variacion, porArea, porLocalidad, iniciales } from './agregados.js';

const ops = [
  { fecha: '2026-12-05', tipo_operacion: 'INGRESO', monto_uyu: 1000, monto_usd: 25, area: 'Jurídica', localidad: 'MONTEVIDEO' },
  { fecha: '2026-12-06', tipo_operacion: 'GASTO', monto_uyu: 400, monto_usd: 10, area: 'Otros', localidad: 'MERCEDES' },
  { fecha: '2026-11-20', tipo_operacion: 'INGRESO', monto_uyu: 800, monto_usd: 20, area: 'Notarial', localidad: 'MERCEDES' },
  { fecha: '2026-12-07', tipo_operacion: 'RETIRO', monto_uyu: 5000, monto_usd: 125, localidad: 'MONTEVIDEO' },
  { fecha: '2025-01-01', tipo_operacion: 'INGRESO', monto_uyu: 999, monto_usd: 1, area: 'Jurídica', localidad: 'MONTEVIDEO' },
];

test('ultimosMeses cruza el cambio de año y termina en el mes pedido', () => {
  const m = ultimosMeses(new Date(2026, 1, 15), 3);
  assert.deepEqual(m.map((x) => x.clave), ['2025-12', '2026-01', '2026-02']);
  assert.deepEqual(m.map((x) => x.etiqueta), ['Dic', 'Ene', 'Feb']);
});

test('porMes suma ingresos y gastos, ignora retiros y meses fuera de rango', () => {
  const r = porMes(ops, ultimosMeses(new Date(2026, 11, 18), 2));
  assert.deepEqual(r, [
    { mes: 'Nov', clave: '2026-11', ingresos: 800, gastos: 0 },
    { mes: 'Dic', clave: '2026-12', ingresos: 1000, gastos: 400 },
  ]);
});

test('porMes respeta la moneda elegida', () => {
  const r = porMes(ops, ultimosMeses(new Date(2026, 11, 18), 1), 'USD');
  assert.deepEqual(r[0], { mes: 'Dic', clave: '2026-12', ingresos: 25, gastos: 10 });
});

test('variacion: porcentaje, y null sin base', () => {
  assert.equal(variacion(110, 100), 10);
  assert.equal(variacion(50, 0), null);
});

test('porArea ordena de mayor a menor con porcentajes que suman 100', () => {
  const r = porArea(ops);
  assert.deepEqual(r.map((a) => a.nombre), ['Jurídica', 'Notarial']);
  assert.equal(Math.round(r.reduce((s, a) => s + a.porcentaje, 0)), 100);
});

test('porLocalidad separa Montevideo y Mercedes', () => {
  assert.deepEqual(porLocalidad(ops), [
    { localidad: 'Montevideo', ingresos: 1999, gastos: 0 },
    { localidad: 'Mercedes', ingresos: 800, gastos: 400 },
  ]);
});

test('iniciales', () => {
  assert.equal(iniciales('Francisco Algorta'), 'FA');
  assert.equal(iniciales('viviana'), 'V');
  assert.equal(iniciales(null), '—');
});
