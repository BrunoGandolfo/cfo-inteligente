/**
 * Hook para módulo URCDP — Resoluciones de Protección de Datos
 *
 * Backend: /api/urcdp/*  (5 endpoints)
 * Corpus: 1.132 resoluciones (2009-2025) clasificadas por IA con Qwen3:32b.
 */

import { useCallback, useState } from 'react';
import toast from 'react-hot-toast';
import axiosClient from '../services/api/axiosClient';

const _extraerMensajeError = (err, fallback) => {
  if (err.response?.data?.detail) {
    if (Array.isArray(err.response.data.detail)) {
      return err.response.data.detail.map(e => e.msg || String(e)).join(', ');
    }
    return typeof err.response.data.detail === 'string'
      ? err.response.data.detail
      : String(err.response.data.detail);
  }
  return err.message || fallback;
};

export function useURCDP() {
  const [facets, setFacets] = useState({
    temas: [],
    resultados: [],
    organismos_denunciados: [],
  });
  const [resoluciones, setResoluciones] = useState([]);
  const [total, setTotal] = useState(0);
  const [detalle, setDetalle] = useState(null);

  const [loadingFacets, setLoadingFacets] = useState(false);
  const [loadingListado, setLoadingListado] = useState(false);
  const [loadingDetalle, setLoadingDetalle] = useState(false);
  const [eliminandoId, setEliminandoId] = useState(null);
  const [error, setError] = useState(null);

  const cargarFacets = useCallback(async () => {
    try {
      setLoadingFacets(true);
      setError(null);
      const { data } = await axiosClient.get('/api/urcdp/facets');
      setFacets({
        temas: Array.isArray(data?.temas) ? data.temas : [],
        resultados: Array.isArray(data?.resultados) ? data.resultados : [],
        organismos_denunciados: Array.isArray(data?.organismos_denunciados)
          ? data.organismos_denunciados
          : [],
      });
      return data;
    } catch (err) {
      const msg = _extraerMensajeError(err, 'No se pudieron cargar los filtros');
      setError(msg);
      toast.error(msg);
      return null;
    } finally {
      setLoadingFacets(false);
    }
  }, []);

  const buscar = useCallback(async ({
    q = '',
    tema = '',
    resultado = '',
    limit = 20,
    offset = 0,
  } = {}) => {
    try {
      setLoadingListado(true);
      setError(null);
      const params = { limit, offset };
      if (tema) params.tema = tema;
      if (resultado) params.resultado = resultado;

      // El endpoint /buscar acepta filtros con o sin q; /  no acepta q.
      // Usamos /buscar siempre que haya q o filtros, y / para listado raw.
      let url = '/api/urcdp/';
      if (q?.trim()) {
        params.q = q.trim();
        url = '/api/urcdp/buscar';
      } else if (tema || resultado) {
        url = '/api/urcdp/buscar';
      }

      const { data } = await axiosClient.get(url, { params });
      setResoluciones(Array.isArray(data?.resoluciones) ? data.resoluciones : []);
      setTotal(typeof data?.total === 'number' ? data.total : 0);
      return data;
    } catch (err) {
      const msg = _extraerMensajeError(err, 'Error al buscar resoluciones');
      setError(msg);
      toast.error(msg);
      setResoluciones([]);
      setTotal(0);
      return null;
    } finally {
      setLoadingListado(false);
    }
  }, []);

  const obtenerDetalle = useCallback(async (id) => {
    try {
      setLoadingDetalle(true);
      setError(null);
      const { data } = await axiosClient.get(`/api/urcdp/${id}`);
      setDetalle(data);
      return data;
    } catch (err) {
      const msg = _extraerMensajeError(err, 'No se pudo cargar el detalle');
      setError(msg);
      toast.error(msg);
      setDetalle(null);
      return null;
    } finally {
      setLoadingDetalle(false);
    }
  }, []);

  const limpiarDetalle = useCallback(() => {
    setDetalle(null);
  }, []);

  const eliminar = useCallback(async (id) => {
    if (!id) return false;
    try {
      setEliminandoId(id);
      await axiosClient.delete(`/api/urcdp/${id}`);
      setResoluciones(prev => prev.filter(r => r.id !== id));
      setTotal(prev => Math.max(0, prev - 1));
      toast.success('Resolución eliminada');
      return true;
    } catch (err) {
      const msg = _extraerMensajeError(err, 'No se pudo eliminar la resolución');
      toast.error(msg);
      return false;
    } finally {
      setEliminandoId(null);
    }
  }, []);

  return {
    facets,
    resoluciones,
    total,
    detalle,
    loadingFacets,
    loadingListado,
    loadingDetalle,
    eliminandoId,
    error,
    cargarFacets,
    buscar,
    obtenerDetalle,
    limpiarDetalle,
    eliminar,
  };
}

export default useURCDP;
