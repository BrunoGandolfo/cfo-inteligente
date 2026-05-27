import { useState } from 'react';
import { Search, X } from 'lucide-react';
import Button from '../ui/Button';

function BuscadorSentencias({ valorInicial = '', onBuscar, onLimpiar, loading }) {
  const [valor, setValor] = useState(valorInicial);

  const submit = (e) => {
    e.preventDefault();
    const limpio = valor.trim();
    if (!limpio) return;
    onBuscar(limpio);
  };

  const limpiar = () => {
    setValor('');
    if (onLimpiar) onLimpiar();
  };

  return (
    <form onSubmit={submit} className="flex gap-2 items-stretch w-full">
      <div className="relative flex-1">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
        <input
          type="text"
          value={valor}
          onChange={(e) => setValor(e.target.value)}
          placeholder="Buscar por palabras clave, número, sede o materia..."
          disabled={loading}
          className="w-full pl-10 pr-10 py-3 text-base border border-border rounded-lg bg-surface text-text-primary focus:ring-2 focus:ring-accent focus:border-transparent disabled:opacity-50"
        />
        {valor ? (
          <button
            type="button"
            onClick={limpiar}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-text-muted hover:text-text-secondary"
            aria-label="Limpiar"
          >
            <X className="w-4 h-4" />
          </button>
        ) : null}
      </div>
      <Button
        type="submit"
        variant="primary"
        disabled={loading || !valor.trim()}
        className="flex items-center gap-2 px-5"
      >
        <Search className="w-4 h-4" />
        Buscar
      </Button>
    </form>
  );
}

export default BuscadorSentencias;
