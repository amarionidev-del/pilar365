"""Panel de administración: login + CRUD de productos.

Vive bajo el prefijo /admin y está protegido por un login de sesión con una
única credencial compartida (variables de entorno ADMIN_USER / ADMIN_PASSWORD).
El catálogo público no tiene ningún link a esta sección.
"""
import json
import os
import secrets
import uuid
from functools import wraps

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

from data.productos import CATEGORIAS
from helpers import img_src
from models import Admin, Producto, db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

EXTENSIONES_OK = {"png", "jpg", "jpeg", "webp", "gif"}
# Categorías para los formularios (sin la pseudo-categoría "todos").
CATS_FORM = [(s, etiqueta) for s, etiqueta in CATEGORIAS if s != "todos"]


# --- Seguridad ---------------------------------------------------------------
def csrf_token() -> str:
    """Token CSRF por sesión; se inserta como campo oculto en los forms."""
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def _csrf_ok() -> bool:
    enviado = request.form.get("_csrf", "")
    guardado = session.get("_csrf", "")
    return bool(enviado) and secrets.compare_digest(enviado, guardado)


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin.login", next=request.path))
        return view(*args, **kwargs)

    return wrapper


# --- Autenticación -----------------------------------------------------------
@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not _csrf_ok():
            abort(400)
        usuario = request.form.get("usuario", "")
        clave = request.form.get("clave", "")
        admin = Admin.query.filter_by(usuario=usuario).first()
        if admin and admin.check_password(clave):
            session["admin"] = admin.id
            destino = request.args.get("next") or url_for("admin.listado")
            return redirect(destino)
        flash("Usuario o contraseña incorrectos.", "error")
    return render_template("admin/login.html")


@admin_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("admin", None)
    flash("Sesión cerrada.", "ok")
    return redirect(url_for("admin.login"))


def _admin_actual() -> Admin | None:
    return db.session.get(Admin, session.get("admin"))


@admin_bp.route("/cuenta", methods=["GET", "POST"])
@login_required
def cuenta():
    admin = _admin_actual()
    if request.method == "POST":
        if not _csrf_ok():
            abort(400)
        clave_actual = request.form.get("clave_actual", "")
        if not admin.check_password(clave_actual):
            flash("La contraseña actual es incorrecta.", "error")
            return redirect(url_for("admin.cuenta"))

        nuevo_usuario = request.form.get("usuario", "").strip()
        nueva = request.form.get("clave_nueva", "")
        nueva2 = request.form.get("clave_nueva2", "")

        if not nuevo_usuario:
            flash("El usuario no puede quedar vacío.", "error")
            return redirect(url_for("admin.cuenta"))

        # Validar usuario único (si lo cambia por uno ya usado).
        existe = Admin.query.filter(
            Admin.usuario == nuevo_usuario, Admin.id != admin.id
        ).first()
        if existe:
            flash("Ese usuario ya está en uso.", "error")
            return redirect(url_for("admin.cuenta"))

        admin.usuario = nuevo_usuario

        if nueva or nueva2:
            if nueva != nueva2:
                flash("Las contraseñas nuevas no coinciden.", "error")
                return redirect(url_for("admin.cuenta"))
            if len(nueva) < 4:
                flash("La contraseña nueva es muy corta.", "error")
                return redirect(url_for("admin.cuenta"))
            admin.set_password(nueva)

        db.session.commit()
        flash("Datos de acceso actualizados.", "ok")
        return redirect(url_for("admin.cuenta"))

    return render_template("admin/cuenta.html", admin=admin)


# --- CRUD --------------------------------------------------------------------
@admin_bp.route("/")
@login_required
def listado():
    productos = Producto.query.order_by(Producto.id.desc()).all()
    datos = [
        {
            "id": p.id,
            "nombre": p.nombre,
            "categoria": p.categoria,
            "precio": p.precio,
            "descripcion": p.descripcion,
            "specs": p.specs,
            "img": img_src(p.img),
            "destacado": p.destacado,
            "oferta": p.oferta,
        }
        for p in productos
    ]
    return render_template(
        "admin/listado.html",
        productos=productos,
        categorias=CATS_FORM,
        productos_json=json.dumps(datos, ensure_ascii=False),
    )


