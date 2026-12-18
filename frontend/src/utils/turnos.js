/**
 * Turnos: cada acción del usuario toma uno nuevo; un resultado que llega tarde
 * se aplica solo si su turno sigue siendo el último. Evita que una carga lenta
 * pise lo que el usuario eligió después (otra conversación, una nueva, una pregunta).
 */
export function crearTurnos() {
  let ultimo = 0;
  return {
    tomar: () => ++ultimo,
    /** El turno actual, sin tomar uno nuevo (para no cancelar lo que esté en curso). */
    actual: () => ultimo,
    vigente: (turno) => turno === ultimo,
  };
}
export default crearTurnos;
