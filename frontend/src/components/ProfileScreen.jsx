import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { supabase } from '../supabase';

const MONTHLY_LIMIT = 20;
const API_BASE = import.meta.env.VITE_API_URL ?? '/api';

function startOfMonth() {
  const d = new Date();
  return new Date(d.getFullYear(), d.getMonth(), 1).toISOString();
}

function nextResetDate() {
  const d    = new Date();
  const next = new Date(d.getFullYear(), d.getMonth() + 1, 1);
  return next.toLocaleDateString('es-CL', { day: 'numeric', month: 'long', year: 'numeric' });
}

function fmtDate(iso) {
  if (!iso) return null;
  return new Date(iso).toLocaleDateString('es-CL', { day: 'numeric', month: 'long', year: 'numeric' });
}

function fmtDateShort(iso) {
  if (!iso) return '';
  return new Date(iso).toLocaleDateString('es-CL', { day: 'numeric', month: 'short', year: 'numeric' });
}

function fmtAmount(amount, currency = 'CLP') {
  return new Intl.NumberFormat('es-CL', { style: 'currency', currency, minimumFractionDigits: 0 }).format(amount);
}

function scoreColor(score) {
  if (score >= 80) return 'var(--success)';
  if (score >= 60) return 'var(--warning)';
  return 'var(--danger)';
}

function scoreBg(score) {
  if (score >= 80) return 'var(--success-bg)';
  if (score >= 60) return 'var(--warning-bg)';
  return 'var(--danger-bg)';
}

function ChevronRight() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ color: 'var(--muted)', flexShrink: 0 }}>
      <polyline points="9 18 15 12 9 6" />
    </svg>
  );
}

