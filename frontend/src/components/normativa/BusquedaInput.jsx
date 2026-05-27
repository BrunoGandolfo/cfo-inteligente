import { useEffect, useMemo, useRef, useState } from 'react'
import clsx from 'clsx'
import { Loader2, Search, Sparkles, X } from 'lucide-react'

function BusquedaInput({
  loading,
  onClear,
  onQueryChange,
  onSelectSuggestion,
  onSubmit,
  query,
  suggestions,
}) {
  const [open, setOpen] = useState(false)
  const [activeIndex, setActiveIndex] = useState(-1)
  const containerRef = useRef(null)

  const normalizedSuggestions = useMemo(() => suggestions ?? [], [suggestions])

  useEffect(() => {
    const handleOutsideClick = (event) => {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        setOpen(false)
        setActiveIndex(-1)
      }
    }

    window.addEventListener('mousedown', handleOutsideClick)
    return () => {
      window.removeEventListener('mousedown', handleOutsideClick)
    }
  }, [])

  useEffect(() => {
    if (!normalizedSuggestions.length) {
      setActiveIndex(-1)
    }
  }, [normalizedSuggestions])

  const handleKeyDown = (event) => {
    if (!open || !normalizedSuggestions.length) {
      if (event.key === 'Enter') {
        onSubmit(event)
      }
      return
    }

    if (event.key === 'ArrowDown') {
      event.preventDefault()
      setActiveIndex((current) =>
        current < normalizedSuggestions.length - 1 ? current + 1 : 0
      )
      return
    }

    if (event.key === 'ArrowUp') {
      event.preventDefault()
      setActiveIndex((current) =>
        current > 0 ? current - 1 : normalizedSuggestions.length - 1
      )
      return
    }

    if (event.key === 'Enter' && activeIndex >= 0) {
      event.preventDefault()
      onSelectSuggestion(normalizedSuggestions[activeIndex])
      setOpen(false)
      return
    }

    if (event.key === 'Escape') {
      setOpen(false)
      setActiveIndex(-1)
    }
  }

  return (
    <div ref={containerRef} className="relative">
      <form onSubmit={onSubmit} className="relative">
        <Search className="pointer-events-none absolute left-4 top-1/2 h-5 w-5 -translate-y-1/2 text-text-secondary" />
        <input
          type="search"
          value={query}
          onChange={(event) => {
            onQueryChange(event.target.value)
            setOpen(true)
          }}
          onFocus={() => setOpen(true)}
          onKeyDown={handleKeyDown}
          placeholder="Buscá por concepto, alias o número. Ej.: rentas fuente uruguaya, LUC, Ley Antilavado"
          className="h-16 w-full rounded-2xl border border-border bg-surface pl-12 pr-28 text-base text-text-primary outline-none transition focus:bg-surface-alt"
        />

        <div className="absolute right-3 top-1/2 flex -translate-y-1/2 items-center gap-2">
          {query ? (
            <button
              type="button"
              onClick={onClear}
              className="inline-flex h-10 w-10 items-center justify-center rounded-xl border border-border bg-surface-alt text-text-secondary transition hover:bg-surface"
              aria-label="Limpiar búsqueda"
            >
              <X className="h-4 w-4" />
            </button>
          ) : null}

          <button
            type="submit"
            className="inline-flex items-center gap-2 rounded-xl border border-border bg-surface-alt px-4 py-2 text-sm font-medium text-text-primary transition hover:bg-surface"
          >
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            Buscar
          </button>
        </div>
      </form>

      {open && normalizedSuggestions.length ? (
        <div className="absolute inset-x-0 top-[calc(100%+0.75rem)] z-30 overflow-hidden rounded-2xl border border-border bg-surface">
            <div className="flex items-center justify-between border-b border-border px-4 py-3 text-xs uppercase tracking-[0.24em] text-text-secondary">
              <span>Accesos directos y alias</span>
              <span>{normalizedSuggestions.length}</span>
            </div>

            <div className="max-h-80 overflow-y-auto p-2">
              {normalizedSuggestions.map((suggestion, index) => (
                <button
                  key={suggestion.alias ?? suggestion.id ?? `${suggestion.norma_id}-${index}`}
                  type="button"
                  onMouseDown={(event) => event.preventDefault()}
                  onClick={() => {
                    onSelectSuggestion(suggestion)
                    setOpen(false)
                  }}
                  className={clsx(
                    'flex w-full items-start gap-3 rounded-xl border border-transparent px-3 py-3 text-left transition',
                    activeIndex === index ? 'border-border bg-surface-alt' : 'hover:bg-surface-alt'
                  )}
                >
                  <div className="mt-0.5 rounded-xl border border-border bg-surface-alt p-2">
                    <Sparkles className="h-4 w-4 text-text-secondary" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="truncate text-sm font-semibold text-text-primary">
                      {suggestion.label}
                    </div>
                    <div className="mt-1 text-sm text-text-secondary">
                      {suggestion.subtitle}
                    </div>
                  </div>
                </button>
              ))}
            </div>
        </div>
      ) : null}
    </div>
  )
}

export default BusquedaInput
