import { useState, useCallback, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { captureReturn, recoverFlow } from './flowRecovery';
import Nav from './components/Nav';
import UploadScreen from './components/UploadScreen';
import AnalyzingScreen from './components/AnalyzingScreen';
import ResultsScreen from './components/ResultsScreen';
import CompareUploadScreen from './components/CompareUploadScreen';
import CompareResultsScreen from './components/CompareResultsScreen';
import ProfileScreen from './components/ProfileScreen';
import PlansScreen from './components/PlansScreen';
import AnonLimitScreen from './components/AnonLimitScreen';
import LoginScreen from './components/LoginScreen';
import PrivacyScreen from './components/PrivacyScreen';
import TermsScreen from './components/TermsScreen';
import SupportScreen from './components/SupportScreen';
import LandingPage from './components/LandingPage';

const API_BASE = import.meta.env.VITE_API_URL ?? '/api';
const UNDER_CONSTRUCTION = true;

function UnderConstructionScreen() {
  return (
    <div className="construction-page fade-up">
      <div className="construction-bg" aria-hidden="true" />
      <section className="construction-card">
        <span className="construction-eyebrow">Mantenimiento programado</span>
        <h1>Estamos en modo construccion</h1>
        <p>
          DocVerify esta recibiendo mejoras de interfaz y rendimiento.
          Estamos trabajando para volver con una experiencia mas solida.
        </p>

        <div className="construction-points">
          <div className="construction-point">Mejoras en analisis y tiempos de respuesta</div>
          <div className="construction-point">Refuerzo de estabilidad en produccion</div>
          <div className="construction-point">Ajustes visuales de la experiencia principal</div>
        </div>

        <div className="construction-actions">
          <a className="btn btn-primary" href="mailto:soporte@docverify.cl">Contactar soporte</a>
          <span className="construction-note">Volvemos pronto. Gracias por la paciencia.</span>
        </div>
      </section>
    </div>
  );
}

/* ── Mode tab switcher ─────────────────────────────── */
function ModeTabs({ mode, onChange }) {
  return (
    <div className="mode-tabs">
      <button
        className={`mode-tab${mode === 'analyze' ? ' mode-tab--active' : ''}`}
        onClick={() => onChange('analyze')}
      >
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        Analizar documento
      </button>
      <button
        className={`mode-tab${mode === 'compare' ? ' mode-tab--active' : ''}`}
        onClick={() => onChange('compare')}
      >
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M8 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h3"/><path d="M16 3h3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-3"/>
          <line x1="12" y1="3" x2="12" y2="21"/>
        </svg>
        Comparar versiones
        <span className="mode-tab-badge">Pro</span>
      </button>
    </div>
  );
}

/* ── Home route — maneja modo analizar + comparar ── */
function HomeRoute() {
  const location  = useLocation();
  const navigate  = useNavigate();
  const initState = location.state;

  const [mode,       setMode]       = useState('analyze');
  const [screen,     setScreen]     = useState(initState?.screen || 'upload');
  const [file,       setFile]       = useState(initState?.file   || null);
  const [result,     setResult]     = useState(initState?.result || null);
  const [error,      setError]      = useState(null);
  const [comparison, setComparison] = useState(null);

  useEffect(() => {
    if (initState) navigate('/', { replace: true, state: null });
  }, []); // eslint-disable-line

  const handleStart = useCallback((f) => {
    setFile(f); setError(null); setScreen('analyzing');
  }, []);

  const handleDone = useCallback((r) => {
    setResult(r); setScreen('results');
  }, []);

  const handleError = useCallback((msg) => {
    if (typeof msg === 'string' && msg.startsWith('ANON_LIMIT:')) {
      setScreen('anon_limit');
    } else {
      setError(msg); setScreen('error');
    }
  }, []);

  const handleReset = useCallback(() => {
    setFile(null); setResult(null); setError(null);
    setComparison(null); setScreen('upload');
  }, []);

  const handleCompare = useCallback((data) => {
    setComparison(data); setScreen('compare_results');
  }, []);

  const handleModeChange = (m) => {
    setMode(m);
    setFile(null); setResult(null); setComparison(null); setError(null);
    setScreen(m === 'compare' ? 'compare_upload' : 'upload');
  };

  const showTabs = screen === 'upload' || screen === 'compare_upload';

  return (
    <>
      {showTabs && <ModeTabs mode={mode} onChange={handleModeChange} />}

      {screen === 'upload' && (
        <UploadScreen onStart={handleStart} onAnonLimit={() => setScreen('anon_limit')} />
      )}
      {screen === 'analyzing' && (
        <AnalyzingScreen file={file} onDone={handleDone} onError={handleError} />
      )}
      {screen === 'results' && (
        <ResultsScreen file={file} result={result} onReset={handleReset} />
      )}
      {screen === 'compare_upload' && (
        <CompareUploadScreen onCompare={handleCompare} />
      )}
      {screen === 'compare_results' && comparison && (
        <CompareResultsScreen comparison={comparison} onReset={handleReset} />
      )}
      {screen === 'anon_limit' && (
        <AnonLimitScreen onBack={handleReset} />
      )}
      {screen === 'error' && (
        <div className="error-wrap fade-up">
          <h2>Error en el análisis</h2>
          <p>{error || 'No se pudo completar el análisis del documento.'}</p>
          <button className="btn btn-ghost" onClick={handleReset}>← Volver al inicio</button>
        </div>
      )}
    </>
  );
}

/* ── AppShell ── */
function AppShell() {
  const { user, session } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [recovery, setRecovery] = useState('idle');
  const [attempt, setAttempt] = useState(0);
  const isPublicLanding = !user && location.pathname === '/';

  useEffect(() => {
    let current = true;
    try {
      captureReturn();
    } catch {
      setRecovery('pending');
      return;
    }
    if (session === undefined) return;
    recoverFlow(session, API_BASE).then(result => {
      if (!current) return;
      setRecovery(result);
      if (result === 'active') navigate('/perfil', { replace: true });
    });
    return () => { current = false; };
  }, [session, attempt, navigate]);

  if (session === undefined) {
    return (
      <div className="shell">
        <main className="main" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" />
        </main>
      </div>
    );
  }

  const notice = ['login', 'mismatch', 'pending', 'checking'].includes(recovery) && (
    <section className="flow-notice" role="status">
      <p>{recovery === 'login' && UNDER_CONSTRUCTION ? 'Tu pago está pendiente de verificación. No repitas el pago. Contacta a soporte si necesitas ayuda.'
        : recovery === 'login' ? 'Vuelve a iniciar sesión con la cuenta que usaste para pagar.'
        : recovery === 'mismatch' ? 'Para comprobar el pago, usa la cuenta con la que lo iniciaste.'
        : recovery === 'checking' ? 'Consultando el estado de tu plan…'
        : 'Aún no podemos verificar tu plan. No repitas el pago. Si el problema continúa, contacta a soporte.'}</p>
      {recovery === 'login' && !UNDER_CONSTRUCTION && location.pathname !== '/login' &&
        <button className="btn btn-primary" onClick={() => navigate('/login')}>Iniciar sesión</button>}
      {recovery === 'pending' && (
        <button className="btn btn-primary" onClick={() => {
          setRecovery('checking');
          setAttempt(n => n + 1);
        }}>Consultar estado</button>
      )}
    </section>
  );

  if (UNDER_CONSTRUCTION) {
    return <>{notice}<UnderConstructionScreen /></>;
  }

  return (
    <div className="shell">
      <Nav />
      {notice}
      <main className={`main${isPublicLanding ? ' main--landing' : ''}`}>
          <Routes>
            <Route path="/"       element={user ? <HomeRoute /> : <LandingPage />} />
            <Route path="/app"    element={<HomeRoute />} />
            <Route path="/perfil" element={user ? <ProfileScreen /> : <Navigate to="/login" replace />} />
            <Route path="/planes" element={<PlansScreen />} />
            <Route path="/login"      element={user ? <Navigate to="/perfil" replace /> : <LoginScreen />} />
            <Route path="/privacidad" element={<PrivacyScreen />} />
            <Route path="/terminos"   element={<TermsScreen />} />
            <Route path="/soporte"    element={<SupportScreen />} />
            <Route path="*"           element={<Navigate to="/" replace />} />
          </Routes>
      </main>
      <footer className="footer">
        <span>
          © 2025{' '}
          <a href="https://cristiandev.cl" target="_blank" rel="noopener noreferrer" style={{ color: 'var(--accent)' }}>
            CristianDev
          </a>
          {' '}· DocVerify
        </span>
        <span>
          <a href="/privacidad" onClick={e => { e.preventDefault(); navigate('/privacidad'); }}>Privacidad</a>
          <span className="fsep">·</span>
          <a href="/terminos" onClick={e => { e.preventDefault(); navigate('/terminos'); }}>Términos de uso</a>
          <span className="fsep">·</span>
          <a href="/soporte" onClick={e => { e.preventDefault(); navigate('/soporte'); }}>Soporte</a>
        </span>
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppShell />
      </BrowserRouter>
    </AuthProvider>
  );
}
