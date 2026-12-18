import { useMemo, useState } from 'react';
import PropTypes from 'prop-types';
import { format } from 'date-fns';
import { es } from 'date-fns/locale';
import { Plus, Loader2 } from 'lucide-react';
import ModalIngreso from '../components/modals/ModalIngreso';
import ModalGasto from '../components/modals/ModalGasto';
import ModalRetiro from '../components/modals/ModalRetiro';
import ModalDistribucion from '../components/modals/ModalDistribucion';
import { useMetrics } from '../hooks/useMetrics';
import { useUltimasOperaciones } from '../hooks/useUltimasOperaciones';
import { useChartData } from '../hooks/useChartData';
import { useEvolucion12m } from '../hooks/useEvolucion12m';
import { useChartColors } from '../hooks/useChartColors';
import { useFilters } from '../hooks/useFilters';
import { formatMoney } from '../utils/formatters';
import { ultimosMeses, porMes, variacion, porArea, porLocalidad, totalesEntre, mismoPeriodoMesAnterior } from '../utils/agregados';
import ActiveFilters from '../components/filters/ActiveFilters';
import KpiStrip from '../components/dashboard/KpiStrip';
import EvolucionChart from '../components/dashboard/EvolucionChart';
import AreasPanel from '../components/dashboard/AreasPanel';
import UltimasOperaciones from '../components/dashboard/UltimasOperaciones';
import ColaboradorView from './ColaboradorView';

/** Botón de acción del encabezado: el primero es el principal (relleno). */
function Accion({ children, onClick, loading, principal = false }) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={loading}
      className={principal
        ? 'inline-flex items-center gap-2 min-h-[40px] px-3.5 rounded-lg bg-accent text-white font-semibold text-sm hover:bg-accent-hover disabled:opacity-60 transition-colors'
        : 'inline-flex items-center gap-2 min-h-[40px] px-3.5 rounded-lg border border-border-strong bg-surface text-text-primary font-medium text-sm hover:bg-surface-alt disabled:opacity-60 transition-colors'}
    >
      {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : principal ? <Plus className="w-4 h-4" strokeWidth={2.5} /> : null}
      {children}
    </button>
  );
}

Accion.propTypes = { children: PropTypes.node, onClick: PropTypes.func, loading: PropTypes.bool, principal: PropTypes.bool };

