/**
 * Página URCDP — Resoluciones de Protección de Datos
 *
 * Corpus: 1.132 resoluciones de la Unidad Reguladora y de Control de Datos
 * Personales (2009-2025), clasificadas por IA con Qwen3:32b.
 *
 * Backend: /api/urcdp/*
 */

import { useEffect, useMemo, useState } from 'react';
import { Shield, ChevronLeft, ChevronRight, RefreshCw } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import FiltrosURCDP from '../components/urcdp/FiltrosURCDP';
import ResolucionRow from '../components/urcdp/ResolucionRow';
import ResolucionDetalleModal from '../components/urcdp/ResolucionDetalleModal';
import { useURCDP } from '../hooks/useURCDP';
import { USUARIOS_ACCESO_JURISPRUDENCIA } from '../utils/accessControl';

const LIMIT = 20;
const FILTROS_VACIOS = { q: '', tema: '', resultado: '' };

function URCDP() {
  const esSocio = localStorage.getItem('esSocio') === 'true';
  const userEmail = (localStorage.getItem('userEmail') || '').toLowerCase();
  const tieneAcceso =
    esSocio || USUARIOS_ACCESO_JURISPRUDENCIA.includes(userEmail);

  const {
    facets,
    resoluciones,
    total,
    detalle,
    loadingFacets,
    loadingListado,
    loadingDetalle,
    eliminandoId,
    cargarFacets,
    buscar,
    obtenerDetalle,
    limpiarDetalle,
    eliminar,
  } = useURCDP();

  const [filtros, setFiltros] = useState(FILTROS_VACIOS);
  const [offset, setOffset] = useState(0);
  const [modalOpen, setModalOpen] = useState(false);

  useEffect(() => {
    if (!tieneAcceso) return;
    cargarFacets();
    buscar({ limit: LIMIT, offset: 0 });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleChangeFiltro = (parcial) => {
    setFiltros(prev => ({ ...prev, ...parcial }));
  };

  const aplicarFiltros = () => {
    setOffset(0);
    buscar({ ...filtros, limit: LIMIT, offset: 0 });
  };

  const limpiarFiltros = () => {
    setFiltros(FILTROS_VACIOS);
    setOffset(0);
    buscar({ limit: LIMIT, offset: 0 });
  };

  const irPagina = (nuevoOffset) => {
    setOffset(nuevoOffset);
    buscar({ ...filtros, limit: LIMIT, offset: nuevoOffset });
  };

  const handleVer = async (id) => {
    setModalOpen(true);
    await obtenerDetalle(id);
  };

  const handleCerrarModal = () => {
    setModalOpen(false);
    // Pequeño delay para que la animación de cierre no muestre el modal vacío
    setTimeout(() => limpiarDetalle(), 250);
  };

  const handleEliminar = async (resolucion) => {
    const ident =
      resolucion.numero && resolucion.anio
        ? `${resolucion.numero}/${resolucion.anio}`
        : resolucion.id;
    const confirmado = window.confirm(
      `¿Eliminar la resolución ${ident}?\n\nEsta acción es reversible (soft delete) pero la oculta del listado.`
    );
    if (!confirmado) return;
    const ok = await eliminar(resolucion.id);
    if (ok && resoluciones.length === 1 && offset > 0) {
      irPagina(Math.max(0, offset - LIMIT));
    }
  };

  const paginaActual = Math.floor(offset / LIMIT) + 1;
  const totalPaginas = Math.max(1, Math.ceil(total / LIMIT));

  const headerSubtitulo = useMemo(() => {
    if (esSocio) {
      return 'Corpus de 1.132 resoluciones (2009-2025) clasificadas por IA. Como socio, podés eliminar resoluciones del corpus.';
    }
    return 'Corpus de 1.132 resoluciones URCDP (2009-2025). Buscá por texto libre o filtrá por tema y resultado.';
  }, [esSocio]);

  if (!tieneAcceso) {
    return (
      <div className="max-w-2xl mx-auto mt-12">
        <div className="bg-surface rounded-lg shadow p-8 border border-border text-center">
          <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-red-100 dark:bg-red-900/30 mb-4">
            <Shield className="w-6 h-6 text-red-600 dark:text-red-400" />
          </div>
          <h1 className="text-xl font-semibold text-text-primary mb-2">
            Acceso restringido
          </h1>
          <p className="text-sm text-text-secondary">
            No tenés acceso al módulo de Protección de Datos. Si creés que es un error,
            contactá a un administrador.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between gap-4 flex-wrap">
        <div className="flex items-start gap-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-accent-soft text-accent shrink-0">
            <Shield className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-text-primary">
              Resoluciones URCDP
            </h1>
            <p className="text-sm text-text-secondary mt-1">{headerSubtitulo}</p>
          </div>
        </div>
        <Button
          variant="ghost"
          onClick={() => {
            cargarFacets();
            buscar({ ...filtros, limit: LIMIT, offset });
          }}
          disabled={loadingListado || loadingFacets}
          className="flex items-center gap-2"
        >
          <RefreshCw
            className={`w-4 h-4 ${loadingListado || loadingFacets ? 'animate-spin' : ''}`}
          />
          Refrescar
        </Button>
      </div>

      {/* Filtros */}
      <Card className="p-4 md:p-5">
        <FiltrosURCDP
          q={filtros.q}
          tema={filtros.tema}
          resultado={filtros.resultado}
          temas={facets.temas}
          resultados={facets.resultados}
          onChange={handleChangeFiltro}
          onAplicar={aplicarFiltros}
          onLimpiar={limpiarFiltros}
          loading={loadingListado}
        />
      </Card>

      {/* Tabla */}
      <Card className="overflow-hidden">
        <div className="px-6 py-4 border-b border-border flex items-center justify-between gap-4 flex-wrap">
          <h2 className="text-lg font-semibold text-text-primary">
            Resoluciones
            {total > 0 ? (
              <span className="ml-2 text-xs font-normal text-text-muted">
                ({total} {total === 1 ? 'resultado' : 'resultados'})
              </span>
            ) : null}
          </h2>
        </div>

        {loadingListado && resoluciones.length === 0 ? (
          <div className="p-8 text-center text-sm text-text-secondary">
            Cargando resoluciones…
          </div>
        ) : resoluciones.length === 0 ? (
          <div className="p-12 text-center">
            <p className="text-sm text-text-secondary">
              No se encontraron resoluciones con los filtros aplicados.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead className="bg-surface-alt/50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-text-secondary">
                    Resolución
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-text-secondary">
                    Fecha
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-text-secondary">
                    Tema
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-text-secondary">
                    Resultado
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-text-secondary">
                    Detalle
                  </th>
                  <th className="px-4 py-3 text-right text-xs font-semibold uppercase tracking-wider text-text-secondary">
                    Acciones
                  </th>
                </tr>
              </thead>
              <tbody>
                {resoluciones.map(resolucion => (
                  <ResolucionRow
                    key={resolucion.id}
                    resolucion={resolucion}
                    esSocio={esSocio}
                    onVer={handleVer}
                    onEliminar={handleEliminar}
                    eliminando={eliminandoId === resolucion.id}
                  />
                ))}
              </tbody>
            </table>
          </div>
        )}

        {total > LIMIT && (
          <div className="px-6 py-3 border-t border-border flex items-center justify-between text-xs text-text-secondary">
            <span>
              Página {paginaActual} de {totalPaginas}
            </span>
            <div className="flex gap-2">
              <Button
                variant="ghost"
                onClick={() => irPagina(Math.max(0, offset - LIMIT))}
                disabled={offset === 0 || loadingListado}
                className="flex items-center gap-1 !py-1.5 !px-3"
              >
                <ChevronLeft className="w-3.5 h-3.5" />
                Anterior
              </Button>
              <Button
                variant="ghost"
                onClick={() => irPagina(offset + LIMIT)}
                disabled={paginaActual >= totalPaginas || loadingListado}
                className="flex items-center gap-1 !py-1.5 !px-3"
              >
                Siguiente
                <ChevronRight className="w-3.5 h-3.5" />
              </Button>
            </div>
          </div>
        )}
      </Card>

      {/* Modal detalle */}
      <ResolucionDetalleModal
        open={modalOpen}
        onClose={handleCerrarModal}
        resolucion={detalle}
        loading={loadingDetalle}
      />
    </div>
  );
}

export default URCDP;
