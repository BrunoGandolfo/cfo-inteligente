import { useState } from 'react';
import { X, Home, FileText, Sparkles, Lock, Users, LogOut, HelpCircle, BarChart3, Scale, Briefcase, Shield, Calculator, BookOpen, Search } from 'lucide-react';
import PropTypes from 'prop-types';
import clsx from 'clsx';
import { AnimatePresence, motion } from 'framer-motion';
import ChangePasswordModal from '../auth/ChangePasswordModal';
import AdminUsersModal from '../admin/AdminUsersModal';
import toast from 'react-hot-toast';
import { USUARIOS_ACCESO_EXPEDIENTES_CASOS, USUARIOS_ACCESO_ALA, USUARIOS_ACCESO_NOTARIAL, USUARIOS_ACCESO_OPERACIONES_CONTABLE, USUARIOS_ACCESO_CONTABLE, USUARIOS_ACCESO_JURISPRUDENCIA } from '../../utils/accessControl';

export function MobileNav({ isOpen, onClose, onChatToggle, onOpsToggle, onSoporteToggle, onIndicadoresToggle, onExpedientesToggle, onCasosToggle, onNotarialToggle, onALAToggle, onContableToggle, onNormativaToggle, onJurisprudenciaToggle, onURCDPToggle, onInvestigacionToggle, onDashboardToggle }) {
  const esSocio = localStorage.getItem('esSocio') === 'true';
  const userName = localStorage.getItem('userName') || 'Usuario';
  const userEmail = localStorage.getItem('userEmail') || '';
  const veExpedientesYCasos = USUARIOS_ACCESO_EXPEDIENTES_CASOS.includes(userEmail.toLowerCase());
  const veALa = esSocio || USUARIOS_ACCESO_ALA.includes(userEmail.toLowerCase());
  const veNotarial = esSocio || USUARIOS_ACCESO_NOTARIAL.includes(userEmail.toLowerCase());
  const veOperacionesContable = USUARIOS_ACCESO_OPERACIONES_CONTABLE.includes(userEmail.toLowerCase());
  const veContable = esSocio || USUARIOS_ACCESO_CONTABLE.includes(userEmail.toLowerCase());
  const veJurisprudencia = esSocio || USUARIOS_ACCESO_JURISPRUDENCIA.includes(userEmail.toLowerCase());
  
  const [showPasswordModal, setShowPasswordModal] = useState(false);
  const [showAdminModal, setShowAdminModal] = useState(false);

  // Items del menú (sincronizado con Sidebar)
  const allItems = [
    { key: 'Dashboard', icon: Home, label: 'Dashboard', action: () => { onDashboardToggle?.(); onClose(); } },
    { key: 'Expedientes', icon: Scale, label: 'Expedientes', action: () => { onExpedientesToggle?.(); onClose(); } },
    { key: 'Notarial', icon: FileText, label: 'Notarial', action: () => { onNotarialToggle?.(); onClose(); } },
    { key: 'ALA', icon: Shield, label: 'ALA', action: () => { onALAToggle?.(); onClose(); } },
    { key: 'Contable', icon: Calculator, label: 'Contable', action: () => { onContableToggle?.(); onClose(); } },
    { key: 'Casos', icon: Briefcase, label: 'Casos', action: () => { onCasosToggle?.(); onClose(); } },
    // Normativa: deshabilitado hasta completar corpus de códigos fundamentales.
    // { key: 'Normativa', icon: BookOpen, label: 'Normativa', action: () => { onNormativaToggle?.(); onClose(); } },
    { key: 'Jurisprudencia', icon: Scale, label: 'Jurisprudencia', action: () => { onJurisprudenciaToggle?.(); onClose(); } },
    { key: 'URCDP', icon: Shield, label: 'Protección de Datos', action: () => { onURCDPToggle?.(); onClose(); } },
    { key: 'Investigacion', icon: Search, label: 'Investigación Jurídica', action: () => { onInvestigacionToggle?.(); onClose(); } },
    { key: 'Operaciones', icon: FileText, label: 'Operaciones', action: () => { onOpsToggle?.(); onClose(); } },
    { key: 'CFO AI', icon: Sparkles, label: 'CFO AI', action: () => { onChatToggle?.(); onClose(); }, highlight: true },
    { key: 'Indicadores', icon: BarChart3, label: 'Indicadores', action: () => { onIndicadoresToggle?.(); onClose(); }, indicadorItem: true },
    { key: 'Dudas', icon: HelpCircle, label: 'Dudas', action: () => { onSoporteToggle?.(); onClose(); }, supportItem: true },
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
        // Normativa, Jurisprudencia, URCDP e Investigación: si es socio o está en USUARIOS_ACCESO_JURISPRUDENCIA
        if (item.key === 'Normativa' || item.key === 'Jurisprudencia' || item.key === 'URCDP' || item.key === 'Investigacion') {
          return veJurisprudencia;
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
          ...(veContable ? ['Contable'] : []),
          ...(veJurisprudencia ? ['Normativa', 'Jurisprudencia', 'URCDP', 'Investigacion'] : [])
        ];
        const visibleKeys = [...baseKeys, ...extraKeys];
        return allItems.filter(item => visibleKeys.includes(item.key));
      })();

  const handleLogout = () => {
    toast.success('Sesión cerrada correctamente');
    setTimeout(() => {
      localStorage.clear();
      window.location.href = '/login';
    }, 500);
  };

  return (
    <>
      <AnimatePresence>
        {isOpen && (
          <>
            {/* Overlay */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={onClose}
              className="fixed inset-0 bg-black/50 z-50 lg:hidden"
            />

            {/* Drawer */}
            <motion.aside
              initial={{ x: -300, opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              exit={{ x: -300, opacity: 0 }}
              transition={{ type: 'spring', damping: 25, stiffness: 200 }}
              className="fixed left-0 top-0 h-full w-[280px] bg-surface border-r border-border z-50 flex flex-col lg:hidden"
            >
              {/* Header del drawer */}
              <div className="flex items-center justify-between p-4 border-b border-border">
                <div>
                  <h2 className="text-lg font-bold text-text-primary">Menú</h2>
                  <p className="text-sm text-text-secondary">{userName}</p>
                </div>
                <button
                  onClick={onClose}
                  className="p-2 rounded-lg hover:bg-surface-alt"
                  aria-label="Cerrar menú"
                >
                  <X className="w-5 h-5 text-text-secondary" />
                </button>
              </div>

              {/* Navegación principal */}
              <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
                {items.map(({ key, icon: Icon, label, action, highlight, supportItem, indicadorItem }) => (
                  <button
                    key={key}
                    onClick={action}
                    className={clsx(
                      'w-full flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-all',
                      highlight
                        ? 'text-blue-600 dark:text-blue-400 bg-blue-50 dark:bg-blue-900/20 font-semibold'
                        : indicadorItem
                        ? 'text-blue-600 dark:text-blue-400 hover:bg-blue-50 dark:hover:bg-blue-900/20'
                        : supportItem
                        ? 'text-green-600 dark:text-green-400 hover:bg-green-50 dark:hover:bg-green-900/20'
                        : 'text-text-primary hover:bg-surface-alt'
                    )}
                  >
                    <Icon className={clsx('w-5 h-5', highlight && 'animate-pulse')} />
                    <span>{label}</span>
                    {highlight && (
                      <span className="ml-auto text-xs bg-blue-100 dark:bg-blue-900/50 text-blue-700 dark:text-blue-300 px-2 py-0.5 rounded-full">
                        Beta
                      </span>
                    )}
                  </button>
                ))}
              </nav>

              {/* Sección inferior */}
              <div className="p-3 border-t border-border space-y-1">
                {/* Administrar usuarios - solo socios */}
                {esSocio && (
                  <button
                    onClick={() => setShowAdminModal(true)}
                    className="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium text-purple-600 dark:text-purple-400 hover:bg-purple-50 dark:hover:bg-purple-900/20"
                  >
                    <Users className="w-5 h-5" />
                    <span>Administrar usuarios</span>
                  </button>
                )}

                {/* Cambiar contraseña */}
                <button
                  onClick={() => setShowPasswordModal(true)}
                  className="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium text-text-secondary hover:bg-surface-alt"
                >
                  <Lock className="w-5 h-5" />
                  <span>Cambiar contraseña</span>
                </button>

                {/* Cerrar sesión */}
                <button
                  onClick={handleLogout}
                  className="w-full flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20"
                >
                  <LogOut className="w-5 h-5" />
                  <span>Cerrar sesión</span>
                </button>
              </div>
            </motion.aside>
          </>
        )}
      </AnimatePresence>

      {/* Modales (fuera del AnimatePresence para que funcionen) */}
      <ChangePasswordModal 
        isOpen={showPasswordModal} 
        onClose={() => setShowPasswordModal(false)} 
      />
      <AdminUsersModal
        isOpen={showAdminModal}
        onClose={() => setShowAdminModal(false)}
      />
    </>
  );
}

MobileNav.propTypes = {
  isOpen: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
  onChatToggle: PropTypes.func,
  onOpsToggle: PropTypes.func,
  onSoporteToggle: PropTypes.func,
  onIndicadoresToggle: PropTypes.func,
  onExpedientesToggle: PropTypes.func,
  onCasosToggle: PropTypes.func,
  onNotarialToggle: PropTypes.func,
  onALAToggle: PropTypes.func,
  onContableToggle: PropTypes.func,
  onNormativaToggle: PropTypes.func,
  onJurisprudenciaToggle: PropTypes.func,
  onURCDPToggle: PropTypes.func,
  onInvestigacionToggle: PropTypes.func,
  onDashboardToggle: PropTypes.func,
};

export default MobileNav;
