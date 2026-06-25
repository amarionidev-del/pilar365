"""Pilar 325 — catálogo de muebles artesanales (Flask).

Catálogo de una sola página, renderizado del lado del servidor. Los filtros,
el ordenamiento y el modal de detalle se resuelven en el navegador con un poco
de JS sobre las tarjetas ya renderizadas. No hay carrito de ventas: cada
producto se consulta directamente por WhatsApp.
"""
import json
from urllib.parse import quote

from flask import Flask, render_template, url_for

from data.productos import CATEGORIAS, PRODUCTOS, WHATSAPP

app = Flask(__name__)


def formatear_precio(n: int) -> str:
    """Formato de precio en pesos argentinos, o leyenda si no hay precio."""
    if not n:
        return "Consultá precio"
    # Separador de miles con punto, estilo es-AR.
    return "$" + f"{n:,}".replace(",", ".")


def link_whatsapp(producto: dict) -> str:
    """Link de WhatsApp con un mensaje pre-armado para un producto."""
    mensaje = (
        f"Hola Pilar 325! Me interesa: *{producto['nombre']}* "
        f"({formatear_precio(producto['precio'])}). ¿Está disponible?"
    )
    return f"https://wa.me/{WHATSAPP}?text={quote(mensaje)}"


def _datos_modal(producto: dict) -> dict:
    """Versión enriquecida de un producto para usar desde el JS del modal."""
    return {
        "id": producto["id"],
        "nombre": producto["nombre"],
        "categoria": producto["categoria"],
        "descripcion": producto["descripcion"],
        "specs": producto["specs"],
        "precio": formatear_precio(producto["precio"]),
        "img": url_for("static", filename="img/" + producto["img"]),
        "wa": link_whatsapp(producto),
    }


@app.route("/")
def index():
    # Orden por defecto: destacados primero (estable vs. el orden original).
    productos = sorted(PRODUCTOS, key=lambda p: not p["destacado"])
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
