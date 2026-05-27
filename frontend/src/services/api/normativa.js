/**
 * Cliente de la API de Normativa.
 *
 * Endpoints:
 *   GET /api/normativa/buscar?q=&limit=&offset=
 *   GET /api/normativa/sugerencias?q=&limit=
 *   GET /api/normativa/resolver-alias?q=
 *   GET /api/normativa/normas/{norma_id}
 */
import axiosClient from './axiosClient'

const LIMIT_BUSQUEDA_DEFAULT = 20
const LIMIT_SUGERENCIAS_DEFAULT = 8

export async function buscarNormas(query, { limit = LIMIT_BUSQUEDA_DEFAULT, offset = 0 } = {}) {
  const q = (query ?? '').trim()
  if (!q) {
    return { resultados: [], total: 0 }
  }
  const { data } = await axiosClient.get('/api/normativa/buscar', {
    params: { q, limit, offset },
  })
  return {
    resultados: data?.resultados ?? [],
    total: data?.total ?? 0,
  }
}

export async function obtenerNorma(normaId) {
  if (!normaId) {
    throw new Error('normaId es requerido')
  }
  const { data } = await axiosClient.get(`/api/normativa/normas/${normaId}`)
  return data
}

/**
 * El backend devuelve { norma, norma_id }. Devolvemos la norma desempaquetada
 * para mantener la firma original del mock (norma | null).
 */
export async function resolverAlias(alias) {
  const q = (alias ?? '').trim()
  if (!q) {
    return null
  }
  try {
    const { data } = await axiosClient.get('/api/normativa/resolver-alias', {
      params: { q },
    })
    return data?.norma ?? null
  } catch (err) {
    if (err.response?.status === 404) {
      return null
    }
    throw err
  }
}

export async function obtenerSugerenciasNormas(query, { limit = LIMIT_SUGERENCIAS_DEFAULT } = {}) {
  const q = (query ?? '').trim()
  const { data } = await axiosClient.get('/api/normativa/sugerencias', {
    params: { q, limit },
  })
  return Array.isArray(data) ? data : []
}
