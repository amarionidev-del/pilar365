"""Pilar 325 — catálogo de muebles artesanales (Flask).

Catálogo público (renderizado del lado del servidor) + panel de administración
con CRUD de productos sobre una base de datos. Sin carrito de ventas: cada
producto se consulta por WhatsApp.

Configuración por variables de entorno (todas opcionales en desarrollo):

    SECRET_KEY       clave para firmar las sesiones (poné una en producción)
    DATABASE_URL     ej. postgresql://...  (por defecto: SQLite local)
    ADMIN_USER       usuario del panel admin (por defecto: "admin")
    ADMIN_PASSWORD   contraseña del panel admin (por defecto: "admin")
"""
import json
import os
from urllib.parse import quote

from flask import Flask, render_template

from admin import admin_bp, csrf_token
from data.productos import CATEGORIAS, PRODUCTOS, WHATSAPP
from helpers import img_src
from models import Admin, Producto, db


def crear_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-inseguro")

    db_url = os.environ.get("DATABASE_URL", "")
    # Algunos hosts dan la URL como "postgres://"; SQLAlchemy quiere
    # "postgresql://".
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url or "sqlite:///pilar325.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    app.register_blueprint(admin_bp)

    # Helpers disponibles en todas las plantillas.
    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals["img_src"] = img_src

    with app.app_context():
        db.create_all()
        seed_si_vacio()
        seed_admin()

    return app


def seed_admin() -> None:
    """Crea la cuenta admin la primera vez. Toma usuario/clave de las variables
    de entorno ADMIN_USER / ADMIN_PASSWORD como valores iniciales (por defecto
    admin/admin). A partir de ahí, la fuente de verdad es la DB y se cambia
    desde el panel (Mi cuenta)."""
    if db.session.query(Admin).count() > 0:
        return
    admin = Admin(usuario=os.environ.get("ADMIN_USER", "admin"))
    admin.set_password(os.environ.get("ADMIN_PASSWORD", "admin"))
    db.session.add(admin)
    db.session.commit()


def seed_si_vacio() -> None:
    """Carga los productos iniciales desde data/productos.py si la DB está
    vacía. Así el catálogo arranca con contenido la primera vez."""
    if db.session.query(Producto).count() > 0:
        return
    for p in PRODUCTOS:
        prod = Producto(
            nombre=p["nombre"],
            categoria=p["categoria"],
            precio=p["precio"],
            descripcion=p["descripcion"],
            img="img/" + p["img"],
            destacado=p["destacado"],
            oferta=p["oferta"],
        )
        prod.specs = p["specs"]
        db.session.add(prod)
    db.session.commit()


def formatear_precio(n: int) -> str:
    """Precio en pesos argentinos, o leyenda si no hay precio."""
    if not n:
        return "Consultá precio"
    return "$" + f"{n:,}".replace(",", ".")


def link_whatsapp(producto: Producto) -> str:
    """Link de WhatsApp con un mensaje pre-armado para un producto."""
    mensaje = (
        f"Hola Pilar 325! Me interesa: *{producto.nombre}* "
        f"({formatear_precio(producto.precio)}). ¿Está disponible?"
    )
    return f"https://wa.me/{WHATSAPP}?text={quote(mensaje)}"


def _datos_modal(producto: Producto) -> dict:
    """Versión enriquecida de un producto para el JS del modal."""
    return {
        "id": producto.id,
        "nombre": producto.nombre,
        "categoria": producto.categoria,
        "descripcion": producto.descripcion,
        "specs": producto.specs,
        "precio": formatear_precio(producto.precio),
        "img": img_src(producto.img),
        "wa": link_whatsapp(producto),
    }


app = crear_app()


@app.route("/")
def index():
    productos = Producto.query.all()
    # Orden por defecto: destacados primero.
    productos.sort(key=lambda p: not p.destacado)
    productos_json = json.dumps(
        [_datos_modal(p) for p in productos], ensure_ascii=False
    )
    return render_template(
        "index.html",
        productos=productos,
        productos_json=productos_json,
        categorias=CATEGORIAS,
        whatsapp=WHATSAPP,
        formatear_precio=formatear_precio,
        link_whatsapp=link_whatsapp,
    )


if __name__ == "__main__":
    app.run(debug=True)
