import { IcoShield } from './Icons';

export default function Nav({ onHome }) {
  return (
    <nav className="nav">
      <div className="logo" onClick={onHome} role="button">
        <IcoShield />
        <span className="logo-text">Doc<em>Verify</em></span>
      </div>
      <div className="nav-right">
        <button className="nav-btn">Historial</button>
        <button className="nav-btn">API</button>
        <button className="nav-btn">Ayuda</button>
        <span className="nav-pill">En línea</span>
      </div>
    </nav>
  );
}
