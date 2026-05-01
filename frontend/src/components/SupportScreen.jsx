import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { IcoBack } from './Icons';

const API_BASE = import.meta.env.VITE_API_URL ?? '/api';

const FAQS = [
  {
    q: '¿Cómo funciona el análisis de documentos?',
    a: 'DocVerify extrae los metadatos internos del archivo (autor, fechas de creación y modificación, software utilizado, firmas digitales, capas ocultas, etc.) y los analiza en busca de inconsistencias. Cada anomalía detectada descuenta puntos del score de autenticidad. Adicionalmente, si está disponible, se aplica un modelo de inteligencia artificial (Veryfi) para detección avanzada de fraude.',
  },
  {
    q: '¿Qué significa el score de autenticidad?',
    a: 'El score va de 0 a 100 e indica qué tan probable es que el documento sea auténtico según sus metadatos. Score 80–100: el documento no presenta anomalías detectables. Score 60–79: hay advertencias que merecen atención. Score 0–59: se detectaron inconsistencias significativas que sugieren posible manipulación. El score es un indicador técnico orientativo, no una certificación legal.',
  },
  {
    q: '¿Qué formatos de archivo acepta DocVerify?',
    a: 'DocVerify acepta archivos PDF, DOCX, DOC, JPG/JPEG, PNG y TIFF. El tamaño máximo por archivo es de 20 MB. Los archivos protegidos con contraseña no pueden ser analizados.',
  },
  {
    q: '¿Los archivos que subo se guardan en el servidor?',
    a: 'No. Los archivos se procesan temporalmente en el servidor y se eliminan de forma automática e inmediata al terminar el análisis. Solo guardamos el resultado: nombre del archivo, score, alertas y metadatos detectados. Nunca almacenamos el documento original.',
  },
  {
    q: '¿El análisis tiene validez legal o pericial?',
    a: 'No. El análisis de DocVerify es de carácter técnico e informativo. No constituye una certificación pericial, judicial ni legal. Para efectos legales o judiciales, debes recurrir a un perito forense certificado reconocido por la autoridad competente.',
  },
  {
    q: '¿Qué incluye el Plan Pro?',
    a: 'El Plan Pro por $9.990 CLP/mes incluye: análisis ilimitados sin restricciones, acceso a detección de fraude con IA (Veryfi), historial completo de documentos, soporte prioritario y acceso anticipado a nuevas funciones. Puedes cancelar cuando quieras desde tu perfil.',
  },
  {
    q: '¿Cómo cancelo mi suscripción?',
    a: 'Ve a tu Perfil → Plan Pro activo → "Cancelar suscripción". La cancelación es inmediata en el sistema, pero mantienes acceso Pro hasta el vencimiento del período ya pagado. No se emiten reembolsos proporcionales.',
  },
  {
    q: '¿Qué hago si el análisis da un error?',
    a: 'Verifica que: el archivo no esté protegido con contraseña, que sea un formato soportado (PDF, DOCX, JPG, PNG, TIFF) y que el tamaño no supere 20 MB. Si el problema persiste, usa el formulario de contacto de esta página y cuéntanos qué tipo de archivo intentaste analizar.',
  },
];

function FaqItem({ faq }) {
  const [open, setOpen] = useState(false);
  return (
    <div className={`faq-item${open ? ' faq-item--open' : ''}`}>
      <button className="faq-q" onClick={() => setOpen(o => !o)}>
        <span>{faq.q}</span>
        <svg
          className={`chev${open ? ' open' : ''}`}
          width="16" height="16" viewBox="0 0 24 24"
          fill="none" stroke="currentColor" strokeWidth="2"
          strokeLinecap="round" strokeLinejoin="round"
        >
          <polyline points="6 9 12 15 18 9" />
        </svg>
      </button>
      {open && <p className="faq-a">{faq.a}</p>}
    </div>
  );
}

