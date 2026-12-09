# WF Store · tienda web

- `index.html`: la tienda. Lee los precios en vivo del catálogo Go Partners (`fjmendez.app/api/c/wfstoreni`) y muestra 3 productos por categoría con precio; el resto se busca y se pide por WhatsApp.
- Para fijar productos en una categoría, poné sus SKU en `CONFIG.fijos` dentro de `index.html`.
- `scripts/actualizar.py` + `.github/workflows/actualizar-precios.yml`: todos los días a las 6:00 a.m. (Managua) guardan `data/precios_actuales.csv`, `data/historial_precios.csv` (solo cambios) y `data/catalogo.json` (respaldo de la web).
