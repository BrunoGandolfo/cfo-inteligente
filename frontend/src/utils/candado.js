/**
 * Candado para tareas asíncronas: mientras una corre, las llamadas nuevas se
 * ignoran (devuelven undefined). Evita, por ejemplo, que dos clics rápidos en
 * "Cargar más" pidan la misma página dos veces y dupliquen filas.
 */
export function crearCandado() {
  let ocupado = false;
  return {
    get ocupado() { return ocupado; },
    async correr(tarea) {
      if (ocupado) return undefined;
      ocupado = true;
      try {
        return await tarea();
      } finally {
        ocupado = false;
      }
    },
  };
}
export default crearCandado;
