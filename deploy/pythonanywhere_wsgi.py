# ------------------------------------------------------------------
# WSGI para PythonAnywhere — Pilar 325
#
# Copiá el CONTENIDO de este archivo en el WSGI que te genera
# PythonAnywhere (pestaña "Web" → link "WSGI configuration file",
# algo como /var/www/USUARIO_pythonanywhere_com_wsgi.py).
# Borrá todo lo que venga por defecto y pegá esto, ajustando:
#   - USUARIO  -> tu usuario de PythonAnywhere
#   - los valores de las variables de entorno (clave admin, secret key)
# ------------------------------------------------------------------
import os
import sys

# 1) Ruta del proyecto (donde está app.py). Ajustá USUARIO.
RUTA = "/home/USUARIO/pilar325"
if RUTA not in sys.path:
    sys.path.insert(0, RUTA)

# 2) Variables de entorno (se leen al importar la app).
#    Generá una SECRET_KEY con:
#      python3 -c "import secrets; print(secrets.token_hex(32))"
os.environ["SECRET_KEY"] = "PEGÁ-ACÁ-UNA-CLAVE-LARGA-Y-SECRETA"
os.environ["ADMIN_USER"] = "tu_usuario_admin"
os.environ["ADMIN_PASSWORD"] = "tu_clave_admin_segura"
# Opcional: si algún día migrás a Postgres, descomentá y completá.
# os.environ["DATABASE_URL"] = "postgresql://usuario:clave@host:5432/basededatos"

# 3) Exponer la app de Flask como "application" (lo que espera PythonAnywhere).
from app import app as application  # noqa: E402
