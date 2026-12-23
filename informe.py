"""Informe HTML de los flujos de la app, con el estilo del informe de EL HORNERO WEB (style.css y tarjetas).

- evidencias/<flujo>_<fecha>/reporte.html: un flujo, con todos sus pasos, capturas y video.
- reporte.html (raíz): la última corrida completa, en un solo archivo para compartir.

Los pasos salen de commands.json, que Maestro escribe en cada ejecución. Lo usa correr_app.py.
"""
import base64
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CAPTURAS_APROBADO = 2  # como la web: en aprobados las 2 últimas; en fallidos todas


def _estilo_web(web: Path):
    """Módulo del informe web: aporta las tarjetas, las etiquetas de estado y style.css."""
    if str(web) not in sys.path:
        sys.path.insert(0, str(web))
    import generar_informe_estatico
    return generar_informe_estatico


def _comentario(ruta: Path) -> str:
    """Primera línea de comentario de un .yaml: es su descripción."""
    try:
        linea = ruta.read_text(encoding="utf-8").split("\n", 1)[0]
    except OSError:
        return ""
    return linea.lstrip("# ").strip() if linea.startswith("#") else ""


def titulo(stem: str) -> str:
    descripcion = _comentario(RAIZ / "flujos" / f"{stem}.yaml").split(" Equivale a ")[0].rstrip(". ")
    return f"{stem[:3]} · {descripcion or stem}"


def pasos(carpeta: Path) -> list[dict]:
    """Un paso por bloque del flujo, con las capturas que se tomaron dentro."""
    archivo = next(iter(sorted(carpeta.glob("debug/*/commands.json"))), None)
    if not archivo:
        return []
    lista: list[dict] = []
    for x in json.loads(archivo.read_text(encoding="utf-8")):
        meta, (tipo, datos) = x["metadata"], next(iter(x["command"].items()))
        if tipo in ("defineVariablesCommand", "applyConfigurationCommand"):
            continue
        if meta.get("depth") == 0:
            origen = Path(datos.get("sourceDescription") or "").stem
            texto = (datos.get("selector") or {}).get("textRegex", "")
            lista.append({
                "nombre": origen.replace("_", " ").capitalize() if origen else f"Tocar «{texto}»" if texto else tipo,
                "detalle": _comentario(RAIZ / "bloques" / f"{origen}.yaml") if origen else "",
                "estado": meta["status"], "segundos": (meta.get("duration") or 0) / 1000, "capturas": [],
            })
        elif lista:  # la captura del fallo se toma del paso más profundo, no de cada bloque que lo contiene
            for a in meta.get("artifacts") or []:
                if a["type"] in ("TAKE_SCREENSHOT", "SCREENSHOT") and (archivo.parent / a["path"]).is_file():
                    if a["type"] == "SCREENSHOT":
                        lista[-1]["capturas"] = [c for c in lista[-1]["capturas"] if "/screenshots/" not in c.as_posix()]
                    lista[-1]["capturas"].append(archivo.parent / a["path"])
    return lista


def _tabla_pasos(lista: list[dict]) -> str:
    marca = {"COMPLETED": "✔", "FAILED": "✘", "SKIPPED": "➖"}
    filas = "".join(
        f'<tr style="border-top:1px solid #e2e8f0;"><td style="padding:6px;">{i}</td>'
        f'<td style="padding:6px;color:{"#dc2626" if p["estado"] == "FAILED" else "#16a34a"};">{marca.get(p["estado"], "·")}</td>'
        f'<td style="padding:6px;"><strong>{html.escape(p["nombre"])}</strong><br>'
        f'<span style="color:#64748b;font-size:12px;">{html.escape(p["detalle"])}</span></td>'
        f'<td style="padding:6px;white-space:nowrap;">{p["segundos"]:.0f}s</td></tr>' for i, p in enumerate(lista, 1))
    return f'<table style="width:100%;border-collapse:collapse;text-align:left;font-size:13px;">{filas}</table>'


def _detalle(i: int, r: dict, w, todas: bool) -> str:
    """Análisis, pasos, capturas y video de un flujo."""
    carpeta, nombre = Path(r["carpeta"]), html.escape(titulo(r["flujo"]))
    lista = pasos(carpeta)
    fondo, borde, color = ("#f0fdf4", "#16a34a", "#14532d") if r["ok"] else ("#fef2f2", "#dc2626", "#7f1d1d")
    texto = "El flujo se ejecutó y validó sin errores." if r["ok"] else f"El flujo falló: {r.get('error') or 'ver maestro.log'}."
    texto += f" {sum(p['estado'] == 'COMPLETED' for p in lista)} de {len(lista)} pasos · {w._duracion_legible(r['segundos'])}"
    if r.get("pedido"):
        texto += f" · Código de pedido {r['pedido']}"
    partes = [
        f'<div style="background:{fondo};border-left:5px solid {borde};color:{color};padding:14px 18px;margin:28px auto 12px;'
        f'max-width:960px;border-radius:12px;text-align:left;box-sizing:border-box;"><strong style="font-size:14px;display:block;'
        f'margin-bottom:4px;">{"🤖 Análisis de Ejecución" if r["ok"] else "⚠️ Análisis de Incidencia"}: {nombre}</strong>'
        f'<span style="font-size:13px;">{html.escape(texto)}</span></div>',
        w._tarjeta("🧾 Pasos", _tabla_pasos(lista), borde) if lista else "",
    ]
    capturas = [(f"Paso {n}: {p['nombre']} — {c.stem if '/takeScreenshot/' in c.as_posix() else 'pantalla del fallo'}", c)
                for n, p in enumerate(lista, 1) for c in p["capturas"]]
    partes += [w._imagen(c, t) for t, c in (capturas if todas or not r["ok"] else capturas[-CAPTURAS_APROBADO:])]
    video = carpeta / "video.mp4"
    if video.is_file():
        datos = base64.b64encode(video.read_bytes()).decode("ascii")
        partes.append(f'<div id="video-{i}">' + w._tarjeta(
            f"🎬 Video de Ejecución — {nombre}",
            '<video controls preload="none" style="max-width:100%;max-height:700px;border-radius:6px;display:block;margin:0 auto;'
            f'background:#0f172a;"><source src="data:video/mp4;base64,{datos}" type="video/mp4"></video>', "#10b981") + "</div>")
    return "\n".join(partes)


