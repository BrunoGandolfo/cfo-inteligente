import { useState } from 'react';
import PropTypes from 'prop-types';
import { ThemeProvider } from '../../context/ThemeContext';
import { FilterProvider } from '../../context/FilterContext';
import Header from './Header';
import Sidebar from './Sidebar';
import ChatPanel from '../chat/ChatPanel';
import OperationsPanel from '../operations/OperationsPanel';
import MobileNav from './MobileNav';

export function Layout({ children, onNavigate, currentPage, onCasosToggle, onNotarialToggle, onALAToggle, onContableToggle, onNormativaToggle, onJurisprudenciaToggle, onURCDPToggle }) {
  const [chatOpen, setChatOpen] = useState(false);
  const [opsOpen, setOpsOpen] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  return (
    <ThemeProvider>
      <FilterProvider>
        <div className="min-h-screen bg-bg">
          <Header onMobileMenuToggle={() => setMobileNavOpen(true)} />
          <div className="pt-20 flex">
            <Sidebar 
              active={
                currentPage === 'soporte' ? 'Dudas' :
                currentPage === 'indicadores' ? 'Indicadores' :
                currentPage === 'notarial' ? 'Notarial' :
                currentPage === 'ala' ? 'ALA' :
                currentPage === 'contable' ? 'Contable' :
                currentPage === 'expedientes' ? 'Expedientes' :
                currentPage === 'casos' ? 'Casos' :
                currentPage === 'normativa' ? 'Normativa' :
                currentPage === 'jurisprudencia' ? 'Jurisprudencia' :
                currentPage === 'urcdp' ? 'URCDP' :
                currentPage === 'investigacion-juridica' ? 'Investigacion' :
                'Dashboard'
              }
              onChatToggle={() => setChatOpen(!chatOpen)}
              onOpsToggle={() => setOpsOpen(!opsOpen)}
              onSoporteToggle={() => onNavigate?.('soporte')}
              onDashboardToggle={() => onNavigate?.('dashboard')}
              onIndicadoresToggle={() => onNavigate?.('indicadores')}
              onExpedientesToggle={() => onNavigate?.('expedientes')}
              onCasosToggle={onCasosToggle}
              onNotarialToggle={onNotarialToggle}
              onALAToggle={onALAToggle}
              onContableToggle={onContableToggle}
              onNormativaToggle={onNormativaToggle}
              onJurisprudenciaToggle={onJurisprudenciaToggle}
              onURCDPToggle={onURCDPToggle}
              onInvestigacionToggle={() => onNavigate?.('investigacion-juridica')}
            />
            <main className="flex-1 p-4 lg:p-6 overflow-y-auto">
              <div className="max-w-[1100px] mx-auto w-full">{children}</div>
            </main>
            <ChatPanel isOpen={chatOpen} onClose={() => setChatOpen(false)} />
            <OperationsPanel 
              isOpen={opsOpen} 
              onClose={() => setOpsOpen(false)}
            />
            <MobileNav
              isOpen={mobileNavOpen}
              onClose={() => setMobileNavOpen(false)}
              onChatToggle={() => setChatOpen(!chatOpen)}
              onOpsToggle={() => setOpsOpen(!opsOpen)}
              onSoporteToggle={() => { setMobileNavOpen(false); onNavigate?.('soporte'); }}
              onIndicadoresToggle={() => { setMobileNavOpen(false); onNavigate?.('indicadores'); }}
              onExpedientesToggle={() => { setMobileNavOpen(false); onNavigate?.('expedientes'); }}
              onCasosToggle={() => { setMobileNavOpen(false); onCasosToggle?.(); }}
              onNotarialToggle={() => { setMobileNavOpen(false); onNotarialToggle?.(); }}
              onALAToggle={() => { setMobileNavOpen(false); onALAToggle?.(); }}
              onContableToggle={() => { setMobileNavOpen(false); onContableToggle?.(); }}
              onNormativaToggle={() => { setMobileNavOpen(false); onNormativaToggle?.(); }}
              onJurisprudenciaToggle={() => { setMobileNavOpen(false); onJurisprudenciaToggle?.(); }}
              onURCDPToggle={() => { setMobileNavOpen(false); onURCDPToggle?.(); }}
              onInvestigacionToggle={() => { setMobileNavOpen(false); onNavigate?.('investigacion-juridica'); }}
              onDashboardToggle={() => { setMobileNavOpen(false); onNavigate?.('dashboard'); }}
            />
          </div>
        </div>
      </FilterProvider>
    </ThemeProvider>
  );
}
Layout.propTypes = { 
  children: PropTypes.node,
  onNavigate: PropTypes.func,
  currentPage: PropTypes.string,
  onCasosToggle: PropTypes.func,
  onNotarialToggle: PropTypes.func,
  onALAToggle: PropTypes.func,
  onContableToggle: PropTypes.func,
  onNormativaToggle: PropTypes.func,
  onJurisprudenciaToggle: PropTypes.func,
  onURCDPToggle: PropTypes.func
};
export default Layout;
