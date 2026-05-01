import { useState, useCallback, useEffect } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { supabase } from './supabase';
import Nav from './components/Nav';
import UploadScreen from './components/UploadScreen';
import AnalyzingScreen from './components/AnalyzingScreen';
import ResultsScreen from './components/ResultsScreen';
import ProfileScreen from './components/ProfileScreen';
import PlansScreen from './components/PlansScreen';
import AnonLimitScreen from './components/AnonLimitScreen';

const API_BASE = import.meta.env.VITE_API_URL ?? '/api';

function AppInner() {
  const { user, session } = useAuth();
  const [screen,  setScreen]  = useState('upload');
  const [file,    setFile]    = useState(null);
  const [result,  setResult]  = useState(null);
  const [error,   setError]   = useState(null);
  const [subInfo, setSubInfo] = useState(null); // {plan, status, current_period_end}

  // Cargar estado de suscripción cuando el usuario ya está autenticado
  useEffect(() => {
    if (!user || !session) return;
    supabase.auth.getSession().then(({ data: { session: s } }) => {
      if (!s) return;
      fetch(`${API_BASE}/subscription/status`, {
        headers: { Authorization: `Bearer ${s.access_token}` },
      })
        .then(r => r.json())
        .then(d => setSubInfo(d))
        .catch(() => {});
    });
  }, [user]);

  // Detectar retorno desde Flow (registro de tarjeta completado)
  useEffect(() => {
    const params  = new URLSearchParams(window.location.search);
    const flowTok = params.get('token');
    const pending = localStorage.getItem('dv_flow_pending');
    if (!flowTok || pending !== 'true') return;

    localStorage.removeItem('dv_flow_pending');
    window.history.replaceState({}, '', window.location.pathname);
    setScreen('confirming_sub');

    supabase.auth.getSession().then(({ data: { session: s } }) => {
      if (!s) { setScreen('upload'); return; }
      fetch(`${API_BASE}/subscription/confirm`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${s.access_token}` },
        body:    JSON.stringify({ token: flowTok }),
      })
        .then(r => r.json())
        .then(d => {
          if (d.plan === 'pro') {
            setSubInfo({ plan: 'pro', status: 'active' });
            setScreen('profile');
          } else {
            setScreen('upload');
          }
        })
        .catch(() => setScreen('upload'));
    });
  }, []);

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

  const handleAnonLimit = useCallback(() => setScreen('anon_limit'), []);
  const handleReset     = useCallback(() => {
    setFile(null); setResult(null); setError(null); setScreen('upload');
  }, []);

  const handleViewResult = useCallback(async (id) => {
    try {
      const { data: { session: s } } = await supabase.auth.getSession();
      const headers = s ? { Authorization: `Bearer ${s.access_token}` } : {};
      const r = await fetch(`${API_BASE}/result/${id}`, { headers });
      const data = await r.json();
      if (data && data.score !== undefined) {
        setResult(data);
        setFile({ name: data.filename });
        setScreen('results');
      }
    } catch {
      // silently fail
    }
  }, []);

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
      <Nav
        onHome={handleReset}
        onProfile={user ? () => setScreen('profile') : undefined}
        onPlans={() => setScreen('plans')}
      />
      <main className="main">
        {screen === 'confirming_sub' && (
          <div className="login-wrap fade-up">
            <div className="spinner" />
            <p style={{ color: 'var(--fg-2)', fontSize: '14px' }}>Activando tu Plan Pro…</p>
          </div>
        )}
        {screen === 'profile' && user && (
          <ProfileScreen onBack={handleReset} onPlans={() => setScreen('plans')} subInfo={subInfo} onViewResult={handleViewResult} />
        )}
        {screen === 'plans' && (
          <PlansScreen
            onBack={screen === 'profile' ? () => setScreen('profile') : handleReset}
            currentPlan={subInfo?.plan}
            currentStatus={subInfo?.status}
          />
        )}
        {screen === 'upload' && (
          <UploadScreen onStart={handleStart} onAnonLimit={handleAnonLimit} />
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
      </main>
      <footer className="footer">
        <span>© 2025 DocVerify — Verificación forense de documentos</span>
        <span>
          <a href="#" onClick={e => e.preventDefault()}>Privacidad</a>
          <span className="fsep">·</span>
          <a href="#" onClick={e => e.preventDefault()}>Términos de uso</a>
          <span className="fsep">·</span>
          <a href="#" onClick={e => e.preventDefault()}>Soporte</a>
        </span>
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppInner />
    </AuthProvider>
  );
}