export default function SupportScreen() {
  const navigate = useNavigate();

  const [form,    setForm]    = useState({ name: '', email: '', subject: '', message: '' });
  const [sending, setSending] = useState(false);
  const [sent,    setSent]    = useState(false);
  const [formErr, setFormErr] = useState(null);

  const handleChange = e => setForm(prev => ({ ...prev, [e.target.name]: e.target.value }));

  const handleSubmit = async e => {
    e.preventDefault();
    if (!form.name.trim() || !form.email.trim() || !form.message.trim()) {
      setFormErr('Por favor completa todos los campos requeridos.');
      return;
    }
    setSending(true);
    setFormErr(null);
    try {
      const res = await fetch(`${API_BASE}/support/contact`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(form),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Error al enviar');
      setSent(true);
      setForm({ name: '', email: '', subject: '', message: '' });
    } catch (err) {
      setFormErr(err.message || 'No se pudo enviar el mensaje. Intenta nuevamente.');
    }
    setSending(false);
  };

  return (
    <div className="legal-wrap fade-up">
      <button className="btn btn-ghost" onClick={() => navigate(-1)} style={{ alignSelf: 'flex-start' }}>
        <IcoBack /> Volver
      </button>

      <div className="legal-header">
        <span className="eyebrow">Centro de ayuda</span>
        <h1>Soporte</h1>
        <p className="legal-date">Tiempo de respuesta estimado: 24–48 horas hábiles</p>
      </div>

      <div className="support-grid">

        {/* FAQ */}
        <div>
          <h2 className="support-section-title">Preguntas frecuentes</h2>
          <div className="faq-list">
            {FAQS.map(faq => <FaqItem key={faq.q} faq={faq} />)}
          </div>
        </div>

        {/* Formulario de contacto */}
        <div>
          <h2 className="support-section-title">Contáctanos</h2>

          {sent ? (
            <div className="contact-success">
              <span style={{ fontSize: '28px' }}>✓</span>
              <p style={{ fontWeight: 600, marginBottom: '6px' }}>¡Mensaje enviado!</p>
              <p style={{ fontSize: '13px', color: 'var(--muted)' }}>
                Nos pondremos en contacto en <strong>crisandru2025@gmail.com</strong> en un plazo de 24–48 horas hábiles.
              </p>
              <button className="btn btn-ghost" onClick={() => setSent(false)} style={{ marginTop: '16px', fontSize: '13px' }}>
                Enviar otro mensaje
              </button>
            </div>
          ) : (
            <form className="contact-form" onSubmit={handleSubmit} noValidate>
              <div className="form-group">
                <label className="form-label">Nombre <span className="form-req">*</span></label>
                <input
                  className="form-input"
                  type="text"
                  name="name"
                  value={form.name}
                  onChange={handleChange}
                  placeholder="Tu nombre"
                  maxLength={100}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label">Email <span className="form-req">*</span></label>
                <input
                  className="form-input"
                  type="email"
                  name="email"
                  value={form.email}
                  onChange={handleChange}
                  placeholder="tu@email.com"
                  maxLength={200}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label">Asunto</label>
                <input
                  className="form-input"
                  type="text"
                  name="subject"
                  value={form.subject}
                  onChange={handleChange}
                  placeholder="Ej: Problema al analizar un PDF"
                  maxLength={200}
                />
              </div>

              <div className="form-group">
                <label className="form-label">Mensaje <span className="form-req">*</span></label>
                <textarea
                  className="form-input form-textarea"
                  name="message"
                  value={form.message}
                  onChange={handleChange}
                  placeholder="Describe tu consulta con el mayor detalle posible..."
                  maxLength={2000}
                  rows={5}
                  required
                />
                <span className="form-hint">{form.message.length}/2000</span>
              </div>

              {formErr && (
                <p style={{ color: 'var(--danger)', fontSize: '13px', marginTop: '-8px' }}>{formErr}</p>
              )}

              <button
                className="btn btn-primary"
                type="submit"
                disabled={sending}
                style={{ width: '100%', justifyContent: 'center' }}
              >
                {sending ? 'Enviando…' : 'Enviar mensaje →'}
              </button>

              <p style={{ fontSize: '11px', color: 'var(--muted)', textAlign: 'center' }}>
                También puedes escribirnos directamente a{' '}
                <a href="mailto:crisandru2025@gmail.com" style={{ color: 'var(--accent)' }}>
                  crisandru2025@gmail.com
                </a>
              </p>
            </form>
          )}
        </div>

      </div>
    </div>
  );
}
