import React, { useState } from 'react';
import { Home, FileText, Settings, Sparkles, Lock, Users, HelpCircle, BarChart3, Scale, Briefcase, Shield, Calculator, List, TrendingUp } from 'lucide-react';
import PropTypes from 'prop-types';
import clsx from 'clsx';
import ChangePasswordModal from '../auth/ChangePasswordModal';
import AdminUsersModal from '../admin/AdminUsersModal';
import { USUARIOS_ACCESO_EXPEDIENTES_CASOS, USUARIOS_ACCESO_ALA, USUARIOS_ACCESO_NOTARIAL, USUARIOS_ACCESO_OPERACIONES_CONTABLE, USUARIOS_ACCESO_CONTABLE } from '../../utils/accessControl';

export function Sidebar({ active = 'Dashboard', onChatToggle, onOpsToggle, onSoporteToggle, onDashboardToggle, onIndicadoresToggle, onExpedientesToggle, onCasosToggle, onNotarialToggle, onALAToggle, onContableToggle }) {
  // Verificar si el usuario es socio
  const esSocio = localStorage.getItem('esSocio') === 'true';
  const userEmail = localStorage.getItem('userEmail') || '';
  const veExpedientesYCasos = USUARIOS_ACCESO_EXPEDIENTES_CASOS.includes(userEmail.toLowerCase());
  const veALa = esSocio || USUARIOS_ACCESO_ALA.includes(userEmail.toLowerCase());
  const veNotarial = esSocio || USUARIOS_ACCESO_NOTARIAL.includes(userEmail.toLowerCase());
  const veOperacionesContable = USUARIOS_ACCESO_OPERACIONES_CONTABLE.includes(userEmail.toLowerCase());
  const veContable = esSocio || USUARIOS_ACCESO_CONTABLE.includes(userEmail.toLowerCase());
  
  const [showPasswordModal, setShowPasswordModal] = useState(false);
  const [showAdminModal, setShowAdminModal] = useState(false);

  // Items completos para socios
  const allItems = [
    { key: 'Dashboard', icon: Home, label: 'Resumen', action: onDashboardToggle, grupo: 'Finanzas' },
    { key: 'Expedientes', icon: Scale, label: 'Expedientes', action: onExpedientesToggle, grupo: 'Legal' },
    { key: 'Notarial', icon: FileText, label: 'Notarial', action: onNotarialToggle, grupo: 'Legal' },
    { key: 'ALA', icon: Shield, label: 'ALA', action: onALAToggle, grupo: 'Legal' },
    { key: 'Contable', icon: Calculator, label: 'Contable', action: onContableToggle, grupo: 'Herramientas' },
    { key: 'Casos', icon: Briefcase, label: 'Casos', action: onCasosToggle, grupo: 'Legal' },
    { key: 'Operaciones', icon: List, label: 'Operaciones', action: onOpsToggle, grupo: 'Finanzas' },
    { key: 'CFO AI', icon: Sparkles, label: 'CFO AI', action: onChatToggle, highlight: true, grupo: 'Finanzas' },
    { key: 'Indicadores', icon: BarChart3, label: 'Indicadores', action: onIndicadoresToggle, grupo: 'Finanzas' },
    { key: 'Dudas', icon: HelpCircle, label: 'Dudas', action: onSoporteToggle, grupo: 'Herramientas' },
    { key: 'Configuración', icon: Settings, label: 'Configuración', grupo: 'Herramientas' },
  ];

  // Lógica de filtrado de items según rol y permisos
  // CRÍTICO: Expedientes y Casos se muestran SOLO si el email está en USUARIOS_ACCESO_EXPEDIENTES_CASOS
  // NO usar esSocio como condición para estos dos ítems
  const items = esSocio
    ? allItems.filter(item => {
        // Expedientes y Casos: solo si está en la lista (NO por ser socio)
        if (item.key === 'Expedientes' || item.key === 'Casos') {
          return veExpedientesYCasos;
        }
        // ALA: si es socio o está en la lista
        if (item.key === 'ALA') {
          return veALa;
        }
        // Contable: si es socio o está en la lista
        if (item.key === 'Contable') {
          return veContable;
        }
        // Resto: visible para socios
        return true;
      })
    : (() => {
        const baseKeys = ['Dashboard', 'Dudas', 'Indicadores'];
        const extraKeys = [
          ...(veExpedientesYCasos ? ['Expedientes', 'Casos'] : []),
          ...(veALa ? ['ALA'] : []),
          ...(veNotarial ? ['Notarial'] : []),
          ...(veOperacionesContable ? ['Operaciones'] : []),
          ...(veContable ? ['Contable'] : [])
        ];
        const visibleKeys = [...baseKeys, ...extraKeys];
        return allItems.filter(item => visibleKeys.includes(item.key));
      })();

  const GRUPOS = ['Finanzas', 'Legal', 'Herramientas'];
  const userName = localStorage.getItem('userName') || 'Usuario';
  const inicialesUsuario = userName.trim().split(/\s+/).slice(0, 2).map((p) => p[0]?.toUpperCase()).join('');

  const itemClase = (isActive) => clsx(
    'w-full flex items-center gap-2.5 px-2.5 py-2 rounded-md text-sm transition-colors duration-150',
    // Navegación de un solo color: el acento marca solo dónde estás.
    isActive
      ? 'bg-accent-soft text-accent font-semibold'
      : 'text-text-secondary font-medium hover:bg-surface-alt hover:text-text-primary'
  );

  return (
    <aside className="hidden lg:flex lg:flex-col fixed inset-y-0 left-0 z-40 w-[232px] border-r border-border bg-surface">
      {/* Marca */}
      <div className="flex items-center gap-2.5 h-16 px-5 border-b border-border shrink-0">
        <div className="w-[30px] h-[30px] rounded-lg bg-accent flex items-center justify-center shrink-0">
          <TrendingUp className="w-4 h-4 text-white" strokeWidth={2.25} />
        </div>
        <div className="flex flex-col min-w-0 leading-tight">
          <span className="text-sm font-semibold text-text-primary">CFO Inteligente</span>
          <span className="text-xs text-text-muted truncate">Conexión Consultora</span>
        </div>
      </div>

      {/* Navegación agrupada por área */}
      <nav aria-label="Menú principal" className="flex-1 overflow-y-auto px-3 py-4 flex flex-col gap-5">
        {GRUPOS.map((grupo) => {
          const delGrupo = items.filter((item) => item.grupo === grupo);
          if (delGrupo.length === 0) return null;
          return (
            <div key={grupo} className="flex flex-col gap-0.5">
              <span className="px-2.5 pb-1.5 text-[11px] font-semibold uppercase tracking-[0.06em] text-text-muted">{grupo}</span>
              {delGrupo.map(({ key, icon: Icon, label, action, highlight }) => (
                <button key={key} type="button" onClick={action} className={itemClase(active === key)} aria-current={active === key ? 'page' : undefined}>
                  <Icon className="w-4 h-4 shrink-0" strokeWidth={2} />
                  <span>{label}</span>
                  {highlight ? (
                    <span className="ml-auto text-[10px] font-semibold text-accent border border-accent/30 rounded px-1.5 py-px">BETA</span>
                  ) : null}
                </button>
              ))}
            </div>
          );
        })}
      </nav>

      {/* Usuario y cuenta */}
      <div className="px-3 py-3 border-t border-border flex flex-col gap-0.5 shrink-0">
        {esSocio ? (
          <button type="button" onClick={() => setShowAdminModal(true)} className={itemClase(false)}>
            <Users className="w-4 h-4" strokeWidth={2} />
            <span>Administrar usuarios</span>
          </button>
        ) : null}
        <button type="button" onClick={() => setShowPasswordModal(true)} className={itemClase(false)}>
          <Lock className="w-4 h-4" strokeWidth={2} />
          <span>Cambiar contraseña</span>
        </button>
        <div className="flex items-center gap-2.5 px-2.5 pt-3 mt-1 border-t border-border">
          <div className="w-7 h-7 rounded-full bg-surface-alt border border-border-strong flex items-center justify-center text-xs font-semibold text-text-primary">{inicialesUsuario}</div>
          <div className="flex flex-col min-w-0 leading-tight">
            <span className="text-[13px] font-medium text-text-primary truncate">{userName}</span>
            <span className="text-xs text-text-muted">{esSocio ? 'Socio' : 'Colaborador'}</span>
          </div>
        </div>
      </div>

      {/* Modal de cambio de contraseña */}
      <ChangePasswordModal 
        isOpen={showPasswordModal} 
        onClose={() => setShowPasswordModal(false)} 
      />
      
      {/* Modal de administración de usuarios */}
      <AdminUsersModal
        isOpen={showAdminModal}
        onClose={() => setShowAdminModal(false)}
      />
    </aside>
  );
}
Sidebar.propTypes = {
  active: PropTypes.string,
  onChatToggle: PropTypes.func,
  onOpsToggle: PropTypes.func,
  onSoporteToggle: PropTypes.func,
  onDashboardToggle: PropTypes.func,
  onIndicadoresToggle: PropTypes.func,
  onExpedientesToggle: PropTypes.func,
  onCasosToggle: PropTypes.func,
  onNotarialToggle: PropTypes.func,
  onALAToggle: PropTypes.func,
  onContableToggle: PropTypes.func,
};
export default Sidebar;