def construir(resultados: list[dict], web: Path, dispositivo: str, *, todas: bool = False) -> str:
    w = _estilo_web(web)
    filas = []
    for i, r in enumerate(resultados, 1):
        estado = "passed" if r["ok"] else "failed"
        video = (f'<a href="#video-{i}" class="video-btn">🎬 Ver Video</a>' if (Path(r["carpeta"]) / "video.mp4").is_file()
                 else '<span class="video-btn video-btn--empty">Sin video</span>')
        filas.append(f"""
        <tr>
          <td class="col-result" style="text-align:center;">{i}</td>
          <td class="col-testId"><strong>{html.escape(titulo(r["flujo"]))}</strong></td>
          <td style="text-align:center;">{html.escape(r.get("pedido") or "—")}</td>
          <td class="col-duration" style="text-align:center;">{r["segundos"]}s</td>
          <td class="col-estado-cell" style="text-align:center;"><span class="status-pill" data-filter="{estado}">{w.ETIQUETAS[estado]}</span></td>
          <td class="col-video" style="text-align:center;">{video}</td>
        </tr>""")
    ok, total = sum(r["ok"] for r in resultados), sum(r["segundos"] for r in resultados)
    fechas = sorted({m[1] for r in resultados if (m := re.search(r"_(\d{8})_\d{6}$", Path(r["carpeta"]).name))})
    fecha = " – ".join(dict.fromkeys(f"{datetime.strptime(f, '%Y%m%d'):%d/%m/%Y}" for f in (fechas[:1] + fechas[-1:])))
    meta = {"Proyecto": "El Hornero App", "Ambiente": "Staging", "Plataforma": "Android / Maestro", "Dispositivo": dispositivo}
    ficha = "".join(f'<div class="env-item"><span class="env-label">{k}</span><span class="env-value">{html.escape(v)}</span></div>'
                    for k, v in meta.items())
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Proyectos Corporativos - TRD Global</title>
  <style>{(web / "style.css").read_text(encoding="utf-8")}</style>
</head>
<body>
  <div class="top-bar">
    <div class="top-bar-brand-box"><span class="brand-trd">TRD</span> <span class="brand-sub">GLOBAL</span></div>
    <span class="top-bar-title">PROYECTOS CORPORATIVOS</span>
  </div>
  <div class="run-info-row"><div class="run-info-pills">
    <span class="info-pill">📅 Ejecución: <strong>{fecha}</strong></span>
    <span class="info-pill">🕐 Duración: <strong>{w._duracion_legible(total)}</strong></span>
    <span class="info-pill">✔ Resultado: <strong>{ok}/{len(resultados)} aprobados</strong></span>
  </div></div>
  <div class="corporate-env-card">
    <div class="env-card-header">📌 METADATA EJECUCIÓN DE LAS PRUEBAS</div>
    <div class="env-card-grid">{ficha}</div>
  </div>
  <table id="results-table">
    <thead><tr><th>#</th><th>PRUEBA</th><th>PEDIDO</th><th>DURACIÓN</th><th>ESTADO</th><th>VIDEO</th></tr></thead>
    <tbody>{"".join(filas)}
    </tbody>
  </table>
  <div class="extras-container">
{chr(10).join(_detalle(i, r, w, todas) for i, r in enumerate(resultados, 1))}
  </div>
</body>
</html>
"""


def ultimos_resultados() -> list[dict]:
    """El último resultado de cada flujo según los resumen_*.json (para --informe)."""
    ultimos: dict[str, dict] = {}
    oficiales = {f.stem for f in (RAIZ / "flujos").glob("*.yaml")}
    for archivo in sorted((RAIZ / "evidencias").glob("resumen_*.json")):
        for r in json.loads(archivo.read_text(encoding="utf-8")):
            if r["flujo"] not in oficiales:
                continue
            if "carpeta" not in r:  # resúmenes anteriores al informe: la última carpeta hasta esa hora
                hasta = archivo.stem.removeprefix("resumen_")
                previas = [d for d in (RAIZ / "evidencias").glob(f"{r['flujo']}_*") if d.name[-15:] <= hasta]
                if not previas:
                    continue
                r["carpeta"] = str(max(previas, key=lambda d: d.name[-15:]))
            ultimos[r["flujo"]] = r
    return [ultimos[k] for k in sorted(ultimos)]
