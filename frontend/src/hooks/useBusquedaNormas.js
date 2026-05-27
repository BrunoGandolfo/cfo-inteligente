import { useCallback, useEffect, useMemo, useRef, useState, useTransition } from 'react'
import {
  buscarNormas,
  obtenerNorma,
  obtenerSugerenciasNormas,
  resolverAlias,
} from '../services/api/normativa'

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

  // Bootstrap: solo sugerencias iniciales. No precargamos una norma destacada
  // porque el ID era del mock antiguo y el backend devuelve 422 con cualquier
  // string que no sea UUID. El usuario verá una norma cuando busque o clickee.
  useEffect(() => {
    let active = true

    obtenerSugerenciasNormas('')
      .then((res) => {
        if (active) setSugerencias(res)
      })
      .catch(() => {
        if (active) setSugerencias([])
      })

    return () => {
      active = false
    }
  }, [])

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

        const targetNormaId =
          aliasNorma?.norma_id ?? aliasNorma?.id ?? response.resultados[0]?.norma_id
        const targetArticuloId = response.resultados[0]?.id ?? null

        if (targetNormaId) {
          setLoadingNorma(true)
          try {
            const norma = await cargarNorma(targetNormaId)
            if (requestIdRef.current !== requestId) {
              return
            }
            setNormaSeleccionada(norma)
            setArticuloSeleccionadoId(targetArticuloId ?? norma?.articulos?.[0]?.id ?? null)
          } catch {
            // Norma referenciada por el alias no existe en BD: dejamos
            // los resultados visibles sin abrir detalle.
            if (requestIdRef.current === requestId) {
              setNormaSeleccionada(null)
              setArticuloSeleccionadoId(null)
            }
          }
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
    setNormaSeleccionada(null)
    setArticuloSeleccionadoId(null)
    try {
      const fresh = await obtenerSugerenciasNormas('')
      setSugerencias(fresh)
    } catch {
      setSugerencias([])
    }
  }, [])

  const stats = useMemo(
    () => ({
      totalResultados: total,
      articulosEnDetalle: normaSeleccionada?.articulos?.length ?? 0,
      relaciones:
        (normaSeleccionada?.relaciones_entrantes?.length ?? 0) +
        (normaSeleccionada?.relaciones_salientes?.length ?? 0),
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
