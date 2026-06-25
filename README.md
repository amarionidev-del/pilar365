# Pilar 325 — Catálogo de Muebles Artesanales

Catálogo de e-commerce (una sola página) hecho con **Flask**. Muestra los
muebles artesanales de Pilar 325 con filtros por categoría, ordenamiento,
modal de detalle y consulta directa por **WhatsApp** para cada pieza.

> **Sin carrito de ventas.** La compra/consulta se hace por WhatsApp: cada
> producto tiene su botón "Consultar" con un mensaje pre-armado.

## Estructura

```
pilar325/
├── app.py                  # App Flask + helpers (precio, link de WhatsApp)
├── extract_assets.py       # Extrae CSS + imágenes del HTML original (1 sola vez)
├── requirements.txt
├── data/
│   └── productos.py        # Catálogo: productos, categorías y nº de WhatsApp
├── templates/
│   ├── base.html
│   └── index.html          # Catálogo renderizado del lado del servidor
└── static/
    ├── css/styles.css      # Estilos (extraídos del HTML original)
    ├── js/main.js          # Filtros, orden y modal (sin carrito)
    └── img/                # Imágenes de productos + logo
```

## Cómo correrlo

```bash
cd pilar325
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Abrir http://127.0.0.1:5000

## Editar el catálogo

Todo el catálogo vive en [`data/productos.py`](data/productos.py):

- **Agregar un producto**: sumá un diccionario a la lista `PRODUCTOS`. El
  campo `img` es el nombre del archivo dentro de `static/img/`.
- **Precio**: en pesos, como entero (`2800000`). Si ponés `0` se muestra
  "Consultá precio".
- **`destacado: True`** pone la etiqueta "Destacado" y lo prioriza en el orden
  por defecto.
- **`oferta: True`** muestra la etiqueta "Oferta".
- **Número de WhatsApp**: variable `WHATSAPP` (formato internacional sin `+`).

## Sobre las imágenes

Las imágenes y el CSS estaban embebidos en base64 dentro del HTML original.
`extract_assets.py` los volcó a archivos sueltos en `static/`. Ya está hecho;
sólo hace falta volver a correrlo si regenerás el HTML original:

```bash
python extract_assets.py "../pilar325-catalogo (2).html"
```
