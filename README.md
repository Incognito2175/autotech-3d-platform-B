# AutoTech 3D Backend

API de ingeniería y consulta técnica automotriz con **Flask**, **SQLAlchemy** y **MySQL**. El frontend React/Three.js se mantiene en un repositorio independiente.

---

## Funcionalidades de la API

- API REST JSON para categorías, piezas, guías de reparación y relaciones de acople.
- Persistencia MySQL con modelos SQLAlchemy, migraciones Alembic y datos de ejemplo.
- Endpoints de salud (`/`, `/health`, `/api/health`) y cabeceras identificadoras en las respuestas.

---

## 🏗️ Estructura del Proyecto

```text
autotech-3d-platform-B/
├── app/                         ← API Flask, configuración, modelos y rutas
├── migrations/                  ← Migraciones Alembic (Flask-Migrate)
├── tests/                       ← Pruebas unitarias y de integración (pytest)
├── .github/workflows/           ← Provisionamiento y CI/CD a EC2
├── .env.example
├── requirements.txt
└── wsgi.py
```

---

## 💻 Ejecución Local en Desarrollo

### Backend (Flask API)

```bash
cd autotech-3d-platform-B
python -m venv .venv

# Activar entorno virtual:
# En Git Bash (Windows):
source .venv/Scripts/activate
# En PowerShell (Windows):
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
cp .env.example .env
```

Edita `.env` con tus credenciales de MySQL:
```env
DATABASE_URL=mysql+pymysql://root:TU_CONTRASEÑA@localhost:3306/autotech_db
```
*(Si no tiene contraseña: `mysql+pymysql://root:@localhost:3306/autotech_db`)*

Verifica la BD e inicia el servidor:
```bash
flask check-db
# Si está vacía, ejecuta: flask init-db
flask run --port 5000
```

### Frontend y despliegue

El frontend React/Vite está en el repositorio independiente `autotech-3d-platform-F` y se despliega en Vercel. El frontend consume `/api/*` mediante un proxy de Vercel; configura `API_ORIGIN` como variable de entorno de Vercel (sin prefijo `VITE_`), con el backend de producción en Production y el de staging en Preview para la rama `develop`.

En cada GitHub Environment (`staging` y `production`), configura la variable `CORS_ORIGINS` con los orígenes permitidos, separados por comas. No es un secreto.

---

## 📮 Endpoints para Postman (`http://localhost:5000`)

| Método | URL | Descripción |
|--------|-----|-------------|
| `GET` | `/` | Mensaje de bienvenida y lista de endpoints |
| `GET` | `/api/health` | Estado de la app y conexión a MySQL |
| `GET` | `/api/categorias` | Listar todas las categorías |
| `POST` | `/api/categorias` | Crear una categoría |
| `GET` | `/api/piezas` | Listar todas las piezas (`?categoria_id=1` o `?q=texto`) |
| `GET` | `/api/piezas/:id` | Detalle de pieza con relaciones de acople |
| `POST` | `/api/piezas` | Crear una pieza |
| `PUT` | `/api/piezas/:id` | Actualizar una pieza |
| `DELETE` | `/api/piezas/:id` | Eliminar una pieza |
| `GET` | `/api/guias` | Listar guías (`?pieza_id=` o `?dificultad=facil\|medio\|dificil`) |
| `GET` | `/api/guias/:id` | Detalle de guía con pasos |
| `POST` | `/api/guias` | Crear una guía |
| `GET` | `/api/relaciones/:pieza_id` | Relaciones de acople de una pieza |
| `POST` | `/api/relaciones` | Crear relación de acople |
