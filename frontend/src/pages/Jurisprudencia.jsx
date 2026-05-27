/**
 * Página Jurisprudencia — Sentencias del Poder Judicial (BJN)
 *
 * Búsqueda full-text + filtros por materia/sede/fecha sobre la base local
 * de sentencias scrapeadas. Detalle con texto completo y resumen IA.
 */

import { useEffect, useMemo, useState } from 'react';
import { BookOpen, ChevronLeft, ChevronRight, Scale } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import BuscadorSentencias from '../components/jurisprudencia/BuscadorSentencias';
import FiltrosSentencias from '../components/jurisprudencia/FiltrosSentencias';
import SentenciaRow from '../components/jurisprudencia/SentenciaRow';
import SentenciaDetalleModal from '../components/jurisprudencia/SentenciaDetalleModal';
import { useJurisprudencia } from '../hooks/useJurisprudencia';
import { USUARIOS_ACCESO_JURISPRUDENCIA, tieneAcceso } from '../utils/accessControl';

const LIMIT = 20;
const FILTROS_VACIOS = { materia: '', sede: '', fecha_desde: '', fecha_hasta: '' };

function Jurisprudencia() {
  const esSocio = localStorage.getItem('esSocio') === 'true';
  const userEmail = (localStorage.getItem('userEmail') || '').toLowerCase();
  const accesoOk = esSocio || tieneAcceso(userEmail, USUARIOS_ACCESO_JURISPRUDENCIA);

  const {
    sentencias,
    sentenciaActual,
    total,
    ultimaQuery,
    modoLista,
    loading,
    loadingDetalle,
    buscar,
    listar,
    obtenerDetalle,
    eliminar,
    setSentenciaActual,
  } = useJurisprudencia();

  const [filtros, setFiltros] = useState(FILTROS_VACIOS);
  const [offset, setOffset] = useState(0);
  const [showDetalle, setShowDetalle] = useState(false);

  // Carga inicial: listado sin filtros
  useEffect(() => {
    if (!accesoOk) return;
    listar({ limit: LIMIT, offset: 0 });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const recargar = (nuevoOffset = offset) => {
    if (modoLista === 'busqueda' && ultimaQuery) {
      buscar(ultimaQuery, LIMIT, nuevoOffset);
    } else {
      listar({ ...filtros, limit: LIMIT, offset: nuevoOffset });
    }
  };

  const handleBuscar = async (q) => {
    setOffset(0);
    await buscar(q, LIMIT, 0);
  };

  const handleLimpiarBusqueda = async () => {
    setOffset(0);
    setFiltros(FILTROS_VACIOS);
    await listar({ limit: LIMIT, offset: 0 });
  };

  const aplicarFiltros = async () => {
    setOffset(0);
    await listar({ ...filtros, limit: LIMIT, offset: 0 });
  };

  const limpiarFiltros = async () => {
    setFiltros(FILTROS_VACIOS);
    setOffset(0);
    await listar({ limit: LIMIT, offset: 0 });
  };

  const irPagina = (nuevoOffset) => {
    setOffset(nuevoOffset);
    recargar(nuevoOffset);
  };

  const handleVer = async (id) => {
    setShowDetalle(true);
    await obtenerDetalle(id);
  };

  const cerrarDetalle = () => {
    setShowDetalle(false);
    setSentenciaActual(null);
  };

  const handleEliminar = async (id) => {
    const ok = await eliminar(id);
    if (ok) {
      cerrarDetalle();
      // Si la página queda vacía y no es la primera, retroceder
      if (sentencias.length === 1 && offset > 0) {
        irPagina(Math.max(0, offset - LIMIT));
      } else {
        recargar(offset);
      }
    }
  };

  const paginaActual = Math.floor(offset / LIMIT) + 1;
  const totalPaginas = Math.max(1, Math.ceil(total / LIMIT));
  const enBusqueda = modoLista === 'busqueda';

  const headerSubtitulo = useMemo(() => {
    return 'Búsqueda en el repositorio local de sentencias del Poder Judicial (BJN).';
  }, []);

  if (!accesoOk) {
    return (
      <div className="max-w-2xl mx-auto mt-12">
        <div className="bg-surface rounded-lg shadow p-8 border border-border text-center">
          <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-red-100 dark:bg-red-900/30 mb-4">
            <Scale className="w-6 h-6 text-red-600 dark:text-red-400" />
          </div>
          <h1 className="text-xl font-semibold text-text-primary mb-2">
            Acceso restringido
          </h1>
          <p className="text-sm text-text-secondary">
            No tenés acceso al módulo de Jurisprudencia. Si creés que es un error, contactá a un administrador.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start gap-4">
        <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-accent-soft text-accent shrink-0">
          <Scale className="w-6 h-6" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-text-primary">Jurisprudencia</h1>
          <p className="text-sm text-text-secondary mt-1">{headerSubtitulo}</p>
        </div>
      </div>

      {/* Buscador prominente */}
      <Card className="p-5">
        <BuscadorSentencias
          valorInicial={ultimaQuery}
          onBuscar={handleBuscar}
          onLimpiar={handleLimpiarBusqueda}
          loading={loading}
        />
        {enBusqueda && ultimaQuery ? (
          <div className="mt-3 text-xs text-text-secondary flex items-center gap-2">
            <span>Resultados para:</span>
            <span className="font-medium text-text-primary">«{ultimaQuery}»</span>
            <button
              type="button"
              onClick={handleLimpiarBusqueda}
              className="text-accent hover:underline"
            >
              · Ver todas
            </button>
          </div>
        ) : null}
      </Card>

      {/* Filtros (solo aplican en modo listado) */}
      {!enBusqueda ? (
        <Card>
          <div className="px-5 py-4 border-b border-border">
            <h2 className="text-sm font-semibold text-text-primary">Filtros</h2>
          </div>
          <div className="px-5 py-4">
            <FiltrosSentencias
              filtros={filtros}
              onChange={setFiltros}
              onAplicar={aplicarFiltros}
              onLimpiar={limpiarFiltros}
              loading={loading}
            />
          </div>
        </Card>
      ) : null}

      {/* Tabla de resultados */}
      <Card className="overflow-hidden">
        <div className="px-6 py-4 border-b border-border flex items-center justify-between gap-4 flex-wrap">
          <div className="flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-accent" />
            <h2 className="text-lg font-semibold text-text-primary">
              {enBusqueda ? 'Resultados de búsqueda' : 'Listado de sentencias'}
            </h2>
            {total > 0 ? (
              <span className="text-xs text-text-muted">({total} total)</span>
            ) : null}
          </div>
        </div>

        {loading && sentencias.length === 0 ? (
          <div className="p-6">
            <div className="animate-pulse space-y-3">
              <div className="h-4 bg-surface-alt rounded w-1/3" />
              <div className="h-10 bg-bg rounded" />
              <div className="h-10 bg-bg rounded" />
              <div className="h-10 bg-bg rounded" />
            </div>
          </div>
        ) : sentencias.length === 0 ? (
          <div className="p-12 text-center">
            <BookOpen className="w-16 h-16 text-text-muted mx-auto mb-4" />
            <h3 className="text-lg font-medium text-text-primary mb-2">
              {enBusqueda ? 'Sin resultados' : 'No hay sentencias cargadas'}
            </h3>
            <p className="text-text-secondary text-sm">
              {enBusqueda
                ? 'Probá con otras palabras clave o limpiá los filtros.'
                : 'Cuando el scraper traiga sentencias, van a aparecer acá.'}
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm">
              <thead className="bg-surface-alt">
                <tr>
                  <th className="px-4 py-2.5 text-left text-xs font-medium text-text-secondary uppercase">Número</th>
                  <th className="px-4 py-2.5 text-left text-xs font-medium text-text-secondary uppercase">Sede</th>
                  <th className="px-4 py-2.5 text-left text-xs font-medium text-text-secondary uppercase">Fecha</th>
                  <th className="px-4 py-2.5 text-left text-xs font-medium text-text-secondary uppercase">Materias</th>
                  <th className="px-4 py-2.5 text-center text-xs font-medium text-text-secondary uppercase">Resumen</th>
                  <th className="px-4 py-2.5 text-center text-xs font-medium text-text-secondary uppercase">Acciones</th>
                </tr>
              </thead>
              <tbody className="bg-surface divide-y divide-border">
                {sentencias.map(s => (
                  <SentenciaRow key={s.id} sentencia={s} onVer={handleVer} />
                ))}
              </tbody>
            </table>
          </div>
        )}

        {total > LIMIT ? (
          <div className="px-6 py-3 border-t border-border flex items-center justify-between text-xs text-text-secondary">
            <span>Página {paginaActual} de {totalPaginas}</span>
            <div className="flex gap-2">
              <Button
                variant="ghost"
                onClick={() => irPagina(Math.max(0, offset - LIMIT))}
                disabled={offset === 0 || loading}
                className="flex items-center gap-1 !px-3 !py-1.5"
              >
                <ChevronLeft className="w-4 h-4" />
                Anterior
              </Button>
              <Button
                variant="ghost"
                onClick={() => irPagina(offset + LIMIT)}
                disabled={offset + LIMIT >= total || loading}
                className="flex items-center gap-1 !px-3 !py-1.5"
              >
                Siguiente
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
        ) : null}
      </Card>

      {/* Modal de detalle */}
      <SentenciaDetalleModal
        sentencia={sentenciaActual}
        open={showDetalle}
        loading={loadingDetalle && !sentenciaActual}
        esSocio={esSocio}
        onClose={cerrarDetalle}
        onEliminar={handleEliminar}
      />
    </div>
  );
}

export default Jurisprudencia;
