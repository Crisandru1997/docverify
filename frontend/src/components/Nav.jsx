import { useNavigate } from 'react-router-dom';
import { IcoShield } from './Icons';
import { useAuth } from '../context/AuthContext';

export default function Nav() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const meta   = user?.user_metadata ?? {};
  const avatar = meta.avatar_url || meta.picture;
  const name   = meta.full_name || meta.name || user?.email;

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <nav className="nav">
      <div className="logo" onClick={() => navigate('/')} role="button">
        <IcoShield />
        <span className="logo-text">Doc<em>Verify</em></span>
      </div>
      <div className="nav-right">
        <button className="nav-btn" onClick={() => navigate('/planes')}>Planes</button>
        {user ? (
          <>
            <button className="nav-btn nav-user-btn" onClick={() => navigate('/perfil')}>
              {avatar
                ? <img src={avatar} alt={name} className="nav-avatar" />
                : <span className="nav-avatar-init">{name?.[0]?.toUpperCase()}</span>
              }
              <span className="nav-user-name">{name}</span>
            </button>
            <button className="nav-btn" onClick={handleLogout}>Salir</button>
          </>
        ) : (
          <button className="nav-btn nav-btn--cta" onClick={() => navigate('/login')}>
            Iniciar sesión
          </button>
        )}
      </div>
    </nav>
  );
}