function Dashboard({ onNavigate }) {
  // Verificar si el usuario es socio (solo socios ven el dashboard completo)
  const esSocio = localStorage.getItem('esSocio')?.toLowerCase() === 'true';

  // Todos los hooks DEBEN estar antes de cualquier return condicional
  const [showIngreso, setShowIngreso] = useState(false);
  const [showGasto, setShowGasto] = useState(false);
  const [showRetiro, setShowRetiro] = useState(false);
  const [showDistrib, setShowDistrib] = useState(false);
  const [loadingIngreso, setLoadingIngreso] = useState(false);
  const [loadingGasto, setLoadingGasto] = useState(false);
  const [loadingRetiro, setLoadingRetiro] = useState(false);
  const [loadingDistrib, setLoadingDistrib] = useState(false);

  // Colaboradores ven ColaboradorView: no se piden datos del estudio entero.
  const { loading, metricas, refreshKey } = useMetrics({ activo: esSocio });
  const [recargas, setRecargas] = useState(0);
  const { operaciones: ultimas } = useUltimasOperaciones(`${refreshKey}-${recargas}`, 8, { activo: esSocio });
  const { operaciones: chartData } = useChartData({ activo: esSocio });
  const { operaciones: ops12m, loading: loading12m } = useEvolucion12m({ activo: esSocio });
  const { from, to, localidad } = useFilters();
  const colores = useChartColors();

  const moneda = metricas?.ingresos?.moneda || 'UYU';

  const serie = useMemo(() => porMes(ops12m, ultimosMeses(to, 12), moneda), [ops12m, to, moneda]);
  const areas = useMemo(() => porArea(chartData, moneda), [chartData, moneda]);
  const localidades = useMemo(() => porLocalidad(chartData, moneda), [chartData, moneda]);

  // Comparación justa: el MISMO tramo de días del mes anterior (15–18 dic vs. 15–18 nov),
  // con el rango exacto del filtro. Si el filtro abarca más de un mes, no se compara.
  const unSoloMes = format(from, 'yyyy-MM') === format(to, 'yyyy-MM');
  const previo = mismoPeriodoMesAnterior(from, to);
  const totActual = useMemo(() => totalesEntre(ops12m, from, to, moneda), [ops12m, from, to, moneda]);
  const totPrevio = useMemo(() => (previo ? totalesEntre(ops12m, previo.desde, previo.hasta, moneda) : null), [ops12m, previo?.desde?.getTime(), previo?.hasta?.getTime(), moneda]); // eslint-disable-line react-hooks/exhaustive-deps
  const rent = (t) => (t && t.ingresos > 0 ? ((t.ingresos - t.gastos) / t.ingresos) * 100 : null);
  const hayComparacion = Boolean(previo && totPrevio && !loading12m);
  const varIngresos = hayComparacion ? variacion(totActual.ingresos, totPrevio.ingresos) : null;
  const varGastos = hayComparacion ? variacion(totActual.gastos, totPrevio.gastos) : null;
  const varRentabilidad = hayComparacion && rent(totActual) !== null && rent(totPrevio) !== null ? rent(totActual) - rent(totPrevio) : null;
  const comparacion = previo
    ? `vs. ${format(previo.desde, 'd', { locale: es })}–${format(previo.hasta, 'd MMM', { locale: es })}`
    : null;

  // Si no es socio, mostrar vista simplificada de colaborador
  if (!esSocio) {
    return <ColaboradorView />;
  }

  if (loading) {
    return <div className="min-h-[60vh] flex items-center justify-center text-text-secondary">Cargando…</div>;
  }

  const ingresosVal = metricas?.ingresos?.valor || 0;
  const gastosVal = metricas?.gastos?.valor || 0;
  const margenOperativo = typeof metricas?.rentabilidad === 'number'
    ? metricas.rentabilidad.toLocaleString('es-UY', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
    : '0,0';
  const areaLider = metricas?.area_lider || null;
  const areaLiderPct = areas.find((a) => a.nombre === areaLider)?.porcentaje || 0;

  const periodo = unSoloMes
    ? format(from, "MMMM yyyy", { locale: es })
    : `${format(from, 'd MMM', { locale: es })} – ${format(to, 'd MMM yyyy', { locale: es })}`;
  const lugar = localidad === 'Todas' ? 'Montevideo y Mercedes' : localidad;
  const monedaTexto = moneda === 'USD' ? 'en dólares' : 'en pesos uruguayos';

  return (
    <>
      <div className="flex flex-col gap-5">
        <div className="flex flex-wrap items-end gap-4">
          <div className="flex-1 min-w-[260px]">
            <h1 className="text-2xl font-semibold tracking-tight text-text-primary">Resumen financiero</h1>
            <p className="mt-1 text-sm text-text-secondary"><span className="capitalize">{periodo}</span> · {lugar} · {monedaTexto}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Accion principal onClick={() => setShowIngreso(true)} loading={loadingIngreso}>Ingreso</Accion>
            <Accion onClick={() => setShowGasto(true)} loading={loadingGasto}>Gasto</Accion>
            <Accion onClick={() => setShowRetiro(true)} loading={loadingRetiro}>Retiro</Accion>
            <Accion onClick={() => setShowDistrib(true)} loading={loadingDistrib}>Distribución</Accion>
          </div>
        </div>

        <ActiveFilters />

        <KpiStrip
          ingresos={formatMoney(ingresosVal, moneda)}
          gastos={formatMoney(gastosVal, moneda)}
          rentabilidad={margenOperativo}
          areaLider={areaLider}
          areaPorcentaje={areaLiderPct}
          varIngresos={varIngresos}
          varGastos={varGastos}
          varRentabilidad={varRentabilidad}
          comparacion={comparacion}
          serieIngresos={serie.slice(-8).map((m) => m.ingresos)}
          serieGastos={serie.slice(-8).map((m) => m.gastos)}
          colores={colores}
        />

        <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
          <div className="xl:col-span-2 min-w-0">
            <EvolucionChart serie={serie} moneda={moneda} colores={colores} loading={loading12m} />
          </div>
          <AreasPanel areas={areas} localidades={localidades} moneda={moneda} colores={colores} />
        </div>

        <UltimasOperaciones operaciones={ultimas} moneda={moneda} onVerTodas={onNavigate ? () => onNavigate('operaciones') : undefined} />
      </div>

      {showIngreso ? (
        <ModalIngreso 
          isOpen={showIngreso} 
          onClose={() => setShowIngreso(false)} 
          onSuccess={() => { 
            setShowIngreso(false); 
            setLoadingIngreso(false); 
            setRecargas((r) => r + 1);
          }}
          setLoading={setLoadingIngreso}
        />
      ) : null}
      {showGasto ? (
        <ModalGasto 
          isOpen={showGasto} 
          onClose={() => setShowGasto(false)} 
          onSuccess={() => { 
            setShowGasto(false); 
            setLoadingGasto(false); 
            setRecargas((r) => r + 1);
          }}
          setLoading={setLoadingGasto}
        />
      ) : null}
      {showRetiro ? (
        <ModalRetiro 
          isOpen={showRetiro} 
          onClose={() => setShowRetiro(false)} 
          onSuccess={() => { 
            setShowRetiro(false); 
            setLoadingRetiro(false); 
            setRecargas((r) => r + 1);
          }}
          setLoading={setLoadingRetiro}
        />
      ) : null}
      {showDistrib ? (
        <ModalDistribucion 
          isOpen={showDistrib} 
          onClose={() => setShowDistrib(false)} 
          onSuccess={() => { 
            setShowDistrib(false); 
            setLoadingDistrib(false); 
            setRecargas((r) => r + 1);
          }}
          setLoading={setLoadingDistrib}
        />
      ) : null}
    </>
  );
}
Dashboard.propTypes = { onNavigate: PropTypes.func };
export default Dashboard;
