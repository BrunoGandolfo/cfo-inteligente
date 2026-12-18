import { useEffect, useMemo, useRef, useState } from 'react';
import PropTypes from 'prop-types';
import { format } from 'date-fns';
import { es } from 'date-fns/locale';
import { Plus, Search, Download, ChevronDown } from 'lucide-react';
import ModalIngreso from '../components/modals/ModalIngreso';
import ModalGasto from '../components/modals/ModalGasto';
import ModalRetiro from '../components/modals/ModalRetiro';
import ModalDistribucion from '../components/modals/ModalDistribucion';
import TipoChip from '../components/operations/TipoChip';
import DetalleOperacion from '../components/operations/DetalleOperacion';
import { useFilters } from '../hooks/useFilters';
import { useChartData } from '../hooks/useChartData';
import { useListaOperaciones } from '../hooks/useListaOperaciones';
import { formatDateShort, formatMoney } from '../utils/formatters';
import { TIPOS, claveTipo, concepto, montoTotal, resumenPeriodo } from '../utils/operaciones';
import { iniciales } from '../utils/agregados';
import { exportarExcel } from '../services/exportarExcel';
import { USUARIOS_ACCESO_OPERACIONES_CONTABLE, AREA_CONTABLE_ID } from '../utils/accessControl';

const PESTANAS = [
  { clave: 'todas', texto: 'Todas' },
  { clave: 'ingreso', texto: 'Ingresos' },
  { clave: 'gasto', texto: 'Gastos' },
  { clave: 'retiro', texto: 'Retiros' },
  { clave: 'distribucion', texto: 'Distribuciones' },
];

/** Menú "Nueva operación": un botón principal que despliega los tipos permitidos. */
function NuevaOperacion({ tipos, onElegir }) {
  const [abierto, setAbierto] = useState(false);
  const ref = useRef(null);
  useEffect(() => {
    if (!abierto) return undefined;
    const cerrar = (e) => { if (ref.current && !ref.current.contains(e.target)) setAbierto(false); };
    const escape = (e) => { if (e.key === 'Escape') setAbierto(false); };
    document.addEventListener('mousedown', cerrar);
    document.addEventListener('keydown', escape);
    return () => { document.removeEventListener('mousedown', cerrar); document.removeEventListener('keydown', escape); };
  }, [abierto]);
  return (
    <div className="relative" ref={ref}>
      <button type="button" onClick={() => setAbierto((v) => !v)} aria-expanded={abierto} aria-haspopup="menu"
        className="inline-flex items-center gap-2 min-h-[40px] px-3.5 rounded-lg bg-accent text-white font-semibold text-sm hover:bg-accent-hover transition-colors">
        <Plus className="w-4 h-4" strokeWidth={2.5} />Nueva operación<ChevronDown className="w-4 h-4 opacity-80" />
      </button>
      {abierto ? (
        <div role="menu" className="absolute right-0 mt-1.5 w-48 bg-surface border border-border rounded-lg shadow-elevated p-1 z-30">
          {tipos.map((t) => (
            <button key={t} type="button" role="menuitem" onClick={() => { setAbierto(false); onElegir(t); }}
              className="w-full text-left px-3 py-2 rounded-md text-sm text-text-primary hover:bg-surface-alt">
              {TIPOS[t.toUpperCase()].texto}
            </button>
          ))}
        </div>
      ) : null}
    </div>
  );
}
NuevaOperacion.propTypes = { tipos: PropTypes.arrayOf(PropTypes.string), onElegir: PropTypes.func };

