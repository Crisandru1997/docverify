import { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { supabase } from '../supabase';
import { IcoBack } from './Icons';

const MONTHLY_LIMIT = 10;

function startOfMonth() {
  const d = new Date();
  return new Date(d.getFullYear(), d.getMonth(), 1).toISOString();
}

function nextResetDate() {
  const d = new Date();
  const next = new Date(d.getFullYear(), d.getMonth() + 1, 1);
  return next.toLocaleDateString('es-CL', { day: 'numeric', month: 'long', year: 'numeric' });
}

export default function ProfileScreen({ onBack }) {
  const { user, logout } = useAuth();
  const [usage, setUsage] = useState(null);

  useEffect(() => {
    if (!user) return;
    supabase
      .from('analyses')
      .select('*', { count: 'exact', head: true })
      .eq('user_id', user.id)
      .gte('created_at', startOfMonth())
      .then(({ count }) => setUsage(count ?? 0));
  }, [user]);

  if (!user) return null;

  const meta   = user.user_metadata ?? {};
  const name   = meta.full_name || meta.name || user.email;
  const avatar = meta.avatar_url || meta.picture;
  const pct    = usage !== null ? Math.min(100, Math.round((usage / MONTHLY_LIMIT) * 100)) : 0;
  const atLimit = usage >= MONTHLY_LIMIT;
  const resetDate = nextResetDate();

  return (
    <div className="profile-wrap fade-up">
      <button className="btn btn-ghost" onClick={onBack} style={{ alignSelf: 'flex-start' }}>
        <IcoBack /> Volver
      </button>

      <div className="profile-card">
        {avatar
          ? <img src={avatar} alt={name} className="profile-avatar" referrerPolicy="no-referrer" />
          : <div className="profile-avatar-init">{name?.[0]?.toUpperCase()}</div>
        }
        <div className="profile-info">
          <div className="profile-name">{name}</div>
          <div className="profile-email">{user.email}</div>
          <span className="nav-pill" style={{ marginTop: '8px' }}>Plan Gratuito</span>
        </div>
      </div>

      <div className="usage-card">
        <div className="usage-head">
          <span className="usage-label">Análisis este mes</span>
          <span className="usage-count">
            {usage !== null ? usage : '—'} / {MONTHLY_LIMIT}
          </span>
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
      </div>

      <button className="btn btn-ghost" onClick={logout}>
        Cerrar sesión
      </button>
    </div>
  );
}
