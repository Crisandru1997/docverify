import { supabase } from '../supabase';
import { IcoShield } from './Icons';

function GoogleIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true" style={{ flexShrink: 0 }}>
      <path fill="#4285F4" d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844c-.209 1.125-.843 2.078-1.796 2.717v2.258h2.908C16.658 14.015 17.64 11.708 17.64 9.2z"/>
      <path fill="#34A853" d="M9 18c2.43 0 4.467-.806 5.956-2.184l-2.908-2.258c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332C2.438 15.983 5.482 18 9 18z"/>
      <path fill="#FBBC05" d="M3.964 10.707c-.18-.54-.282-1.117-.282-1.707s.102-1.167.282-1.707V4.961H.957C.347 6.174 0 7.548 0 9s.348 2.826.957 4.039l3.007-2.332z"/>
      <path fill="#EA4335" d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0 5.482 0 2.438 2.017.957 4.961L3.964 7.293C4.672 5.163 6.656 3.58 9 3.58z"/>
    </svg>
  );
}

const BENEFITS = [
  '20 análisis por mes, con reset automático',
  'Historial de todos tus documentos verificados',
  'Sin costo — plan gratuito para siempre',
  'Próximamente: plan Pro con análisis ilimitados',
];

export default function AnonLimitScreen({ onBack }) {
  const handleGoogleLogin = async () => {
    await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: { redirectTo: window.location.origin },
    });
  };

  return (
    <div className="anon-limit-wrap fade-up">
      <div className="login-logo">
        <IcoShield />
        <span className="logo-text">Doc<em>Verify</em></span>
      </div>

      <div className="login-card" style={{ width: '100%' }}>
        <h1 className="login-title">Agotaste tus análisis gratuitos</h1>
        <p className="login-sub">
          Registrarte es gratis y desbloquea muchos más análisis cada mes.
        </p>

        <ul className="anon-limit-benefits">
          {BENEFITS.map((b) => (
            <li key={b}>
              <span className="alb-check">✓</span>
              <span>{b}</span>
            </li>
          ))}
        </ul>

        <button className="btn-google" onClick={handleGoogleLogin}>
          <GoogleIcon />
          Registrarse con Google — es gratis
        </button>

        <button
          className="btn btn-ghost"
          onClick={onBack}
          style={{ width: '100%', justifyContent: 'center' }}
        >
          ← Volver al inicio
        </button>
      </div>
    </div>
  );
}