@admin_bp.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():
    if request.method == "POST":
        if not _csrf_ok():
            abort(400)
        prod = Producto()
        _aplicar_form(prod)
        db.session.add(prod)
        db.session.commit()
        flash("Producto creado.", "ok")
        return redirect(url_for("admin.listado"))
    return render_template(
        "admin/formulario.html", producto=None, categorias=CATS_FORM
    )


@admin_bp.route("/<int:prod_id>/editar", methods=["GET", "POST"])
@login_required
def editar(prod_id):
    prod = Producto.query.get_or_404(prod_id)
    if request.method == "POST":
        if not _csrf_ok():
            abort(400)
        _aplicar_form(prod)
        db.session.commit()
        flash("Producto actualizado.", "ok")
        return redirect(url_for("admin.listado"))
    return render_template(
        "admin/formulario.html", producto=prod, categorias=CATS_FORM
    )


@admin_bp.route("/<int:prod_id>/eliminar", methods=["POST"])
@login_required
def eliminar(prod_id):
    if not _csrf_ok():
        abort(400)
    prod = Producto.query.get_or_404(prod_id)
    db.session.delete(prod)
    db.session.commit()
    flash("Producto eliminado.", "ok")
    return redirect(url_for("admin.listado"))


# --- Helpers de formulario ---------------------------------------------------
def _aplicar_form(prod: Producto) -> None:
    """Vuelca los datos del form sobre un producto (nuevo o existente)."""
    prod.nombre = request.form.get("nombre", "").strip()
    prod.categoria = request.form.get("categoria", "mesas")
    prod.descripcion = request.form.get("descripcion", "").strip()
    prod.destacado = bool(request.form.get("destacado"))
    prod.oferta = bool(request.form.get("oferta"))

    try:
        prod.precio = int(request.form.get("precio") or 0)
    except ValueError:
        prod.precio = 0

    prod.specs = _specs_de_form()

    # Imagen: sólo se reemplaza si subieron un archivo nuevo.
    archivo = request.files.get("imagen")
    if archivo and archivo.filename:
        ruta = _guardar_imagen(archivo)
        if ruta:
            prod.img = ruta


def _specs_de_form() -> dict:
    """Arma el diccionario de specs a partir de los campos dinámicos del
    formulario (listas paralelas spec_clave[] / spec_valor[])."""
    claves = request.form.getlist("spec_clave")
    valores = request.form.getlist("spec_valor")
    specs = {}
    for clave, valor in zip(claves, valores):
        clave, valor = clave.strip(), valor.strip()
        if clave and valor:
            specs[clave] = valor
    return specs


def _guardar_imagen(archivo) -> str | None:
    """Guarda la imagen subida y devuelve la referencia a guardar en la DB.

    - En producción (si está configurado CLOUDINARY_URL): la sube a Cloudinary
      y devuelve su URL absoluta (persistente, sobrevive redeploys).
    - En desarrollo: la guarda en static/uploads/ y devuelve la ruta relativa.
    Devuelve None si la extensión no está permitida o falla la subida.
    """
    nombre = secure_filename(archivo.filename)
    ext = nombre.rsplit(".", 1)[-1].lower() if "." in nombre else ""
    if ext not in EXTENSIONES_OK:
        flash("Formato no permitido (usá jpg, png, webp o gif).", "error")
        return None

    if os.environ.get("CLOUDINARY_URL"):
        import cloudinary.uploader

        try:
            res = cloudinary.uploader.upload(archivo, folder="pilar325")
            return res["secure_url"]
        except Exception as e:
            # Log del error real (aparece en los logs de Render).
            current_app.logger.exception("Fallo la subida a Cloudinary")
            flash(f"No se pudo subir la imagen: {e}", "error")
            return None

    carpeta = os.path.join(current_app.static_folder, "uploads")
    os.makedirs(carpeta, exist_ok=True)
    final = f"{uuid.uuid4().hex}.{ext}"
    archivo.save(os.path.join(carpeta, final))
    return "uploads/" + final
