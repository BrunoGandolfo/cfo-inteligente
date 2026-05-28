/**
 * Cliente de la API del motor RAG jurídico.
 *
 * Endpoints:
 *   POST /api/rag/consultar  → flujo RAG completo (auth requerida).
 *   GET  /api/rag/health     → estado de BD/Ollama/vLLM (sin auth).
 *
 * Response shape de /consultar:
 *   {
 *     respuesta: string,
 *     documentos: Array<{
 *       id, numero, anio, tema, resultado, score_rrf, extracto
 *     }>,
 *     modelo_usado: string,
 *     tiempo_busqueda_ms: number,
 *     tiempo_generacion_ms: number,
 *     tipo: string,
 *   }
 */
import axiosClient from './axiosClient'

const TIPO_DEFAULT = 'informe'
const MODELO_DEFAULT = 'qwen3.6:27b'

/**
 * Extrae un mensaje legible del error de axios. Maneja los tres formatos
 * que devuelve el backend: detail string, detail array (Pydantic 422) y
 * fallback al mensaje genérico de axios.
 */
function _mensajeError(err, fallback) {
  const detail = err?.response?.data?.detail
  if (Array.isArray(detail)) {
    return detail.map((d) => d?.msg || String(d)).join(', ')
  }
  if (typeof detail === 'string') {
    return detail
  }
  return err?.message || fallback
}

/**
 * Ejecuta una consulta RAG contra el corpus jurídico.
 *
 * @param {object} params
 * @param {string} params.consulta - Pregunta del usuario (mínimo 3 caracteres).
 * @param {string} [params.tipo="informe"] - "informe" o "repregunta".
 * @param {string} [params.modelo="qwen3.6:27b"] - Modelo de generación.
 * @returns {Promise<object>} Respuesta completa del backend.
 * @throws {Error} Con mensaje descriptivo si la llamada falla.
 */
export async function consultarRAG({ consulta, tipo = TIPO_DEFAULT, modelo = MODELO_DEFAULT } = {}) {
  const q = (consulta ?? '').trim()
  if (!q) {
    throw new Error('La consulta no puede estar vacía')
  }

  try {
    const { data } = await axiosClient.post('/api/rag/consultar', {
      consulta: q,
      tipo,
      modelo,
    })
    return data
  } catch (err) {
    throw new Error(_mensajeError(err, 'Error al ejecutar la consulta RAG'))
  }
}

/**
 * Health check del motor RAG. No requiere autenticación, pero el axiosClient
 * inyecta el token si existe — el endpoint lo ignora.
 *
 * @returns {Promise<{bd: boolean, ollama: boolean, vllm: boolean, status: string}>}
 */
export async function healthRAG() {
  try {
    const { data } = await axiosClient.get('/api/rag/health')
    return {
      bd: Boolean(data?.bd),
      ollama: Boolean(data?.ollama),
      vllm: Boolean(data?.vllm),
      status: data?.status ?? 'offline',
    }
  } catch (err) {
    throw new Error(_mensajeError(err, 'Error al consultar el estado del RAG'))
  }
}

/**
 * Variante streaming del consultar.
 *
 * TODO: cuando el backend exponga un endpoint SSE (ej. POST /api/rag/consultar/stream),
 * esta función va a usar `EventSource` (o `fetch` con `ReadableStream` para soportar
 * Authorization header, ya que EventSource nativo no permite headers custom) para
 * recibir los chunks del LLM en tiempo real y devolver un async iterator.
 * Por ahora delega en `consultarRAG` y devuelve la respuesta completa de una vez.
 *
 * @param {object} params - Igual contrato que consultarRAG.
 * @returns {Promise<object>} Respuesta completa del backend.
 */
export async function consultarRAGStream({ consulta, tipo = TIPO_DEFAULT, modelo = MODELO_DEFAULT } = {}) {
  return consultarRAG({ consulta, tipo, modelo })
}
