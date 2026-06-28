# Pilar 325 — Catálogo de Muebles Artesanales

Catálogo de e-commerce (una sola página) hecho con **Flask**, con un **panel de
administración** para que los creadores carguen, editen y eliminen productos.
Los datos viven en una base de datos.

> **Sin carrito de ventas.** La compra/consulta se hace por WhatsApp: cada
> producto tiene su botón "Consultar" con un mensaje pre-armado.

## Dos perfiles

| Perfil | URL | Para qué |
|--------|-----|----------|
| **Público** | `/` | El catálogo que ve cualquier visitante. No tiene ningún link al admin. |
| **Administrador** | `/admin` | Login + ABM de productos (crear, editar, eliminar). Protegido por contraseña. |

El público y el admin **no se interfieren**: el panel está bajo `/admin`, pide
login y no se enlaza desde la página pública. Para entrar, andá directo a
`/admin` (o `/admin/login`).

### Credenciales del admin

La cuenta (usuario + contraseña) vive en la **base de datos**. La primera vez
que arranca, se crea automáticamente tomando los valores de las variables
`ADMIN_USER` / `ADMIN_PASSWORD` (por defecto `admin` / `admin`).

A partir de ahí, **la fuente de verdad es la DB**: cambiás usuario y contraseña
desde el panel, en **"Mi cuenta"** (arriba a la derecha). Para guardar un
cambio hay que confirmar con la contraseña actual. La contraseña se guarda
*hasheada* (scrypt), nunca en texto plano.

## Estructura

```
pilar325/
├── app.py               # App Flask: config, DB, seed inicial y página pública
├── admin.py             # Panel /admin: login + CRUD (blueprint)
├── models.py            # Modelo Producto (SQLAlchemy)
├── extract_assets.py    # Extrajo CSS + imágenes del HTML original (1 sola vez)
├── requirements.txt
├── Procfile             # Para hosts tipo Render / Railway (gunicorn)
├── .env.example         # Variables de entorno de ejemplo
├── data/
│   └── productos.py     # Datos semilla: se cargan a la DB la primera vez
├── templates/
│   ├── base.html
│   ├── index.html       # Catálogo público
│   └── admin/           # login, listado y formulario del panel
└── static/
    ├── css/             # styles.css (público) + admin.css (panel)
    ├── js/main.js       # Filtros, orden y modal del público
    ├── img/             # Imágenes semilla + logo
    └── uploads/         # Imágenes subidas desde el admin (no se versionan)
```

## Cómo correrlo en local

```bash
cd pilar325
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Configurá las variables (ver .env.example). En local podés exportarlas:
export SECRET_KEY="algo-secreto"
export ADMIN_USER="admin"
export ADMIN_PASSWORD="tu-clave"

python app.py
```

- Catálogo público: http://127.0.0.1:5000
- Panel admin: http://127.0.0.1:5000/admin

La primera vez se crea la base SQLite (`instance/pilar325.db`) y se cargan los
20 productos iniciales desde `data/productos.py`.

> En desarrollo, si no definís variables, usa los valores por defecto
> `admin` / `admin`. **Cambialos en producción.**

## Variables de entorno

| Variable | Default | Para qué |
|----------|---------|----------|
| `SECRET_KEY` | `dev-inseguro` | Firma las sesiones. **Obligatorio en producción.** |
| `ADMIN_USER` | `admin` | Usuario admin **inicial** (sólo se usa al crear la cuenta la primera vez). |
| `ADMIN_PASSWORD` | `admin` | Contraseña admin **inicial** (ídem; después se cambia desde "Mi cuenta"). |
| `DATABASE_URL` | SQLite local | Conexión a la DB. Soporta Postgres (`postgresql://...`). |

## Despliegue en host gratuito

👉 **Guía recomendada paso a paso: [DEPLOY.md](DEPLOY.md)** (PythonAnywhere,
gratis, con disco persistente — no se borran la base ni las imágenes).

El proyecto es liviano y arranca con `gunicorn app:app` (ver `Procfile`).
Funciona en Render, Railway, Fly.io, PythonAnywhere, etc.

**Importante — persistencia de datos.** Muchos planes gratuitos tienen disco
*efímero*: se borra en cada redeploy o reinicio. Eso afectaría a:

- la base **SQLite** (`instance/pilar325.db`), y
- las **imágenes subidas** (`static/uploads/`).

Recomendado para que no se pierda nada:

1. **Base de datos**: usá un Postgres gratuito (Neon, Supabase, Railway) y
   pasá la conexión por `DATABASE_URL`. No hay que tocar código.
2. **Imágenes**: si el host tiene disco efímero, conviene un disco persistente
   (Render lo ofrece) o subir las fotos a un servicio externo (Cloudinary,
   S3, etc.). Si recién arrancás y el catálogo cambia poco, el disco efímero
   alcanza, pero tené presente que las subidas se pierden al redeploy.

## Editar el catálogo

Desde el panel `/admin`:

- **Crear / Editar / Eliminar** productos con formularios.
- **Imagen**: se sube un archivo (jpg, png, webp, gif). Al editar, sólo se
  reemplaza si subís una nueva.
- **Especificaciones**: campos agregables (botón "+ Agregar especificación").
  Cada fila es una Clave (ej. `Madera`) y un Valor (ej. `Guayca`); se quitan
  con la ✕.
- **Precio**: en pesos, entero. `0` muestra "Consultá precio".
- **Destacado / Oferta**: ponen las etiquetas correspondientes.
- **Mi cuenta**: cambiar usuario y contraseña de acceso.

`data/productos.py` ya sólo se usa como **semilla inicial**. Una vez creada la
DB, los cambios se hacen desde el panel.
