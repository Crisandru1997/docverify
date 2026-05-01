import { useState, useCallback } from 'react';
import { IcoUpload } from './Icons';

const DEMO_FILES = [
  { name: 'Contrato_Obra_Edificio_Central.pdf',   ext: 'PDF',  size: '2.4 MB', desc: 'Constructora Andes SpA — Contrato de obra mayor'              },
  { name: 'Plano_Arquitectonico_Torre_Norte.docx', ext: 'DOCX', size: '1.8 MB', desc: 'Estudio Arq. Cifuentes — Plano arquitectónico piso 3'         },
  { name: 'OrdenCompra_Materiales_2024.jpg',       ext: 'JPG',  size: '0.9 MB', desc: 'Maestranza del Sur — OC N° 4821'                              },
  { name: 'Factura_Adulterada_2024.pdf',           ext: 'PDF',  size: '1.1 MB', desc: 'Ejemplo con inconsistencias críticas — score 35% · Sospechoso' },
];

const MAX_FILE_SIZE = 20 * 1024 * 1024; // 20 MB

export default function UploadScreen({ onStart }) {
  const [dragging, setDragging] = useState(false);
  const [sizeError, setSizeError] = useState(false);

  const handleFile = useCallback((f) => {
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
  }, [onStart]);

  const handleDemo = useCallback((demo) => {
    onStart({ ...demo, isDemo: true });
  }, [onStart]);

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
