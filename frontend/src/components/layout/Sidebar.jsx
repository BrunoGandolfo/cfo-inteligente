import React, { useState } from 'react';
import { Home, FileText, Settings, Sparkles, Lock, Users, HelpCircle, BarChart3, Scale, Briefcase, Shield, Calculator } from 'lucide-react';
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
    { key: 'Dashboard', icon: Home, label: 'Dashboard', action: onDashboardToggle },
    { key: 'Expedientes', icon: Scale, label: 'Expedientes', action: onExpedientesToggle },
    { key: 'Notarial', icon: FileText, label: 'Notarial', action: onNotarialToggle },
    { key: 'ALA', icon: Shield, label: 'ALA', action: onALAToggle },
    { key: 'Contable', icon: Calculator, label: 'Contable', action: onContableToggle },
    { key: 'Casos', icon: Briefcase, label: 'Casos', action: onCasosToggle },
    { key: 'Operaciones', icon: FileText, label: 'Operaciones', action: onOpsToggle },
    { key: 'CFO AI', icon: Sparkles, label: 'CFO AI', action: onChatToggle, highlight: true },
    { key: 'Indicadores', icon: BarChart3, label: 'Indicadores', action: onIndicadoresToggle },
    { key: 'Dudas', icon: HelpCircle, label: 'Dudas', action: onSoporteToggle },
    { key: 'Configuración', icon: Settings, label: 'Configuración' },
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

  return (
    <aside className={`hidden lg:flex lg:flex-col w-[250px] shrink-0 border-r border-border bg-surface justify-between sticky self-start ${esSocio ? 'top-16 h-[calc(100vh-4rem)]' : 'top-20 h-[calc(100vh-5rem)]'}`}>
      <nav className="px-3 py-4 space-y-0.5">
        {items.map(({ key, icon: Icon, label, action, highlight }) => {
          const isActive = active === key;
          const isToolSection = key === 'CFO AI';
          return (
            <React.Fragment key={key}>
              {isToolSection ? (
                <div className="my-3 mx-3 border-t border-border" />
              ) : null}
              <button
                onClick={action}
                className={clsx(
                  'relative w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors duration-150',
                  // Navegación de un solo color: el acento marca solo dónde estás.
                  isActive
                    ? 'bg-accent-soft text-accent'
                    : 'text-text-secondary hover:bg-surface-alt hover:text-text-primary'
                )}
              >
                <Icon className="w-[18px] h-[18px] shrink-0" strokeWidth={1.75} />
                <span>{label}</span>
                {highlight ? (
                  <span className="ml-auto text-[10px] uppercase tracking-wide font-semibold border border-accent/30 text-accent px-1.5 py-0.5 rounded">
                    Beta
                  </span>
                ) : null}
              </button>
            </React.Fragment>
          );
        })}
      </nav>
      
      {/* Botones de administración */}
      <div className="px-3 py-3 border-t border-border">
        {/* Administrar usuarios - solo socios */}
        {esSocio && (
          <button
            onClick={() => setShowAdminModal(true)}
            className="w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium text-text-secondary hover:bg-surface-alt hover:text-text-primary transition-colors mb-0.5"
          >
            <Users className="w-[18px] h-[18px]" strokeWidth={1.75} />
            <span>Administrar usuarios</span>
          </button>
        )}
        
        {/* Cambiar Contraseña - visible para todos */}
        <button
          onClick={() => setShowPasswordModal(true)}
          className="w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium text-text-secondary hover:bg-surface-alt hover:text-text-primary transition-colors"
        >
          <Lock className="w-[18px] h-[18px]" strokeWidth={1.75} />
          <span>Cambiar contraseña</span>
        </button>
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
