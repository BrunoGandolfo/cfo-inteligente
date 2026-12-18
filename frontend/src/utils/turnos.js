/**
 * Turnos: cada acción del usuario toma uno nuevo; un resultado que llega tarde
 * se aplica solo si su turno sigue siendo el último. Evita que una carga lenta
 * pise lo que el usuario eligió después (otra conversación, una nueva, una pregunta).
 */
export function crearTurnos() {
  let ultimo = 0;
  return {
    tomar: () => ++ultimo,
    vigente: (turno) => turno === ultimo,
  };
}
export default crearTurnos;
