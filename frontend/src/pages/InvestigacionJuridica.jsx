import { useEffect, useRef, useState } from 'react';
import { Scale, Search, Eraser, Loader2 } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import { useRAG } from '../hooks/useRAG';
import { ResultadoRAG, HealthIndicator } from '../components/rag';

const MODELOS = [
  { value: 'qwen3.6:27b', label: 'Qwen 3.6 27B (recomendado)' },
  {
    value: 'casperhansen/llama-3.3-70b-instruct-awq',
    label: 'Llama 3.3 70B (máxima calidad)',
  },
];

const TIPOS = [
  { value: 'informe', label: 'Informe completo' },
  { value: 'repregunta', label: 'Respuesta breve' },
];

const PLACEHOLDER =
  '¿Escribí tu consulta jurídica... Ejemplo: ¿Qué sanciones ha aplicado la URCDP a empresas de cobranza por tratamiento ilegítimo de datos?';

function InvestigacionJuridica() {
  const {
    respuesta,
    documentos,
    loading,
    error,
    tiempos,
    modeloUsado,
    health,
    consultar,
    limpiar,
    verificarHealth,
  } = useRAG();

  const [consulta, setConsulta] = useState('');
  const [tipo, setTipo] = useState('informe');
  const [modelo, setModelo] = useState(MODELOS[0].value);
  const [segundos, setSegundos] = useState(0);

  const resultadoRef = useRef(null);

  useEffect(() => {
    if (typeof verificarHealth === 'function') {
      verificarHealth();
    }
  }, [verificarHealth]);

  useEffect(() => {
    if (!loading) {
      setSegundos(0);
      return undefined;
    }
    const inicio = Date.now();
    const id = setInterval(() => {
      setSegundos(Math.floor((Date.now() - inicio) / 1000));
    }, 1000);
    return () => clearInterval(id);
  }, [loading]);

  useEffect(() => {
    if (!loading && (respuesta || error) && resultadoRef.current) {
      resultadoRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }, [loading, respuesta, error]);

  const consultaValida = consulta.trim().length >= 3;
  const puedeConsultar = consultaValida && !loading;
  const tieneResultado = Boolean(respuesta || error);

  const handleConsultar = () => {
    if (!puedeConsultar) return;
    consultar({ consulta: consulta.trim(), tipo, modelo });
  };

  const handleLimpiar = () => {
    setConsulta('');
    if (typeof limpiar === 'function') limpiar();
  };

  const handleKeyDown = (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
      event.preventDefault();
      handleConsultar();
    }
  };

  return (
    <div className="p-4 lg:p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
        <div className="flex items-center gap-3">
          <Scale className="w-8 h-8 text-accent" />
          <div>
            <h1 className="text-2xl font-bold text-text-primary">
              Investigación Jurídica
            </h1>
            <p className="text-sm text-text-secondary mt-1">
              Motor de búsqueda inteligente sobre corpus de protección de datos (URCDP)
            </p>
          </div>
        </div>
        <div className="sm:self-start">
          <HealthIndicator health={health} onRefresh={verificarHealth} />
        </div>
      </div>

      {/* Sección de consulta */}
      <Card className="p-4 lg:p-6 space-y-4">
        <div>
          <label
            htmlFor="rag-consulta"
            className="block text-sm font-medium text-text-secondary mb-2"
          >
            Consulta jurídica
          </label>
          <textarea
            id="rag-consulta"
            value={consulta}
            onChange={(e) => setConsulta(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={PLACEHOLDER}
            rows={4}
            disabled={loading}
            className="w-full min-h-[8rem] px-4 py-3 border border-border rounded-md bg-surface text-text-primary placeholder:text-text-muted focus:ring-2 focus:ring-accent focus:border-transparent resize-y disabled:opacity-60 disabled:cursor-not-allowed"
          />
          <p className="mt-1 text-xs text-text-muted">
            Atajo: <kbd className="px-1 py-0.5 rounded border border-border bg-surface-alt text-[10px]">Ctrl</kbd>{' '}
            +{' '}
            <kbd className="px-1 py-0.5 rounded border border-border bg-surface-alt text-[10px]">Enter</kbd>{' '}
            para consultar.
          </p>
        </div>

        <div className="flex flex-col gap-3 lg:flex-row lg:items-end lg:justify-between">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 lg:flex-1">
            <div>
              <label
                htmlFor="rag-tipo"
                className="block text-xs font-medium text-text-secondary mb-1"
              >
                Tipo de respuesta
              </label>
              <select
                id="rag-tipo"
                value={tipo}
                onChange={(e) => setTipo(e.target.value)}
                disabled={loading}
                className="w-full px-3 py-2 border border-border rounded-md bg-surface text-text-primary focus:ring-2 focus:ring-accent focus:border-transparent disabled:opacity-60 disabled:cursor-not-allowed"
              >
                {TIPOS.map((t) => (
                  <option key={t.value} value={t.value}>
                    {t.label}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label
                htmlFor="rag-modelo"
                className="block text-xs font-medium text-text-secondary mb-1"
              >
                Modelo
              </label>
              <select
                id="rag-modelo"
                value={modelo}
                onChange={(e) => setModelo(e.target.value)}
                disabled={loading}
                className="w-full px-3 py-2 border border-border rounded-md bg-surface text-text-primary focus:ring-2 focus:ring-accent focus:border-transparent disabled:opacity-60 disabled:cursor-not-allowed"
              >
                {MODELOS.map((m) => (
                  <option key={m.value} value={m.value}>
                    {m.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="flex flex-col-reverse sm:flex-row gap-2 sm:items-center sm:justify-end">
            {tieneResultado && !loading ? (
              <Button
                variant="ghost"
                onClick={handleLimpiar}
                className="flex items-center justify-center gap-2"
              >
                <Eraser className="w-4 h-4" />
                Limpiar
              </Button>
            ) : null}
            <Button
              variant="primary"
              onClick={handleConsultar}
              disabled={!puedeConsultar}
              className="flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Generando... {segundos}s
                </>
              ) : (
                <>
                  <Search className="w-4 h-4" />
                  Consultar
                </>
              )}
            </Button>
          </div>
        </div>
      </Card>

      {/* Sección de resultados */}
      <div ref={resultadoRef}>
        {loading || tieneResultado ? (
          <ResultadoRAG
            respuesta={respuesta}
            documentos={documentos}
            tiempos={tiempos}
            loading={loading}
            error={error}
            modeloUsado={modeloUsado}
          />
        ) : null}
      </div>
    </div>
  );
}

export default InvestigacionJuridica;
