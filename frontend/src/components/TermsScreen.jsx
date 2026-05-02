import { useNavigate } from 'react-router-dom';
import { IcoBack } from './Icons';

export default function TermsScreen() {
  const navigate = useNavigate();
  return (
    <div className="legal-wrap fade-up">
      <button className="btn btn-ghost" onClick={() => navigate(-1)} style={{ alignSelf: 'flex-start' }}>
        <IcoBack /> Volver
      </button>

      <div className="legal-header">
        <span className="eyebrow">Documentación legal</span>
        <h1>Términos de Uso</h1>
        <p className="legal-date">Última actualización: 1 de mayo de 2025</p>
      </div>

      <div className="legal-body">

        <section className="legal-section">
          <h2>1. Aceptación de los términos</h2>
          <p>Al acceder o usar DocVerify, aceptas quedar obligado por estos Términos de Uso. Si no estás de acuerdo con alguno de ellos, no debes usar el servicio. El uso continuado de DocVerify tras cualquier modificación de estos términos implica tu aceptación de las condiciones actualizadas.</p>
        </section>

        <section className="legal-section">
          <h2>2. Descripción del servicio</h2>
          <p>DocVerify es un servicio desarrollado y operado por <strong>CristianDev</strong>. Es una plataforma de análisis forense de documentos digitales que permite a los usuarios verificar la autenticidad de archivos (PDF, DOCX, imágenes) mediante la extracción y análisis de metadatos, detección de inconsistencias y generación de un score de autenticidad orientativo.</p>
          <p>DocVerify no es un laboratorio forense certificado ni un organismo de acreditación legal. El análisis proporcionado es de carácter técnico e informativo.</p>
        </section>

        <section className="legal-section">
          <h2>3. Cuentas de usuario</h2>
          <p>Para acceder al Plan Gratuito completo (20 análisis/mes) o al Plan Pro, debes crear una cuenta mediante Google OAuth. Eres responsable de mantener la confidencialidad de tu sesión y de todas las acciones realizadas desde tu cuenta.</p>
          <p>Debes tener al menos 18 años para usar DocVerify. Al crear una cuenta, declaras que la información que proporcionas es veraz y actualizada.</p>
        </section>

        <section className="legal-section">
          <h2>4. Uso aceptable</h2>
          <p>Aceptas usar DocVerify únicamente para fines lícitos. Está expresamente prohibido:</p>
          <ul className="legal-list">
            <li>Subir documentos que contengan malware, código malicioso o exploits.</li>
            <li>Usar DocVerify para verificar la autenticidad de documentos con el fin de cometer fraude, falsificación u otro delito.</li>
            <li>Intentar acceder a datos de otros usuarios o vulnerar la seguridad del sistema.</li>
            <li>Realizar scraping, ingeniería inversa o automatizar el uso masivo del servicio sin autorización expresa.</li>
            <li>Revender, sublicenciar o comercializar el acceso a DocVerify sin autorización escrita.</li>
          </ul>
          <p>DocVerify se reserva el derecho de suspender o eliminar cuentas que incumplan estas condiciones sin previo aviso ni reembolso.</p>
        </section>

        <section className="legal-section">
          <h2>5. Alcance y limitaciones del análisis</h2>
          <p><strong>El análisis de DocVerify es orientativo y no constituye una certificación legal, pericial ni judicial.</strong> El score de autenticidad es un indicador técnico basado en la información contenida en los metadatos del archivo; no garantiza ni certifica la autenticidad o falsedad definitiva de un documento.</p>
          <p>Para efectos legales, judiciales o periciales, se debe recurrir a un perito forense certificado y reconocido por las autoridades competentes. DocVerify no asume responsabilidad por decisiones tomadas basándose en los resultados del análisis.</p>
        </section>

        <section className="legal-section">
          <h2>6. Planes y pagos</h2>
          <p><strong>Plan Gratuito:</strong> Permite hasta 20 análisis por mes calendario sin costo. Los usuarios sin cuenta pueden realizar hasta 3 análisis en total desde la misma dirección IP.</p>
          <p><strong>Plan Pro:</strong> Permite análisis ilimitados por un precio de $9.990 CLP por mes. El cobro se realiza a través de Flow, pasarela de pago chilena, al momento de completar la suscripción.</p>
          <p>El Plan Pro tiene una vigencia de 30 días desde la fecha de activación. Para renovarlo, el usuario debe realizar un nuevo pago desde la sección "Planes" de su perfil.</p>
        </section>

        <section className="legal-section">
          <h2>7. Cancelación y reembolsos</h2>
          <p>Puedes cancelar tu suscripción Pro en cualquier momento desde tu perfil. Al cancelar, mantendrás acceso al Plan Pro hasta el vencimiento del período ya pagado. No se emiten reembolsos proporcionales por los días no utilizados.</p>
          <p>Excepcionalmente, se podrá evaluar un reembolso en caso de error técnico comprobable de nuestra parte que haya impedido el uso del servicio durante un período significativo del período pagado. Para solicitarlo, contáctanos en <a href="mailto:crisandru2025@gmail.com">crisandru2025@gmail.com</a> dentro de los 7 días siguientes al cobro.</p>
        </section>

        <section className="legal-section">
          <h2>8. Propiedad intelectual</h2>
          <p>DocVerify y todos sus componentes (código, diseño, marca, logotipos, textos) son propiedad de <strong>CristianDev</strong> y están protegidos por las leyes de propiedad intelectual aplicables. Queda prohibida su reproducción total o parcial sin autorización expresa por escrito.</p>
          <p>Los documentos que subes a DocVerify son de tu exclusiva propiedad. DocVerify no reclama ningún derecho sobre ellos.</p>
        </section>

        <section className="legal-section">
          <h2>9. Limitación de responsabilidad</h2>
          <p>DocVerify se proporciona "tal como está" y "según disponibilidad". En la máxima medida permitida por la ley, no garantizamos disponibilidad ininterrumpida, ni la exactitud absoluta de los resultados de análisis.</p>
          <p>En ningún caso CristianDev, DocVerify ni sus colaboradores serán responsables por daños indirectos, incidentales, especiales o consecuentes derivados del uso o la imposibilidad de uso del servicio, incluidos, entre otros, pérdidas de datos, pérdidas económicas o daños reputacionales.</p>
          <p>La responsabilidad total de DocVerify hacia un usuario no excederá el monto pagado por dicho usuario en los 30 días previos al evento que originó el reclamo.</p>
        </section>

        <section className="legal-section">
          <h2>10. Modificaciones del servicio</h2>
          <p>DocVerify se reserva el derecho de modificar, suspender o interrumpir el servicio (o cualquier parte de él) en cualquier momento, con o sin previo aviso. También podemos modificar los precios con un aviso mínimo de 30 días.</p>
        </section>

        <section className="legal-section">
          <h2>11. Ley aplicable y jurisdicción</h2>
          <p>Estos Términos de Uso se rigen por las leyes de la República de Chile. Cualquier controversia derivada de su interpretación o cumplimiento se someterá a los tribunales ordinarios de justicia de Santiago de Chile.</p>
        </section>

        <section className="legal-section">
          <h2>12. Contacto</h2>
          <p>Para consultas sobre estos términos, contáctanos en:</p>
          <p><a href="mailto:crisandru2025@gmail.com">crisandru2025@gmail.com</a></p>
        </section>

      </div>
    </div>
  );
}
