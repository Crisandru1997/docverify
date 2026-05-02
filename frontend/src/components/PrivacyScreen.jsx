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
          <p>DocVerify es un servicio desarrollado y operado por <strong>CristianDev</strong> (en adelante, "nosotros" o "DocVerify"), contacto: <a href="mailto:contacto@cristiandev.cl">contacto@cristiandev.cl</a>.</p>
          <p>Al usar DocVerify aceptas el tratamiento de tus datos personales conforme a esta Política de Privacidad y a la legislación chilena vigente, en particular la Ley N° 19.628 sobre Protección de la Vida Privada.</p>
        </section>

        <section className="legal-section">
          <h2>2. Datos que recopilamos</h2>
          <p>Dependiendo de cómo uses el servicio, podemos recopilar los siguientes datos:</p>
          <ul className="legal-list">
            <li><strong>Datos de cuenta:</strong> Cuando inicias sesión con Google recibimos tu nombre, correo electrónico y foto de perfil, proporcionados por el servicio de autenticación de Google.</li>
            <li><strong>Resultados de análisis:</strong> Guardamos el resultado de cada análisis: nombre del archivo, tipo, tamaño, score de autenticidad y los metadatos detectados. <strong>No almacenamos el archivo original.</strong></li>
            <li><strong>Datos de suscripción:</strong> Si contratas el Plan Pro guardamos el estado de tu suscripción, la fecha de vigencia y el identificador de pago. Los datos de tarjeta son gestionados exclusivamente por el procesador de pagos y nunca llegan a nuestros servidores.</li>
            <li><strong>Uso anónimo:</strong> Para usuarios sin cuenta registramos la dirección IP de forma temporal únicamente para controlar el límite de análisis gratuitos. Este dato no se vincula a ningún perfil personal.</li>
            <li><strong>Mensajes de soporte:</strong> Si nos contactas mediante el formulario de soporte guardamos tu nombre, email y el contenido del mensaje para poder responderte.</li>
          </ul>
        </section>

        <section className="legal-section">
          <h2>3. Cómo usamos tus datos</h2>
          <p>Usamos tus datos exclusivamente para los siguientes fines:</p>
          <ul className="legal-list">
            <li>Identificarte y gestionar tu cuenta de usuario.</li>
            <li>Permitirte acceder a tu historial de análisis.</li>
            <li>Controlar los límites de uso según tu plan.</li>
            <li>Procesar pagos y gestionar tu suscripción.</li>
            <li>Responderte si nos contactas por soporte.</li>
            <li>Mejorar el servicio mediante análisis estadístico agregado y anónimo.</li>
          </ul>
          <p>No vendemos, alquilamos ni compartimos tus datos personales con terceros con fines comerciales.</p>
        </section>

        <section className="legal-section">
          <h2>4. Documentos analizados</h2>
          <p>Los archivos que subes a DocVerify se procesan de forma temporal en nuestros servidores. <strong>El archivo original se elimina automáticamente al finalizar el análisis.</strong> No almacenamos copias de tus documentos.</p>
          <p>Como parte del análisis, el documento puede ser enviado a un servicio externo de detección de fraude mediante inteligencia artificial. Este servicio procesa el contenido del archivo con el único fin de identificar indicios de manipulación y está sujeto a sus propias condiciones de privacidad.</p>
          <p>Solo conservamos el resultado del análisis (metadatos detectados, score, alertas), asociado a tu cuenta para que puedas consultarlo en tu historial.</p>
        </section>

        <section className="legal-section">
          <h2>5. Servicios de terceros</h2>
          <p>DocVerify utiliza servicios de terceros necesarios para su funcionamiento:</p>
          <ul className="legal-list">
            <li><strong>Autenticación:</strong> Usamos Google OAuth 2.0 para el inicio de sesión. Solo recibimos los datos que Google nos proporciona (nombre, email, foto de perfil). La política de privacidad de Google aplica a dicho proceso.</li>
            <li><strong>Procesamiento de pagos:</strong> Los pagos del Plan Pro se procesan a través de Flow, pasarela de pago chilena, bajo su normativa y estándares de seguridad. Los datos de tarjeta son gestionados exclusivamente por Flow.</li>
            <li><strong>Infraestructura:</strong> Utilizamos proveedores de servicios en la nube para almacenar datos y alojar el servicio. Estos proveedores acceden a los datos únicamente para prestar sus servicios de infraestructura y están sujetos a acuerdos de confidencialidad.</li>
            <li><strong>Detección de fraude:</strong> El análisis avanzado con inteligencia artificial se realiza a través de un servicio externo especializado. Los documentos enviados a dicho servicio se procesan conforme a sus propias políticas de privacidad.</li>
          </ul>
        </section>

        <section className="legal-section">
          <h2>6. Almacenamiento y seguridad</h2>
          <p>Los datos se almacenan en servidores seguros con cifrado en reposo y en tránsito (HTTPS/TLS). Implementamos controles de acceso que garantizan que cada usuario solo pueda ver sus propios datos.</p>
          <p>Los datos de cuenta se conservan mientras tu cuenta esté activa. Puedes solicitar la eliminación completa de tu cuenta y datos en cualquier momento contactándonos.</p>
          <p>Aunque implementamos medidas de seguridad razonables, ningún sistema es completamente infalible. Te recomendamos no subir documentos que contengan información extremadamente sensible más allá de lo necesario para el análisis.</p>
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
          <p>Para ejercer cualquiera de estos derechos escríbenos a <a href="mailto:contacto@cristiandev.cl">contacto@cristiandev.cl</a>. Responderemos en un plazo máximo de 30 días.</p>
        </section>

        <section className="legal-section">
          <h2>8. Almacenamiento en el navegador</h2>
          <p>DocVerify no utiliza cookies de seguimiento ni publicidad. Usamos el almacenamiento local del navegador (<em>localStorage</em>) únicamente para mantener tu sesión activa y gestionar el flujo de uso de la aplicación. Estos datos permanecen en tu dispositivo y no se comparten con terceros.</p>
        </section>

        <section className="legal-section">
          <h2>9. Cambios a esta política</h2>
          <p>Podemos actualizar esta Política de Privacidad ocasionalmente. Notificaremos los cambios significativos mediante un aviso en la plataforma. La fecha de última actualización figura al inicio de este documento.</p>
        </section>

        <section className="legal-section">
          <h2>10. Contacto</h2>
          <p>Cualquier consulta sobre esta política o el tratamiento de tus datos puedes dirigirla a:</p>
          <p><a href="mailto:contacto@cristiandev.cl">contacto@cristiandev.cl</a></p>
        </section>

      </div>
    </div>
  );
}
