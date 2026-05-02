import { useState, useCallback, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { supabase } from './supabase';
import Nav from './components/Nav';
import UploadScreen from './components/UploadScreen';
import AnalyzingScreen from './components/AnalyzingScreen';
import ResultsScreen from './components/ResultsScreen';
import ProfileScreen from './components/ProfileScreen';
import PlansScreen from './components/PlansScreen';
import AnonLimitScreen from './components/AnonLimitScreen';
import LoginScreen from './components/LoginScreen';
import PrivacyScreen from './components/PrivacyScreen';
import TermsScreen from './components/TermsScreen';
import SupportScreen from './components/SupportScreen';
import LandingPage from './components/LandingPage';

const API_BASE = import.meta.env.VITE_API_URL ?? '/api';

function HomeRoute() {
  const location  = useLocation();
  const navigate  = useNavigate();
  const initState = location.state;

  const [screen, setScreen] = useState(initState?.screen || 'upload');
  const [file,   setFile]   = useState(initState?.file   || null);
  const [result, setResult] = useState(initState?.result || null);
  const [error,  setError]  = useState(null);

  // Clear router state so a refresh doesn't re-apply it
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
    setFile(null); setResult(null); setError(null); setScreen('upload');
  }, []);

  return (
    <>
      {screen === 'upload' && (
        <UploadScreen onStart={handleStart} onAnonLimit={() => setScreen('anon_limit')} />
      )}
      {screen === 'analyzing' && (
        <AnalyzingScreen file={file} onDone={handleDone} onError={handleError} />
      )}
      {screen === 'results' && (
        <ResultsScreen file={file} result={result} onReset={handleReset} />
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

function AppShell() {
  const { user, session } = useAuth();
  const navigate = useNavigate();
  const [confirming, setConfirming] = useState(false);

  // Detect return from Flow payment — runs once on mount
  useEffect(() => {
    const params  = new URLSearchParams(window.location.search);
    const flowTok = params.get('token');
    const pending = localStorage.getItem('dv_flow_pending');
    if (!flowTok || pending !== 'true') return;

    localStorage.removeItem('dv_flow_pending');
    window.history.replaceState({}, '', window.location.pathname);
    setConfirming(true);

    supabase.auth.getSession().then(({ data: { session: s } }) => {
      if (!s) { setConfirming(false); return; }
      fetch(`${API_BASE}/subscription/confirm`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${s.access_token}` },
        body:    JSON.stringify({ token: flowTok }),
      })
        .then(r => r.json())
        .then(d => { if (d.plan === 'pro') navigate('/perfil'); })
        .catch(() => {})
        .finally(() => setConfirming(false));
    });
  }, []); // eslint-disable-line

  // Spinner during auth hydration
  if (session === undefined) {
    return (
      <div className="shell">
        <main className="main" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div className="spinner" />
        </main>
      </div>
    );
  }

  return (
    <div className="shell">
      <Nav />
      <main className="main">
        {confirming ? (
          <div className="login-wrap fade-up">
            <div className="spinner" />
            <p style={{ color: 'var(--fg-2)', fontSize: '14px' }}>Activando tu Plan Pro…</p>
          </div>
        ) : (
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
        )}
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