export default function ProfileScreen() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [usage,      setUsage]      = useState(null);
  const [subInfo,    setSubInfo]    = useState(null);
  const [subLoading, setSubLoading] = useState(true);
  const [cancelling, setCancelling] = useState(false);
  const [history,    setHistory]    = useState(null);
  const [payments,   setPayments]   = useState(null);
  const [viewingId,  setViewingId]  = useState(null);

  useEffect(() => {
    if (!user) return;

    supabase
      .from('analyses')
      .select('*', { count: 'exact', head: true })
      .eq('user_id', user.id)
      .gte('created_at', startOfMonth())
      .then(({ count }) => setUsage(count ?? 0));

    supabase
      .from('analyses')
      .select('id, filename, filetype, score, created_at')
      .eq('user_id', user.id)
      .order('created_at', { ascending: false })
      .limit(15)
      .then(({ data }) => setHistory(data ?? []));

    supabase
      .from('payments')
      .select('id, amount, currency, status, description, created_at')
      .eq('user_id', user.id)
      .order('created_at', { ascending: false })
      .limit(20)
      .then(({ data }) => setPayments(data ?? []));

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
  }, [user]); // eslint-disable-line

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

  const handleViewResult = async (id) => {
    setViewingId(id);
    try {
      const { data: { session } } = await supabase.auth.getSession();
      const headers = session ? { Authorization: `Bearer ${session.access_token}` } : {};
      const r    = await fetch(`${API_BASE}/result/${id}`, { headers });
      const data = await r.json();
      if (data?.score !== undefined) {
        navigate('/', { state: { screen: 'results', result: data, file: { name: data.filename } } });
      }
    } catch {
      // silently fail
    }
    setViewingId(null);
  };

  if (!user) return null;

  const meta      = user.user_metadata ?? {};
  const name      = meta.full_name || meta.name || user.email;
  const avatar    = meta.avatar_url || meta.picture;
  const isPro     = !subLoading && subInfo?.plan === 'pro'     && subInfo?.status === 'active';
  const isEmpresa = !subLoading && subInfo?.plan === 'empresa' && subInfo?.status === 'active';
  const isExpired = !subLoading && subInfo?.status === 'expired';
  const pct       = usage !== null ? Math.min(100, Math.round((usage / MONTHLY_LIMIT) * 100)) : 0;
  const atLimit   = !isPro && !isEmpresa && usage >= MONTHLY_LIMIT;
  const resetDate = nextResetDate();

  const barColor = atLimit
    ? 'var(--danger)'
    : pct >= 75
      ? 'var(--warning)'
      : undefined;

  const daysLeft = (() => {
    if (!isPro || !subInfo?.current_period_end) return null;
    const diff = new Date(subInfo.current_period_end) - new Date();
    return Math.max(0, Math.ceil(diff / (1000 * 60 * 60 * 24)));
  })();

  const showPayments = (!subLoading && isPro) || (payments !== null && payments.length > 0);

  return (
    <div className="profile-wrap fade-up">

      {/* ── Header: avatar + datos de usuario ── */}
      <div className="profile-card">
        {avatar
          ? <img src={avatar} alt={name} className="profile-avatar" />
          : <div className="profile-avatar-init">{name?.[0]?.toUpperCase()}</div>
        }
        <div className="profile-info">
          <div className="profile-name">{name}</div>
          <div className="profile-email">{user.email}</div>
          {subLoading
            ? <span className="plan-badge-loading" style={{ marginTop: '8px' }} />
            : isEmpresa
              ? <span className="plan-badge plan-badge--empresa" style={{ marginTop: '8px', display: 'inline-flex' }}>✦ Plan Empresa</span>
              : isPro
                ? <span className="plan-badge plan-badge--pro" style={{ marginTop: '8px', display: 'inline-flex' }}>✦ Plan Pro</span>
                : <span className="nav-pill" style={{ marginTop: '8px' }}>Plan Gratuito</span>
          }
        </div>
      </div>

      {/* ── Layout 2 columnas ── */}
      <div className="profile-layout">

        {/* Columna izquierda: plan + uso + sesión */}
        <div className="profile-col">

          {/* Skeleton mientras carga el plan */}
          {subLoading && (
            <div className="usage-card">
              <div className="skeleton-line" style={{ width: '60%', height: '14px', marginBottom: '10px' }} />
              <div className="skeleton-line" style={{ width: '40%', height: '11px' }} />
            </div>
          )}

          {/* Plan Empresa activo */}
          {!subLoading && isEmpresa && (
            <div className="usage-card">
              <div className="usage-head">
                <span className="usage-label">✦ Plan Empresa activo</span>
                <span className="usage-count">Ilimitado</span>
              </div>
              {subInfo?.current_period_end && (
                <p className="usage-reset">Vence el {fmtDate(subInfo.current_period_end)}</p>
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

          {/* Plan Pro activo */}
          {!subLoading && isPro && (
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
                  <button className="btn btn-primary" onClick={() => navigate('/planes')} style={{ marginTop: '8px', fontSize: '12px' }}>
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
          {!subLoading && isExpired && (
            <div className="usage-card" style={{ borderColor: 'oklch(62% 0.20 25 / 0.30)' }}>
              <p style={{ fontSize: '13px', color: 'var(--danger)', marginBottom: '10px' }}>
                Tu Plan Pro venció. Renuévalo para seguir con análisis ilimitados.
              </p>
              <button className="btn btn-primary" onClick={() => navigate('/planes')} style={{ fontSize: '13px' }}>
                Renovar Plan Pro →
              </button>
            </div>
          )}

          {/* Suscripción cancelada */}
          {!subLoading && subInfo?.status === 'cancelled' && (
            <div className="usage-card" style={{ borderColor: 'oklch(62% 0.20 25 / 0.30)' }}>
              <p style={{ fontSize: '13px', color: 'var(--danger)' }}>
                Suscripción cancelada.
                {subInfo.current_period_end
                  ? ` Mantienes acceso Pro hasta el ${fmtDate(subInfo.current_period_end)}.`
                  : ''}
              </p>
              <button className="btn btn-primary" onClick={() => navigate('/planes')} style={{ marginTop: '10px', fontSize: '13px' }}>
                Renovar suscripción
              </button>
            </div>
          )}

          {/* Uso mensual — solo Free */}
          {!subLoading && !isPro && !isEmpresa && (
            <div className="usage-card">
              <div className="usage-head">
                <span className="usage-label">Análisis este mes</span>
                <span className="usage-count">{usage !== null ? usage : '—'} / {MONTHLY_LIMIT}</span>
              </div>
              <div className="prog-track" style={{ marginTop: '10px' }}>
                <div
                  className="prog-fill"
                  style={{ width: `${pct}%`, background: barColor, transition: 'width 0.6s ease' }}
                />
              </div>
              {atLimit
                ? <p className="usage-warn">Límite alcanzado. Se reinicia el {resetDate}.</p>
                : pct >= 75
                  ? <p className="usage-warn" style={{ color: 'var(--warning)' }}>
                      {MONTHLY_LIMIT - usage} análisis restantes · Reinicia el {resetDate}.
                    </p>
                  : <p className="usage-reset">Se reinicia el {resetDate}</p>
              }
              <button className="btn btn-primary" onClick={() => navigate('/planes')} style={{ marginTop: '12px', fontSize: '13px' }}>
                Ver Plan Pro →
              </button>
            </div>
          )}

          <button className="btn btn-ghost" onClick={logout} style={{ justifyContent: 'center' }}>
            Cerrar sesión
          </button>
        </div>

        {/* Columna derecha: historial documentos + pagos */}
        <div className="profile-col">

          {/* Historial de análisis */}
          <div className="usage-card">
            <div className="usage-head" style={{ marginBottom: '14px' }}>
              <span className="usage-label">Historial de análisis</span>
              {history !== null && (
                <span className="usage-count">
                  {history.length} {history.length === 1 ? 'doc.' : 'docs.'}
                </span>
              )}
            </div>

            {history === null && (
              <div style={{ display: 'flex', justifyContent: 'center', padding: '16px 0' }}>
                <div className="spinner" style={{ width: '20px', height: '20px' }} />
              </div>
            )}

            {history !== null && history.length === 0 && (
              <p style={{ fontSize: '13px', color: 'var(--muted)', textAlign: 'center', padding: '12px 0' }}>
                Aún no has analizado ningún documento.
              </p>
            )}

            {history !== null && history.length > 0 && (
              <div className="hist-list">
                {history.map(item => (
                  <button
                    key={item.id}
                    className="hist-item"
                    onClick={() => handleViewResult(item.id)}
                    disabled={viewingId === item.id}
                  >
                    <div className="hist-main">
                      <span className="hist-name" title={item.filename}>{item.filename}</span>
                      <span className="hist-meta">
                        {item.filetype ?? '—'} · {fmtDateShort(item.created_at)}
                      </span>
                    </div>
                    <div className="hist-right">
                      {viewingId === item.id
                        ? <div className="spinner" style={{ width: '16px', height: '16px', flexShrink: 0 }} />
                        : (
                          <span
                            className="hist-score"
                            style={{ color: scoreColor(item.score), background: scoreBg(item.score) }}
                          >
                            {item.score}
                          </span>
                        )
                      }
                      <ChevronRight />
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Historial de pagos */}
          {showPayments && (
            <div className="usage-card">
              <div className="usage-head" style={{ marginBottom: '14px' }}>
                <span className="usage-label">Historial de pagos</span>
              </div>

              {payments === null && (
                <div style={{ display: 'flex', justifyContent: 'center', padding: '16px 0' }}>
                  <div className="spinner" style={{ width: '20px', height: '20px' }} />
                </div>
              )}

              {payments !== null && payments.length === 0 && (
                <p style={{ fontSize: '13px', color: 'var(--muted)', textAlign: 'center', padding: '12px 0' }}>
                  Sin pagos registrados.
                </p>
              )}

              {payments !== null && payments.length > 0 && (
                <div className="pay-list">
                  {payments.map(p => (
                    <div key={p.id} className="pay-item">
                      <div className="pay-main">
                        <span className="pay-desc">{p.description || 'DocVerify Plan Pro'}</span>
                        <span className="pay-date">{fmtDateShort(p.created_at)}</span>
                      </div>
                      <div className="pay-right">
                        <span className="pay-amount">{fmtAmount(p.amount, p.currency)}</span>
                        <span
                          className="pay-status"
                          style={{
                            color:      p.status === 'paid' ? 'var(--success)' : p.status === 'failed' ? 'var(--danger)' : 'var(--warning)',
                            background: p.status === 'paid' ? 'var(--success-bg)' : p.status === 'failed' ? 'var(--danger-bg)' : 'var(--warning-bg)',
                          }}
                        >
                          {p.status === 'paid' ? 'Pagado' : p.status === 'failed' ? 'Fallido' : 'Pendiente'}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

        </div>
      </div>
    </div>
  );
}
