import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { parseSSEEvent, readSSEStream } from './sseHelper.js';

// Lo que emite backend/app/api/cfo_streaming.py:sse_format para TEXTO, cortado
// en pedazos como lo corta el streaming real. El backend tiene un test que
// verifica que sigue generando exactamente este archivo (contrato entre ambos).
const CONTRATO = readFileSync(new URL('./sse_contrato_cfo.txt', import.meta.url), 'utf8');
const TEXTO = 'Este mes la rentabilidad es del **48,2 %**.\n\n| Concepto | Monto |\n|---|---:|\n| Ingresos | $ 3.665.536 |\n';

const streamDe = (texto, pedazo = 7) => new ReadableStream({
  start(c) {
    const bytes = new TextEncoder().encode(texto);
    for (let i = 0; i < bytes.length; i += pedazo) c.enqueue(bytes.slice(i, i + pedazo));
    c.close();
  },
});

test('el texto del streaming llega idéntico: espacios, saltos de línea y tablas', async () => {
  let texto = '';
  // pedazos de 7 bytes: además corta eventos (y la ñ/acentos) a la mitad
  await readSSEStream(streamDe(CONTRATO), async ({ event, data }) => { if (event === 'token') texto += data; });
  assert.equal(texto, TEXTO);
});

test('de data: se quita un solo espacio, no todos', () => {
  assert.deepEqual(parseSSEEvent('event: token\ndata:  mes '), { event: 'token', data: ' mes ' });
  assert.deepEqual(parseSSEEvent('event: token\ndata:sin espacio'), { event: 'token', data: 'sin espacio' });
});

test('un salto de línea final viaja como renglón data vacío', () => {
  assert.deepEqual(parseSSEEvent('event: token\ndata: fila |\ndata: '), { event: 'token', data: 'fila |\n' });
});

test('eventos JSON y finales de línea CRLF', () => {
  assert.deepEqual(parseSSEEvent('event: status\r\ndata: {"message":"Ejecutando consulta"}\r'),
    { event: 'status', data: '{"message":"Ejecutando consulta"}' });
  assert.equal(parseSSEEvent('   '), null);
  assert.equal(parseSSEEvent('event: ping'), null);
});
