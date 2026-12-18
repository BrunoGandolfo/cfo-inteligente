import { test } from 'node:test';
import assert from 'node:assert/strict';
import { crearTurnos } from './turnos.js';

const esperar = (ms, valor) => new Promise((r) => setTimeout(() => r(valor), ms));

test('una carga lenta no pisa la elegida después', async () => {
  const turnos = crearTurnos();
  let pantalla = null;
  const abrir = async (nombre, demora) => {
    const t = turnos.tomar();
    const mensajes = await esperar(demora, nombre);
    if (turnos.vigente(t)) pantalla = mensajes;
  };
  await Promise.all([abrir('A', 30), abrir('B', 5)]); // A termina última
  assert.equal(pantalla, 'B');
});

test('empezar una nueva o preguntar invalida una carga en curso', async () => {
  const turnos = crearTurnos();
  let pantalla = 'nueva';
  const t = turnos.tomar();          // empieza a abrir A
  turnos.tomar();                    // el usuario aprieta "Nueva conversación"
  const mensajes = await esperar(5, 'A');
  if (turnos.vigente(t)) pantalla = mensajes;
  assert.equal(pantalla, 'nueva');
});
