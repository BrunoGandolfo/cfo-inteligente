/**
 * Un evento SSE crudo → { event, data }. Sigue el estándar: de cada renglón
 * "data:" se quita UN espacio inicial y nada más. Un trim() acá borraba los
 * espacios entre palabras del streaming ("Estemeslarentabilidad…").
 */
export function parseSSEEvent(rawEvent) {
  if (!rawEvent?.trim()) {
    return null;
  }

  let event = 'message';
  const dataLines = [];

  for (const crudo of rawEvent.split('\n')) {
    const line = crudo.endsWith('\r') ? crudo.slice(0, -1) : crudo;
    if (line.startsWith('event:')) {
      event = line.slice(6).trim();
    } else if (line.startsWith('data:')) {
      const valor = line.slice(5);
      dataLines.push(valor.startsWith(' ') ? valor.slice(1) : valor);
    }
  }

  if (dataLines.length === 0) {
    return null;
  }

  return { event, data: dataLines.join('\n') };
}

export async function readSSEStream(stream, onEvent) {
  if (!stream) {
    throw new Error('Streaming no disponible');
  }

  const reader = stream.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { value, done } = await reader.read();
    if (done) {
      break;
    }

    buffer += decoder.decode(value, { stream: true });
    const rawEvents = buffer.split('\n\n');
    buffer = rawEvents.pop() || '';

    for (const rawEvent of rawEvents) {
      const parsed = parseSSEEvent(rawEvent);
      if (parsed) {
        await onEvent(parsed);
      }
    }
  }

  buffer += decoder.decode();
  if (buffer.trim()) {
    const parsed = parseSSEEvent(buffer);
    if (parsed) {
      await onEvent(parsed);
    }
  }
}
