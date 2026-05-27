/**
 * Hook para módulo Jurisprudencia (sentencias BJN del Poder Judicial)
 *
 * Endpoints:
 *  GET    /api/jurisprudencia/buscar?q=...
 *  GET    /api/jurisprudencia/?materia=&sede=&fecha_desde=&fecha_hasta=
 *  GET    /api/jurisprudencia/{id}
 *  GET    /api/jurisprudencia/bjn/{bjn_id}
 *  DELETE /api/jurisprudencia/{id}  (solo socios)
 */

import { useCallback, useState } from 'react';
import toast from 'react-hot-toast';
import axiosClient from '../services/api/axiosClient';

export function useJurisprudencia() {
  const [sentencias, setSentencias] = useState([]);
  const [sentenciaActual, setSentenciaActual] = useState(null);
  const [total, setTotal] = useState(0);
  const [ultimaQuery, setUltimaQuery] = useState('');
  const [modoLista, setModoLista] = useState('listado'); // 'listado' | 'busqueda'
  const [loading, setLoading] = useState(false);
  const [loadingDetalle, setLoadingDetalle] = useState(false);
  const [error, setError] = useState(null);

  const _extraerError = (err, fallback) => {
    const detail = err?.response?.data?.detail;
    if (Array.isArray(detail)) return detail.map(e => e.msg || String(e)).join(', ');
    if (typeof detail === 'string') return detail;
    return err?.message || fallback;
  };

  /**
   * Búsqueda full-text + ILIKE.
   * @param {string} query
   * @param {number} limit
   * @param {number} offset
   */
  const buscar = useCallback(async (query, limit = 20, offset = 0) => {
    try {
      setLoading(true);
      setError(null);
      const { data } = await axiosClient.get('/api/jurisprudencia/buscar', {
        params: { q: query, limit, offset },
      });
      setSentencias(data.sentencias || []);
      setTotal(data.total || 0);
      setUltimaQuery(data.query || query);
      setModoLista('busqueda');
      return data;
    } catch (err) {
      const msg = _extraerError(err, 'Error al buscar sentencias');
      setError(msg);
      toast.error(msg);
      console.error('buscar sentencias:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Listar sentencias con filtros opcionales.
   * @param {Object} filtros
   * @param {string} filtros.materia
   * @param {string} filtros.sede
   * @param {string} filtros.fecha_desde - YYYY-MM-DD
   * @param {string} filtros.fecha_hasta - YYYY-MM-DD
   * @param {number} filtros.limit
   * @param {number} filtros.offset
   */
  const listar = useCallback(async (filtros = {}) => {
    try {
      setLoading(true);
      setError(null);
      const params = { limit: 20, offset: 0 };
      ['materia', 'sede', 'fecha_desde', 'fecha_hasta', 'limit', 'offset'].forEach(k => {
        if (filtros[k] !== undefined && filtros[k] !== '' && filtros[k] !== null) {
          params[k] = filtros[k];
        }
      });
      const { data } = await axiosClient.get('/api/jurisprudencia/', { params });
      setSentencias(data.sentencias || []);
      setTotal(data.total || 0);
      setUltimaQuery('');
      setModoLista('listado');
      return data;
    } catch (err) {
      const msg = _extraerError(err, 'Error al listar sentencias');
      setError(msg);
      toast.error(msg);
      console.error('listar sentencias:', err);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Obtiene una sentencia completa por ID.
   */
  const obtenerDetalle = useCallback(async (id) => {
    try {
      setLoadingDetalle(true);
      setError(null);
      const { data } = await axiosClient.get(`/api/jurisprudencia/${id}`);
      setSentenciaActual(data);
      return data;
    } catch (err) {
      const msg = _extraerError(err, 'Error al obtener sentencia');
      setError(msg);
      toast.error(msg);
      console.error('obtener sentencia:', err);
      return null;
    } finally {
      setLoadingDetalle(false);
    }
  }, []);

  /**
   * Obtiene una sentencia por su bjn_id.
   */
  const obtenerPorBjnId = useCallback(async (bjnId) => {
    try {
      setLoadingDetalle(true);
      setError(null);
      const { data } = await axiosClient.get(`/api/jurisprudencia/bjn/${bjnId}`);
      setSentenciaActual(data);
      return data;
    } catch (err) {
      const msg = _extraerError(err, 'Error al obtener sentencia por BJN');
      setError(msg);
      toast.error(msg);
      console.error('obtener por bjn_id:', err);
      return null;
    } finally {
      setLoadingDetalle(false);
    }
  }, []);

  /**
   * Soft delete (solo socios). Pide confirmación.
   * @returns {boolean} true si fue eliminada
   */
  const eliminar = useCallback(async (id) => {
    const ok = window.confirm(
      '¿Eliminar esta sentencia del repositorio local? Esta acción no se puede deshacer.'
    );
    if (!ok) return false;

    try {
      setLoading(true);
      setError(null);
      const { data } = await axiosClient.delete(`/api/jurisprudencia/${id}`);
      toast.success(data?.mensaje || 'Sentencia eliminada');
      if (sentenciaActual?.id === id) setSentenciaActual(null);
      setSentencias(prev => prev.filter(s => s.id !== id));
      setTotal(prev => Math.max(0, prev - 1));
      return true;
    } catch (err) {
      const msg = _extraerError(err, 'Error al eliminar sentencia');
      setError(msg);
      toast.error(msg);
      console.error('eliminar sentencia:', err);
      return false;
    } finally {
      setLoading(false);
    }
  }, [sentenciaActual]);

  const limpiarActual = useCallback(() => {
    setSentenciaActual(null);
  }, []);

  return {
    // Estado
    sentencias,
    sentenciaActual,
    total,
    ultimaQuery,
    modoLista,
    loading,
    loadingDetalle,
    error,
    // Acciones
    buscar,
    listar,
    obtenerDetalle,
    obtenerPorBjnId,
    eliminar,
    limpiarActual,
    // Setters
    setSentenciaActual,
  };
}

export default useJurisprudencia;
