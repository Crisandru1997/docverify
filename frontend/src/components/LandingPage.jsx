import { useNavigate } from 'react-router-dom';
import {
  IcoShield, IcoStar,
  IcoMockCheck, IcoMockWarn, IcoMockCrit,
  IcoCalendar, IcoSettings, IcoPenTool,
  IcoLayers, IcoClock, IcoCpu, IcoImage, IcoLock, IcoDiff,
} from './Icons';

/* ── Hero mockup ── */
function HeroMockup() {
  return (
    <div className="l-mockup" aria-hidden="true">
      <div className="l-mock-topbar">
        <div className="l-mock-dot" style={{ background: 'var(--danger)' }} />
        <div className="l-mock-dot" style={{ background: 'var(--warning)' }} />
        <div className="l-mock-dot" style={{ background: 'var(--success)' }} />
        <span className="l-mock-fname">Contrato_Concepcion.pdf</span>
      </div>

      <div className="l-mock-score-row">
        <div className="l-mock-ring l-mock-ring--warn">
          <span className="l-mock-num">73</span>
          <span className="l-mock-denom">/100</span>
        </div>
        <div className="l-mock-score-info">
          <div className="l-mock-score-label" style={{ color: 'var(--warning)' }}>Confianza media</div>
          <div className="l-mock-score-sub">Se detectaron inconsistencias</div>
          <div className="l-mock-bar">
            <div className="l-mock-bar-fill" style={{ width: '73%', background: 'var(--warning)' }} />
          </div>
        </div>
      </div>

      <div className="l-mock-items">
        <div className="l-mock-item l-mock-item--crit">
          <IcoMockCrit /><span>Modificación posterior a la firma</span>
        </div>
        <div className="l-mock-item l-mock-item--warn">
          <IcoMockWarn /><span>Autor no coincide con firmante</span>
        </div>
        <div className="l-mock-item l-mock-item--ok">
          <IcoMockCheck /><span>Integridad del archivo verificada</span>
        </div>
        <div className="l-mock-item l-mock-item--ok">
          <IcoMockCheck /><span>Estructura PDF válida</span>
        </div>
      </div>

      <div className="l-mock-meta">
        <div className="l-mock-meta-row"><span>Autor</span><span>Juan García</span></div>
        <div className="l-mock-meta-row"><span>Creado</span><span>15 mar 2024</span></div>
        <div className="l-mock-meta-row"><span>Modificado</span><span>18 mar 2024</span></div>
        <div className="l-mock-meta-row">
          <span>Firma digital</span>
          <span style={{ color: 'var(--success)' }}>Sí</span>
        </div>
      </div>
    </div>
  );
}

/* ── Hero floating background ── */
function FloatingBg() {
  return (
    <div className="l-float-bg" aria-hidden="true">
      <div className="l-float-grid" />
      <div className="l-float-grid-sm" />
      <div className="l-float-blob l-float-blob--1" />
      <div className="l-float-blob l-float-blob--2" />
      <div className="l-float-blob l-float-blob--3" />
      <div className="l-float-blob l-float-blob--4" />
      <div className="l-float-blob l-float-blob--5" />
    </div>
  );
}

/* ── Stats strip ── */
const STATS = [
  { num: '92%',  label: 'aumento en fraude documental en Chile (2024)' },
  { num: '$38B', label: 'en perjuicios anuales por documentos falsificados' },
  { num: '30s',  label: 'promedio por análisis completo en DocVerify' },
];

function StatsStrip() {
  return (
    <div className="l-stats-strip">
      {STATS.map((s, i) => (
        <div key={i} className="l-stat-item">
          <div className="l-stat-num">{s.num}</div>
          <div className="l-stat-label">{s.label}</div>
        </div>
      ))}
    </div>
  );
}

/* ── Step icons ── */
function IcoStepUpload() {
  return (
    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
      <polyline points="17 8 12 3 7 8"/>
      <line x1="12" y1="3" x2="12" y2="15"/>
    </svg>
  );
}

function IcoStepScan() {
  return (
    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="11" cy="11" r="8"/>
      <line x1="21" y1="21" x2="16.65" y2="16.65"/>
    </svg>
  );
}

function IcoStepResult() {
  return (
    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
    </svg>
  );
}

/* ── Document type icons ── */
function IcoInvoice() {
  return (
    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="18" height="18" rx="2"/>
      <line x1="7" y1="8" x2="17" y2="8"/>
      <line x1="7" y1="12" x2="17" y2="12"/>
      <line x1="7" y1="16" x2="13" y2="16"/>
    </svg>
  );
}

