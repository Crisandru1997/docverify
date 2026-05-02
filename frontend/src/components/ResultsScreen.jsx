import { useState } from 'react';

const API_BASE = import.meta.env.VITE_API_URL ?? '/api';
import ScoreGauge from './ScoreGauge';
import { IcoBack, IcoDownload, IcoCheck, IcoWarn, IcoError, IcoChevron } from './Icons';

// ── Explicaciones humanas por label de alerta ────────────────────────────────
const HUMAN_DESC = {
  'Modificación posterior a la firma':
    'Una firma digital "sella" el documento en ese momento. Si el archivo fue editado después, la firma ya no garantiza nada. Es la señal de alerta más seria.',
  'Capas de objetos ocultos detectadas':
    'El PDF tiene contenido invisible al lector normal. Esta técnica puede usarse para ocultar texto original o añadir datos falsos sin que se note al imprimir.',
  'Autor no coincide con firmante':
    'El creador declarado en los metadatos y quien firmó digitalmente son personas distintas. Puede ser normal en organizaciones, pero conviene confirmarlo con el emisor.',
  'Versión de software inconsistente':
    'El programa declarado como creador no encaja con las características técnicas del archivo. Puede indicar que fue generado o convertido con otra herramienta.',
  'Guardados incrementales detectados':
    'Cada edición posterior en un PDF deja un rastro interno. Varios guardados pueden indicar que el documento fue modificado en distintas ocasiones tras su creación.',
  'Último editor distinto al autor':
    'La última modificación la realizó alguien diferente al autor original. Común en flujos de trabajo colaborativos, pero vale verificarlo si el documento debe ser de una sola fuente.',
  'Alto número de revisiones':
    'El documento fue editado muchas veces. Un número inusualmente alto puede indicar cambios frecuentes en su contenido a lo largo del tiempo.',
  'Campo de autor vacío':
    'Los programas de oficina registran el autor automáticamente. Que este campo esté vacío puede ser intencional para dificultar la trazabilidad del documento.',
  'Fecha de modificación anterior a creación':
    'Es físicamente imposible modificar un archivo antes de que exista. Este dato indica que los metadatos fueron manipulados directamente.',
  'Brecha temporal inusual':
    'La diferencia de tiempo entre la creación y la última modificación parece sospechosa. Podría indicar que el documento fue backdatado (antedatado artificialmente).',
  'Imagen modificada después de la captura':
    'La imagen fue editada con software después de ser tomada. No siempre es fraude, pero en documentos que deben ser originales es un dato importante a verificar.',
  'Editada con software de retoque':
    'Se detectó el uso de un programa de edición de imágenes (como Photoshop o GIMP). En documentos que deben ser fotografías originales, esto es una señal de alerta.',
  'Sin fecha de captura':
    'Los teléfonos y cámaras guardan automáticamente cuándo se tomó la foto. Su ausencia puede indicar que la imagen fue exportada o que sus metadatos fueron borrados.',
  'Sin información de cámara':
    'No hay datos sobre el dispositivo que capturó la imagen. Esto ocurre frecuentemente cuando la imagen fue procesada o exportada digitalmente.',
  'Metadatos EXIF ausentes':
    'La imagen no tiene metadatos técnicos. Puede ser normal en imágenes descargadas de internet o exportadas desde editores, pero inusual en fotos tomadas directamente.',
  'Coherencia de fechas':
    'Las fechas internas del documento no son coherentes entre sí, lo que puede indicar modificaciones en los metadatos.',
};

