import { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { supabase } from '../supabase';
import { IcoBack } from './Icons';

const MONTHLY_LIMIT = 20;
const API_BASE = import.meta.env.VITE_API_URL ?? '/api';

function startOfMonth() {
  const d = new Date();
  return new Date(d.getFullYear(), d.getMonth(), 1).toISOString();
}

function nextResetDate() {
  const d = new Date();
  const next = new Date(d.getFullYear(), d.getMonth() + 1, 1);
  return next.toLocaleDateString('es-CL', { day: 'numeric', month: 'long', year: 'numeric' });
}

function fmtDate(iso) {
  if (!iso) return null;
  return new Date(iso).toLocaleDateString('es-CL', { day: 'numeric', month: 'long', year: 'numeric' });
}

export default function ProfileScreen({ onBack, onPlans, subInfo: subInfoProp }) {
  const { user, logout } = useAuth();
  const [usage,   setUsage]   = useState(null);
  const [subInfo, setSubInfo] = useState(subInfoProp ?? null);
  const [cancelling, setCancelling] = useState(false);

  useEffect(() => {
    if (!user) return;
    // Cargar uso mensual
    supabase
      .from('analyses')
      .select('*', { count: 'exact', head: true })
      .eq('user_id', user.id)
      .gte('created_at', startOfMonth())
      .then(({ count }) => setUsage(count ?? 0));

    // Cargar estado de suscripción desde backend
    supabase.auth.getSession().then(({ data: { session } }) => {
      if (!session) return;
      fetch(`${API_BASE}/subscription/status`, {
        headers: { Authorization: `Bearer ${session.access_token}` },
      })
        .then(r => r.json())
        .then(d => setSubInfo(d))
        .catch(() => {});
    });
  }, [user]);

  const handleCancel = async () => {
    if (!confirm('¿Cancelar tu suscripción Pro? Mantendrás el acceso hasta el fin del período actual.')) return;
    setCancelling(true);
    try {
      const { data: { session } } = await supabase.auth.getSession();
      await fetch(`${API_BASE}/subscription/cancel`, {
        method:  'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
      });
      setSubInfo(prev => ({ ...prev, status: 'cancelled' }));
    } catch {
      // silently fail
    }
    setCancelling(false);
  };

  if (!user) return null;

  const meta    = user.user_metadata ?? {};
  const name    = meta.full_name || meta.name || user.email;
  const avatar  = meta.avatar_url || meta.picture;
  const isPro   = subInfo?.plan === 'pro' && subInfo?.status === 'active';
  const isExpired = subInfo?.status === 'expired';
  const pct     = usage !== null ? Math.min(100, Math.round((usage / MONTHLY_LIMIT) * 100)) : 0;
  const atLimit = !isPro && usage >= MONTHLY_LIMIT;
  const resetDate = nextResetDate();

  // Días restantes del plan Pro
  const daysLeft = (() => {
    if (!isPro || !subInfo?.current_period_end) return null;
    const diff = new Date(subInfo.current_period_end) - new Date();
    return Math.max(0, Math.ceil(diff / (1000 * 60 * 60 * 24)));
  })();

  return (
    <div className="profile-wrap fade-up">
      <button className="btn btn-ghost" onClick={onBack} style={{ alignSelf: 'flex-start' }}>
        <IcoBack /> Volver
      </button>

      <div className="profile-card">
        {avatar
          ? <img src={avatar} alt={name} className="profile-avatar" />
          : <div className="profile-avatar-init">{name?.[0]?.toUpperCase()}</div>
        }
        <div className="profile-info">
          <div className="profile-name">{name}</div>
          <div className="profile-email">{user.email}</div>
          {isPro
            ? <span className="plan-badge plan-badge--pro" style={{ marginTop: '8px', display: 'inline-flex' }}>✦ Plan Pro</span>
            : <span className="nav-pill" style={{ marginTop: '8px' }}>Plan Gratuito</span>
          }
        </div>
      </div>

      {/* Suscripción Pro activa */}
      {isPro && (
        <div className="usage-card">
          <div className="usage-head">
            <span className="usage-label">✦ Plan Pro activo</span>
            <span className="usage-count">Ilimitado</span>
          </div>
          {subInfo?.current_period_end && (
            <p className="usage-reset">Vence el {fmtDate(subInfo.current_period_end)}</p>
          )}
          {daysLeft !== null && daysLeft <= 7 && (
            <div className="renewal-warning">
              ⚠ Vence en {daysLeft} día{daysLeft !== 1 ? 's' : ''}.
              <button className="btn btn-primary" onClick={onPlans} style={{ marginTop: '8px', fontSize: '12px' }}>
                Renovar ahora
              </button>
            </div>
          )}
          <button
            className="btn btn-ghost"
            onClick={handleCancel}
            disabled={cancelling}
            style={{ marginTop: '12px', fontSize: '12px', color: 'var(--danger)', borderColor: 'var(--danger)' }}
          >
            {cancelling ? 'Cancelando…' : 'Cancelar suscripción'}
          </button>
        </div>
      )}

      {/* Plan expirado */}
      {isExpired && (
        <div className="usage-card" style={{ borderColor: 'oklch(62% 0.20 25 / 0.30)' }}>
          <p style={{ fontSize: '13px', color: 'var(--danger)', marginBottom: '10px' }}>
            Tu Plan Pro venció. Renuévalo para seguir con análisis ilimitados.
          </p>
          <button className="btn btn-primary" onClick={onPlans} style={{ fontSize: '13px' }}>
            Renovar Plan Pro →
          </button>
        </div>
      )}

      {/* Suscripción cancelada */}
      {subInfo?.status === 'cancelled' && (
        <div className="usage-card" style={{ borderColor: 'oklch(62% 0.20 25 / 0.30)' }}>
          <p style={{ fontSize: '13px', color: 'var(--danger)' }}>
            Suscripción cancelada.
            {subInfo.current_period_end
              ? ` Mantienes acceso Pro hasta el ${fmtDate(subInfo.current_period_end)}.`
              : ''}
          </p>
          <button className="btn btn-primary" onClick={onPlans} style={{ marginTop: '10px', fontSize: '13px' }}>
            Renovar suscripción
          </button>
        </div>
      )}

      {/* Uso mensual (solo para free) */}
      {!isPro && (
        <div className="usage-card">
          <div className="usage-head">
            <span className="usage-label">Análisis este mes</span>
            <span className="usage-count">{usage !== null ? usage : '—'} / {MONTHLY_LIMIT}</span>
          </div>
          <div className="prog-track" style={{ marginTop: '10px' }}>
            <div
              className="prog-fill"
              style={{
                width: `${pct}%`,
                background: atLimit ? 'var(--danger)' : undefined,
                transition: 'width 0.6s ease',
              }}
            />
          </div>
          {atLimit
            ? <p className="usage-warn">Límite alcanzado. Se reinicia el {resetDate}.</p>
            : <p className="usage-reset">Se reinicia el {resetDate}</p>
          }
          <button className="btn btn-primary" onClick={onPlans} style={{ marginTop: '12px', fontSize: '13px' }}>
            Ver Plan Pro →
          </button>
        </div>
      )}

      <button className="btn btn-ghost" onClick={logout}>
        Cerrar sesión
      </button>
    </div>
  );
}
