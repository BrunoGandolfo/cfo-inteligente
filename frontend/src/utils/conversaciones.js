/**
 * Reglas de presentación del CFO AI: historial agrupado por fecha, fecha
 * corta de cada conversación, mensajes guardados → mensajes de pantalla y
 * límite de largo. Funciones puras, probadas en conversaciones.test.js.
 */
import { differenceInCalendarDays, format, isSameDay, parseISO } from 'date-fns';
import { es } from 'date-fns/locale';

// El backend guarda en UTC sin zona (DateTime naive con utc_now) y la API
// devuelve "2026-12-18T22:20:00": sin la Z, el navegador lo leería como hora
// local y en Uruguay se vería 3 horas adelantado. Un texto sin zona es UTC.
const SIN_ZONA = /T\d{2}:\d{2}(:\d{2}(\.\d+)?)?$/;
export const aFecha = (valor) => {
  if (valor instanceof Date) return valor;
  return parseISO(SIN_ZONA.test(valor) ? `${valor}Z` : valor);
};

/** 'Hoy' | 'Esta semana' (últimos 7 días) | 'Anteriores'. */
export function grupoDeFecha(fecha, hoy = new Date()) {
  const d = aFecha(fecha);
  if (isSameDay(d, hoy)) return 'Hoy';
  if (differenceInCalendarDays(hoy, d) < 7) return 'Esta semana';
  return 'Anteriores';
}

/** Conversaciones (ya ordenadas, la más reciente primero) en grupos sin vacíos. */
export function agruparPorFecha(conversaciones, hoy = new Date()) {
  const grupos = { Hoy: [], 'Esta semana': [], Anteriores: [] };
  for (const c of conversaciones || []) grupos[grupoDeFecha(c.updated_at, hoy)].push(c);
  return Object.entries(grupos)
    .filter(([, items]) => items.length > 0)
    .map(([nombre, items]) => ({ nombre, items }));
}

/** '19:20' si es de hoy, 'lunes' en la semana, '28 nov' antes. */
export function cuandoCorto(fecha, hoy = new Date()) {
  const d = aFecha(fecha);
  const grupo = grupoDeFecha(d, hoy);
  if (grupo === 'Hoy') return format(d, 'HH:mm');
  if (grupo === 'Esta semana') return format(d, 'EEEE', { locale: es });
  return format(d, 'd MMM', { locale: es });
}

/** Mensajes como los devuelve GET /api/cfo/conversaciones/{id} → forma de pantalla. */
export function mensajesDesdeServidor(mensajes) {
  return (mensajes || []).map((m) => ({
    id: m.id,
    role: m.rol === 'user' ? 'user' : 'assistant',
    content: m.contenido || '',
    timestamp: m.created_at ? aFecha(m.created_at) : null,
    // Solo las respuestas guardadas se pueden exportar a PDF.
    backendId: m.rol === 'assistant' ? m.id : undefined,
    streaming: false,
    pasos: [],
  }));
}

// A partir de cierta cantidad de preguntas la conversación pierde precisión
// (el contexto que se manda crece): se avisa y luego se pide empezar otra.
export const AVISO_PREGUNTAS = 25;
export const LIMITE_PREGUNTAS = 27;

/** 'ok' | 'aviso' | 'limite' según cuántas preguntas hizo el usuario. */
export function estadoLimite(mensajes) {
  const preguntas = (mensajes || []).filter((m) => m.role === 'user').length;
  if (preguntas >= LIMITE_PREGUNTAS) return 'limite';
  if (preguntas >= AVISO_PREGUNTAS) return 'aviso';
  return 'ok';
}
