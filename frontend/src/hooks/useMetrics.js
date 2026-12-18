import { useEffect, useState } from 'react';
import axiosClient from '../services/api/axiosClient';
import { formatISO } from 'date-fns';
import { useFilters } from './useFilters';

/** activo=false no pide nada: /api/metricas es solo para socios (403 al resto). */
export function useMetrics({ activo = true } = {}) {
  const { from, to, localidad, monedaVista, version } = useFilters();
  const [loading, setLoading] = useState(true);
  const [metricas, setMetricas] = useState(null);
  const [filtros, setFiltros] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    if (!activo) { setLoading(false); return; }
    const fetchAll = async () => {
      try {
        setLoading(true);
        const params = {
          fecha_desde: formatISO(from, { representation: 'date' }),
          fecha_hasta: formatISO(to, { representation: 'date' }),
          localidad: localidad === 'Todas' ? undefined : localidad,
          moneda_vista: monedaVista
        };
        const { data } = await axiosClient.get('/api/metricas/dashboard', { params });
        setMetricas(data.metricas);
        setFiltros(data.filtros_aplicados);
        setRefreshKey(k => k + 1);
      } finally {
        setLoading(false);
      }
    };
    fetchAll();
  }, [from, to, localidad, monedaVista, version, activo]);

  return { loading, metricas, filtros, refreshKey };
}
export default useMetrics;


