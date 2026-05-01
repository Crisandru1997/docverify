import { useState, useCallback } from 'react';
import Nav from './components/Nav';
import UploadScreen from './components/UploadScreen';
import AnalyzingScreen from './components/AnalyzingScreen';
import ResultsScreen from './components/ResultsScreen';

export default function App() {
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
    setError(msg);
    setScreen('error');
  }, []);

  const handleReset = useCallback(() => {
    setFile(null);
    setResult(null);
    setError(null);
    setScreen('upload');
  }, []);

  return (
    <div className="shell">
      <Nav onHome={handleReset} />
      <main className="main">
        {screen === 'upload' && (
          <UploadScreen onStart={handleStart} />
        )}
        {screen === 'analyzing' && (
          <AnalyzingScreen file={file} onDone={handleDone} onError={handleError} />
        )}
        {screen === 'results' && (
          <ResultsScreen file={file} result={result} onReset={handleReset} />
        )}
        {screen === 'error' && (
          <div className="error-wrap fade-up">
            <h2>Error en el análisis</h2>
            <p>{error || 'No se pudo completar el análisis del documento. Verifica que el backend esté en ejecución.'}</p>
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
