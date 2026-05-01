import { useState, useEffect, useCallback } from 'react';
import { IcoCheck, IcoSpinning, IcoPending } from './Icons';
import { supabase } from '../supabase';
import { useAuth } from '../context/AuthContext';

const STEPS = [
  { id: 'extract', label: 'Extrayendo metadatos del documento'     },
  { id: 'struct',  label: 'Analizando estructura del archivo'       },
  { id: 'hash',    label: 'Verificando integridad del hash MD5'     },
  { id: 'mods',    label: 'Detectando posibles modificaciones'      },
  { id: 'exif',    label: 'Examinando propiedades EXIF'             },
  { id: 'score',   label: 'Calculando índice de confianza'          },
];

const DEMO_RESULT = {
  filename: 'Contrato_Obra_Edificio_Central.pdf',
  filesize: '2.4 MB', filetype: 'PDF', pages: 12, score: 73,
  scanned: '1 de mayo de 2025, 14:32',
  critical: [
    { label: 'Modificación posterior a la firma',
      desc: 'La fecha de modificación del archivo es 3 días posterior a la firma electrónica registrada. El documento podría haber sido alterado después de firmarse.' },
    { label: 'Capas de objetos ocultos detectadas',
      desc: 'Se detectaron 2 capas de objetos ocultos en el PDF. Esto puede indicar que se ocultó contenido original antes de imprimir o firmar.' },
  ],
  warnings: [
    { label: 'Autor no coincide con firmante',
      desc: 'El campo "Author" del PDF (Juan García) no coincide con el nombre del firmante digital registrado (J. García Morales).' },
    { label: 'Versión de software inconsistente',
      desc: 'El documento declara ser PDF/A-2b, un formato que Word 2019 no genera de forma nativa. Posible conversión posterior.' },
    { label: 'Metadatos EXIF incompletos',
      desc: 'Las imágenes adjuntas no contienen datos EXIF de cámara ni geolocalización, lo cual es inusual en fotografías de obra.' },
  ],
  ok: [
    { label: 'Integridad del archivo',  desc: 'Hash MD5 verificado. Sin alteraciones en tránsito.'     },
    { label: 'Estructura PDF válida',   desc: 'Sin anomalías en el árbol de objetos interno del PDF.'  },
    { label: 'Nombre de archivo',       desc: 'Sigue la convención de nomenclatura del proyecto.'      },
    { label: 'Fecha de creación',       desc: 'Dentro del rango de fechas esperado para el proyecto.'  },
    { label: 'Tamaño del archivo',      desc: 'Proporcional al número de páginas y adjuntos declarados.' },
  ],
  meta: [
    { k: 'Autor',               v: 'Juan García Morales'           },
    { k: 'Empresa',             v: 'Constructora Andes SpA'        },
    { k: 'Fecha de creación',   v: '15 mar 2024, 14:32'            },
    { k: 'Última modificación', v: '18 mar 2024, 09:17'            },
    { k: 'Aplicación',          v: 'Microsoft Word 16.0'           },
    { k: 'Generado por',        v: 'Acrobat PDFMaker 23.0'         },
    { k: 'Versión PDF',         v: '1.7'                           },
    { k: 'Páginas',             v: '12'                            },
    { k: 'Idioma',              v: 'es-CL'                         },
    { k: 'Cifrado',             v: 'No'                            },
    { k: 'Firma digital',       v: 'Sí'                            },
    { k: 'Tamaño',              v: '2.4 MB'                        },
  ],
  raw: [
    { f: 'File:FileName',                  v: 'Contrato_Obra_Edificio_Central.pdf',   s: 'Sistema'  },
    { f: 'File:FileSize',                  v: '2 506 240 bytes',                      s: 'Sistema'  },
    { f: 'PDF:PDFVersion',                 v: '1.7',                                  s: 'PyMuPDF'  },
    { f: 'PDF:PageCount',                  v: '12',                                   s: 'PyMuPDF'  },
    { f: 'XMP:Creator',                    v: 'Juan García Morales',                  s: 'XMP'      },
    { f: 'XMP:CreatorTool',                v: 'Microsoft® Word for Microsoft 365',    s: 'XMP'      },
    { f: 'XMP:CreateDate',                 v: '2024:03:15 14:32:11+03:00',            s: 'XMP'      },
    { f: 'XMP:ModifyDate',                 v: '2024:03:18 09:17:45+03:00',            s: 'XMP'      },
    { f: 'PDF:Producer',                   v: 'Adobe PDF Library 23.3.74',            s: 'PyMuPDF'  },
    { f: 'PDF:Encrypted',                  v: 'No',                                   s: 'PyMuPDF'  },
    { f: 'File:MD5',                       v: 'a3f5c8d21e4b96f07a18c3e52d7b4091',    s: 'hashlib'  },
    { f: 'Signatures:HasDigitalSignature', v: 'True',                                 s: 'PyMuPDF'  },
    { f: 'Signatures:SignerName',          v: 'J. García Morales',                    s: 'PyMuPDF'  },
    { f: 'PDF:HiddenLayerCount',           v: '2',                                    s: 'PyMuPDF'  },
  ],
};

