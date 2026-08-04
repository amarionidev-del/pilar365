# Desplegar Pilar 325 en Render (gratis, sin tarjeta)

Stack: **Render** (corre la app) + **Neon** (base de datos Postgres) +
**Cloudinary** (imágenes). Los tres tienen plan gratuito **sin tarjeta** y **no
caducan**. El código ya está preparado para esto en la rama `deploy-cloud`.

> Único "pero": tras un rato sin visitas, la app de Render "duerme" y el primer
> acceso tarda ~30-60 s en despertar. Después va normal.

Vas a crear 3 cuentas y copiar 2 valores (una URL de Neon y una de Cloudinary).
Nada de tarjeta.

---

## 1) Subir la rama a GitHub

Desde tu compu:

```bash
cd pilar325
git push -u origin deploy-cloud
```

## 2) Cloudinary (imágenes)

1. Entrá a https://cloudinary.com y registrate (**Sign up free**, sin tarjeta).
2. En el **Dashboard** vas a ver **API Environment variable**, con un valor tipo:
   ```
   CLOUDINARY_URL=cloudinary://123456789:abcdefg_XxXxXx@tu-cloud-name
   ```
3. Copiá **todo lo que va después de `CLOUDINARY_URL=`** (empieza con
   `cloudinary://`). Guardalo para el paso 4.

## 3) Neon (base de datos)

1. Entrá a https://neon.tech y registrate (con GitHub o email, sin tarjeta).
2. Creá un proyecto (**Create project**); dejá la región que te sugiere.
3. En **Connection string** / **Connect**, copiá la URL. Es tipo:
   ```
   postgresql://usuario:clave@ep-xxxx.neon.tech/neondb?sslmode=require
   ```
   (Si te ofrece "pooled connection", esa sirve bien.) Guardala para el paso 4.

## 4) Render (la app)

1. Entrá a https://render.com y registrate con **GitHub** (sin tarjeta).
2. **New +** → **Blueprint**.
3. Elegí tu repo de GitHub. Render detecta el archivo `render.yaml` y propone
   crear el servicio **pilar325**. Dale **Apply**.
4. Te va a pedir cargar las variables marcadas. Completá:
   - **ADMIN_USER** → el usuario que querés para entrar a `/admin`.
   - **ADMIN_PASSWORD** → una contraseña segura.
   - **DATABASE_URL** → la URL de Neon (paso 3).
   - **CLOUDINARY_URL** → la de Cloudinary (paso 2).
   - **SECRET_KEY** → la genera Render solo (no la toques).
5. **Create / Apply** y esperá a que termine el deploy (unos minutos).

> ¿No aparece el Blueprint? Alternativa manual: **New + → Web Service** → elegí
> el repo y la rama **`deploy-cloud`** → Build: `pip install -r requirements.txt`
> → Start: `gunicorn app:app --bind 0.0.0.0:$PORT` → y agregá las 5 variables
> de arriba a mano en **Environment**.

## 5) Probar

Cuando el deploy diga **Live**, Render te da una URL tipo
`https://pilar325.onrender.com`:

- Catálogo: `/`
- Panel: `/admin` (con el ADMIN_USER / ADMIN_PASSWORD que cargaste)

La primera carga crea las tablas en Neon y siembra los 20 productos. Las fotos
que subas desde el admin van a Cloudinary y **quedan guardadas** aunque Render
redeploye.

---

## Actualizar el sitio

Cada vez que pushees a la rama `deploy-cloud`, Render **redeploya solo**. Tu
base (Neon) y tus imágenes (Cloudinary) no se tocan.

## Tu dominio propio (cuando lo compres)

En Render: servicio → **Settings → Custom Domains → Add** el dominio, y cargás
en tu proveedor de dominio los registros DNS que te indica. El HTTPS es
automático y gratis.

## Notas

- Todo el free tier acá **no pide tarjeta** y **no vence**. Los límites igual
  conviene confirmarlos al registrarte, porque cambian seguido.
- En local seguís sin cambios: sin `DATABASE_URL` usa SQLite y sin
  `CLOUDINARY_URL` guarda las fotos en `static/uploads/`.
