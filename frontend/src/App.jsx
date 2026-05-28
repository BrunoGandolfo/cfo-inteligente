import { useState, useEffect, useCallback, lazy, Suspense } from 'react';
import Home from './pages/Home';
import axiosClient from './services/api/axiosClient';
import { Toaster } from 'react-hot-toast';
import ErrorBoundary from './components/shared/ErrorBoundary';

const Layout = lazy(() => import('./components/layout/Layout'));
const WelcomeModal = lazy(() => import('./components/modals/WelcomeModal'));
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Soporte = lazy(() => import('./pages/Soporte'));
const Indicadores = lazy(() => import('./pages/Indicadores'));
const Expedientes = lazy(() => import('./pages/Expedientes'));
const Contratos = lazy(() => import('./pages/Contratos'));
const Casos = lazy(() => import('./pages/Casos'));
const ALA = lazy(() => import('./pages/ALA'));
const Contable = lazy(() => import('./pages/Contable'));
const Normativa = lazy(() => import('./pages/Normativa'));
const Jurisprudencia = lazy(() => import('./pages/Jurisprudencia'));
const URCDP = lazy(() => import('./pages/URCDP'));
const InvestigacionJuridica = lazy(() => import('./pages/InvestigacionJuridica'));

function PageLoader({ message = 'Cargando módulo...', fullscreen = false }) {
  return (
    <div
      className={
        fullscreen
          ? 'min-h-screen bg-bg flex items-center justify-center px-6'
          : 'flex min-h-[50vh] items-center justify-center px-4'
      }
    >
      <div className="w-full max-w-md rounded-3xl border border-border bg-surface px-8 py-10 shadow-sm">
        <div className="flex flex-col items-center gap-4 text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-border bg-surface-alt">
            <div className="h-5 w-5 animate-spin rounded-full border-2 border-accent border-t-transparent" />
          </div>
          <div className="space-y-1">
            <p className="text-xs font-semibold uppercase tracking-[0.24em] text-text-secondary">
              Cargando
            </p>
            <p className="text-sm text-text-secondary">{message}</p>
          </div>
        </div>
      </div>
    </div>
  );
}

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [isValidating, setIsValidating] = useState(true);
  const [showWelcome, setShowWelcome] = useState(false);
  const [welcomeFrase, setWelcomeFrase] = useState(null);
  const [welcomeFraseLoading, setWelcomeFraseLoading] = useState(false);

  // Validar token contra el backend
  const validateToken = useCallback(async () => {
    const token = localStorage.getItem('token');
    
    if (!token) {
      setIsValidating(false);
      return false;
    }

    try {
      // Verificar token con endpoint /me (accesible por todos los usuarios)
      await axiosClient.get('/api/auth/me');
      setIsValidating(false);
      
      // ELIMINADO: Ya no usamos localStorage para el modal
      
      return true;
    } catch {
      // Token inválido o expirado - limpiar
      localStorage.removeItem('token');
      localStorage.removeItem('userName');
      localStorage.removeItem('esSocio');
      localStorage.removeItem('userEmail');
      setIsValidating(false);
      return false;
    }
  }, []);

  // Callback centralizado para login exitoso
  const handleLoginSuccess = useCallback(() => {
    // Navegar inmediatamente
    setCurrentPage('dashboard');
    
    // Iniciar fetch de frase en paralelo (sin await, no bloquea)
    setWelcomeFraseLoading(true);
    
    axiosClient.get('/api/frases/motivacional')
    .then(res => {
      setWelcomeFrase(res.data.frase);
      setWelcomeFraseLoading(false);
    })
    .catch(() => {
      setWelcomeFrase('¡Bienvenido al sistema!');
      setWelcomeFraseLoading(false);
    });
    
    // Mostrar modal inmediatamente (mientras carga la frase)
    setShowWelcome(true);
  }, []);

  // Callback estable para cerrar modal
  const handleCloseWelcome = useCallback(() => {
    setShowWelcome(false);
    // Reset frase cuando se cierra el modal
    setWelcomeFrase(null);
    setWelcomeFraseLoading(false);
  }, []);

  useEffect(() => {
    const checkAuth = async () => {
      const isValid = await validateToken();
      if (isValid && (currentPage === 'home' || currentPage === 'login')) {
      setCurrentPage('dashboard');
      } else if (!isValid && !['home', 'login'].includes(currentPage)) {
      setCurrentPage('home');
    }
    };
    checkAuth();
  }, [currentPage, validateToken]);

  // Función para renderizar el contenido según la página
  const renderContent = () => {
    switch (currentPage) {
      case 'expedientes':
        return <Expedientes />;
      case 'notarial':
        return <Contratos />;
      case 'ala':
        return <ALA />;
      case 'contable':
        return <Contable />;
      // Normativa: deshabilitado hasta completar corpus de códigos fundamentales.
      // case 'normativa':
      //   return <Normativa />;
      case 'jurisprudencia':
        return <Jurisprudencia />;
      case 'urcdp':
        return <URCDP />;
      case 'investigacion-juridica':
        return <InvestigacionJuridica />;
      case 'casos':
        return <Casos />;
      case 'soporte':
        return <Soporte onNavigate={setCurrentPage} />;
      case 'indicadores':
        return <Indicadores onNavigate={setCurrentPage} />;
      case 'dashboard':
      default:
        return <Dashboard />;
    }
  };

  const token = localStorage.getItem('token');

  return (
    <ErrorBoundary>
      {isValidating ? (
        <PageLoader message="Verificando sesión..." fullscreen />
      ) : currentPage === 'home' ? (
        <>
          <Home onLoginSuccess={handleLoginSuccess} />
          <Toaster position="top-right" />
        </>
      ) : currentPage === 'login' ? (
        <>
          <Home onLoginSuccess={handleLoginSuccess} />
          <Toaster position="top-right" />
        </>
      ) : !token ? (
        <>
          <Home />
          <Toaster position="top-right" />
        </>
      ) : (
        <>
          <Suspense fallback={<PageLoader message="Cargando interfaz..." fullscreen />}>
            <Layout
              onNavigate={setCurrentPage}
              currentPage={currentPage}
              onNotarialToggle={() => setCurrentPage('notarial')}
              onALAToggle={() => setCurrentPage('ala')}
              onContableToggle={() => setCurrentPage('contable')}
              onCasosToggle={() => setCurrentPage('casos')}
              onNormativaToggle={() => setCurrentPage('normativa')}
              onJurisprudenciaToggle={() => setCurrentPage('jurisprudencia')}
              onURCDPToggle={() => setCurrentPage('urcdp')}
            >
              <Suspense fallback={<PageLoader message="Cargando página..." />}>
                {renderContent()}
              </Suspense>
            </Layout>
          </Suspense>
          <Toaster position="top-right" />
          {showWelcome ? (
            <Suspense fallback={null}>
              <WelcomeModal 
                isOpen={showWelcome} 
                onClose={handleCloseWelcome}
                frasePreCargada={welcomeFrase}
                fraseLoading={welcomeFraseLoading}
              />
            </Suspense>
          ) : null}
        </>
      )}
    </ErrorBoundary>
  );
}

export default App;
