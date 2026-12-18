import { useCallback, useEffect, useRef, useState } from 'react';
import { formatISO } from 'date-fns';
import toast from 'react-hot-toast';
import axiosClient from '../services/api/axiosClient';
import { useFilters } from './useFilters';
import { crearCandado } from '../utils/candado';

const POR_PAGINA = 25;

/**
 * Lista de operaciones de la página Operaciones: respeta período y localidad
 * del filtro global (solo si conPeriodo; los colaboradores no pueden cambiarlo),
 * más tipo y texto de búsqueda. Pagina de a 25 ("Cargar más").
 * El filtrado lo hace el backend (GET /api/operaciones), no el navegador.
 */
export function useListaOperaciones({ tipo, buscar, conPeriodo = true }) {
  const { from, to, localidad, version, apply } = useFilters();
  const [operaciones, setOperaciones] = useState([]);
  const [loading, setLoading] = useState(true);
  const [hayMas, setHayMas] = useState(false);
  const [cargandoMas, setCargandoMas] = useState(false);
  const pedido = useRef(0);
  const candado = useRef(crearCandado()).current;
  // true mientras se pide la primera página de los filtros actuales: en ese
  // lapso la lista en pantalla es de los filtros anteriores y su largo no
  // sirve como offset.
  const cargandoPrimera = useRef(true);

  const pedir = useCallback(async (offset) => {
    const { data } = await axiosClient.get('/api/operaciones', {
      params: {
        limit: POR_PAGINA,
        offset,
        // Sin período (colaboradores): no tienen controles de fecha ni
        // localidad, así que ven todas, de la más reciente a la más vieja.
        fecha_desde: conPeriodo ? formatISO(from, { representation: 'date' }) : undefined,
        fecha_hasta: conPeriodo ? formatISO(to, { representation: 'date' }) : undefined,
        localidad: conPeriodo && localidad !== 'Todas' ? localidad : undefined,
        tipo: tipo === 'todas' ? undefined : tipo,
        buscar: buscar?.trim() || undefined,
      },
    });
    return data || [];
  }, [from, to, localidad, tipo, buscar, conPeriodo]);

  // Primera página: cada vez que cambia un filtro (con una pequeña espera al tipear).
  useEffect(() => {
    const id = ++pedido.current;
    cargandoPrimera.current = true;
    setLoading(true);
    setHayMas(false);
    const t = setTimeout(() => {
      pedir(0)
        .then((filas) => { if (id === pedido.current) { setOperaciones(filas); setHayMas(filas.length === POR_PAGINA); } })
        .catch(() => { if (id === pedido.current) { setOperaciones([]); setHayMas(false); toast.error('Error al cargar operaciones'); } })
        .finally(() => { if (id === pedido.current) { cargandoPrimera.current = false; setLoading(false); } });
    }, buscar ? 300 : 0);
    return () => clearTimeout(t);
  }, [pedir, version, buscar]);

  // Una sola "página siguiente" a la vez: dos clics rápidos pedirían el mismo
  // offset, duplicarían filas y la página siguiente se saltaría otras.
  const cargarMas = useCallback(() => candado.correr(async () => {
    if (cargandoPrimera.current) return;
    const id = pedido.current;
    setCargandoMas(true);
    try {
      const filas = await pedir(operaciones.length);
      if (id !== pedido.current) return;
      setOperaciones((previas) => [...previas, ...filas]);
      setHayMas(filas.length === POR_PAGINA);
    } catch {
      toast.error('Error al cargar más operaciones');
    } finally {
      setCargandoMas(false);
    }
  }), [candado, pedir, operaciones.length]);

  // Tras crear, editar o anular se refresca todo lo que depende del filtro
  // global (esta lista y el resumen del período), no solo la lista.
  const recargar = useCallback(() => apply(), [apply]);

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

  return { operaciones, loading, hayMas, cargandoMas, cargarMas, recargar, anular };
}

export default useListaOperaciones;