// ── Tooltips para propiedades de metadatos ───────────────────────────────────
const META_TOOLTIPS = {
  'Hash MD5':
    'Huella digital única del archivo. Si se modifica aunque sea un carácter, este código cambia. Confirma que el archivo llegó intacto.',
  'Autor':
    'Nombre registrado como creador del documento en sus metadatos internos. Puede ser diferente al firmante.',
  'Autor DOCX':
    'Nombre registrado como autor en las propiedades del archivo Word.',
  'Fecha de creación':
    'Cuándo fue creado el documento según sus metadatos. Este dato puede modificarse manualmente.',
  'Última modificación':
    'Fecha de la última edición guardada. Muy posterior a la creación puede indicar cambios tardíos.',
  'Aplicación':
    'Programa con el que fue creado el documento (ej. Microsoft Word, LibreOffice).',
  'Aplicación DOCX':
    'Programa con el que se generó el archivo Word.',
  'Generado por':
    'Herramienta técnica que exportó o convirtió el PDF. Distinto al programa de autoría.',
  'Versión PDF':
    'Estándar técnico del PDF. Las versiones antiguas tienen menos características de seguridad.',
  'Guardados incrementales':
    'Número de ediciones posteriores guardadas en el PDF. Cero es lo esperado en un documento original sin cambios.',
  'Capas ocultas':
    'Número de capas invisibles en el PDF. Las capas ocultas pueden contener texto o imágenes no visibles al lector.',
  'Firma digital':
    'Firma electrónica certificada que garantiza que el documento no fue modificado desde que fue firmado.',
  'Cifrado':
    'Indica si el contenido está protegido con contraseña.',
  'Páginas':
    'Número total de páginas del documento.',
  'Tamaño':
    'Peso del archivo en disco.',
  'Idioma':
    'Idioma declarado en los metadatos del documento.',
  'Revisiones':
    'Número de revisiones en el historial de cambios. Valores muy altos pueden indicar ediciones frecuentes.',
  'Empresa':
    'Organización registrada en los metadatos del documento.',
  'Software':
    'Software con el que se procesó la imagen, registrado en sus metadatos.',
  'Cámara':
    'Marca y modelo del dispositivo con que se tomó la fotografía.',
  'GPS':
    'Coordenadas geográficas donde fue tomada la foto.',
  'Formato':
    'Formato técnico del archivo de imagen (JPEG, PNG, TIFF, etc.).',
  'Dimensiones':
    'Tamaño en píxeles de la imagen (ancho × alto).',
};

// ── Contexto del score ───────────────────────────────────────────────────────
function getScoreContext(score, criticalCount, warningCount) {
  if (score >= 90 && criticalCount === 0) {
    return 'Los indicadores técnicos son sólidos. No se detectaron señales de manipulación.';
  }
  if (score >= 75) {
    if (warningCount > 0)
      return `Documento íntegro en lo principal, con ${warningCount} detalle${warningCount > 1 ? 's' : ''} menor${warningCount > 1 ? 'es' : ''} que conviene revisar antes de validarlo oficialmente.`;
    return 'El documento presenta indicadores técnicos positivos. Puede usarse con confianza razonable.';
  }
  if (score >= 50) {
    if (criticalCount > 0)
      return `Hay ${criticalCount} problema${criticalCount > 1 ? 's' : ''} crítico${criticalCount > 1 ? 's' : ''} que requiere${criticalCount > 1 ? 'n' : ''} atención. Se recomienda verificación antes de proceder.`;
    return 'El documento tiene inconsistencias que merecen revisión. No lo uses para trámites importantes sin verificarlo.';
  }
  return 'Múltiples indicadores de posible alteración. No utilices este documento sin una revisión profesional.';
}

// ── Recomendación final ──────────────────────────────────────────────────────
function getFinalRecommendation(score, criticalCount, warningCount) {
  if (score >= 90 && criticalCount === 0 && warningCount === 0) {
    return {
      cls: 'rec-ok',
      title: 'Documento confiable',
      text: 'No se detectaron señales de alteración. Puedes proceder con confianza para trámites, firmas o validaciones oficiales.',
    };
  }
  if (score >= 75 && criticalCount === 0) {
    return {
      cls: 'rec-ok',
      title: 'Documento válido con observaciones menores',
      text: `Los indicadores principales son correctos. ${warningCount > 0 ? `Revisa las ${warningCount} advertencia${warningCount > 1 ? 's' : ''} detectada${warningCount > 1 ? 's' : ''} — si tienen explicación lógica, el documento es apto para usar.` : 'Puedes usarlo con confianza.'}`,
    };
  }
  if (score >= 50) {
    return {
      cls: 'rec-warn',
      title: 'Verificación recomendada antes de usar',
      text: `Solicita al emisor que confirme el origen del documento. ${criticalCount > 0 ? `Las ${criticalCount} alerta${criticalCount > 1 ? 's' : ''} crítica${criticalCount > 1 ? 's' : ''} detectada${criticalCount > 1 ? 's' : ''} no deben ignorarse.` : 'Las advertencias pueden tener explicación, pero vale confirmarlas.'} No lo uses para trámites legales sin obtener confirmación primero.`,
    };
  }
  return {
    cls: 'rec-fail',
    title: 'No recomendamos usar este documento',
    text: 'Presenta múltiples señales técnicas de posible falsificación o manipulación. Verifica su autenticidad directamente con la entidad emisora antes de proceder con cualquier trámite.',
  };
}

