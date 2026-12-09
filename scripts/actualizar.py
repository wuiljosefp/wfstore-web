"""Descarga el catálogo de Go Partners de WF Store y guarda precios + historial.

Archivos que escribe:
  data/catalogo.json          copia completa (respaldo de la página web)
  data/precios_actuales.csv   todos los productos con su precio de hoy
  data/historial_precios.csv  solo los cambios: producto nuevo, precio cambiado o retirado
"""
import csv
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

API = os.environ.get("CATALOGO_API", "https://fjmendez.app/api/c/wfstoreni")
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
MANAGUA = timezone(timedelta(hours=-6))

CAMPOS_ACTUALES = ["fecha", "sku", "categoria", "marca", "nombre", "precio", "precio_mayorista", "garantia_meses"]
CAMPOS_HISTORIAL = ["fecha", "sku", "categoria", "marca", "nombre", "precio_anterior", "precio_nuevo", "diferencia", "tipo"]


def descargar():
    req = urllib.request.Request(API, headers={"User-Agent": "Mozilla/5.0 (WF Store actualizador)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def leer_previos(ruta):
    if not os.path.exists(ruta):
        return {}
    with open(ruta, newline="", encoding="utf-8") as f:
        return {row["sku"]: row for row in csv.DictReader(f)}


def main():
    datos = descargar()
    items = [p for p in datos.get("items", []) if p.get("disponible") and p.get("precio")]
    if not items:
        sys.exit("El catálogo vino vacío; no se cambia nada.")

    ahora = datetime.now(MANAGUA)
    fecha = ahora.strftime("%Y-%m-%d")
    os.makedirs(DATA, exist_ok=True)

    datos["actualizado"] = ahora.strftime("%Y-%m-%d %H:%M")
    with open(os.path.join(DATA, "catalogo.json"), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, separators=(",", ":"))

    ruta_actuales = os.path.join(DATA, "precios_actuales.csv")
    previos = leer_previos(ruta_actuales)
    actuales = {}
    for p in sorted(items, key=lambda x: (x.get("categoria", ""), x.get("precio", 0))):
        actuales[p["sku"]] = {
            "fecha": fecha,
            "sku": p["sku"],
            "categoria": p.get("categoria", ""),
            "marca": p.get("marca", ""),
            "nombre": p.get("nombre", ""),
            "precio": p["precio"],
            "precio_mayorista": (p.get("mayorista") or {}).get("precio", ""),
            "garantia_meses": p.get("garantia_meses", ""),
        }

    cambios = []
    for sku, a in actuales.items():
        prev = previos.get(sku)
        if prev is None:
            cambios.append({**a, "precio_anterior": "", "precio_nuevo": a["precio"], "diferencia": "", "tipo": "nuevo" if previos else "inicial"})
        elif float(prev["precio"]) != float(a["precio"]):
            dif = float(a["precio"]) - float(prev["precio"])
            cambios.append({**a, "precio_anterior": prev["precio"], "precio_nuevo": a["precio"], "diferencia": f"{dif:g}", "tipo": "sube" if dif > 0 else "baja"})
    for sku, prev in previos.items():
        if sku not in actuales:
            cambios.append({**prev, "fecha": fecha, "precio_anterior": prev["precio"], "precio_nuevo": "", "diferencia": "", "tipo": "retirado"})

    with open(ruta_actuales, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_ACTUALES)
        w.writeheader()
        w.writerows(actuales.values())

    ruta_hist = os.path.join(DATA, "historial_precios.csv")
    nuevo = not os.path.exists(ruta_hist)
    with open(ruta_hist, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS_HISTORIAL, extrasaction="ignore")
        if nuevo:
            w.writeheader()
        w.writerows(cambios)

    # Logo del negocio (para usarlo local en la web)
    foto = ((datos.get("partner") or {}).get("negocio") or {}).get("foto")
    if foto:
        try:
            req = urllib.request.Request("https://fjmendez.app" + foto, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r, open(os.path.join(DATA, "logo.webp"), "wb") as f:
                f.write(r.read())
        except Exception as e:
            print("No se pudo bajar el logo:", e)

    print(f"{len(actuales)} productos, {len(cambios)} cambios registrados ({fecha}).")


if __name__ == "__main__":
    main()
