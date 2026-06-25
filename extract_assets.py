"""
Extrae los assets embebidos (CSS + imágenes en base64) del HTML original
del catálogo y los guarda como archivos sueltos dentro de static/.

Uso (una sola vez):
    python extract_assets.py "../pilar325-catalogo (2).html"
"""
import base64
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMG_DIR = HERE / "static" / "img"
CSS_DIR = HERE / "static" / "css"


def main(src_path: str) -> None:
    html = Path(src_path).read_text(encoding="utf-8", errors="replace")

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    CSS_DIR.mkdir(parents=True, exist_ok=True)

    # --- CSS embebido entre <style>...</style> -------------------------------
    style = re.search(r"<style>(.*?)</style>", html, re.S)
    if style:
        (CSS_DIR / "styles.css").write_text(style.group(1).strip(), encoding="utf-8")
        print("OK  static/css/styles.css")

    # --- Logo (primer data:image/png del documento) --------------------------
    logo = re.search(r'data:image/png;base64,([A-Za-z0-9+/=]+)', html)
    if logo:
        (IMG_DIR / "logo.png").write_bytes(base64.b64decode(logo.group(1)))
        print("OK  static/img/logo.png")

    # --- Imágenes de productos: objeto  const I = {clave:"data:image...",...}
    # Capturamos cada par  clave:"data:image/<fmt>;base64,<datos>"
    pattern = re.compile(
        r'(\w+)\s*:\s*"data:image/(jpeg|jpg|png|webp);base64,([A-Za-z0-9+/=]+)"'
    )
    count = 0
    for key, fmt, data in pattern.findall(html):
        ext = "jpg" if fmt in ("jpeg", "jpg") else fmt
        (IMG_DIR / f"{key}.{ext}").write_bytes(base64.b64decode(data))
        count += 1
    print(f"OK  {count} imágenes de productos en static/img/")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
