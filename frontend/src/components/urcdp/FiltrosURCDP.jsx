import PropTypes from 'prop-types';
import { Search, X } from 'lucide-react';
import Button from '../ui/Button';

const SELECT_CLASS =
  'w-full px-3 py-2 text-sm border border-border rounded-lg bg-surface text-text-primary focus:ring-2 focus:ring-accent focus:border-transparent';
const LABEL_CLASS = 'block text-xs font-medium uppercase tracking-wider text-text-secondary mb-1';

function FiltrosURCDP({
  q,
  tema,
  resultado,
  temas,
  resultados,
  onChange,
  onAplicar,
  onLimpiar,
  loading,
}) {
  const handleSubmit = (event) => {
    event.preventDefault();
    onAplicar?.();
  };

  return (
    <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-12 gap-3 items-end">
      <div className="md:col-span-5">
        <label htmlFor="urcdp-q" className={LABEL_CLASS}>Búsqueda libre</label>
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
          <input
            id="urcdp-q"
            type="text"
            value={q}
            onChange={(e) => onChange?.({ q: e.target.value })}
            placeholder="Texto, número de resolución, tema…"
            className={`${SELECT_CLASS} pl-9`}
          />
        </div>
      </div>

      <div className="md:col-span-3">
        <label htmlFor="urcdp-tema" className={LABEL_CLASS}>Tema</label>
        <select
          id="urcdp-tema"
          value={tema}
          onChange={(e) => onChange?.({ tema: e.target.value })}
          className={SELECT_CLASS}
        >
          <option value="">Todos los temas</option>
          {temas.map(item => (
            <option key={item.nombre} value={item.nombre}>
              {item.nombre} ({item.count})
            </option>
          ))}
        </select>
      </div>

      <div className="md:col-span-3">
        <label htmlFor="urcdp-resultado" className={LABEL_CLASS}>Resultado</label>
        <select
          id="urcdp-resultado"
          value={resultado}
          onChange={(e) => onChange?.({ resultado: e.target.value })}
          className={SELECT_CLASS}
        >
          <option value="">Todos los resultados</option>
          {resultados.map(item => (
            <option key={item.nombre} value={item.nombre}>
              {item.nombre} ({item.count})
            </option>
          ))}
        </select>
      </div>

      <div className="md:col-span-1 flex gap-1">
        <Button type="submit" disabled={loading} className="flex-1">
          {loading ? '…' : 'Buscar'}
        </Button>
        <Button
          type="button"
          variant="ghost"
          onClick={onLimpiar}
          disabled={loading}
          aria-label="Limpiar filtros"
        >
          <X className="w-4 h-4" />
        </Button>
      </div>
    </form>
  );
}

FiltrosURCDP.propTypes = {
  q: PropTypes.string,
  tema: PropTypes.string,
  resultado: PropTypes.string,
  temas: PropTypes.array,
  resultados: PropTypes.array,
  onChange: PropTypes.func,
  onAplicar: PropTypes.func,
  onLimpiar: PropTypes.func,
  loading: PropTypes.bool,
};

export default FiltrosURCDP;
