import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { supabase } from '../supabase';
import { beginFlow } from '../flowRecovery';
import { IcoBack } from './Icons';

const API_BASE = import.meta.env.VITE_API_URL ?? '/api';

const FREE_FEATURES = [
  '20 análisis de documentos por mes',
  'Detección de manipulación digital',
  'Análisis de metadatos y EXIF',
  'Informe descargable en PDF',
  'Historial guardado en tu cuenta',
];

const PRO_FEATURES = [
  'Análisis ilimitados sin restricciones',
  'Comparación entre versiones de documentos',
  'Detección de fraude con IA (Veryfi)',
  'Todo lo del plan gratuito incluido',
  'Soporte prioritario',
];

const EMPRESA_FEATURES = [
  'Todo lo del plan Pro incluido',
  'Hasta 5 usuarios con la misma cuenta',
  'Análisis ilimitados para todos los usuarios',
  'Informes PDF con logo de la empresa',
  'Historial de análisis por usuario',
  'Soporte prioritario por email',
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

  const isPro     = subInfo?.plan === 'pro'     && subInfo?.status === 'active';
  const isEmpresa = subInfo?.plan === 'empresa' && subInfo?.status === 'active';
  const isActive  = isPro || isEmpresa;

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
      await beginFlow(session.user.id, data.redirect_url);
      window.location.href = data.redirect_url;
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  };

  return (
    <div className="plans-wrap plans-wrap--wide fade-up">
      <button className="btn btn-ghost" onClick={() => navigate(-1)} style={{ alignSelf: 'flex-start' }}>
        <IcoBack /> Volver
      </button>

      <div className="plans-hdr">
        <h1 className="plans-title">Elige tu plan</h1>
        <p className="plans-sub">Empieza gratis. Actualiza cuando lo necesites.</p>
      </div>

      <div className="plans-grid plans-grid--three">

        {/* Plan Gratuito */}
        <div className={`plan-card${!subLoading && !isActive ? ' plan-card--current' : ''}`}>
          {!subLoading && !isActive && (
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
            {!subLoading && isActive ? 'Plan anterior' : 'Plan actual'}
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
              <span className="plan-btn-spinner" aria-hidden="true" />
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

        {/* Plan Empresa */}
        <div className={`plan-card plan-card--empresa${!subLoading && isEmpresa ? ' plan-card--current' : ''}`}>
          {!subLoading && (
            <span className="plan-badge plan-badge--empresa">
              {isEmpresa ? 'Tu plan actual' : 'Empresas'}
            </span>
          )}
          <div className="plan-name">Empresa</div>
          <div className="plan-price">
            <span className="plan-amount">$49.990</span>
            <span className="plan-period"> CLP / mes</span>
          </div>
          <ul className="plan-features">
            {EMPRESA_FEATURES.map(f => (
              <li key={f}><span className="pf-check pf-check--empresa">✓</span>{f}</li>
            ))}
          </ul>
          {subLoading ? (
            <button className="btn btn-ghost plan-btn" disabled>
              <span className="plan-btn-spinner" aria-hidden="true" />
            </button>
          ) : isEmpresa ? (
            <button className="btn btn-ghost plan-btn" disabled>Activo</button>
          ) : (
            <button
              className="btn btn-ghost plan-btn"
              onClick={() => navigate('/soporte')}
            >
              Contactar para activar →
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
