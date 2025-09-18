# Streamlit + Firebase Auth (Email/Password, Google, Microsoft)

Este proyecto es una app de Streamlit que permite autenticación con Firebase mediante:
- Email/Contraseña
- Google
- Microsoft (OAuth provider)

La app está dockerizada y puede ejecutarse con `docker compose up` usando variables de entorno desde `.env`.

## 1) Requisitos
- Docker y Docker Compose
- Proyecto de Firebase con Authentication habilitado

## 2) Configuración en Firebase
1. En Firebase Console > Authentication > Sign-in method, habilita:
   - Email/Password
   - Google
   - Microsoft
2. Configura los dominios autorizados (Authorized domains) e incluye `localhost` y/o el host donde desplegarás.
3. Obtén la configuración de tu app web de Firebase (apiKey, authDomain, projectId, etc.).
4. Crea (o descarga) una credencial de cuenta de servicio (Service Account) con rol de verificación de tokens.

   - Convierte el JSON de la cuenta de servicio a base64:
     ```bash
     base64 -w0 serviceAccount.json > serviceAccount.json.b64
     ```

## 3) Variables de entorno
Copia el archivo `.env.example` a `.env` y completa los valores:

```
FIREBASE_API_KEY=...
FIREBASE_AUTH_DOMAIN=...
FIREBASE_PROJECT_ID=...
FIREBASE_STORAGE_BUCKET=...
FIREBASE_MESSAGING_SENDER_ID=...
FIREBASE_APP_ID=...
FIREBASE_MEASUREMENT_ID=...

# Pega el contenido base64 del JSON de la cuenta de servicio
FIREBASE_SERVICE_ACCOUNT_BASE64=...

# Puerto expuesto por la app de Streamlit
PORT=8501
```

Para Microsoft, en el método de inicio de sesión de Firebase agrega el proveedor "Microsoft" y registra tus credenciales. Asegúrate de usar los mismos dominios de redirección.

## 4) Desarrollo local con Docker

```bash
# Construir imagen y levantar contenedor
docker compose up --build
# Luego abre http://localhost:8501
```

La app muestra el formulario de login (FirebaseUI) y al autenticarse guarda un token en una cookie. El backend verifica el token con Firebase Admin y muestra contenido protegido si es válido.

## 5) Estructura del proyecto
```
.
├── app
│   ├── app.py
│   └── static
│       ├── firebase_login.html
│       └── firebase_logout.html
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .dockerignore
└── README.md
```

## 6) Notas
- El archivo `.env` se monta en la imagen durante la construcción. Para despliegues, configura variables de entorno seguras.
- Si cambias claves o dominios, vuelve a construir con `--build`.
