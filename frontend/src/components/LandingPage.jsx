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

/* ── Step icons ── */
function IcoStepUpload() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
      <polyline points="17 8 12 3 7 8"/>
      <line x1="12" y1="3" x2="12" y2="15"/>
    </svg>
  );
}

function IcoStepScan() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="11" cy="11" r="8"/>
      <line x1="21" y1="21" x2="16.65" y2="16.65"/>
    </svg>
  );
}

function IcoStepResult() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
    </svg>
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
  'Informe descargable en .txt',
  'Historial de documentos',
];

const PRO_FEATURES = [
  'Análisis ilimitados sin restricciones',
  'Comparación entre versiones de documentos',
  'Detección de fraude con IA',
  'Todo lo del plan gratuito',
  'Soporte prioritario',
];

const TESTIMONIALS = [
  { text: 'Detectó en segundos que un contrato había sido modificado después de la firma. Impresionante.', role: 'Abogado corporativo' },
  { text: 'Lo uso para verificar documentos de proveedores antes de firmar. Me da tranquilidad extra.', role: 'Gerente de compras' },
  { text: 'Simple, rápido y sin instalar nada. Exactamente lo que necesitaba.', role: 'Contador auditor' },
];

/* ── Component ── */
export default function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="landing fade-up">

      {/* ── Hero ── */}
      <section className="l-hero">
        <div className="l-hero-text">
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
        <div className="l-hero-visual">
          <HeroMockup />
        </div>
      </section>

      {/* ── Trust bar ── */}
      <div className="l-trust">
        <span className="l-trust-label">Formatos soportados</span>
        {['PDF', 'DOCX', 'DOC', 'JPG', 'PNG', 'TIFF'].map(f => (
          <span key={f} className="chip">{f}</span>
        ))}
        <span className="l-trust-sep" />
        <span className="l-trust-label">Hasta 20 MB por archivo</span>
      </div>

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

      {/* ── Testimonials ── */}
      <section className="l-section">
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
      <section className="l-section l-section--alt">
        <div className="l-section-hdr">
          <span className="eyebrow">Precios</span>
          <h2 className="l-h2">Planes y precios</h2>
          <p className="l-section-sub">Empieza gratis. Actualiza cuando lo necesites.</p>
        </div>
        <div className="l-plans">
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
        </div>
        <p style={{ textAlign: 'center', fontSize: '12px', color: 'var(--muted)', marginTop: '16px' }}>
          Pago seguro procesado por Flow · Cancela cuando quieras
        </p>
      </section>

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
