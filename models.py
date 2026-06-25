"""Modelo de datos del catálogo (SQLAlchemy)."""
import json

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class Admin(db.Model):
    """Credenciales del panel (una sola cuenta compartida, editable)."""

    __tablename__ = "admin"

    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(80), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, clave: str) -> None:
        self.password_hash = generate_password_hash(clave)

    def check_password(self, clave: str) -> bool:
        return check_password_hash(self.password_hash, clave)


class Producto(db.Model):
    __tablename__ = "productos"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    categoria = db.Column(db.String(50), nullable=False, default="mesas")
    precio = db.Column(db.Integer, nullable=False, default=0)
    descripcion = db.Column(db.Text, nullable=False, default="")
    # Las specs (Madera, Medidas, etc.) se guardan como JSON en una columna.
    specs_json = db.Column(db.Text, nullable=False, default="{}")
    # Ruta de imagen relativa a static/ (ej. "img/m.jpg", "uploads/x.jpg").
    img = db.Column(db.String(300), nullable=False, default="")
    destacado = db.Column(db.Boolean, nullable=False, default=False)
    oferta = db.Column(db.Boolean, nullable=False, default=False)

    @property
    def specs(self) -> dict:
        try:
            return json.loads(self.specs_json or "{}")
        except (ValueError, TypeError):
            return {}

    @specs.setter
    def specs(self, value: dict) -> None:
        self.specs_json = json.dumps(value or {}, ensure_ascii=False)

    def __repr__(self) -> str:
        return f"<Producto {self.id} {self.nombre!r}>"
