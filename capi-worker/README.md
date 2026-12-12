# API de conversiones (Meta) para la tienda

La tienda es estática (GitHub Pages), así que no puede guardar el token de Meta. Este Worker de Cloudflare (gratis) recibe cada evento que manda la tienda y lo reenvía a la API de conversiones con el **mismo `event_id`** que usa el píxel, para que Meta lo deduplique.

## Puesta en marcha (una vez)
1. Events Manager → píxel "WF Store Tienda Web" → Configuración → API de conversiones → **Generar token de acceso**. Copiarlo.
2. Cloudflare → Workers y Pages → Crear Worker → pegar `worker.js` → Desplegar.
3. En el Worker: Configuración → Variables → agregar secreto `META_TOKEN` con el token.
4. Copiar la URL del Worker (ej. `https://wfstore-capi.<cuenta>.workers.dev`) y ponerla en `WF_CAPI` dentro del bloque del píxel en `index.html` y `descuento.html`.

Con `WF_CAPI` vacío la tienda sigue mandando solo el píxel (con `eventID`).
