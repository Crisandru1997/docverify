import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { supabase } from '../supabase';
import { IcoBack } from './Icons';

const API_BASE = import.meta.env.VITE_API_URL ?? '/api';

const FREE_FEATURES = [
  '20 análisis de documentos por mes',
  'Detección de manipulación digital',
  'Análisis de metadatos y EXIF',
  'Informe descargable en .txt',
  'Historial guardado en tu cuenta',
];

const PRO_FEATURES = [
  'Análisis ilimitados sin restricciones',
  'Todo lo del plan gratuito incluido',
  'Detección de IA (Veryfi)',
  'Soporte prioritario',
  'Acceso anticipado a nuevas funciones',
];

export default function PlansScreen() {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [subInfo,     setSubInfo]     = useState(null);
  const [subLoading,  setSubLoading]  = useState(true);
  const [loading,     setLoading]     = useState(false);
  const [error,       setError]       = useState(null);

  useEffect(() => {
    if (!user) { setSubLoading(false); return; }
    supabase.auth.getSession().then(({ data: { session } }) => {
      if (!session) { setSubLoading(false); return; }
      fetch(`${API_BASE}/subscription/status`, {
        headers: { Authorization: `Bearer ${session.access_token}` },
      })
        .then(r => r.json())
        .then(d => setSubInfo(d))
        .catch(() => {})
        .finally(() => setSubLoading(false));
    });
  }, [user]);

  const isPro = subInfo?.plan === 'pro' && subInfo?.status === 'active';

  const handleSubscribe = async () => {
    if (!user) { navigate('/login'); return; }
    setLoading(true);
    setError(null);
    try {
      const { data: { session } } = await supabase.auth.getSession();
      const res  = await fetch(`${API_BASE}/subscription/start`, {
        method:  'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Error al iniciar suscripción');
      localStorage.setItem('dv_flow_pending', 'true');
      window.location.href = data.redirect_url;
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  };

  return (
    <div className="plans-wrap fade-up">
      <button className="btn btn-ghost" onClick={() => navigate(-1)} style={{ alignSelf: 'flex-start' }}>
        <IcoBack /> Volver
      </button>

      <div className="plans-hdr">
        <h1 className="plans-title">Elige tu plan</h1>
        <p className="plans-sub">Empieza gratis. Actualiza cuando lo necesites.</p>
      </div>

      <div className="plans-grid">
        {/* Plan Gratuito */}
        <div className={`plan-card${!subLoading && !isPro ? ' plan-card--current' : ''}`}>
          {!subLoading && !isPro && (
            <span className="plan-badge plan-badge--current">Tu plan actual</span>
          )}
          <div className="plan-name">Gratuito</div>
          <div className="plan-price">
            <span className="plan-amount">$0</span>
            <span className="plan-period">/ mes</span>
          </div>
          <ul className="plan-features">
            {FREE_FEATURES.map(f => (
              <li key={f}><span className="pf-check pf-check--ok">✓</span>{f}</li>
            ))}
          </ul>
          <button className="btn btn-ghost plan-btn" disabled>
            {!subLoading && isPro ? 'Plan anterior' : 'Plan actual'}
          </button>
        </div>

        {/* Plan Pro */}
        <div className={`plan-card plan-card--pro${!subLoading && isPro ? ' plan-card--current' : ''}`}>
          {!subLoading && (
            <span className="plan-badge plan-badge--pro">
              {isPro ? 'Tu plan actual' : 'Recomendado'}
            </span>
          )}
          <div className="plan-name">Pro</div>
          <div className="plan-price">
            <span className="plan-amount">$9.990</span>
            <span className="plan-period"> CLP / mes</span>
          </div>
          <ul className="plan-features">
            {PRO_FEATURES.map(f => (
              <li key={f}><span className="pf-check pf-check--pro">✓</span>{f}</li>
            ))}
          </ul>
          {subLoading ? (
            <button className="btn btn-primary plan-btn" disabled>
              <div className="spinner" style={{ width: '14px', height: '14px' }} />
            </button>
          ) : isPro ? (
            <button className="btn btn-ghost plan-btn" disabled>Activo</button>
          ) : (
            <button
              className="btn btn-primary plan-btn"
              onClick={handleSubscribe}
              disabled={loading}
            >
              {loading ? 'Redirigiendo…' : user ? 'Suscribirse →' : 'Iniciar sesión para suscribirte →'}
            </button>
          )}
        </div>
      </div>

      {error && (
        <p style={{ color: 'var(--danger)', fontSize: '13px', textAlign: 'center', marginTop: '8px' }}>
          {error}
        </p>
      )}

      <p className="plans-footer-note">
        Pago seguro procesado por Flow · Cancela cuando quieras desde tu perfil
      </p>
    </div>
  );
}