function IcoContract() {
  return (
    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
      <polyline points="14 2 14 8 20 8"/>
      <line x1="16" y1="13" x2="8" y2="13"/>
      <line x1="16" y1="17" x2="8" y2="17"/>
      <polyline points="10 9 9 9 8 9"/>
    </svg>
  );
}

function IcoPurchaseOrder() {
  return (
    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/>
      <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/>
    </svg>
  );
}

function IcoId() {
  return (
    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <rect x="2" y="5" width="20" height="14" rx="2"/>
      <circle cx="8.5" cy="12" r="2.5"/>
      <path d="M14 9h4M14 12h3M14 15h2"/>
    </svg>
  );
}

function IcoBlueprint() {
  return (
    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="18" height="18" rx="2"/>
      <path d="M9 3v18M3 9h6M3 15h6"/>
      <path d="M15 7l2 2-2 2M15 13l2 2-2 2"/>
    </svg>
  );
}

function IcoPhoto() {
  return (
    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="18" height="18" rx="2"/>
      <circle cx="8.5" cy="8.5" r="1.5"/>
      <polyline points="21 15 16 10 5 21"/>
    </svg>
  );
}

const DOC_TYPES = [
  { Icon: IcoInvoice,       label: 'Facturas',           desc: 'Montos, RUT o datos alterados' },
  { Icon: IcoContract,      label: 'Contratos',          desc: 'Firmas y fechas de modificación' },
  { Icon: IcoPurchaseOrder, label: 'Órdenes de compra',  desc: 'Ítems, totales y proveedor' },
  { Icon: IcoId,            label: 'Cédulas y pasaportes', desc: 'Edición digital de datos personales' },
  { Icon: IcoBlueprint,     label: 'Planos y certificados', desc: 'Capas ocultas y metadatos técnicos' },
  { Icon: IcoPhoto,         label: 'Imágenes de docs',   desc: 'EXIF, cámara, GPS, software' },
];

/* ── Empresa section ── */
function EmpresaSection({ navigate }) {
  return (
    <section className="l-empresa">
      <div className="l-empresa-glow" aria-hidden="true" />
      <div className="l-empresa-inner">
        <span className="l-empresa-eyebrow">Para equipos y empresas</span>
        <h2 className="l-empresa-h2">
          El fraude documental aumentó un 92%<br />en Chile en 2024
        </h2>
        <p className="l-empresa-sub">
          ¿Tu empresa maneja órdenes de compra y facturas de proveedores?
          DocVerify detecta manipulaciones que el ojo humano no ve —
          fuentes mezcladas, metadatos falsificados, texto oculto y firmas digitales comprometidas.
          Protege tu empresa antes de aprobar un pago.
        </p>
        <div className="l-empresa-feats">
          {['Hasta 5 usuarios por cuenta', 'Informes PDF con logo corporativo', 'Historial de análisis por usuario', 'Soporte prioritario por email'].map(f => (
            <div key={f} className="l-empresa-feat">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <polyline points="20 6 9 17 4 12"/>
              </svg>
              {f}
            </div>
          ))}
        </div>
        <button className="btn btn-primary l-btn-lg" onClick={() => navigate('/soporte')}>
          Contactar al equipo de ventas
        </button>
        <p className="l-empresa-note">Respuesta en menos de 24 horas hábiles</p>
      </div>
    </section>
  );
}

/* ── Science section icons ── */
function IcoFingerprint() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 10a2 2 0 0 0-2 2c0 1.02-.1 2.51-.26 4"/>
      <path d="M14 13.12c0 2.38 0 6.38-1 8.88"/>
      <path d="M17.29 21.02c.12-.6.43-2.3.5-3.02"/>
      <path d="M2 12a10 10 0 0 1 18-6"/>
      <path d="M2 17h2"/>
      <path d="M20.56 9a10 10 0 0 1 .44 3"/>
      <path d="M5 19.5C5.5 18 6 15 6 12a6 6 0 0 1 .34-2"/>
      <path d="M8.65 22c.21-.66.45-1.32.57-2"/>
      <path d="M9 6.8a6 6 0 0 1 9 5.2v2"/>
    </svg>
  );
}

function IcoFontMix() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="4 7 4 4 20 4 20 7"/>
      <line x1="9" y1="20" x2="15" y2="20"/>
      <line x1="12" y1="4" x2="12" y2="20"/>
      <line x1="5" y1="12" x2="19" y2="12"/>
    </svg>
  );
}

function IcoEntropy() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
    </svg>
  );
}

