import { useNavigate } from 'react-router-dom';
import { IcoBack } from './Icons';

export default function PrivacyScreen() {
  const navigate = useNavigate();
  return (
    <div className="legal-wrap fade-up">
      <button className="btn btn-ghost" onClick={() => navigate(-1)} style={{ alignSelf: 'flex-start' }}>
        <IcoBack /> Volver
      </button>

      <div className="legal-header">
        <span className="eyebrow">Documentación legal</span>
        <h1>Política de Privacidad</h1>
        <p className="legal-date">Última actualización: 1 de mayo de 2025</p>
      </div>

      <div className="legal-body">

        <section className="legal-section">
          <h2>1. Responsable del tratamiento</h2>
          <p>DocVerify es un servicio desarrollado y operado por Cristian Andrés (en adelante, "nosotros" o "DocVerify"), con dirección de contacto: <a href="mailto:crisandru2025@gmail.com">crisandru2025@gmail.com</a>.</p>
          <p>Al usar DocVerify, aceptas el tratamiento de tus datos personales conforme a esta Política de Privacidad y de acuerdo con la legislación chilena vigente, en particular la Ley N° 19.628 sobre Protección de la Vida Privada.</p>
        </section>

        <section className="legal-section">
          <h2>2. Datos que recopilamos</h2>
          <p>Dependiendo de cómo uses DocVerify, podemos recopilar los siguientes datos:</p>
          <ul className="legal-list">
            <li><strong>Datos de cuenta:</strong> Cuando inicias sesión con Google, recibimos tu nombre completo, dirección de correo electrónico y foto de perfil, proporcionados por Google OAuth 2.0.</li>
            <li><strong>Resultados de análisis:</strong> Guardamos los resultados de cada análisis realizado (nombre del archivo, tipo, tamaño, score de autenticidad, alertas y metadatos detectados). No se almacena el archivo original.</li>
            <li><strong>Datos de suscripción:</strong> Si contratas el Plan Pro, guardamos información de la suscripción como estado del plan, fecha de vencimiento y el identificador de pago asignado por Flow. Los datos de tarjeta son gestionados exclusivamente por Flow y nunca llegan a nuestros servidores.</li>
            <li><strong>Datos de uso anónimo:</strong> Para usuarios sin cuenta, registramos la dirección IP de forma temporal con el único fin de controlar el límite gratuito de análisis (3 por IP). No se vincula a ningún perfil personal.</li>
            <li><strong>Mensajes de soporte:</strong> Si nos contactas a través del formulario de soporte, guardamos tu nombre, email y el contenido del mensaje para poder responderte.</li>
          </ul>
        </section>

        <section className="legal-section">
          <h2>3. Cómo usamos tus datos</h2>
          <p>Usamos tus datos exclusivamente para los siguientes fines:</p>
          <ul className="legal-list">
            <li>Identificarte y gestionar tu cuenta de usuario.</li>
            <li>Permitirte acceder a tu historial de análisis.</li>
            <li>Gestionar y controlar los límites de uso según tu plan (gratuito o Pro).</li>
            <li>Procesar pagos y gestionar tu suscripción.</li>
            <li>Responderte si nos contactas por soporte.</li>
            <li>Mejorar el servicio mediante análisis estadístico agregado y anónimo.</li>
          </ul>
          <p>No vendemos, alquilamos ni compartimos tus datos personales con terceros con fines comerciales.</p>
        </section>

        <section className="legal-section">
          <h2>4. Documentos analizados</h2>
          <p>Los archivos que subes a DocVerify son procesados en el servidor de forma temporal. <strong>El archivo original se elimina automáticamente del servidor inmediatamente después de completarse el análisis.</strong> No almacenamos copias de tus documentos.</p>
          <p>Solo conservamos el resultado del análisis: nombre del archivo, tipo de documento, score de autenticidad, alertas detectadas y los metadatos extraídos (como autor, fechas, software de creación). Esta información se guarda asociada a tu cuenta para que puedas consultarla en tu historial.</p>
        </section>

        <section className="legal-section">
          <h2>5. Proveedores y terceros</h2>
          <p>DocVerify utiliza los siguientes servicios de terceros para su funcionamiento:</p>
          <ul className="legal-list">
            <li><strong>Supabase (Estados Unidos):</strong> Plataforma de base de datos y autenticación donde se almacenan los datos de usuario, historial de análisis y suscripciones. Supabase cumple con el estándar SOC 2 Type 2.</li>
            <li><strong>Google OAuth 2.0:</strong> Sistema de autenticación de Google para el inicio de sesión. Solo recibimos los datos que Google nos proporciona (nombre, email, foto). La política de privacidad de Google aplica al proceso de autenticación.</li>
            <li><strong>Flow (Chile):</strong> Pasarela de pago chilena que procesa las transacciones del Plan Pro. Los datos de tarjeta de crédito son gestionados exclusivamente por Flow bajo su normativa PCI-DSS.</li>
            <li><strong>Veryfi (Estados Unidos):</strong> Servicio de detección de fraude mediante inteligencia artificial. Se envían imágenes de los documentos analizados para procesamiento. Los datos se tratan conforme a la política de privacidad de Veryfi.</li>
            <li><strong>Render (Estados Unidos):</strong> Servicio de hosting donde opera el servidor backend de DocVerify.</li>
          </ul>
        </section>

        <section className="legal-section">
          <h2>6. Almacenamiento y seguridad</h2>
          <p>Los datos se almacenan en servidores seguros proporcionados por Supabase con cifrado en reposo y en tránsito (TLS/HTTPS). Implementamos controles de acceso mediante Row Level Security (RLS) para que cada usuario solo pueda acceder a sus propios datos.</p>
          <p>Los datos de cuenta se conservan mientras tu cuenta esté activa. Puedes solicitar la eliminación de tu cuenta y todos tus datos en cualquier momento contactándonos.</p>
        </section>

        <section className="legal-section">
          <h2>7. Tus derechos</h2>
          <p>Conforme a la Ley N° 19.628 y normativa aplicable, tienes derecho a:</p>
          <ul className="legal-list">
            <li><strong>Acceso:</strong> Solicitar información sobre qué datos personales tuyos tenemos.</li>
            <li><strong>Rectificación:</strong> Solicitar la corrección de datos incorrectos.</li>
            <li><strong>Eliminación:</strong> Solicitar la eliminación de tu cuenta y todos los datos asociados.</li>
            <li><strong>Portabilidad:</strong> Solicitar una copia de tus datos en formato legible.</li>
          </ul>
          <p>Para ejercer cualquiera de estos derechos, contáctanos en <a href="mailto:crisandru2025@gmail.com">crisandru2025@gmail.com</a>. Responderemos en un plazo máximo de 30 días.</p>
        </section>

        <section className="legal-section">
          <h2>8. Almacenamiento local (cookies)</h2>
          <p>DocVerify no utiliza cookies de seguimiento ni publicidad. Usamos <em>localStorage</em> del navegador únicamente para:</p>
          <ul className="legal-list">
            <li>Mantener tu sesión activa entre visitas (token de autenticación).</li>
            <li>Controlar el contador de análisis gratuitos para usuarios sin cuenta.</li>
            <li>Gestionar el flujo de pago con Flow (flag temporal que se elimina automáticamente al completar el proceso).</li>
          </ul>
        </section>

        <section className="legal-section">
          <h2>9. Cambios a esta política</h2>
          <p>Podemos actualizar esta Política de Privacidad ocasionalmente. Te notificaremos los cambios significativos mediante un aviso en la plataforma o por correo electrónico. La fecha de la última actualización aparece al inicio de este documento.</p>
        </section>

        <section className="legal-section">
          <h2>10. Contacto</h2>
          <p>Si tienes preguntas sobre esta política o el tratamiento de tus datos, puedes contactarnos en:</p>
          <p><a href="mailto:crisandru2025@gmail.com">crisandru2025@gmail.com</a></p>
        </section>

      </div>
    </div>
  );
}
