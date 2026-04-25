import { MOCK_ALIASES, MOCK_ARTICULOS, MOCK_NORMAS } from '../../data/mockNormativa'

const NETWORK_DELAY_MS = 280

const stopWords = new Set([
  'a',
  'al',
  'con',
  'de',
  'del',
  'el',
  'en',
  'la',
  'las',
  'los',
  'para',
  'por',
  'un',
  'una',
  'y',
])

const normalize = (value = '') =>
  value
    .toString()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim()

const deepClone = (value) => JSON.parse(JSON.stringify(value))

const delay = (ms = NETWORK_DELAY_MS) =>
  new Promise((resolve) => {
    window.setTimeout(resolve, ms)
  })

const buildSearchTerms = (query) =>
  normalize(query)
    .split(/\s+/)
    .filter((term) => term && !stopWords.has(term))

const getCorpusForArticle = (articulo) =>
  normalize(
    [
      articulo.numero_articulo,
      articulo.titulo,
      articulo.texto,
      articulo.notas,
      articulo.referencias,
      articulo.indexacion,
      articulo.ley.nombre,
      articulo.ley.tipo_norma,
      `${articulo.ley.numero}`,
      `${articulo.ley.numero}/${articulo.ley.anio}`,
    ].join(' ')
  )

const findAliasNorma = (query) => {
  const normalizedQuery = normalize(query)
  if (!normalizedQuery) {
    return null
  }

  return (
    MOCK_NORMAS.find((norma) =>
      norma.aliases.some((alias) => normalize(alias) === normalizedQuery)
    ) ?? null
  )
}

const extractSnippet = (text, query) => {
  if (!text) {
    return ''
  }

  const normalizedText = normalize(text)
  const terms = buildSearchTerms(query)
  const firstTerm = terms.find((term) => normalizedText.includes(term))
  const startIndex = firstTerm ? normalizedText.indexOf(firstTerm) : 0
  const sliceStart = Math.max(startIndex - 72, 0)
  const sliceEnd = Math.min(sliceStart + 220, text.length)
  const prefix = sliceStart > 0 ? '…' : ''
  const suffix = sliceEnd < text.length ? '…' : ''

  return `${prefix}${text.slice(sliceStart, sliceEnd).trim()}${suffix}`
}

const computeScore = (articulo, query, aliasNorma) => {
  const normalizedQuery = normalize(query)
  const terms = buildSearchTerms(query)
  const corpus = getCorpusForArticle(articulo)
  const title = normalize(articulo.titulo)
  const text = normalize(articulo.texto)
  const lawName = normalize(articulo.ley.nombre)
  const aliases = normalize(
    (MOCK_NORMAS.find((norma) => norma.id === articulo.norma_id)?.aliases ?? []).join(' ')
  )

  let score = 0

  if (aliasNorma && aliasNorma.id === articulo.norma_id) {
    score += 28
  }

  if (lawName.includes(normalizedQuery) || aliases.includes(normalizedQuery)) {
    score += 18
  }

  terms.forEach((term) => {
    if (title.includes(term)) {
      score += 14
    }
    if (lawName.includes(term)) {
      score += 10
    }
    if (aliases.includes(term)) {
      score += 12
    }
    if (text.includes(term)) {
      score += 6
    }
    if (corpus.includes(term)) {
      score += 2
    }
  })

  if (normalizedQuery && text.includes(normalizedQuery)) {
    score += 16
  }

  if (normalizedQuery && title.includes(normalizedQuery)) {
    score += 22
  }

  return score
}

const buildRanking = (score, articulo) =>
  Number((score / 10 + ((Number(articulo.numero_articulo) || 1) % 7) / 100).toFixed(2))

const buildResult = (articulo, query, ranking) => ({
  ...deepClone(articulo),
  ranking,
  snippet: extractSnippet(articulo.texto, query),
})

export async function buscarNormas(query) {
  await delay()

  const normalizedQuery = normalize(query)
  if (!normalizedQuery) {
    return { resultados: [], total: 0 }
  }

  const aliasNorma = findAliasNorma(query)
  const resultados = MOCK_ARTICULOS.map((articulo) => {
    const score = computeScore(articulo, query, aliasNorma)
    if (score <= 0) {
      return null
    }

    return buildResult(articulo, query, buildRanking(score, articulo))
  })
    .filter(Boolean)
    .sort((left, right) => right.ranking - left.ranking)

  return {
    resultados,
    total: resultados.length,
  }
}

export async function obtenerNorma(id) {
  await delay(180)

  const norma = MOCK_NORMAS.find((item) => item.id === id)
  if (!norma) {
    throw new Error('Norma no encontrada')
  }

  return deepClone(norma)
}

export async function resolverAlias(alias) {
  await delay(140)

  const match = findAliasNorma(alias)
  return match ? deepClone(match) : null
}

export async function obtenerSugerenciasNormas(query) {
  await delay(120)

  const normalizedQuery = normalize(query)
  const baseSuggestions = MOCK_ALIASES

  if (!normalizedQuery) {
    return deepClone(baseSuggestions.slice(0, 6))
  }

  const suggestions = baseSuggestions.filter((suggestion) => {
    const normalizedLabel = normalize(suggestion.label)
    const normalizedSubtitle = normalize(suggestion.subtitle)

    return (
      normalizedLabel.includes(normalizedQuery) ||
      normalizedSubtitle.includes(normalizedQuery)
    )
  })

  return deepClone(suggestions.slice(0, 8))
}

/*
 * Reemplazo futuro por backend real:
 *
 * import axiosClient from './axiosClient'
 *
 * export const buscarNormas = async (query) => {
 *   const { data } = await axiosClient.get('/api/normativa/buscar', { params: { q: query } })
 *   return data
 * }
 */