function IcoAiDetect() {
  return (
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="18" height="18" rx="2"/>
      <path d="M9 9h1v6H9M15 9h-1.5a1.5 1.5 0 0 0 0 3H15m0 0h-1.5a1.5 1.5 0 0 0 0 3H15"/>
    </svg>
  );
}

const SCIENCE_CARDS = [
  {
    Icon: IcoFingerprint,
    tech: 'Huella binaria del software',
    source: 'Adhatarao & Lauradoux — IFIP SEC 2022',
  },
  {
    Icon: IcoFontMix,
    tech: 'Detección de manipulación por fuentes',
    source: 'Bland, Iyer & Levchenko — Univ. de Illinois 2022',
  },
  {
    Icon: IcoEntropy,
    tech: 'Análisis de entropía estructural',
    source: 'ScienceDirect — Digital Forensics 2025',
  },
  {
    Icon: IcoAiDetect,
    tech: 'Detección de contenido generado por IA',
    source: 'Veryfi AI Detection API',
  },
];

function ScienceSection({ navigate }) {
  return (
    <section className="l-science">
      <div className="l-science-hdr">
        <span className="eyebrow">Investigación científica aplicada</span>
        <h2 className="l-h2" style={{ marginBottom: '10px' }}>No es magia, es ciencia</h2>
        <p className="l-science-sub">
          DocVerify implementa técnicas de forensia digital desarrolladas por universidades e instituciones de investigación,
          disponibles por primera vez en una herramienta accesible para empresas latinoamericanas.
        </p>
      </div>
      <div className="l-science-grid">
        {SCIENCE_CARDS.map((c, i) => (
          <div key={i} className="l-science-card">
            <div className="l-science-icon"><c.Icon /></div>
            <div className="l-science-tech">{c.tech}</div>
            <div className="l-science-source">{c.source}</div>
          </div>
        ))}
      </div>
      <div className="l-science-footer">
        <button
          className="l-science-link"
          onClick={() => navigate('/metodologia')}
        >
          Ver metodología completa →
        </button>
      </div>
    </section>
  );
}

/* ── Data ── */
const STEPS = [
  {
    n: '01',
    Icon: IcoStepUpload,
    title: 'Sube tu documento',
    desc: 'Arrastra o selecciona un PDF, DOCX, JPG o PNG. Hasta 20 MB. El archivo se elimina automáticamente tras el análisis.',
  },
  {
    n: '02',
    Icon: IcoStepScan,
    title: 'Analizamos los metadatos',
    desc: 'Extraemos más de 20 indicadores: fechas, autor, software de creación, firmas digitales, capas ocultas y datos EXIF.',
  },
  {
    n: '03',
    Icon: IcoStepResult,
    title: 'Recibes el resultado',
    desc: 'Un score de 0 a 100, alertas clasificadas por severidad y un informe completo descargable. Todo en menos de 30 segundos.',
  },
];

const DETECTS = [
  { Icon: IcoCalendar, label: 'Fechas manipuladas',     desc: 'Detecta cuando la modificación es posterior a la firma o la creación.' },
  { Icon: IcoSettings, label: 'Software sospechoso',     desc: 'Identifica editores de imagen usados para generar documentos de texto.' },
  { Icon: IcoPenTool,  label: 'Firma vs. autor',         desc: 'Compara el autor del archivo con el nombre del firmante digital.' },
  { Icon: IcoLayers,   label: 'Capas y objetos ocultos', desc: 'Detecta contenido invisible que puede indicar alteración del original.' },
  { Icon: IcoClock,    label: 'Ediciones posteriores',   desc: 'Cuenta guardados incrementales que revelan modificaciones al original.' },
  { Icon: IcoCpu,      label: 'Detección con IA',        desc: 'Análisis avanzado con inteligencia artificial para detectar fraude.' },
  { Icon: IcoImage,    label: 'Metadatos EXIF',          desc: 'Cámara, ubicación GPS y fecha real de captura en imágenes.' },
  { Icon: IcoLock,     label: 'Cifrado y permisos',      desc: 'Verifica protecciones, restricciones de edición y estado de cifrado.' },
  { Icon: IcoDiff,     label: 'Comparación de versiones', desc: 'Detecta cambios entre dos versiones del mismo documento: metadata, texto, estructura y hash.' },
];

const FREE_FEATURES = [
  '20 análisis por mes calendario',
  'Detección de manipulación digital',
  'Análisis de metadatos y EXIF',
  'Informe descargable en PDF',
  'Historial de documentos',
];

const PRO_FEATURES = [
  'Análisis ilimitados sin restricciones',
  'Comparación entre versiones de documentos',
  'Detección de fraude con IA',
  'Todo lo del plan gratuito',
  'Soporte prioritario',
];

