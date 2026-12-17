# DocVerify

[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/Crisandru1997/docverify/badge)](https://scorecard.dev/viewer/?uri=github.com/Crisandru1997/docverify)
[![Pruebas](https://github.com/Crisandru1997/docverify/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Crisandru1997/docverify/actions/workflows/tests.yml)
[![CodeQL](https://github.com/Crisandru1997/docverify/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Crisandru1997/docverify/actions/workflows/codeql.yml)

El estado de CodeQL indica si se ejecutó el análisis. Para informar de un problema de seguridad, consulta [SECURITY.md](SECURITY.md).

Plataforma de verificación y análisis de documentos con inteligencia artificial. Detecta manipulaciones, analiza contenido y compara documentos usando técnicas avanzadas de análisis forense.

## 🎯 Características

- 📄 **Análisis de documentos**: Soporta PDF, DOCX e imágenes
- 🔍 **Detección de manipulaciones**: Análisis forense profundo y análisis de contenido
- 📊 **Comparación de documentos**: Compara dos archivos para encontrar diferencias
- 📈 **Puntuación de confiabilidad**: Sistema de scoring para evaluar la autenticidad
- 💳 **Sistema de suscripciones**: Diferentes planes para usuarios individuales y empresas
- 🔐 **Autenticación**: Integración con Supabase para gestión de usuarios

## 📋 Requisitos Previos

- **Node.js** 18+ (para el frontend)
- **Python** 3.9+ (para el backend)
- **pip** (gestor de paquetes de Python)
- Cuenta de **Supabase** (para la base de datos)
- Variables de entorno configuradas

## ⚡ Quick Start (Comandos Listos)

Copia y pega estos comandos en orden. Solo necesitas reemplazar los valores de `SUPABASE_URL` y `SUPABASE_KEY`.

```bash
# 1. Clonar y entrar al proyecto
git clone <repository-url>
cd doc-verify

# 2. Crear archivo .env en la raíz con Supabase
cat > .env << 'EOF'
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu-anon-key-aqui
FLASK_ENV=development
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
EOF

# 3. Backend - Instalar dependencias
cd backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..

# 4. Frontend - Instalar dependencias
cd frontend
npm install
cat > .env.local << 'EOF'
VITE_SUPABASE_URL=https://tu-proyecto.supabase.co
VITE_SUPABASE_ANON_KEY=tu-anon-key-aqui
EOF
cd ..

# ✅ Setup completado!
```

### Ejecutar en desarrollo

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # En Windows: venv\Scripts\activate
python app.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Listo ✅ Abre `http://localhost:5173` en tu navegador.

---

## 🚀 Setup Detallado

### 1. Clonar el repositorio

```bash
git clone <repository-url>
cd doc-verify
```

### 2. Configurar variables de entorno

#### Backend (`.env` en la raíz)

```bash
# Supabase
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu-anon-key-aqui

# Flask
FLASK_ENV=development

# CORS (orígenes permitidos)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Email (opcional, para notificaciones)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu-email@gmail.com
SMTP_PASSWORD=tu-password

# Veryfi (opcional, para análisis adicional)
VERYFI_CLIENT_ID=tu-client-id
VERYFI_CLIENT_SECRET=tu-secret
```

#### Frontend (`.env.local` en `frontend/`)

```bash
VITE_SUPABASE_URL=https://tu-proyecto.supabase.co
VITE_SUPABASE_ANON_KEY=tu-anon-key-aqui
```

### 3. Configurar Supabase

1. Crea un proyecto en [supabase.com](https://supabase.com)
2. Ejecuta las migraciones SQL:

```bash
# Conectate a tu proyecto Supabase y ejecuta los scripts en orden:
# supabase/schema.sql
# supabase/migrations/001_add_ai_analysis.sql
# supabase/migrations/002_enable_rls.sql
# ... (resto de migraciones)
```

O usa la CLI de Supabase:

```bash
supabase link --project-ref tu-project-ref
supabase db push
```

### 4. Instalar dependencias del Backend

```bash
cd backend
python -m venv venv

# Activar el entorno virtual
# En macOS/Linux:
source venv/bin/activate
# En Windows:
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 5. Instalar dependencias del Frontend

```bash
cd frontend
npm install
```

## 💻 Ejecutar en desarrollo

Abre dos terminales y ejecuta en paralelo:

### Terminal 1 - Backend

```bash
cd backend
source venv/bin/activate  # En Windows: venv\Scripts\activate
python app.py
```

✅ Backend disponible en `http://localhost:5000`

### Terminal 2 - Frontend

```bash
cd frontend
npm run dev
```

✅ Frontend disponible en `http://localhost:5173`
✅ **Abre el navegador en: http://localhost:5173**

## 🏗️ Build para producción

### Frontend

```bash
cd frontend
npm run build
```

La carpeta `dist/` contiene los archivos estáticos listos para servir.

### Backend

```bash
cd backend
pip install -r requirements.txt
gunicorn app:app --workers 1 --threads 4 --timeout 120 --worker-class gthread
```

## 📦 Deployment

### Opción 1: Render.com (recomendado)

El proyecto incluye `render.yaml` pre-configurado:

1. Conecta tu repositorio a [Render](https://render.com)
2. Render detectará automáticamente el archivo `render.yaml`
3. Configura las variables de entorno en el dashboard de Render:
   - `SUPABASE_URL`
   - `SUPABASE_KEY`
   - `ALLOWED_ORIGINS`

### Opción 2: Vercel (Frontend)

```bash
cd frontend
npm i -g vercel
vercel
```

### Opción 3: Docker

```bash
docker build -t docverify-api ./backend
docker run -p 5000:5000 --env-file .env docverify-api
```

## 📁 Estructura del proyecto

```
doc-verify/
├── backend/
│   ├── app.py                 # Aplicación principal Flask
│   ├── requirements.txt        # Dependencias Python
│   ├── comparator.py          # Lógica de comparación de docs
│   ├── pdf_report.py          # Generación de reportes PDF
│   ├── flow_client.py         # Cliente de integración
│   ├── analyzers/             # Módulos de análisis
│   │   ├── pdf_analyzer.py
│   │   ├── docx_analyzer.py
│   │   ├── image_analyzer.py
│   │   ├── content_manipulation.py
│   │   ├── deep_forensics.py
│   │   ├── veryfi_analyzer.py
│   │   └── score_calculator.py
│   └── supabase/              # Configuración de BD
│
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       ├── supabase.js        # Config de cliente Supabase
│       ├── components/        # Componentes React
│       └── context/           # Context API (Auth, etc)
│
└── supabase/
    ├── schema.sql             # Esquema inicial
    └── migrations/            # Migraciones SQL
```

## 🔑 Variables de entorno principales

### Backend

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `SUPABASE_URL` | URL del proyecto Supabase | `https://abc123.supabase.co` |
| `SUPABASE_KEY` | Clave anónima de Supabase | `eyJ...` |
| `FLASK_ENV` | Entorno (development/production) | `development` |
| `ALLOWED_ORIGINS` | Orígenes CORS permitidos | `http://localhost:3000` |
| `SMTP_SERVER` | Servidor SMTP para emails | `smtp.gmail.com` |

### Frontend

| Variable | Descripción |
|----------|-------------|
| `VITE_SUPABASE_URL` | URL del proyecto Supabase |
| `VITE_SUPABASE_ANON_KEY` | Clave anónima para cliente |

## 🧪 Testing

### Backend

```bash
cd backend
source venv/bin/activate
pytest tests/
```

### Frontend

```bash
cd frontend
npm test
```

## 📚 API Endpoints Principales

- `POST /analyze` - Analiza un documento
- `POST /compare` - Compara dos documentos
- `POST /report` - Genera reporte PDF
- `GET /health` - Estado del servicio

Consulta el código en `backend/app.py` para documentación completa.

## 🆘 Troubleshooting

### Error: "No module named 'flask'"

```bash
# Asegúrate de activar el entorno virtual
source backend/venv/bin/activate
pip install -r backend/requirements.txt
```

### Error: "SUPABASE_URL not found"

Verifica que el archivo `.env` existe en la raíz y contiene las variables correctas.

### Error: CORS issues

Revisa la variable `ALLOWED_ORIGINS` en el backend. Debe incluir el URL del frontend.

### El frontend no se conecta al backend

- Verifica que el backend está ejecutándose en `http://localhost:5000`
- Revisa la consola del navegador para errores de CORS
- Asegúrate que `ALLOWED_ORIGINS` incluya `http://localhost:5173`

## 📞 Soporte

Para reportar bugs o sugerir mejoras, abre un issue en el repositorio.

## 📄 Licencia

Specify your license here.

---

**Última actualización**: Mayo 2026
