import { useState, useEffect, useCallback, lazy, Suspense } from 'react';
import Home from './pages/Home';
import axiosClient from './services/api/axiosClient';
import Layout from './components/layout/Layout';
import { Toaster } from 'react-hot-toast';
import WelcomeModal from './components/modals/WelcomeModal';
import ErrorBoundary from './components/shared/ErrorBoundary';

const Dashboard = lazy(() => import('./pages/Dashboard'));
const Soporte = lazy(() => import('./pages/Soporte'));
const Indicadores = lazy(() => import('./pages/Indicadores'));
const Expedientes = lazy(() => import('./pages/Expedientes'));
const Contratos = lazy(() => import('./pages/Contratos'));
const Casos = lazy(() => import('./pages/Casos'));
const ALA = lazy(() => import('./pages/ALA'));
const Contable = lazy(() => import('./pages/Contable'));
const Operaciones = lazy(() => import('./pages/Operaciones'));
const CFOAI = lazy(() => import('./pages/CFOAI'));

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
      case 'casos':
        return <Casos />;
      case 'operaciones':
        return <Operaciones />;
      case 'cfo':
        return <CFOAI />;
      case 'soporte':
        return <Soporte onNavigate={setCurrentPage} />;
      case 'indicadores':
        return <Indicadores onNavigate={setCurrentPage} />;
      case 'dashboard':
      default:
        return <Dashboard onNavigate={setCurrentPage} />;
    }
  };

  const fallback = (
    <div className="flex items-center justify-center h-screen">
      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-accent"></div>
    </div>
  );

  const token = localStorage.getItem('token');

  return (
    <ErrorBoundary>
      {isValidating ? (
        <div className="min-h-screen bg-bg flex items-center justify-center">
          <div className="text-text-muted">Verificando sesión...</div>
        </div>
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
          <Layout
            onNavigate={setCurrentPage}
            currentPage={currentPage}
            onNotarialToggle={() => setCurrentPage('notarial')}
            onALAToggle={() => setCurrentPage('ala')}
            onContableToggle={() => setCurrentPage('contable')}
            onCasosToggle={() => setCurrentPage('casos')}
          >
            <Suspense fallback={fallback}>
              {renderContent()}
            </Suspense>
          </Layout>
          <Toaster position="top-right" />
          <WelcomeModal 
            isOpen={showWelcome} 
            onClose={handleCloseWelcome}
            frasePreCargada={welcomeFrase}
            fraseLoading={welcomeFraseLoading}
          />
        </>
      )}
    </ErrorBoundary>
  );
}

export default App;