// ── Simplificar nombre de software productor ─────────────────────────────────
function simplifyProducer(raw) {
  if (!raw) return 'Desconocido';
  const s = raw.toLowerCase();
  if (s.includes('google docs') || s.includes('skia'))  return 'Google Docs';
  if (s.includes('google'))                              return 'Google';
  if (s.includes('microsoft word'))                     return 'Microsoft Word';
  if (s.includes('microsoft excel'))                    return 'Microsoft Excel';
  if (s.includes('microsoft powerpoint'))               return 'Microsoft PowerPoint';
  if (s.includes('microsoft'))                          return 'Microsoft Office';
  if (s.includes('adobe acrobat'))                      return 'Adobe Acrobat';
  if (s.includes('adobe pdf library'))                  return 'Adobe Acrobat';
  if (s.includes('adobe pdf'))                          return 'Adobe PDF';
  if (s.includes('adobe'))                              return 'Adobe';
  if (s.includes('libreoffice'))                        return 'LibreOffice';
  if (s.includes('openoffice'))                         return 'OpenOffice';
  if (s.includes('apple pages') || s.includes('pages')
      || s.includes('quartz pdfcontext'))               return 'Apple Pages / macOS';
  if (s.includes('wps'))                                return 'WPS Office';
  if (s.includes('chromium') || s.includes('chrome'))  return 'Google Chrome';
  if (s.includes('firefox'))                            return 'Firefox';
  if (s.includes('itext'))                              return 'iText';
  if (s.includes('reportlab'))                          return 'ReportLab';
  if (s.includes('fpdf'))                               return 'FPDF';
  if (s.includes('pdfium'))                             return 'PDFium';
  if (s.includes('nitro'))                              return 'Nitro PDF';
  if (s.includes('foxit'))                              return 'Foxit';
  if (s.includes('pdftk'))                              return 'PDFtk';
  if (s.includes('canva'))                              return 'Canva';
  if (s.includes('gimp'))                               return 'GIMP';
  if (s.includes('photoshop'))                          return 'Adobe Photoshop';
  return 'Desconocido';
}

// ── Análisis Estructural Profundo ─────────────────────────────────────────────

