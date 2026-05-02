import { useState, useCallback, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { supabase } from '../supabase';

const API_BASE    = import.meta.env.VITE_API_URL ?? '/api';
const MAX_SIZE    = 20 * 1024 * 1024;
const ALLOWED_EXT = new Set(['.pdf', '.docx', '.doc', '.jpg', '.jpeg', '.png', '.tiff', '.tif']);

function ext(name) {
  return name.slice(name.lastIndexOf('.')).toLowerCase();
}

function FileZone({ label, file, onFile, disabled }) {
  const [dragging, setDragging] = useState(false);
  const [error,    setError]    = useState(null);

  const accept = f => {
    setError(null);
    if (!f) return;
    if (f.size > MAX_SIZE)          { setError('Supera el límite de 20 MB'); return; }
    if (!ALLOWED_EXT.has(ext(f.name))) { setError('Formato no soportado'); return; }
    onFile(f);
  };

  return (
    <div className="cmp-zone-wrap">
      <div className="cmp-zone-label">{label}</div>
      <div
        className={`cmp-zone${dragging ? ' cmp-zone--active' : ''}${file ? ' cmp-zone--filled' : ''}${disabled ? ' cmp-zone--disabled' : ''}`}
        onDragOver={e => { e.preventDefault(); if (!disabled) setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={e => { e.preventDefault(); setDragging(false); if (!disabled) accept(e.dataTransfer.files[0]); }}
        onClick={() => { if (!disabled) document.getElementById(`cmp-input-${label}`).click(); }}
      >
        <input
          id={`cmp-input-${label}`}
          type="file"
          accept=".pdf,.docx,.doc,.jpg,.jpeg,.png,.tiff"
          style={{ display: 'none' }}
          onChange={e => accept(e.target.files[0])}
        />
        {file ? (
          <div className="cmp-zone-file">
            <div className="cmp-zone-fname" title={file.name}>{file.name}</div>
            <div className="cmp-zone-fsize">{(file.size / 1048576).toFixed(1)} MB</div>
            <button
              className="cmp-zone-clear"
              onClick={e => { e.stopPropagation(); onFile(null); }}
              title="Quitar archivo"
            >
              ×
            </button>
          </div>
        ) : (
          <div className="cmp-zone-empty">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" style={{ color: 'var(--accent)', marginBottom: '10px' }}>
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
              <polyline points="17 8 12 3 7 8"/>
              <line x1="12" y1="3" x2="12" y2="15"/>
            </svg>
            <span>Arrastra o haz clic para seleccionar</span>
            <span className="cmp-zone-hint">PDF, DOCX, JPG, PNG — hasta 20 MB</span>
          </div>
        )}
      </div>
      {error && <p className="cmp-zone-error">{error}</p>}
    </div>
  );
}

export default function CompareUploadScreen({ onCompare }) {
  const { user }    = useAuth();
  const navigate    = useNavigate();
  const [file1, setFile1] = useState(null);
  const [file2, setFile2] = useState(null);
  const [subInfo,    setSubInfo]    = useState(null);
  const [subLoading, setSubLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [apiErr,     setApiErr]     = useState(null);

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

  const isPro = !subLoading && subInfo?.plan === 'pro' && subInfo?.status === 'active';

  const handleSubmit = useCallback(async () => {
    if (!file1 || !file2) return;
    if (!user) { navigate('/login'); return; }
    if (!isPro) { navigate('/planes'); return; }

    setSubmitting(true);
    setApiErr(null);

    try {
      const { data: { session } } = await supabase.auth.getSession();
      const body = new FormData();
      body.append('file1', file1);
      body.append('file2', file2);

      const res  = await fetch(`${API_BASE}/compare`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${session.access_token}` },
        body,
      });
      const data = await res.json();

      if (!res.ok) {
        if (res.status === 403) { navigate('/planes'); return; }
        throw new Error(data.error || `Error ${res.status}`);
      }

      onCompare(data);
    } catch (err) {
      setApiErr(err.message);
      setSubmitting(false);
    }
  }, [file1, file2, user, isPro, navigate, onCompare]);

  const canSubmit = !!file1 && !!file2 && !submitting;

  return (
    <div className="cmp-upload-wrap fade-up">
      <div className="cmp-upload-hdr">
        <span className="eyebrow">Análisis comparativo</span>
        <h1>Comparar versiones de un documento</h1>
        <p>Sube dos versiones del mismo documento para detectar cambios en metadata, contenido, hash y estructura.</p>
      </div>

      {/* Pro gate para usuarios free */}
      {!subLoading && user && !isPro && (
        <div className="cmp-pro-gate">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0 }}>
            <rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>
          </svg>
          <div>
            <strong>Funcionalidad exclusiva del Plan Pro</strong>
            <span>La comparación de documentos requiere Plan Pro ($9.990 CLP/mes).</span>
          </div>
          <button className="btn btn-primary" style={{ fontSize: '13px', flexShrink: 0 }} onClick={() => navigate('/planes')}>
            Ver Plan Pro →
          </button>
        </div>
      )}

      {!user && (
        <div className="cmp-pro-gate">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0 }}>
            <rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>
          </svg>
          <div>
            <strong>Inicia sesión para comparar documentos</strong>
            <span>Esta funcionalidad requiere una cuenta con Plan Pro.</span>
          </div>
          <button className="btn btn-primary" style={{ fontSize: '13px', flexShrink: 0 }} onClick={() => navigate('/login')}>
            Iniciar sesión →
          </button>
        </div>
      )}

      {/* Dropzones */}
      <div className="cmp-zones">
        <FileZone label="Versión 1" file={file1} onFile={setFile1} disabled={submitting} />
        <div className="cmp-vs">VS</div>
        <FileZone label="Versión 2" file={file2} onFile={setFile2} disabled={submitting} />
      </div>

      {apiErr && (
        <p style={{ color: 'var(--danger)', fontSize: '13px', textAlign: 'center' }}>{apiErr}</p>
      )}

      <button
        className="btn btn-primary"
        style={{ alignSelf: 'center', padding: '12px 32px', fontSize: '15px' }}
        onClick={handleSubmit}
        disabled={!canSubmit || (!isPro && !subLoading && user) || !user}
      >
        {submitting ? 'Comparando…' : 'Comparar documentos →'}
      </button>

      <p style={{ fontSize: '11px', color: 'var(--muted)', textAlign: 'center' }}>
        Los archivos se procesan de forma segura y se eliminan inmediatamente tras la comparación
      </p>
    </div>
  );
}