const DEMO_SUSPICIOUS = {
  filename: 'Factura_Adulterada_2024.pdf',
  filesize: '1.1 MB', filetype: 'PDF', pages: 3, score: 35,
  scanned: '1 de mayo de 2025, 15:48',
  critical: [
    {
      label: 'Fecha de creación posterior a fecha de modificación',
      desc: 'La fecha de creación (22 abr 2024, 09:15) es posterior a la fecha de modificación registrada (18 abr 2024, 14:33). Esto es físicamente imposible e indica manipulación directa de los metadatos del documento.',
    },
    {
      label: 'Software de edición no coincide con el origen declarado',
      desc: 'El documento declara haber sido generado por "Microsoft Word 2019", pero el campo Producer expone "GIMP 2.10.36", un software de retoque de imágenes sin capacidad de generar PDFs de texto nativos.',
    },
  ],
  warnings: [
    {
      label: 'Autor no registrado',
      desc: 'El campo "Author" de los metadatos está vacío. Los documentos legítimos generados por herramientas ofimáticas incluyen esta información de forma automática.',
    },
    {
      label: 'Guardados incrementales detectados (posibles ediciones)',
      desc: 'Se detectaron 4 guardados incrementales en el archivo PDF. Cada guardado incremental puede representar una edición realizada sobre el documento después de su creación original.',
    },
  ],
  ok: [
    { label: 'Integridad del archivo', desc: 'Hash MD5 verificado. El archivo no fue alterado durante la transferencia.' },
  ],
  meta: [
    { k: 'Autor',               v: '(vacío)'                    },
    { k: 'Aplicación',          v: 'Microsoft Word 2019'        },
    { k: 'Generado por',        v: 'GIMP 2.10.36'               },
    { k: 'Fecha de creación',   v: '22 abr 2024, 09:15'         },
    { k: 'Última modificación', v: '18 abr 2024, 14:33'         },
    { k: 'Versión PDF',         v: '1.4'                        },
    { k: 'Páginas',             v: '3'                          },
    { k: 'Cifrado',             v: 'No'                         },
    { k: 'Firma digital',       v: 'No'                         },
    { k: 'Capas ocultas',       v: '0'                          },
    { k: 'Guardados increm.',   v: '4'                          },
    { k: 'Tamaño',              v: '1.1 MB'                     },
  ],
  raw: [
    { f: 'File:FileName',           v: 'Factura_Adulterada_2024.pdf',      s: 'Sistema'  },
    { f: 'File:FileSize',           v: '1 153 024 bytes',                  s: 'Sistema'  },
    { f: 'File:MD5',                v: 'b7e3a91f2d0c58e4a6f1b3d9c2e7f5a8', s: 'hashlib' },
    { f: 'PDF:PDFVersion',          v: '1.4',                              s: 'PyMuPDF'  },
    { f: 'PDF:PageCount',           v: '3',                                s: 'PyMuPDF'  },
    { f: 'PDF:Encrypted',           v: 'False',                            s: 'PyMuPDF'  },
    { f: 'PDF:IncrementalSaves',    v: '4',                                s: 'PyMuPDF'  },
    { f: 'PDF:HiddenLayers',        v: '0',                                s: 'PyMuPDF'  },
    { f: 'XMP:Creator',             v: '—',                                s: 'XMP'      },
    { f: 'XMP:CreatorTool',         v: 'Microsoft Word 2019',              s: 'XMP'      },
    { f: 'XMP:Producer',            v: 'GIMP 2.10.36',                     s: 'XMP'      },
    { f: 'XMP:CreateDate',          v: '2024:04:22 09:15:03+00:00',        s: 'XMP'      },
    { f: 'XMP:ModifyDate',          v: '2024:04:18 14:33:21+00:00',        s: 'XMP'      },
    { f: 'Signatures:Present',      v: 'False',                            s: 'PyMuPDF'  },
  ],
};