function DeepAnalysisSection({ deep }) {
  const VERDICT_STYLE = {
    clean:      { color: 'var(--success)', bg: 'var(--success-bg)' },
    suspicious: { color: 'var(--warning)', bg: 'var(--warning-bg)' },
    anomalous:  { color: 'var(--danger)',  bg: 'var(--danger-bg)'  },
  };
  const vs = VERDICT_STYLE[deep.verdict] ?? VERDICT_STYLE.suspicious;

  const complexityLabel = deep.overall_entropy > 7.2 ? 'Alta' : deep.overall_entropy > 5.5 ? 'Normal' : 'Baja';

  const prevVersions = (() => {
    const n = (deep.eof_count ?? 1) - 1;
    if (n <= 0) return 'Ninguna';
    return `${n} versión${n > 1 ? 'es' : ''} anterior${n > 1 ? 'es' : ''}`;
  })();

  return (
    <div className="section deep-section">
      <div className="deep-header">
        <div>
          <span className="deep-eyebrow">Verificación avanzada</span>
          <div className="sec-title" style={{ marginBottom: 0 }}>Análisis Estructural Profundo</div>
        </div>
        <span className="deep-verdict-badge" style={{ color: vs.color, background: vs.bg }}>
          {deep.verdict_label}
        </span>
      </div>

      <div className="deep-stats">
        {deep.doc_type_label && (
          <div className="deep-stat">
            <span className="deep-stat-label">Tipo de documento</span>
            <span className="deep-stat-val">{deep.doc_type_label}</span>
          </div>
        )}
        <div className="deep-stat">
          <span className="deep-stat-label">Complejidad del archivo</span>
          <span className="deep-stat-val">{complexityLabel}</span>
        </div>
        <div className="deep-stat">
          <span className="deep-stat-label">Software identificado</span>
          <span className="deep-stat-val">
            {deep.detected_software?.length ? deep.detected_software.join(', ') : 'No identificado'}
          </span>
        </div>
        <div className="deep-stat">
          <span className="deep-stat-label">Versiones previas en el archivo</span>
          <span className="deep-stat-val">{prevVersions}</span>
        </div>
        {deep.score_deduction > 0 && (
          <div className="deep-stat">
            <span className="deep-stat-label">Efecto en el score</span>
            <span className="deep-stat-val" style={{ color: 'var(--danger)' }}>
              Reduce el score en {deep.score_deduction} puntos
            </span>
          </div>
        )}
      </div>

      <div className="alert-items">
        {(deep.findings || []).map((f, i) => {
          const cls  = f.level === 'critical' ? 'r' : f.level === 'warning' ? 'y' : 'g';
          const Icon = f.level === 'critical' ? IcoError : f.level === 'warning' ? IcoWarn : IcoCheck;
          return (
            <div key={i} className={`aitem ${cls}`}>
              <div className="aitem-ico"><Icon /></div>
              <div>
                {/* Solo lenguaje humano — los datos técnicos van al desplegable */}
                <div className="aitem-label">{f.human}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ── Detección de Manipulación de Contenido ────────────────────────────────────

function ContentManipulationSection({ content }) {
  const VERDICT_STYLE = {
    clean:       { color: 'var(--success)', bg: 'var(--success-bg)' },
    suspicious:  { color: 'var(--warning)', bg: 'var(--warning-bg)' },
    manipulated: { color: 'var(--danger)',  bg: 'var(--danger-bg)'  },
  };
  const vs = VERDICT_STYLE[content.verdict] ?? VERDICT_STYLE.suspicious;

  const allFindings = [
    ...(content.font_mixing?.findings   || []),
    ...(content.invisible_text?.findings || []),
    ...(content.ocr_layer?.findings     || []),
  ].sort((a, b) => {
    const order = { critical: 0, warning: 1, ok: 2 };
    return (order[a.level] ?? 2) - (order[b.level] ?? 2);
  });

  return (
    <div className="section deep-section">
      <div className="deep-header">
        <div>
          <span className="deep-eyebrow">Verificación de contenido</span>
          <div className="sec-title" style={{ marginBottom: 0 }}>Detección de Manipulación de Contenido</div>
        </div>
        <span className="deep-verdict-badge" style={{ color: vs.color, background: vs.bg }}>
          {content.verdict_label}
        </span>
      </div>

      {content.score_deduction > 0 && (
        <div className="deep-stats">
          <div className="deep-stat">
            <span className="deep-stat-label">Efecto en el score</span>
            <span className="deep-stat-val" style={{ color: 'var(--danger)' }}>
              Reduce el score en {content.score_deduction} puntos
            </span>
          </div>
        </div>
      )}

      <div className="alert-items">
        {allFindings.length === 0 ? (
          <div className="aitem g">
            <div className="aitem-ico"><IcoCheck /></div>
            <div>
              <div className="aitem-label">Sin indicios de manipulación de contenido</div>
              <div className="aitem-desc">No se detectaron fuentes mezcladas, texto oculto ni inconsistencias en la capa de texto del documento.</div>
            </div>
          </div>
        ) : (
          allFindings.map((f, i) => {
            const cls  = f.level === 'critical' ? 'r' : f.level === 'warning' ? 'y' : 'g';
            const Icon = f.level === 'critical' ? IcoError : f.level === 'warning' ? IcoWarn : IcoCheck;
            return (
              <div key={i} className={`aitem ${cls}`}>
                <div className="aitem-ico"><Icon /></div>
                <div>
                  <div className="aitem-label">{f.human}</div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

export default function ResultsScreen({ file, result, onReset }) {
  const [open, setOpen] = useState(false);
  const r = result;

  const verdict = r.score >= 75
    ? { label: 'Confiable',            cls: 'v-ok'   }
    : r.score >= 50
    ? { label: 'Revisión recomendada', cls: 'v-warn' }
    : { label: 'No confiable',         cls: 'v-fail' };

  const ftypeCls = (r.filetype || '').toLowerCase();
  const pagesLabel = r.pages > 0 ? `${r.pages} página${r.pages !== 1 ? 's' : ''} · ` : '';

  const rec = getFinalRecommendation(r.score, r.critical.length, r.warnings.length);

  const [downloading, setDownloading] = useState(false);

  const downloadReport = async () => {
    if (!r.id || downloading) return;
    setDownloading(true);
    try {
      const res  = await fetch(`${API_BASE}/report/${r.id}`);
      if (!res.ok) throw new Error('Error al generar informe');
      const blob = await res.blob();
      const url  = URL.createObjectURL(blob);
      const a    = document.createElement('a');
      a.href     = url;
      a.download = `docverify-${r.filename.replace(/\.[^.]+$/, '')}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      // silently fail — el botón vuelve a estar disponible
    }
    setDownloading(false);
  };

  return (
    <div className="results-wrap fade-up">
      <div className="res-hdr">
        <div className="res-finfo">
          <div className={`res-ficon ${ftypeCls}`}>{r.filetype}</div>
          <div>
            <div className="res-fname">{file.name || r.filename}</div>
            <div className="res-fsub">{pagesLabel}{r.filesize} · Analizado el {r.scanned}</div>
          </div>
        </div>
        <div className="res-btns">
          <button className="btn btn-ghost" onClick={onReset}><IcoBack /> Nuevo análisis</button>
          <button className="btn btn-primary" onClick={downloadReport} disabled={downloading || !r.id}>
            <IcoDownload /> {downloading ? 'Generando PDF…' : 'Descargar informe PDF'}
          </button>
        </div>
      </div>

      <div className="score-alerts">
        <div className="score-card">
          <div className="score-lbl">Índice de confianza</div>
          <ScoreGauge score={r.score} />
          <div className={`score-verdict ${verdict.cls}`}>{verdict.label}</div>
          <div className="score-context">{getScoreContext(r.score, r.critical.length, r.warnings.length)}</div>
          <div className="score-note">
            {r.critical.length > 0
              ? `${r.critical.length} inconsistencia${r.critical.length !== 1 ? 's' : ''} crítica${r.critical.length !== 1 ? 's' : ''} detectada${r.critical.length !== 1 ? 's' : ''}. Se recomienda revisión profesional antes de usar este documento.`
              : r.warnings.length > 0
              ? `${r.warnings.length} advertencia${r.warnings.length !== 1 ? 's' : ''} detectada${r.warnings.length !== 1 ? 's' : ''}. Revisa los detalles antes de validar el documento.`
              : 'No se detectaron inconsistencias significativas en el documento.'
            }
          </div>
        </div>

        <div className="alerts-stack">
          {r.critical.length > 0 && (
            <div className="alert-group">
              <div className="ag-hdr">
                <div className="ag-title"><span className="dot dot-r" />Alertas críticas</div>
                <span className="ag-cnt cnt-r">{r.critical.length}</span>
              </div>
              <div className="alert-items">
                {r.critical.map((a, i) => (
                  <div key={i} className="aitem r">
                    <div className="aitem-ico"><IcoError /></div>
                    <div>
                      <div className="aitem-label">{a.label}</div>
                      <div className="aitem-desc">{a.desc}</div>
                      {HUMAN_DESC[a.label] && (
                        <div className="aitem-human">{HUMAN_DESC[a.label]}</div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {r.warnings.length > 0 && (
            <div className="alert-group">
              <div className="ag-hdr">
                <div className="ag-title"><span className="dot dot-y" />Advertencias</div>
                <span className="ag-cnt cnt-y">{r.warnings.length}</span>
              </div>
              <div className="alert-items">
                {r.warnings.map((a, i) => (
                  <div key={i} className="aitem y">
                    <div className="aitem-ico"><IcoWarn /></div>
                    <div>
                      <div className="aitem-label">{a.label}</div>
                      <div className="aitem-desc">{a.desc}</div>
                      {HUMAN_DESC[a.label] && (
                        <div className="aitem-human">{HUMAN_DESC[a.label]}</div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="alert-group">
            <div className="ag-hdr">
              <div className="ag-title"><span className="dot dot-g" />Verificaciones correctas</div>
              <span className="ag-cnt cnt-g">{r.ok.length}</span>
            </div>
            <div className={`alert-items${r.ok.length > 2 ? ' two-col' : ''}`}>
              {r.ok.map((a, i) => (
                <div key={i} className="aitem g">
                  <div className="aitem-ico"><IcoCheck /></div>
                  <div><div className="aitem-label">{a.label}</div><div className="aitem-desc">{a.desc}</div></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {r.deep_analysis && (
        <DeepAnalysisSection deep={r.deep_analysis} />
      )}

      {r.content_analysis && (
        <ContentManipulationSection content={r.content_analysis} />
      )}

      {r.ai_analysis && (
        <div className="section">
          <div className="sec-title">Análisis de IA</div>
          <div className="ai-summary">
            {r.ai_analysis.detected_labels?.length > 0 ? (
              <>
                <div className={`ai-badge ai-badge-${r.ai_analysis.fraud_color}`}>
                  {r.ai_analysis.fraud_color === 'red'    && 'Alto riesgo de alteración con IA'}
                  {r.ai_analysis.fraud_color === 'yellow' && 'Posibles indicios de alteración con IA'}
                </div>
                <div className="alert-items" style={{ marginTop: '10px' }}>
                  {r.ai_analysis.detected_labels.map((label, i) => (
                    <div key={i} className={`aitem ${r.ai_analysis.fraud_color === 'red' ? 'r' : 'y'}`}>
                      <div className="aitem-ico"><IcoError /></div>
                      <div><div className="aitem-label">{label}</div></div>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <div className="aitem g">
                <div className="aitem-ico"><IcoCheck /></div>
                <div>
                  <div className="aitem-label">Sin indicadores de IA detectados</div>
                  <div className="aitem-desc">No se encontraron señales de generación o alteración con inteligencia artificial.</div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {r.meta.length > 0 && (
        <div className="section">
          <div className="sec-title">Propiedades del documento</div>
          <div className="meta-grid">
            {r.meta.map(m => (
              <div key={m.k} className="mitem">
                <div className="mkey">
                  <span>{m.k}</span>
                  {META_TOOLTIPS[m.k] && (
                    <div className="tip-wrap">
                      <span className="tip-btn">?</span>
                      <div className="tip-box">{META_TOOLTIPS[m.k]}</div>
                    </div>
                  )}
                </div>
                <div className="mval">{m.k === 'Generado por' ? simplifyProducer(m.v) : m.v}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className={`final-rec ${rec.cls}`}>
        <div className="rec-title">{rec.title}</div>
        <div className="rec-text">{rec.text}</div>
      </div>

      {(r.raw.length > 0 || r.deep_analysis) && (
        <>
          <button className={`coll-btn${open ? ' is-open' : ''}`} onClick={() => setOpen(o => !o)}>
            <span>Ver detalles técnicos completos</span>
            <IcoChevron open={open} />
          </button>
          {open && (
            <div className="coll-body">
              {r.raw.length > 0 && (
                <table className="raw-tbl">
                  <thead>
                    <tr><th>Campo</th><th>Valor</th><th>Fuente</th></tr>
                  </thead>
                  <tbody>
                    {r.raw.map(row => (
                      <tr key={row.f}>
                        <td className="tbl-f">{row.f}</td>
                        <td className="tbl-v">{row.v || '—'}</td>
                        <td className="tbl-s">{row.s}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
              {r.deep_analysis?.findings?.length > 0 && (
                <table className="raw-tbl" style={{ marginTop: r.raw.length > 0 ? '16px' : 0 }}>
                  <thead>
                    <tr><th>Verificación estructural</th><th>Detalle técnico</th><th>Nivel</th></tr>
                  </thead>
                  <tbody>
                    {r.deep_analysis.findings.map((f, i) => (
                      <tr key={i}>
                        <td className="tbl-f">{f.label}</td>
                        <td className="tbl-v">{f.tech || '—'}</td>
                        <td className="tbl-s">{f.level}</td>
                      </tr>
                    ))}
                    <tr>
                      <td className="tbl-f">Entropía global</td>
                      <td className="tbl-v">{r.deep_analysis.overall_entropy?.toFixed(3)} bits/byte</td>
                      <td className="tbl-s">Forense</td>
                    </tr>
                    <tr>
                      <td className="tbl-f">Revisiones (%%EOF)</td>
                      <td className="tbl-v">{r.deep_analysis.eof_count}</td>
                      <td className="tbl-s">Forense</td>
                    </tr>
                  </tbody>
                </table>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
