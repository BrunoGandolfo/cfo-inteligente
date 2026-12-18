import { useEffect, useState } from 'react';
import { formatISO } from 'date-fns';
import axiosClient from '../services/api/axiosClient';
import { useFilters } from './useFilters';

/**
 * Las últimas operaciones DEL PERÍODO Y LA LOCALIDAD filtrados, para que la
 * tabla del Resumen muestre lo mismo que los indicadores de arriba.
 * El filtro lo hace el backend: la API devuelve solo las más recientes, así
 * que filtrar acá dejaría vacío un período histórico.
 */
export function useUltimasOperaciones(refreshKey, cantidad = 8, { activo = true } = {}) {
  const { from, to, localidad, version } = useFilters();
  const [operaciones, setOperaciones] = useState([]);

  useEffect(() => {
    if (!activo) { setOperaciones([]); return undefined; }
    let vigente = true;
    axiosClient
      .get('/api/operaciones', {
        params: {
          limit: cantidad,
          fecha_desde: formatISO(from, { representation: 'date' }),
          fecha_hasta: formatISO(to, { representation: 'date' }),
          localidad: localidad === 'Todas' ? undefined : localidad,
        },
      })
      .then(({ data }) => { if (vigente) setOperaciones(data || []); })
      .catch(() => { if (vigente) setOperaciones([]); });
    return () => { vigente = false; };
  }, [from, to, localidad, version, refreshKey, cantidad, activo]);

  return { operaciones };
}

export default useUltimasOperaciones;
