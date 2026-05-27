import { useCallback, useEffect, useMemo, useRef, useState, useTransition } from 'react'
import {
  buscarNormas,
  obtenerNorma,
  obtenerSugerenciasNormas,
  resolverAlias,
} from '../services/api/normativa'

const NORMA_DESTACADA_ID = 'norma-19574'

export function useBusquedaNormas() {
  const [query, setQuery] = useState('')
  const [resultados, setResultados] = useState([])
  const [total, setTotal] = useState(0)
  const [normaSeleccionada, setNormaSeleccionada] = useState(null)
  const [articuloSeleccionadoId, setArticuloSeleccionadoId] = useState(null)
  const [sugerencias, setSugerencias] = useState([])
  const [loading, setLoading] = useState(false)
  const [loadingNorma, setLoadingNorma] = useState(false)
  const [error, setError] = useState(null)
  const [hasSearched, setHasSearched] = useState(false)
  const [isPending, startTransition] = useTransition()

  const normCacheRef = useRef(new Map())
  const requestIdRef = useRef(0)

  const cargarNorma = useCallback(async (normaId) => {
    if (normCacheRef.current.has(normaId)) {
      return normCacheRef.current.get(normaId)
    }

    const norma = await obtenerNorma(normaId)
    normCacheRef.current.set(normaId, norma)
    return norma
  }, [])

  useEffect(() => {
    let active = true

    const bootstrap = async () => {
      setLoadingNorma(true)

      // Sugerencias iniciales y norma destacada se cargan independientemente:
      // si la destacada no existe en el backend (404), no debe romper la página.
      const [normaResult, sugerenciasResult] = await Promise.allSettled([
        cargarNorma(NORMA_DESTACADA_ID),
        obtenerSugerenciasNormas(''),
      ])

      if (!active) {
        return
      }

      if (normaResult.status === 'fulfilled' && normaResult.value) {
        setNormaSeleccionada(normaResult.value)
        setArticuloSeleccionadoId(normaResult.value.articulos?.[0]?.id ?? null)
      }

      if (sugerenciasResult.status === 'fulfilled') {
        setSugerencias(sugerenciasResult.value)
      }

      setLoadingNorma(false)
    }

    bootstrap()

    return () => {
      active = false
    }
  }, [cargarNorma])

  useEffect(() => {
    let active = true
    const timeoutId = window.setTimeout(async () => {
      try {
        const nextSuggestions = await obtenerSugerenciasNormas(query)
        if (active) {
          setSugerencias(nextSuggestions)
        }
      } catch {
        if (active) {
          setSugerencias([])
        }
      }
    }, 120)

    return () => {
      active = false
      window.clearTimeout(timeoutId)
    }
  }, [query])

  const ejecutarBusqueda = useCallback(
    async (rawQuery) => {
      const nextQuery = rawQuery.trim()

      if (!nextQuery) {
        setResultados([])
        setTotal(0)
        setError(null)
        setHasSearched(false)
        return
      }

      const requestId = requestIdRef.current + 1
      requestIdRef.current = requestId

      setLoading(true)
      setError(null)
      setHasSearched(true)

      try {
        const aliasNorma = await resolverAlias(nextQuery)
        const response = await buscarNormas(nextQuery)

        if (requestIdRef.current !== requestId) {
          return
        }

        startTransition(() => {
          setResultados(response.resultados)
          setTotal(response.total)
        })

        const targetNormaId = aliasNorma?.id ?? response.resultados[0]?.norma_id
        const targetArticuloId = response.resultados[0]?.id ?? aliasNorma?.articulos?.[0]?.id

        if (targetNormaId) {
          setLoadingNorma(true)
          const norma = await cargarNorma(targetNormaId)
          if (requestIdRef.current !== requestId) {
            return
          }
          setNormaSeleccionada(norma)
          setArticuloSeleccionadoId(targetArticuloId ?? norma.articulos[0]?.id ?? null)
        }
      } catch (nextError) {
        if (requestIdRef.current === requestId) {
          setError(nextError.message || 'No se pudo ejecutar la búsqueda')
        }
      } finally {
        if (requestIdRef.current === requestId) {
          setLoading(false)
          setLoadingNorma(false)
        }
      }
    },
    [cargarNorma]
  )

  const handleSubmit = useCallback(
    async (event) => {
      event?.preventDefault?.()
      await ejecutarBusqueda(query)
    },
    [ejecutarBusqueda, query]
  )

  const seleccionarResultado = useCallback(
    async (resultado) => {
      try {
        setLoadingNorma(true)
        const norma = await cargarNorma(resultado.norma_id)
        setNormaSeleccionada(norma)
        setArticuloSeleccionadoId(resultado.id)
      } catch (nextError) {
        setError(nextError.message || 'No se pudo abrir la norma seleccionada')
      } finally {
        setLoadingNorma(false)
      }
    },
    [cargarNorma]
  )

  const seleccionarSugerencia = useCallback(
    async (suggestion) => {
      setQuery(suggestion.label)
      await ejecutarBusqueda(suggestion.label)
    },
    [ejecutarBusqueda]
  )

  const seleccionarArticulo = useCallback((articuloId) => {
    setArticuloSeleccionadoId(articuloId)
  }, [])

  const resetBusqueda = useCallback(async () => {
    setQuery('')
    setResultados([])
    setTotal(0)
    setError(null)
    setHasSearched(false)
    const [normaResult, sugerenciasResult] = await Promise.allSettled([
      cargarNorma(NORMA_DESTACADA_ID),
      obtenerSugerenciasNormas(''),
    ])
    if (normaResult.status === 'fulfilled' && normaResult.value) {
      setNormaSeleccionada(normaResult.value)
      setArticuloSeleccionadoId(normaResult.value.articulos?.[0]?.id ?? null)
    } else {
      setNormaSeleccionada(null)
      setArticuloSeleccionadoId(null)
    }
    if (sugerenciasResult.status === 'fulfilled') {
      setSugerencias(sugerenciasResult.value)
    }
  }, [cargarNorma])

  const stats = useMemo(
    () => ({
      totalResultados: total,
      articulosEnDetalle: normaSeleccionada?.articulos.length ?? 0,
      relaciones:
        (normaSeleccionada?.relaciones_entrantes.length ?? 0) +
        (normaSeleccionada?.relaciones_salientes.length ?? 0),
    }),
    [normaSeleccionada, total]
  )

  return {
    query,
    setQuery,
    resultados,
    total,
    normaSeleccionada,
    articuloSeleccionadoId,
    sugerencias,
    loading: loading || isPending,
    loadingNorma,
    error,
    hasSearched,
    stats,
    handleSubmit,
    seleccionarResultado,
    seleccionarSugerencia,
    seleccionarArticulo,
    resetBusqueda,
  }
}

export default useBusquedaNormas
