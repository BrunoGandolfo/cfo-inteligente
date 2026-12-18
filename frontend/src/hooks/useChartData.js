import { useEffect, useState } from 'react';
import axiosClient from '../services/api/axiosClient';
import { formatISO } from 'date-fns';
import { useFilters } from './useFilters';

/** @param {{activo?: boolean}} opciones activo=false no pide nada (p. ej. usuarios que no son socios). */
export function useChartData({ activo = true } = {}) {
  const { from, to, localidad, version } = useFilters();
  const [loading, setLoading] = useState(true);
  const [operaciones, setOperaciones] = useState([]);

  useEffect(() => {
    if (!activo) { setOperaciones([]); setLoading(false); return; }
    const fetchChartData = async () => {
      try {
        setLoading(true);
        const params = {
          fecha_desde: formatISO(from, { representation: 'date' }),
          fecha_hasta: formatISO(to, { representation: 'date' }),
          localidad: localidad === 'Todas' ? undefined : localidad
        };
        const { data } = await axiosClient.get('/api/metricas/operaciones-grafico', { params });
        setOperaciones(data.operaciones || []);
      } catch (error) {
        console.error('Error fetching chart data:', error);
        setOperaciones([]);
      } finally {
        setLoading(false);
      }
    };
    fetchChartData();
  }, [from, to, localidad, version, activo]);

  return { operaciones, loading };
}

export default useChartData;

