import { useFilters } from '../../hooks/useFilters';

export default function MonedaToggle() {
  const { monedaVista, setMonedaVista, apply } = useFilters();

  const setUYU = () => { setMonedaVista('UYU'); apply(); };
  const setUSD = () => { setMonedaVista('USD'); apply(); };

  return (
    <div className="flex shrink-0 items-center rounded-md border-2 border-accent/50 bg-surface-alt p-0.5 transition-all shadow-sm hover:shadow-md">
      <button
        onClick={setUYU}
        className={`whitespace-nowrap px-3 py-2 text-xs md:text-sm rounded-md transition-all duration-200 ${
          monedaVista==='UYU'
            ? 'bg-surface text-text-primary font-semibold shadow-md'
            : 'text-text-secondary hover:bg-surface/60'
        }`}
        aria-pressed={monedaVista==='UYU'}
      >
        $ UYU
      </button>
      <button
        onClick={setUSD}
        className={`ml-1 whitespace-nowrap px-3 py-2 text-xs md:text-sm rounded-md transition-all duration-200 ${
          monedaVista==='USD'
            ? 'bg-surface text-text-primary font-semibold shadow-md'
            : 'text-text-secondary hover:bg-surface/60'
        }`}
        aria-pressed={monedaVista==='USD'}
      >
        US$ USD
      </button>
    </div>
  );
}