function Operaciones() {
  const esSocio = localStorage.getItem('esSocio')?.toLowerCase() === 'true';
  const userEmail = (localStorage.getItem('userEmail') || '').toLowerCase();
  // Usuarios de Contable: solo ven y cargan operaciones del área Contable (el backend ya filtra).
  const soloContable = USUARIOS_ACCESO_OPERACIONES_CONTABLE.includes(userEmail);

  const [tipo, setTipo] = useState('todas');
  const [buscar, setBuscar] = useState('');
  const [selId, setSelId] = useState(null);
  const [editar, setEditar] = useState(null);
  const [nueva, setNueva] = useState(null);

  const { from, to, localidad, monedaVista } = useFilters();
  const moneda = monedaVista || 'UYU';
  const { operaciones, loading, hayMas, cargandoMas, cargarMas, recargar, anular } = useListaOperaciones({ tipo, buscar, conPeriodo: esSocio });
  // Resumen del período: solo para socios (son totales de todo el estudio).
  const { operaciones: delPeriodo } = useChartData({ activo: esSocio });
  const resumen = useMemo(() => resumenPeriodo(esSocio ? delPeriodo : [], moneda), [delPeriodo, moneda, esSocio]);

  const detalleRef = useRef(null);
  useEffect(() => {
    // Debajo de xl el detalle va arriba de la lista: subir hasta él para que se vea.
    if (selId && detalleRef.current && window.matchMedia('(max-width: 1279px)').matches) {
      detalleRef.current.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }, [selId]);

  const seleccionada = operaciones.find((op) => op.id === selId) || null;
  const tiposPermitidos = soloContable ? ['ingreso', 'gasto'] : ['ingreso', 'gasto', 'retiro', 'distribucion'];

  const unSoloMes = format(from, 'yyyy-MM') === format(to, 'yyyy-MM');
  const periodo = unSoloMes ? format(from, 'MMMM yyyy', { locale: es }) : `${format(from, 'd MMM', { locale: es })} – ${format(to, 'd MMM yyyy', { locale: es })}`;
  const lugar = localidad === 'Todas' ? 'Montevideo y Mercedes' : localidad;

  const alGuardar = () => { setEditar(null); setNueva(null); recargar(); };
  const alAnular = async (id) => { if (await anular(id)) setSelId(null); };
  const modalAbierto = editar || nueva;
  const tipoModal = editar ? claveTipo(editar).toLowerCase() : nueva;
  const extra = editar ? { editMode: editar } : {};
  const area = soloContable ? { areaForzada: AREA_CONTABLE_ID } : {};

  return (
    <>
      <div className="flex flex-col gap-5">
        <div className="flex flex-wrap items-end gap-4">
          <div className="flex-1 min-w-[240px]">
            <h1 className="text-2xl font-semibold tracking-tight text-text-primary">Operaciones</h1>
            <p className="mt-1 text-sm text-text-secondary">
              {esSocio ? <><span className="capitalize">{periodo}</span> · {lugar}</> : 'Todas las fechas · más recientes primero'}
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            {esSocio ? (
              <button type="button" onClick={() => exportarExcel(from, to)}
                className="inline-flex items-center gap-2 min-h-[40px] px-3.5 rounded-lg border border-border-strong bg-surface text-text-primary font-medium text-sm hover:bg-surface-alt">
                <Download className="w-4 h-4" />Exportar Excel
              </button>
            ) : null}
            <NuevaOperacion tipos={tiposPermitidos} onElegir={setNueva} />
          </div>
        </div>

        {esSocio ? (
          <section aria-label="Resumen del período" className="grid grid-cols-2 lg:grid-cols-4 gap-px bg-border border border-border rounded-xl overflow-hidden shadow-card">
            {[
              ['Operaciones', resumen.cantidad.toLocaleString('es-UY'), 'text-text-primary'],
              ['Ingresos', formatMoney(resumen.ingresos, moneda), 'text-success'],
              ['Gastos', formatMoney(resumen.gastos, moneda), 'text-text-primary'],
              ['Retiros y distribuciones', formatMoney(resumen.retirosDistribuciones, moneda), 'text-text-primary'],
            ].map(([titulo, valor, color]) => (
              <div key={titulo} className="bg-surface px-[18px] py-3.5 min-w-0">
                <div className="text-xs text-text-secondary">{titulo}</div>
                <div className={`tabular-nums text-xl font-semibold mt-1 truncate ${color}`}>{valor}</div>
              </div>
            ))}
          </section>
        ) : null}

        <div className="flex flex-wrap items-center gap-2.5">
          <div role="tablist" aria-label="Tipo de operación" className="flex flex-wrap gap-1 bg-surface-alt border border-border rounded-lg p-[3px]">
            {PESTANAS.filter((p) => p.clave === 'todas' || tiposPermitidos.includes(p.clave)).map((p) => (
              <button key={p.clave} type="button" role="tab" aria-selected={tipo === p.clave} onClick={() => setTipo(p.clave)}
                className={tipo === p.clave
                  ? 'px-3 py-1.5 rounded-md text-[13px] font-semibold bg-surface text-text-primary shadow-sm'
                  : 'px-3 py-1.5 rounded-md text-[13px] font-medium text-text-secondary hover:text-text-primary'}>
                {p.texto}
              </button>
            ))}
          </div>
          <div className="relative flex-1 min-w-[220px]">
            <Search className="w-4 h-4 text-text-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" aria-hidden="true" />
            <label htmlFor="buscar-operaciones" className="sr-only">Buscar operaciones</label>
            <input id="buscar-operaciones" value={buscar} onChange={(e) => setBuscar(e.target.value)} maxLength={100}
              placeholder="Buscar cliente, proveedor o concepto"
              className="w-full pl-9 pr-3 py-2 rounded-lg border border-border-strong bg-surface text-sm text-text-primary placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-accent/40" />
          </div>
        </div>

        <div className="flex flex-col xl:flex-row gap-5 items-start">
          {seleccionada ? (
            <div ref={detalleRef} className="w-full xl:w-auto xl:order-last scroll-mt-24">
              <DetalleOperacion op={seleccionada} onCerrar={() => setSelId(null)} onEditar={setEditar} onAnular={alAnular}
                puedeEditar={!soloContable || ['INGRESO', 'GASTO'].includes(claveTipo(seleccionada))} />
            </div>
          ) : null}

          <section aria-label="Lista de operaciones" className="flex-1 min-w-0 w-full bg-surface border border-border rounded-xl shadow-card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full table-fixed md:table-auto md:min-w-[720px] text-[13px] border-separate border-spacing-0">
                <thead>
                  <tr className="bg-surface-alt">
                    <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 pl-4 pr-2 w-[58px] md:w-[9%]">Fecha</th>
                    <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 px-2 w-[92px] md:w-[13%]">Tipo</th>
                    <th scope="col" className="text-left font-medium text-xs text-text-muted py-2.5 px-2">Concepto</th>
                    <th scope="col" className="hidden md:table-cell text-left font-medium text-xs text-text-muted py-2.5 px-2 w-[13%]">Área</th>
                    <th scope="col" className="hidden md:table-cell text-left font-medium text-xs text-text-muted py-2.5 px-2 w-[12%]">Localidad</th>
                    <th scope="col" className="hidden md:table-cell text-left font-medium text-xs text-text-muted py-2.5 px-2 w-[7%]">Cargó</th>
                    <th scope="col" className="text-right font-medium text-xs text-text-muted py-2.5 pr-4 pl-2 w-[112px] md:w-[15%]">Monto</th>
                  </tr>
                </thead>
                <tbody>
                  {loading && operaciones.length === 0 ? (
                    <tr><td colSpan={7} className="px-4 py-10 text-center text-text-muted border-t border-border">Cargando…</td></tr>
                  ) : operaciones.length === 0 ? (
                    <tr><td colSpan={7} className="px-4 py-10 text-center text-text-muted border-t border-border">No hay operaciones con estos filtros.</td></tr>
                  ) : operaciones.map((op) => {
                    const { titulo, detalle } = concepto(op);
                    const clave = claveTipo(op);
                    const activa = op.id === selId;
                    return (
                      <tr key={op.id} onClick={() => setSelId(activa ? null : op.id)}
                        className={`cursor-pointer [&>td]:border-t [&>td]:border-border ${activa ? 'bg-accent-soft/60' : 'hover:bg-surface-alt'}`}>
                        <td className="tabular-nums py-3 pl-4 pr-2 text-text-secondary">{op.fecha ? formatDateShort(op.fecha) : '—'}</td>
                        <td className="py-3 px-2"><TipoChip op={op} /></td>
                        <td className="py-3 px-2 md:max-w-[300px]">
                          <button type="button" onClick={(e) => { e.stopPropagation(); setSelId(op.id); }} className="text-left w-full">
                            <span className="block font-medium text-text-primary truncate" title={titulo}>{titulo}</span>
                            {detalle ? <span className="block text-xs text-text-muted truncate">{detalle}</span> : null}
                          </button>
                        </td>
                        <td className="hidden md:table-cell py-3 px-2 text-text-secondary">{op.area?.nombre || '—'}</td>
                        <td className="hidden md:table-cell py-3 px-2 text-text-secondary">{op.localidad ? op.localidad.charAt(0) + op.localidad.slice(1).toLowerCase() : '—'}</td>
                        <td className="hidden md:table-cell py-3 px-2 text-text-secondary" title={op.cargado_por || 'Cargada antes del registro de actividad'}>{iniciales(op.cargado_por)}</td>
                        <td className={`tabular-nums py-3 pr-4 pl-2 text-right font-semibold whitespace-nowrap ${clave === 'INGRESO' ? 'text-success' : 'text-text-primary'}`}>
                          {TIPOS[clave]?.signo} {formatMoney(montoTotal(op, moneda), moneda)}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 border-t border-border text-[13px] text-text-secondary">
              <span>{operaciones.length} {operaciones.length === 1 ? 'operación' : 'operaciones'}{hayMas ? ' (hay más)' : ''}</span>
              {hayMas ? (
                <button type="button" onClick={cargarMas} disabled={cargandoMas} className="min-h-[36px] px-3 rounded-lg border border-border-strong bg-surface text-text-primary font-medium hover:bg-surface-alt disabled:opacity-60 disabled:cursor-wait">{cargandoMas ? 'Cargando…' : 'Cargar más'}</button>
              ) : null}
            </div>
          </section>
        </div>
      </div>

      {modalAbierto && tipoModal === 'ingreso' ? <ModalIngreso isOpen onClose={() => { setEditar(null); setNueva(null); }} onSuccess={alGuardar} setLoading={() => {}} {...extra} {...area} /> : null}
      {modalAbierto && tipoModal === 'gasto' ? <ModalGasto isOpen onClose={() => { setEditar(null); setNueva(null); }} onSuccess={alGuardar} setLoading={() => {}} {...extra} {...area} /> : null}
      {modalAbierto && !soloContable && tipoModal === 'retiro' ? <ModalRetiro isOpen onClose={() => { setEditar(null); setNueva(null); }} onSuccess={alGuardar} setLoading={() => {}} {...extra} /> : null}
      {modalAbierto && !soloContable && tipoModal === 'distribucion' ? <ModalDistribucion isOpen onClose={() => { setEditar(null); setNueva(null); }} onSuccess={alGuardar} setLoading={() => {}} {...extra} /> : null}
    </>
  );
}

export default Operaciones;