const EMPRESA_FEATURES = [
  'Todo lo del plan Pro incluido',
  'Hasta 5 usuarios con la misma cuenta',
  'Informes PDF con logo de la empresa',
  'Historial de análisis por usuario',
  'Soporte prioritario por email',
];

const TESTIMONIALS = [
  { text: 'Detectó en segundos que un contrato había sido modificado después de la firma. Impresionante.', role: 'Abogado corporativo' },
  { text: 'Lo uso para verificar documentos de proveedores antes de firmar. Me da tranquilidad extra.', role: 'Gerente de compras' },
  { text: 'Simple, rápido y sin instalar nada. Exactamente lo que necesitaba.', role: 'Contador auditor' },
  { text: 'Ahora exigimos que todos los contratos de proveedores pasen por DocVerify antes de aprobarse.', role: 'Director de operaciones' },
];

/* ── Component ── */
export default function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="landing fade-up">

      {/* ── Hero ── */}
      <section className="l-hero">
        <FloatingBg />
        <div className="l-hero-text" style={{ position: 'relative', zIndex: 1 }}>
          <span className="eyebrow">Verifica, compara y protege tus documentos</span>
          <h1 className="l-h1">
            Es auténtico<br />
            <span className="l-h1-accent">tu documento?</span>
          </h1>
          <p className="l-hero-sub">
            DocVerify analiza metadatos, detecta manipulaciones digitales y compara versiones de un mismo documento. Score de confianza en segundos. Sin instalar nada.
          </p>
          <div className="l-hero-btns">
            <button className="btn btn-primary l-btn-lg" onClick={() => navigate('/login')}>
              Comenzar gratis
            </button>
            <button className="btn btn-ghost l-btn-lg" onClick={() => navigate('/app')}>
              Probar sin registrarse
            </button>
          </div>
          <p className="l-hero-note">Sin tarjeta de crédito · Plan gratuito con 20 análisis/mes</p>
        </div>
        <div className="l-hero-visual" style={{ position: 'relative', zIndex: 1 }}>
          <HeroMockup />
        </div>
      </section>

      {/* ── Stats strip ── */}
      <StatsStrip />

      {/* ── Trust bar ── */}
      <div className="l-trust">
        <span className="l-trust-label">Formatos soportados</span>
        {['PDF', 'DOCX', 'DOC', 'JPG', 'PNG', 'TIFF'].map(f => (
          <span key={f} className="chip">{f}</span>
        ))}
        <span className="l-trust-sep" />
        <span className="l-trust-label">Hasta 20 MB por archivo</span>
      </div>

      {/* ── Science section ── */}
      <ScienceSection navigate={navigate} />

      {/* ── How it works ── */}
      <section className="l-section">
        <div className="l-section-hdr">
          <span className="eyebrow">Proceso</span>
          <h2 className="l-h2">Cómo funciona</h2>
          <p className="l-section-sub">Obtén el análisis forense de cualquier documento en menos de 30 segundos.</p>
        </div>
        <div className="l-steps">
          {STEPS.map((s, i) => (
            <div key={s.n} className="l-step">
              {i < STEPS.length - 1 && <div className="l-step-connector" aria-hidden="true" />}
              <div className="l-step-icon-wrap"><s.Icon /></div>
              <div className="l-step-n">{s.n}</div>
              <h3 className="l-step-title">{s.title}</h3>
              <p className="l-step-desc">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── What we detect ── */}
      <section className="l-section l-section--alt">
        <div className="l-section-hdr">
          <span className="eyebrow">Análisis forense</span>
          <h2 className="l-h2">Qué detectamos</h2>
          <p className="l-section-sub">Más de 20 indicadores forenses analizados en cada documento.</p>
        </div>
        <div className="l-detect-grid">
          {DETECTS.map(d => (
            <div key={d.label} className="l-detect-card">
              <div className="l-detect-icon-wrap"><d.Icon /></div>
              <div>
                <div className="l-detect-label">{d.label}</div>
                <div className="l-detect-desc">{d.desc}</div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* ── Document types ── */}
      <section className="l-section">
        <div className="l-section-hdr">
          <span className="eyebrow">Cobertura</span>
          <h2 className="l-h2">Documentos que analizamos</h2>
          <p className="l-section-sub">Desde facturas y contratos hasta imágenes de cédula y planos técnicos.</p>
        </div>
        <div className="l-doctype-grid">
          {DOC_TYPES.map(d => (
            <div key={d.label} className="l-doctype-card">
              <div className="l-doctype-icon"><d.Icon /></div>
              <div className="l-doctype-label">{d.label}</div>
              <div className="l-doctype-desc">{d.desc}</div>
            </div>
          ))}
        </div>
      </section>

      {/* ── Testimonials ── */}
      <section className="l-section l-section--alt">
        <div className="l-section-hdr">
          <span className="eyebrow">Testimonios</span>
          <h2 className="l-h2">Lo que dicen nuestros usuarios</h2>
        </div>
        <div className="l-testi-grid">
          {TESTIMONIALS.map((t, i) => (
            <div key={i} className="l-testi-card">
              <div className="l-testi-stars">
                {Array.from({ length: 5 }).map((_, k) => (
                  <span key={k} style={{ color: 'var(--warning)' }}><IcoStar /></span>
                ))}
              </div>
              <p className="l-testi-text">"{t.text}"</p>
              <div className="l-testi-role">— {t.role}</div>
            </div>
          ))}
        </div>
      </section>

      {/* ── Pricing ── */}
      <section className="l-section">
        <div className="l-section-hdr">
          <span className="eyebrow">Precios</span>
          <h2 className="l-h2">Planes y precios</h2>
          <p className="l-section-sub">Empieza gratis. Actualiza cuando lo necesites.</p>
        </div>
        <div className="l-plans l-plans--three">
          <div className="l-plan-card">
            <div className="l-plan-name">Gratuito</div>
            <div className="l-plan-price">
              <span className="l-plan-amt">$0</span>
              <span className="l-plan-per"> / mes</span>
            </div>
            <ul className="l-plan-feats">
              {FREE_FEATURES.map(f => (
                <li key={f}><span className="pf-check pf-check--ok">✓</span>{f}</li>
              ))}
            </ul>
            <button className="btn btn-ghost plan-btn" onClick={() => navigate('/login')}>
              Crear cuenta gratis
            </button>
          </div>

          <div className="l-plan-card l-plan-card--pro">
            <span className="plan-badge plan-badge--pro" style={{ alignSelf: 'flex-start' }}>Recomendado</span>
            <div className="l-plan-name">Pro</div>
            <div className="l-plan-price">
              <span className="l-plan-amt">$9.990</span>
              <span className="l-plan-per"> CLP / mes</span>
            </div>
            <ul className="l-plan-feats">
              {PRO_FEATURES.map(f => (
                <li key={f}><span className="pf-check pf-check--pro">✓</span>{f}</li>
              ))}
            </ul>
            <button className="btn btn-primary plan-btn" onClick={() => navigate('/planes')}>
              Ver Plan Pro
            </button>
          </div>

          <div className="l-plan-card l-plan-card--empresa">
            <span className="plan-badge plan-badge--empresa" style={{ alignSelf: 'flex-start' }}>Empresas</span>
            <div className="l-plan-name">Empresa</div>
            <div className="l-plan-price">
              <span className="l-plan-amt">$49.990</span>
              <span className="l-plan-per"> CLP / mes</span>
            </div>
            <ul className="l-plan-feats">
              {EMPRESA_FEATURES.map(f => (
                <li key={f}><span className="pf-check pf-check--empresa">✓</span>{f}</li>
              ))}
            </ul>
            <button className="btn btn-ghost plan-btn" onClick={() => navigate('/soporte')}>
              Contactar para activar
            </button>
          </div>
        </div>
        <p style={{ textAlign: 'center', fontSize: '12px', color: 'var(--muted)', marginTop: '16px' }}>
          Pago seguro procesado por Flow · Cancela cuando quieras
        </p>
      </section>

      {/* ── Empresa section ── */}
      <div style={{ padding: '0 0 60px' }}>
        <EmpresaSection navigate={navigate} />
      </div>

      {/* ── Final CTA ── */}
      <section className="l-cta">
        <div className="l-cta-glow" aria-hidden="true" />
        <IcoShield />
        <h2 className="l-cta-h2">Comienza a verificar documentos hoy</h2>
        <p className="l-cta-sub">
          Gratis, sin tarjeta de crédito, sin instalaciones.<br />
          20 análisis al mes en el plan base.
        </p>
        <div className="l-hero-btns" style={{ justifyContent: 'center' }}>
          <button className="btn btn-primary l-btn-lg" onClick={() => navigate('/login')}>
            Crear cuenta gratis
          </button>
          <button className="btn btn-ghost l-btn-lg" onClick={() => navigate('/app')}>
            Probar sin registrarse
          </button>
        </div>
      </section>

    </div>
  );
}
