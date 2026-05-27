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
   * Comparador robusto: ordena por fecha DESC (más reciente primero), NULLS LAST.
   * Tolera fechas como string ISO ("YYYY-MM-DD" o "YYYY-MM-DDTHH:mm:ss..."),
   * Date objects, o timestamps numéricos. Cualquier valor no parseable cae al
   * final como si fuera null.
   */
  const _tsFecha = (v) => {
    if (v === null || v === undefined || v === '') return NaN;
    if (v instanceof Date) return v.getTime();
    const t = Date.parse(v);  // parsea ISO strings y la mayoría de formatos
    return Number.isNaN(t) ? NaN : t;
  };

  const _ordenarPorFechaDesc = (lista) =>
    [...(lista || [])].sort((a, b) => {
      const ta = _tsFecha(a?.fecha);
      const tb = _tsFecha(b?.fecha);
      const aNaN = Number.isNaN(ta);
      const bNaN = Number.isNaN(tb);
      if (aNaN && bNaN) return 0;
      if (aNaN) return 1;   // nulls al final
      if (bNaN) return -1;
      return tb - ta;       // DESC: más nuevo primero
    });

  /**
   * Búsqueda full-text + ILIKE.
   *
   * NOTA SOBRE PRECISIÓN:
   * El backend usa plainto_tsquery('spanish', q) que internamente une los
   * términos con AND. Es decir, "responsabilidad extracontractual" YA exige
   * que ambos lexemas aparezcan en la sentencia (no es OR). Si igual aparecen
   * resultados de "responsabilidad contractual", la causa es:
   *   (a) el stemmer español comparte raíz "contractual" para ambas palabras
   *       en algunos contextos, o
   *   (b) el fallback ILIKE del backend en numero/sede/abstract trae matches
   *       parciales que no respetan la frase exacta.
   * Para frase literal hay que cambiar backend a phraseto_tsquery o agregar
   * un filtro client-side post-recepción. Dejo el query tal cual: enviar
   * espacios entre términos da el mejor comportamiento posible con AND.
   *
   * @param {string} query
   * @param {number} limit
   * @param {number} offset
   */
  const buscar = useCallback(async (query, limit = 20, offset = 0) => {
    try {
      setLoading(true);
      setError(null);
      const q = (query || '').trim().replace(/\s+/g, ' ');
      const { data } = await axiosClient.get('/api/jurisprudencia/buscar', {
        params: { q, limit, offset },
      });
      setSentencias(data.sentencias || []);
      setTotal(data.total || 0);
      setUltimaQuery(data.query || q);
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
      // El backend ya ordena por fecha DESC NULLS LAST. Reordenamos en cliente
      // como defensa en profundidad: si alguien cambia el orden del backend o
      // si la fecha llegara como Date/timestamp en vez de ISO string, el
      // listado sigue mostrando lo más reciente arriba.
      setSentencias(_ordenarPorFechaDesc(data.sentencias));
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
