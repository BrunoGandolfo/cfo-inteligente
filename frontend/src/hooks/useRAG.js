/**
 * Hook para módulo de investigación jurídica (RAG).
 *
 * Backend: POST /api/rag/consultar (~50s informe, ~15s repregunta).
 *          GET  /api/rag/health    (verifica Ollama/vLLM/BD en Atlas).
 *
 * Comportamiento clave:
 *  - Health-check automático al montar.
 *  - Durante una consulta no se borran respuesta/documentos previos para que
 *    el usuario pueda seguir leyendo la última mientras espera la nueva.
 *  - Errores se traducen a mensajes en español listos para mostrar inline.
 */

import { useCallback, useEffect, useState } from 'react';
import toast from 'react-hot-toast';

import { consultarRAG, healthRAG } from '../services/api/rag';

const ERROR_RED_GENERICO = 'No se pudo conectar al servidor. Verificá tu conexión.';

/**
 * Mapea un error de axios al mensaje en español apropiado.
 * No expone trazas técnicas al usuario final.
 */
function mapearError(err) {
  // Sin response → timeout o problema de red
  if (!err?.response) {
    if (err?.code === 'ECONNABORTED' || /timeout/i.test(err?.message || '')) {
      return ERROR_RED_GENERICO;
    }
    if (/network/i.test(err?.message || '')) {
      return ERROR_RED_GENERICO;
    }
    return ERROR_RED_GENERICO;
  }

  switch (err.response.status) {
    case 401:
      return 'Tu sesión expiró. Volvé a iniciar sesión.';
    case 422:
      return 'La consulta es demasiado corta. Escribí al menos 3 caracteres.';
    case 503:
      return 'El servidor de IA no está disponible. Verificá que Ollama esté corriendo en Atlas.';
    case 504:
      return 'El servidor de IA tardó demasiado en responder. Intentá de nuevo.';
    default:
      return 'Error inesperado. Intentá de nuevo.';
  }
}

export function useRAG() {
  const [respuesta, setRespuesta] = useState(null);
  const [documentos, setDocumentos] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [tiempos, setTiempos] = useState(null);
  const [modeloUsado, setModeloUsado] = useState(null);
  const [tipoConsulta, setTipoConsulta] = useState(null);
  const [health, setHealth] = useState(null);

  const verificarHealth = useCallback(async () => {
    try {
      const data = await healthRAG();
      setHealth({
        bd: Boolean(data?.bd),
        ollama: Boolean(data?.ollama),
        vllm: Boolean(data?.vllm),
        status: data?.status ?? 'offline',
      });
      return data;
    } catch {
      // Health falla → marcamos offline pero no rompemos la UI ni toasteamos:
      // la página puede decidir mostrar un badge sin interrumpir al usuario.
      setHealth({ bd: false, ollama: false, vllm: false, status: 'offline' });
      return null;
    }
  }, []);

  const consultar = useCallback(async (consulta, opciones = {}) => {
    const consultaLimpia = (consulta ?? '').trim();
    if (!consultaLimpia) {
      const msg = 'La consulta es demasiado corta. Escribí al menos 3 caracteres.';
      setError(msg);
      toast.error(msg);
      return null;
    }

    // No limpiamos respuesta/documentos: si hay anterior, queda visible
    // mientras se espera la nueva (UX consistente con búsquedas largas).
    setLoading(true);
    setError(null);

    try {
      const data = await consultarRAG({
        consulta: consultaLimpia,
        tipo: opciones.tipo ?? 'informe',
        modelo: opciones.modelo,
        conversation_id: opciones.conversation_id,
      });

      setRespuesta(data?.respuesta ?? '');
      setDocumentos(Array.isArray(data?.documentos) ? data.documentos : []);
      setTiempos({
        busqueda_ms: data?.tiempo_busqueda_ms ?? 0,
        generacion_ms: data?.tiempo_generacion_ms ?? 0,
      });
      setModeloUsado(data?.modelo_usado ?? null);
      setTipoConsulta(data?.tipo ?? opciones.tipo ?? 'informe');

      return data;
    } catch (err) {
      const msg = mapearError(err);
      setError(msg);
      toast.error(msg);
      // No degradamos respuesta/documentos previos: el usuario sigue viendo
      // el último informe exitoso.
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const limpiar = useCallback(() => {
    setRespuesta(null);
    setDocumentos([]);
    setError(null);
    setTiempos(null);
    setModeloUsado(null);
    setTipoConsulta(null);
    // health NO se resetea: refleja el estado del backend, no la sesión de
    // consulta del usuario.
  }, []);

  // Health-check único al montar. Si la página quiere reverificar, expone
  // verificarHealth() en el return.
  useEffect(() => {
    verificarHealth();
  }, [verificarHealth]);

  return {
    respuesta,
    documentos,
    loading,
    error,
    tiempos,
    modeloUsado,
    tipoConsulta,
    health,
    consultar,
    limpiar,
    verificarHealth,
  };
}

export default useRAG;
