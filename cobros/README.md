# Cobros · WF Store

App móvil para el negocio de semanero: clientes, productos, proveedores, ventas a crédito (semanal, quincenal, mensual o libre), abonos, entregas y recordatorios/recibos por WhatsApp.

- Todo está en `index.html` (HTML + CSS + JS, sin dependencias).
- Dentro de Claude guarda los datos en la nube (base de datos del artefacto).
- Abierta desde GitHub Pages u otro hosting, funciona en **modo "Solo este equipo"**: los datos quedan en el navegador (localStorage). Para compartir datos entre teléfonos fuera de Claude hay que conectarla a una base de datos (p. ej. Supabase).
- **Más › Respaldo** copia todos los datos en JSON y permite restaurarlos, útil para migrar.
