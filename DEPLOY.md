# Desplegar Pilar 325 en PythonAnywhere (gratis)

Guía paso a paso. Elegimos PythonAnywhere porque tiene **disco persistente**:
la base SQLite y las imágenes que subís desde el admin **no se borran** entre
reinicios ni redeploys, y funciona con el código tal cual (sin Postgres ni
servicios externos).

> Tené en cuenta del plan free: hay que **renovar la web cada 3 meses** con un
> clic (te avisan por mail), el dominio es `tuusuario.pythonanywhere.com`, y los
> recursos son limitados (suficiente para un catálogo de bajo tráfico).

---

## Paso 0 — (recomendado) Dejar la versión final en `master`

Si ya estás conforme con el rediseño, mergealo a `master` antes de publicar:

```bash
cd pilar325
git checkout master
git merge rediseno-moderno
```

## Paso 1 — Subir el código a GitHub

PythonAnywhere clona desde un repo. Si todavía no lo subiste:

1. Creá un repo vacío en GitHub (ej. `pilar325`), **privado** está bien.
2. Desde tu proyecto:

```bash
cd pilar325
git remote add origin https://github.com/TU_USUARIO/pilar325.git
git push -u origin master
```

> ¿No querés usar GitHub? Alternativa: comprimí la carpeta en un `.zip`,
> subila desde la pestaña **Files** de PythonAnywhere y descomprimila en una
> consola Bash con `unzip pilar325.zip`. El resto es igual.

## Paso 2 — Crear la cuenta y traer el código

1. Registrate en https://www.pythonanywhere.com (plan **Beginner**, gratis).
2. Abrí una consola **Bash** (pestaña *Consoles* → *Bash*) y cloná el repo:

```bash
git clone https://github.com/TU_USUARIO/pilar325.git
```

Queda en `/home/TU_USUARIO/pilar325`.

## Paso 3 — Crear el entorno virtual e instalar dependencias

En la misma consola Bash:

```bash
cd ~/pilar325
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

(Podés usar `python3.10` o `python3.13`; cualquiera 3.10+ sirve.)

## Paso 4 — Crear la Web app

1. Pestaña **Web** → **Add a new web app** → **Next**.
2. Elegí **Manual configuration** (¡no "Flask"!) → la misma versión de Python
   que usaste en el venv (ej. **3.11**) → **Next**.

Esto crea la app; ahora la configuramos.

## Paso 5 — Apuntar el virtualenv

En la pestaña **Web**, sección **Virtualenv**, escribí:

```
/home/TU_USUARIO/pilar325/.venv
```

## Paso 6 — Configurar el archivo WSGI

1. En **Web**, hacé clic en el link del **WSGI configuration file**
   (algo como `/var/www/TU_USUARIO_pythonanywhere_com_wsgi.py`).
2. **Borrá todo** el contenido y pegá el de
   [`deploy/pythonanywhere_wsgi.py`](deploy/pythonanywhere_wsgi.py).
3. Ajustá en ese archivo:
   - `USUARIO` → tu usuario de PythonAnywhere.
   - `SECRET_KEY` → generá una con:
     `python3 -c "import secrets; print(secrets.token_hex(32))"`
   - `ADMIN_USER` y `ADMIN_PASSWORD` → tu usuario y clave de admin.
4. Guardá (botón **Save**).

## Paso 7 — Servir los archivos estáticos

En **Web**, sección **Static files**, agregá una entrada:

| URL | Directory |
|-----|-----------|
| `/static/` | `/home/TU_USUARIO/pilar325/static/` |

Así las fotos y el CSS se sirven rápido (incluidas las subidas a
`static/uploads/`).

## Paso 8 — Recargar y probar

1. Botón verde **Reload** (arriba en la pestaña Web).
2. Entrá a `https://TU_USUARIO.pythonanywhere.com`
   - Catálogo público: `/`
   - Panel admin: `/admin` (con el usuario/clave que pusiste en el WSGI)

La primera carga crea la base `instance/pilar325.db` y la siembra con los 20
productos iniciales. Desde ahí, gestionás todo desde el panel.

---

## Actualizar el sitio más adelante

Cuando hagas cambios y los subas a GitHub:

```bash
# en una consola Bash de PythonAnywhere
cd ~/pilar325
git pull
source .venv/bin/activate
pip install -r requirements.txt   # sólo si cambiaron las dependencias
```

Después, **Reload** en la pestaña Web. Importante: `git pull` **no toca** tu
base ni tus imágenes subidas (están en `instance/` y `static/uploads/`, que no
se versionan).

## Notas

- **Backup**: de vez en cuando descargá `instance/pilar325.db` y la carpeta
  `static/uploads/` desde la pestaña *Files* (es toda tu data).
- **Seguridad**: el archivo WSGI no es público, así que tener ahí la clave
  está bien para este caso. Igual, usá una `SECRET_KEY` y un
  `ADMIN_PASSWORD` fuertes.
- Si en el futuro necesitás más capacidad o dominio propio, el mismo código
  se puede mover a un plan pago o a otro host (ya soporta `DATABASE_URL`).
