"""Utilidades compartidas por app.py y admin.py."""
from flask import url_for


def img_src(img: str) -> str:
    """Devuelve la URL para mostrar la imagen de un producto.

    - Si `img` es una URL absoluta (Cloudinary en producción), se usa tal cual.
    - Si es una ruta relativa ("img/mesa1.jpg", "uploads/x.jpg"), se sirve
      desde /static/ (desarrollo local o imágenes semilla del repo).
    """
    if not img:
        return ""
    if img.startswith("http://") or img.startswith("https://"):
        return img
    return url_for("static", filename=img)
