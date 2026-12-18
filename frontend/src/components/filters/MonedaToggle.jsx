import { useFilters } from '../../hooks/useFilters';

export default function MonedaToggle() {
  const { monedaVista, setMonedaVista, apply } = useFilters();

  const setUYU = () => { setMonedaVista('UYU'); apply(); };
  const setUSD = () => { setMonedaVista('USD'); apply(); };

  return (
    <div className="flex items-center rounded-md border-2 border-accent bg-surface-alt p-0.5 transition-all shadow-sm hover:shadow-md">
      <button
        onClick={setUYU}
        className={`px-3 py-2 text-xs md:text-sm rounded-md transition-all duration-200 ${
          monedaVista==='UYU'
            ? 'bg-surface text-text-primary dark:text-white shadow-md'
            : 'text-text-secondary hover:bg-white/50 dark:hover:bg-surface-alt'
        }`}
        aria-pressed={monedaVista==='UYU'}
      >
        $ UYU
      </button>
      <button
        onClick={setUSD}
        className={`ml-1 px-3 py-2 text-xs md:text-sm rounded-md transition-all duration-200 ${
          monedaVista==='USD'
            ? 'bg-surface text-text-primary dark:text-white shadow-md'
            : 'text-text-secondary hover:bg-white/50 dark:hover:bg-surface-alt'
        }`}
        aria-pressed={monedaVista==='USD'}
      >
        US$ USD
      </button>
    </div>
  );
}


