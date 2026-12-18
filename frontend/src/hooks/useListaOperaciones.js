import { useCallback, useEffect, useRef, useState } from 'react';
import { formatISO } from 'date-fns';
import toast from 'react-hot-toast';
import axiosClient from '../services/api/axiosClient';
import { useFilters } from './useFilters';

const POR_PAGINA = 25;

/**
 * Lista de operaciones de la página Operaciones: respeta período y localidad
 * del filtro global, más tipo y texto de búsqueda. Pagina de a 25 ("Cargar más").
 * El filtrado lo hace el backend (GET /api/operaciones), no el navegador.
 */
export function useListaOperaciones({ tipo, buscar }) {
  const { from, to, localidad, version } = useFilters();
  const [operaciones, setOperaciones] = useState([]);
  const [loading, setLoading] = useState(true);
  const [hayMas, setHayMas] = useState(false);
  const [recarga, setRecarga] = useState(0);
  const pedido = useRef(0);

  const pedir = useCallback(async (offset) => {
    const { data } = await axiosClient.get('/api/operaciones', {
      params: {
        limit: POR_PAGINA,
        offset,
        fecha_desde: formatISO(from, { representation: 'date' }),
        fecha_hasta: formatISO(to, { representation: 'date' }),
        localidad: localidad === 'Todas' ? undefined : localidad,
        tipo: tipo === 'todas' ? undefined : tipo,
        buscar: buscar?.trim() || undefined,
      },
    });
    return data || [];
  }, [from, to, localidad, tipo, buscar]);

  // Primera página: cada vez que cambia un filtro (con una pequeña espera al tipear).
  useEffect(() => {
    const id = ++pedido.current;
    setLoading(true);
    const t = setTimeout(() => {
      pedir(0)
        .then((filas) => { if (id === pedido.current) { setOperaciones(filas); setHayMas(filas.length === POR_PAGINA); } })
        .catch(() => { if (id === pedido.current) { setOperaciones([]); setHayMas(false); toast.error('Error al cargar operaciones'); } })
        .finally(() => { if (id === pedido.current) setLoading(false); });
    }, buscar ? 300 : 0);
    return () => clearTimeout(t);
  }, [pedir, version, recarga, buscar]);

  const cargarMas = useCallback(async () => {
    const id = pedido.current;
    try {
      const filas = await pedir(operaciones.length);
      if (id !== pedido.current) return;
      setOperaciones((previas) => [...previas, ...filas]);
      setHayMas(filas.length === POR_PAGINA);
    } catch {
      toast.error('Error al cargar más operaciones');
    }
  }, [pedir, operaciones.length]);

  const recargar = useCallback(() => setRecarga((r) => r + 1), []);

  /** Anula (no borra): la operación queda registrada como anulada. */
  const anular = useCallback(async (id) => {
    try {
      await axiosClient.patch(`/api/operaciones/${id}/anular`);
      toast.success('Operación anulada');
      recargar();
      return true;
    } catch {
      toast.error('No se pudo anular la operación');
      return false;
    }
  }, [recargar]);

  return { operaciones, loading, hayMas, cargarMas, recargar, anular };
}

export default useListaOperaciones;
