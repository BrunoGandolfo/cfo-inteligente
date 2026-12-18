import { test } from 'node:test';
import assert from 'node:assert/strict';
import { crearCandado } from './candado.js';

const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

test('dos llamadas simultáneas ejecutan la tarea una sola vez', async () => {
  const candado = crearCandado();
  let veces = 0;
  const tarea = async () => { veces += 1; await esperar(10); return 'ok'; };
  const [a, b] = await Promise.all([candado.correr(tarea), candado.correr(tarea)]);
  assert.equal(veces, 1);
  assert.equal(a, 'ok');
  assert.equal(b, undefined);
});

test('terminada una tarea, la siguiente sí corre', async () => {
  const candado = crearCandado();
  let veces = 0;
  await candado.correr(async () => { veces += 1; });
  await candado.correr(async () => { veces += 1; });
  assert.equal(veces, 2);
  assert.equal(candado.ocupado, false);
});

test('si la tarea falla, el candado se libera', async () => {
  const candado = crearCandado();
  await assert.rejects(candado.correr(async () => { throw new Error('red'); }));
  assert.equal(candado.ocupado, false);
  assert.equal(await candado.correr(async () => 1), 1);
});
