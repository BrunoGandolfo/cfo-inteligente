// Pruebas de las reglas de presentación de operaciones (`npm test`).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { claveTipo, montoTotal, tienePartes, concepto, resumenPeriodo } from './operaciones.js';

const distribUSD = { tipo_operacion: 'distribucion', monto_uyu: 0, monto_usd: 100, total_pesificado: 4000, total_dolarizado: 100 };
const ingreso = { tipo_operacion: 'ingreso', monto_uyu: 1000, total_pesificado: 1000, total_dolarizado: 25, cliente: 'ACME', descripcion: 'Honorarios' };
const gasto = { tipo_operacion: 'GASTO', total_pesificado: 300, total_dolarizado: 7.5, proveedor: 'UTE' };

test('claveTipo normaliza mayúsculas', () => {
  assert.equal(claveTipo(ingreso), 'INGRESO');
  assert.equal(claveTipo(gasto), 'GASTO');
});

test('montoTotal usa los totales convertidos, nunca una sola parte', () => {
  assert.equal(montoTotal(distribUSD, 'UYU'), 4000);
  assert.equal(montoTotal(distribUSD, 'USD'), 100);
});

test('tienePartes solo para retiros y distribuciones', () => {
  assert.equal(tienePartes(distribUSD), true);
  assert.equal(tienePartes(ingreso), false);
});

test('concepto: descripción arriba y tercero abajo; o solo el tercero', () => {
  assert.deepEqual(concepto(ingreso), { titulo: 'Honorarios', detalle: 'Cliente: ACME' });
  assert.deepEqual(concepto(gasto), { titulo: 'UTE', detalle: '' });
  assert.deepEqual(concepto({}), { titulo: '—', detalle: '' });
});

test('resumenPeriodo separa ingresos, gastos y retiros+distribuciones', () => {
  assert.deepEqual(resumenPeriodo([ingreso, gasto, distribUSD]), { cantidad: 3, ingresos: 1000, gastos: 300, retirosDistribuciones: 4000 });
});