const DEMO_MAP = {
  'Factura_Adulterada_2024.pdf': DEMO_SUSPICIOUS,
};

const API_BASE = import.meta.env.VITE_API_URL ?? '/api';

export default function AnalyzingScreen({ file, onDone, onError }) {
  const { user } = useAuth();
  const [step, setStep] = useState(-1);
  const [pct,  setPct]  = useState(0);
  const [animDone, setAnimDone] = useState(false);
  const [apiResult, setApiResult] = useState(null);
  const [apiError,  setApiError]  = useState(null);

  // Animation loop
  useEffect(() => {
    let cancelled = false;
    let i = 0;
    const next = () => {
      if (cancelled) return;
      if (i >= STEPS.length) {
        setTimeout(() => { if (!cancelled) setAnimDone(true); }, 500);
        return;
      }
      setStep(i);
      setPct(Math.round(((i + 1) / STEPS.length) * 100));
      i++;
      setTimeout(next, 640 + Math.random() * 460);
    };
    const t = setTimeout(next, 320);
    return () => { cancelled = true; clearTimeout(t); };
  }, []);

  // API call
  useEffect(() => {
    const doUpload = async () => {
      if (file.isDemo) {
        setApiResult(DEMO_MAP[file.name] ?? DEMO_RESULT);
        return;
      }
      try {
        const { data: { session } } = await supabase.auth.getSession();
        const token = session?.access_token;

        const body = new FormData();
        body.append('file', file.fileObj);
        const uploadRes = await fetch(`${API_BASE}/upload`, {
          method: 'POST',
          body,
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });

        if (!uploadRes.ok) {
          const err = await uploadRes.json().catch(() => ({}));

          if (uploadRes.status === 429 && err.error === 'limit_reached') {
            const resetFormatted = err.reset_date
              ? new Date(err.reset_date).toLocaleDateString('es-CL', {
                  day: 'numeric', month: 'long', year: 'numeric',
                })
              : 'el próximo mes';
            throw new Error(
              `Has alcanzado el límite de 20 análisis mensuales. Tu cuota se reinicia el ${resetFormatted}.`
            );
          }

          if (uploadRes.status === 429 && err.error === 'anon_limit_reached') {
            throw new Error('ANON_LIMIT:');
          }

          throw new Error(err.error || `Error del servidor (${uploadRes.status})`);
        }

        const { id } = await uploadRes.json();

        // Registrar análisis anónimo en localStorage
        if (!user) {
          const prev = parseInt(localStorage.getItem('dv_anon_count') || '0', 10);
          localStorage.setItem('dv_anon_count', String(prev + 1));
        }

        const resultRes = await fetch(`${API_BASE}/result/${id}`);
        if (!resultRes.ok) throw new Error('No se pudo obtener el resultado del análisis.');
        setApiResult(await resultRes.json());
      } catch (err) {
        setApiError(err.message);
      }
    };
    doUpload();
  }, [file]);

  // Transition once both anim + API are done
  useEffect(() => {
    if (!animDone) return;
    if (apiResult) { onDone(apiResult); return; }
    if (apiError)  { onError(apiError); }
  }, [animDone, apiResult, apiError, onDone, onError]);

  const label = step >= 0 && step < STEPS.length ? STEPS[step].label : 'Iniciando análisis…';

  return (
    <div className="analyzing-wrap fade-up">
      <h2>Analizando documento</h2>
      <div className="ana-file">{file.name} · {file.size || '—'}</div>
      <div className="spinner" />
      <div className="prog-head"><span>{label}…</span><span>{pct}%</span></div>
      <div className="prog-track"><div className="prog-fill" style={{ width: `${pct}%` }} /></div>
      <p style={{ fontSize: '12px', color: 'var(--muted)', marginBottom: '4px' }}>
        Esto puede tomar unos segundos. No cierres esta ventana.
      </p>
      <div className="step-list">
        {STEPS.map((s, i) => (
          <div key={s.id} className={`step-row${i < step ? ' s-done' : i === step ? ' s-current' : ''}`}>
            <div style={{ flexShrink: 0 }}>
              {i < step ? <IcoCheck s={18} /> : i === step ? <IcoSpinning /> : <IcoPending />}
            </div>
            <span className="step-txt">{s.label}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
