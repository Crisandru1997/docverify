import { useState, useCallback } from 'react';
import { IcoUpload } from './Icons';
import { useAuth } from '../context/AuthContext';
import { supabase } from '../supabase';

const DEMO_FILES = [
  { name: 'Contrato_Obra_Edificio_Central.pdf',   ext: 'PDF',  size: '2.4 MB', desc: 'Constructora Andes SpA — Contrato de obra mayor'              },
  { name: 'Plano_Arquitectonico_Torre_Norte.docx', ext: 'DOCX', size: '1.8 MB', desc: 'Estudio Arq. Cifuentes — Plano arquitectónico piso 3'         },
  { name: 'OrdenCompra_Materiales_2024.jpg',       ext: 'JPG',  size: '0.9 MB', desc: 'Maestranza del Sur — OC N° 4821'                              },
  { name: 'Factura_Adulterada_2024.pdf',           ext: 'PDF',  size: '1.1 MB', desc: 'Ejemplo con inconsistencias críticas — score 35% · Sospechoso' },
];

const MAX_FILE_SIZE = 20 * 1024 * 1024;
const ANON_LIMIT    = 3;

function GoogleIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 18 18" aria-hidden="true" style={{ flexShrink: 0 }}>
      <path fill="#4285F4" d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844c-.209 1.125-.843 2.078-1.796 2.717v2.258h2.908C16.658 14.015 17.64 11.708 17.64 9.2z"/>
      <path fill="#34A853" d="M9 18c2.43 0 4.467-.806 5.956-2.184l-2.908-2.258c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332C2.438 15.983 5.482 18 9 18z"/>
      <path fill="#FBBC05" d="M3.964 10.707c-.18-.54-.282-1.117-.282-1.707s.102-1.167.282-1.707V4.961H.957C.347 6.174 0 7.548 0 9s.348 2.826.957 4.039l3.007-2.332z"/>
      <path fill="#EA4335" d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0 5.482 0 2.438 2.017.957 4.961L3.964 7.293C4.672 5.163 6.656 3.58 9 3.58z"/>
    </svg>
  );
}

export default function UploadScreen({ onStart, onAnonLimit }) {
  const { user } = useAuth();
  const [dragging,  setDragging]  = useState(false);
  const [sizeError, setSizeError] = useState(false);

  const anonCount = !user
    ? parseInt(localStorage.getItem('dv_anon_count') || '0', 10)
    : 0;

  const handleGoogleLogin = async () => {
    await supabase.auth.signInWithOAuth({
      provider: 'google',
      options: { redirectTo: window.location.origin },
    });
  };

  const handleFile = useCallback((f) => {
    if (!user && anonCount >= ANON_LIMIT) {
      onAnonLimit();
      return;
    }
    if (f.size > MAX_FILE_SIZE) {
      setSizeError(true);
      return;
    }
    setSizeError(false);
    onStart({
      name: f.name,
      size: `${(f.size / 1048576).toFixed(1)} MB`,
      ext: f.name.split('.').pop().toUpperCase(),
      fileObj: f,
      isDemo: false,
    });
  }, [onStart, onAnonLimit, user, anonCount]);

  const handleDemo = useCallback((demo) => {
    onStart({ ...demo, isDemo: true });
  }, [onStart]);

  const nudge = !user && anonCount === 1
    ? { msg: '2 análisis gratuitos restantes.', cta: true }
    : !user && anonCount === 2
    ? { msg: '1 análisis gratuito restante.', cta: true }
    : null;

  return (
    <div className="upload-wrap fade-up">
      <div className="upload-hdr">
        <span className="eyebrow">Análisis forense de documentos</span>
        <h1>Verifica la autenticidad<br/>de tus documentos</h1>
        <p>Detecta modificaciones, extrae metadatos ocultos y obtén un índice de confianza en segundos. Sin instalar nada.</p>
      </div>

      <div
        className={`dropzone${dragging ? ' dz-active' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); const f = e.dataTransfer.files[0]; if (f) handleFile(f); }}
        onClick={() => document.getElementById('dv-file').click()}
      >
        <div className="dz-icon"><IcoUpload /></div>
        <h2>Sube tu documento para verificar su autenticidad</h2>
        <p>Arrastra y suelta aquí, o haz clic para seleccionar un archivo</p>
        <div className="chips">
          {['PDF', 'DOCX', 'JPG', 'PNG', 'TIFF'].map(ext => (
            <span key={ext} className="chip">{ext}</span>
          ))}
        </div>
        <input
          id="dv-file"
          type="file"
          accept=".pdf,.docx,.jpg,.jpeg,.png,.tiff"
          style={{ display: 'none' }}
          onChange={(e) => { const f = e.target.files[0]; if (f) handleFile(f); }}
        />
      </div>

      {sizeError && (
        <p style={{ color: 'var(--danger)', fontSize: '13px', textAlign: 'center', marginTop: '10px' }}>
          El archivo supera el límite de 20 MB. Por favor elige un archivo más pequeño.
        </p>
      )}

      {nudge && (
        <div className="anon-nudge">
          <span>{nudge.msg} Regístrate gratis para obtener 20 análisis al mes.</span>
          <button className="btn-google" onClick={handleGoogleLogin} style={{ fontSize: '13px', padding: '7px 14px' }}>
            <GoogleIcon />
            Registrarse gratis
          </button>
        </div>
      )}

      <div className="demo-section">
        <div className="demo-lbl">Documentos de demostración</div>
        <div className="demo-list">
          {DEMO_FILES.map(f => (
            <div key={f.name} className="demo-item" onClick={() => handleDemo(f)}>
              <div className={`ftype ${f.ext.toLowerCase()}`}>{f.ext}</div>
              <div className="fmeta">
                <div className="fname">{f.name}</div>
                <div className="fdesc">{f.desc} · {f.size}</div>
              </div>
              <span className="fhint">Analizar →</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
