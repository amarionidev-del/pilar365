"""Panel de administración: login + CRUD de productos.

Vive bajo el prefijo /admin y está protegido por un login de sesión con una
única credencial compartida (variables de entorno ADMIN_USER / ADMIN_PASSWORD).
El catálogo público no tiene ningún link a esta sección.
"""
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
from models import Producto, db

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
        admin_user = os.environ.get("ADMIN_USER", "admin")
        admin_pass = os.environ.get("ADMIN_PASSWORD", "admin")
        ok_user = secrets.compare_digest(usuario, admin_user)
        ok_pass = secrets.compare_digest(clave, admin_pass)
        if ok_user and ok_pass:
            session["admin"] = True
            destino = request.args.get("next") or url_for("admin.listado")
            return redirect(destino)
        flash("Usuario o contraseña incorrectos.", "error")
    return render_template("admin/login.html")


@admin_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("admin", None)
    flash("Sesión cerrada.", "ok")
    return redirect(url_for("admin.login"))


# --- CRUD --------------------------------------------------------------------
@admin_bp.route("/")
@login_required
def listado():
    productos = Producto.query.order_by(Producto.id.desc()).all()
    return render_template("admin/listado.html", productos=productos)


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

    prod.specs = _parsear_specs(request.form.get("specs", ""))

    # Imagen: sólo se reemplaza si subieron un archivo nuevo.
    archivo = request.files.get("imagen")
    if archivo and archivo.filename:
        ruta = _guardar_imagen(archivo)
        if ruta:
            prod.img = ruta


def _parsear_specs(texto: str) -> dict:
    """Convierte un textarea con líneas 'Clave: Valor' en un diccionario."""
    specs = {}
    for linea in texto.splitlines():
        if ":" in linea:
            clave, valor = linea.split(":", 1)
            clave, valor = clave.strip(), valor.strip()
            if clave and valor:
                specs[clave] = valor
    return specs


def _guardar_imagen(archivo) -> str | None:
    """Guarda la imagen subida en static/uploads/ y devuelve su ruta relativa
    a static/, o None si la extensión no está permitida."""
    nombre = secure_filename(archivo.filename)
    ext = nombre.rsplit(".", 1)[-1].lower() if "." in nombre else ""
    if ext not in EXTENSIONES_OK:
        flash("Formato no permitido (usá jpg, png, webp o gif).", "error")
        return None
    carpeta = os.path.join(current_app.static_folder, "uploads")
    os.makedirs(carpeta, exist_ok=True)
    final = f"{uuid.uuid4().hex}.{ext}"
    archivo.save(os.path.join(carpeta, final))
    return "uploads/" + final
