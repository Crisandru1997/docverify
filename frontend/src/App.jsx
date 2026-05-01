import { useState, useCallback } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import Nav from './components/Nav';
import UploadScreen from './components/UploadScreen';
import AnalyzingScreen from './components/AnalyzingScreen';
import ResultsScreen from './components/ResultsScreen';
import ProfileScreen from './components/ProfileScreen';
import AnonLimitScreen from './components/AnonLimitScreen';

function AppInner() {
  const { user, session } = useAuth();
  const [screen, setScreen] = useState('upload');
  const [file,   setFile]   = useState(null);
  const [result, setResult] = useState(null);
  const [error,  setError]  = useState(null);

  const handleStart = useCallback((f) => {
    setFile(f);
    setError(null);
    setScreen('analyzing');
  }, []);

  const handleDone = useCallback((r) => {
    setResult(r);
    setScreen('results');
  }, []);

  const handleError = useCallback((msg) => {
    if (typeof msg === 'string' && msg.startsWith('ANON_LIMIT:')) {
      setScreen('anon_limit');
    } else {
      setError(msg);
      setScreen('error');
    }
  }, []);

  const handleAnonLimit = useCallback(() => {
    setScreen('anon_limit');
  }, []);

  const handleReset = useCallback(() => {
    setFile(null);
    setResult(null);
    setError(null);
    setScreen('upload');
  }, []);

  // Supabase todavía hidratando la sesión — evita flash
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
      <Nav onHome={handleReset} onProfile={user ? () => setScreen('profile') : undefined} />
      <main className="main">
        {screen === 'profile' && user && (
          <ProfileScreen onBack={handleReset} />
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
