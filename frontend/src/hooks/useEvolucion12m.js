import { useEffect, useState } from 'react';
import { formatISO } from 'date-fns';
import axiosClient from '../services/api/axiosClient';
import { useFilters } from './useFilters';

/**
 * Operaciones de los últimos 12 meses (hasta la fecha "hasta" del filtro),
 * para el gráfico de evolución y la comparación con el mes anterior.
 * Usa el mismo endpoint que el resto de los gráficos; respeta la localidad.
 * activo=false no pide nada (el endpoint es solo para socios).
 */
export function useEvolucion12m({ activo = true } = {}) {
  const { to, localidad, version } = useFilters();
  const [operaciones, setOperaciones] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!activo) { setOperaciones([]); setLoading(false); return undefined; }
    let vigente = true;
    const desde = new Date(to.getFullYear(), to.getMonth() - 11, 1);
    setLoading(true);
    axiosClient
      .get('/api/metricas/operaciones-grafico', {
        params: {
          fecha_desde: formatISO(desde, { representation: 'date' }),
          fecha_hasta: formatISO(to, { representation: 'date' }),
          localidad: localidad === 'Todas' ? undefined : localidad,
        },
      })
      .then(({ data }) => { if (vigente) setOperaciones(data.operaciones || []); })
      .catch(() => { if (vigente) setOperaciones([]); })
      .finally(() => { if (vigente) setLoading(false); });
    return () => { vigente = false; };
  }, [to, localidad, version, activo]);

  return { operaciones, loading };
}

export default useEvolucion12m;
