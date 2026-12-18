import { test } from 'node:test';
import assert from 'node:assert/strict';
import { aFecha, agruparPorFecha, cuandoCorto, estadoLimite, grupoDeFecha, mensajesDesdeServidor } from './conversaciones.js';

const HOY = new Date(2026, 11, 18, 19, 30); // viernes 18/12/2026

test('grupos por fecha: hoy, últimos 7 días y anteriores', () => {
  assert.equal(grupoDeFecha(new Date(2026, 11, 18, 0, 5), HOY), 'Hoy');
  assert.equal(grupoDeFecha(new Date(2026, 11, 17, 23, 59), HOY), 'Esta semana');
  assert.equal(grupoDeFecha(new Date(2026, 11, 12, 10, 0), HOY), 'Esta semana');
  assert.equal(grupoDeFecha(new Date(2026, 11, 11, 10, 0), HOY), 'Anteriores');
});

test('agrupar omite grupos vacíos y respeta el orden recibido', () => {
  const lista = [
    { id: 'a', updated_at: new Date(2026, 11, 18, 19, 0) },
    { id: 'b', updated_at: new Date(2026, 11, 18, 9, 0) },
    { id: 'c', updated_at: new Date(2026, 10, 28, 9, 0) },
  ];
  const grupos = agruparPorFecha(lista, HOY);
  assert.deepEqual(grupos.map((g) => g.nombre), ['Hoy', 'Anteriores']);
  assert.deepEqual(grupos[0].items.map((c) => c.id), ['a', 'b']);
  assert.deepEqual(agruparPorFecha([], HOY), []);
});

test('fecha corta según antigüedad', () => {
  assert.equal(cuandoCorto(new Date(2026, 11, 18, 9, 5), HOY), '09:05');
  assert.equal(cuandoCorto(new Date(2026, 11, 14, 9, 5), HOY), 'lunes');
  assert.equal(cuandoCorto(new Date(2026, 10, 28, 9, 5), HOY), '28 nov');
});

test('mensajes del servidor: rol, contenido y solo respuestas exportables', () => {
  const m = mensajesDesdeServidor([
    { id: 'u1', rol: 'user', contenido: '¿Cuánto facturamos?', created_at: '2026-12-18T10:00:00' },
    { id: 'r1', rol: 'assistant', contenido: 'Facturaron $ 100.', created_at: '2026-12-18T10:00:05' },
  ]);
  assert.deepEqual(m.map((x) => [x.role, x.content, x.backendId]), [
    ['user', '¿Cuánto facturamos?', undefined],
    ['assistant', 'Facturaron $ 100.', 'r1'],
  ]);
  assert.ok(m.every((x) => x.streaming === false));
  assert.deepEqual(mensajesDesdeServidor(undefined), []);
});

test('límite de conversación: aviso desde 25 preguntas, tope en 27', () => {
  const preguntas = (n) => Array.from({ length: n }, () => ({ role: 'user' })).concat([{ role: 'assistant' }]);
  assert.equal(estadoLimite(preguntas(24)), 'ok');
  assert.equal(estadoLimite(preguntas(25)), 'aviso');
  assert.equal(estadoLimite(preguntas(27)), 'limite');
  assert.equal(estadoLimite([]), 'ok');
});

test('hora del servidor sin zona se toma como UTC (no como hora local)', () => {
  assert.equal(aFecha('2026-12-18T22:20:00').toISOString(), '2026-12-18T22:20:00.000Z');
  assert.equal(aFecha('2026-12-18T22:20:00.123456').toISOString(), '2026-12-18T22:20:00.123Z');
  // Con zona explícita se respeta tal cual.
  assert.equal(aFecha('2026-12-18T19:20:00-03:00').toISOString(), '2026-12-18T22:20:00.000Z');
  assert.equal(aFecha('2026-12-18T22:20:00Z').toISOString(), '2026-12-18T22:20:00.000Z');
});
