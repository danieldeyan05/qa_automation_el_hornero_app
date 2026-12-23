"""Ejecuta los flujos Maestro de EL HORNERO APP con los mismos datos de prueba que EL HORNERO WEB.

  python correr_app.py 14A 17A        solo esos flujos
  python correr_app.py                todos, en orden
  python correr_app.py --listar
  python correr_app.py --informe      rehace reporte.html con el último resultado de cada flujo, sin correr nada
  python correr_app.py 14A --sin-video

- Datos: .env de esta carpeta. Del proyecto web (HW_WEB_DIR) solo se usa código: lector de OTP y estilo del informe.
- OTP: levanta un servidor local (127.0.0.1) que usa el lector de Gmail del proyecto web; lo consulta scripts/otp.js.
- Los datos viajan a Maestro como variables de entorno MAESTRO_HW_* (no en la línea de comandos).
- Cada flujo deja capturas, video y reporte.html en evidencias/; al final, reporte.html en la raíz.
- No hay reintentos: repetir un flujo que ya pulsó «Pagar ahora» crearía otro pedido.
"""
import argparse
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from dotenv import dotenv_values

import informe

RAIZ = Path(__file__).resolve().parent
ENV = {k: v for k, v in dotenv_values(RAIZ / ".env", encoding="utf-8-sig").items() if v}
if not ENV:
    sys.exit(f"Falta {RAIZ / '.env'} con los datos de prueba (HW_*).")
WEB = Path(ENV.get("HW_WEB_DIR") or RAIZ.parent / "EL HORNERO WEB").resolve()

COMPLETO = "COMPLETO Lomo|Ají pizza|1/2 Ensalada"
MOZZARELLA = "MOZZARELLA|Ají pizza|1/2 Ensalada"
PESTO = "PESTO TRES QUESOS"
OPC_PESTO = "FINA|Ají Envasado|Ají pizza|1/2 Ensalada"
# Lo que cambia por flujo respecto a los valores comunes (igual que los scripts ##R / ##A de la web).
POR_FLUJO = {
    "06R": {"OPCIONES": ENV.get("HW_OPCIONES_PRODUCTO_06R", MOZZARELLA)},
    "07R": {"CUPON": ENV.get("HW_CUPON_ENVIO_GRATIS", "ENVIOGRATIS")},
    "08R": {"CUPON": ENV.get("HW_CUPON_PORCENTAJE", "DOMICILIO15"),
            "PRODUCTO": ENV.get("HW_PRODUCTO_08R", PESTO), "OPCIONES": ENV.get("HW_OPCIONES_PRODUCTO_08R", OPC_PESTO)},
    "09R": {"CUPON": ENV.get("HW_CUPON_MONTO_FIJO", "DOMICILIO5")},
    "10R": {"CUPON": ENV.get("HW_CUPON_DESCUENTO_PRODUCTO", "PRODUCTO20"),
            "PRODUCTO": ENV.get("HW_PRODUCTO_10R", PESTO), "OPCIONES": ENV.get("HW_OPCIONES_PRODUCTO_10R", OPC_PESTO)},
    "11R": {"CUPON": ENV.get("HW_CUPON_PRODUCTO_GRATIS", "REGALO")},
    "17A": {"MONTO": ENV.get("HW_MONTO_EFECTIVO_17A", "24")},
}


def dato(*nombres: str, defecto: str = "") -> str:
    return next((ENV[n].strip() for n in nombres if ENV.get(n, "").strip()), defecto)


def variables(codigo: str) -> dict[str, str]:
    propias = POR_FLUJO.get(codigo, {})
    op = (propias.get("OPCIONES") or dato("HW_OPCIONES_PRODUCTO", defecto=COMPLETO)).split("|")
    ahora = datetime.now()
    usuario, _, dominio = dato("HW_GMAIL_CUENTA").partition("@")
    v = {
        "FLUJO": codigo,
        "CORREO": dato("HW_USUARIO_CORREO"),
        "NOMBRE": dato("HW_USUARIO_NOMBRE", "HW_REG_NOMBRE"),
        "APELLIDO": dato("HW_USUARIO_APELLIDO", "HW_REG_APELLIDO"),
        "INV_NOMBRE": dato("HW_INVITADO_NOMBRE", "HW_REG_NOMBRE"),
        "INV_APELLIDO": dato("HW_INVITADO_APELLIDO", "HW_REG_APELLIDO"),
        "INV_TELEFONO": dato("HW_INVITADO_TELEFONO", "HW_REG_TELEFONO"),
        "INV_CORREO": dato("HW_INVITADO_CORREO", "HW_USUARIO_CORREO"),
        "DOC_NUMERO": dato("HW_DOC_NUMERO"),
        # 01R: alias único de Gmail y celular único por corrida
        "REG_CORREO": f"{usuario}+reg.{ahora:%y%m%d%H%M%S}{secrets.token_hex(1)}@{dominio}",
        "REG_NOMBRE": dato("HW_REG_NOMBRE"),
        "REG_APELLIDO": dato("HW_REG_APELLIDO"),
        "REG_TELEFONO": secrets.choice(("91", "93", "94", "95", "96", "97", "98", "99")) + f"{secrets.randbelow(10**7):07d}",
        "FACT_NOMBRE": dato("HW_FACTURA_NOMBRE_LEGAL"),
        "FACT_EDITADO": dato("HW_FACTURA_NOMBRE_EDITADO"),
        "FACT_DIRECCION": dato("HW_FACTURA_DIRECCION", defecto="Quito"),
        "FACT_RUC": dato("HW_DOC_NUMERO_13A"),
        "SUFIJO": f"{ahora:%H%M%S}",
        "TIENDA": dato("HW_PUNTO_ENTREGA", defecto="EL HORNERO REPUBLICA DEL SALVADOR"),
        "BUSQUEDA_TIENDA": dato("HW_BUSQUEDA_TIENDA_APP", defecto="Avenida Republica del Salvador"),
        "ETIQUETA": dato("HW_DIRECCION_ETIQUETA", defecto="Casa"),
        "DIRECCION": dato("HW_DIRECCION_BUSQUEDA_14A", "HW_DIRECCION_BUSQUEDA_04R", defecto="La Carolina, Quito"),
        "DIRECCION_TEXTO": dato("HW_DIRECCION_TEXTO_ANONIMO", defecto="TEST"),
        "DIRECCION_EDITAR": dato("HW_DIRECCION_TEXTO_EDITAR", defecto="Test Cumbaya"),
        "PRODUCTO": propias.get("PRODUCTO") or dato("HW_PRODUCTO", defecto="CHIVITOS"),
        "OPCION_1": op[0], "OPCION_2": op[1], "OPCION_3": op[2],
        "OPCION_4": op[3] if len(op) > 3 else "-",  # Windows descarta las variables vacías
        "CUPON": propias.get("CUPON", ""),
        "MONTO": propias.get("MONTO") or dato("HW_MONTO_EFECTIVO", defecto="25"),
        "TARJETA_NUMERO": re.sub(r"\D", "", dato("HW_TARJETA_NUMERO")),
        "TARJETA_VENCE": re.sub(r"\D", "", dato("HW_TARJETA_VENCE")),
        "TARJETA_CVV": dato("HW_TARJETA_CVV"),
        "TARJETA_TITULAR": dato("HW_TARJETA_TITULAR"),
        "TARJETA_3DS": dato("HW_TARJETA_OTP_3DS", defecto="1234"),
    }
    v["REG_CORREO_REGEX"] = re.sub(r"[.+]", ".", v["REG_CORREO"])  # Maestro compara con expresiones regulares
    return {f"MAESTRO_HW_{k}": x for k, x in v.items()}


# ── OTP ──────────────────────────────────────────────────────────────────────────────────────

class ServidorOTP(BaseHTTPRequestHandler):
    proveedor = None
    pedido = ""
    serie = ""
    ruta = "/" + secrets.token_urlsafe(16)  # solo la conoce este proceso y su Maestro

    def do_GET(self):
        url = urlparse(self.path)
        if url.path != self.ruta:
            self.send_error(404)
            return
        q = parse_qs(url.query)
        if "pedido" in q:  # scripts/pedido.js informa el código del pedido creado
            type(self).pedido = q["pedido"][0]
            self.send_response(200)
            self.end_headers()
            return
        if "teclado" in q:  # scripts/teclado.js
            adb = ["adb", "-s", type(self).serie, "shell"]
            if "mInputShown=true" in subprocess.run([*adb, "dumpsys", "input_method"], capture_output=True, text=True,
                                                    encoding="utf-8", errors="replace").stdout:
                subprocess.run([*adb, "input", "keyevent", "4"], capture_output=True)
            self.send_response(200)
            self.end_headers()
            return
        try:
            codigo, estado = type(self).proveedor(q["correo"][0], float(q["desde"][0]) / 1000, 6), 200
        except Exception as e:  # el flujo falla con este mensaje
            codigo, estado = f"{type(e).__name__}: {e}", 500
        self.send_response(estado)
        self.end_headers()
        self.wfile.write(codigo.encode())

    def log_message(self, *_):
        pass


def iniciar_otp(serie: str) -> str:
    ServidorOTP.serie = serie
    os.environ.update({k: v for k, v in ENV.items() if k.startswith("HW_")})
    sys.path.insert(0, str(WEB))
    from r_flujos.otp import resolver_proveedor_otp
    ServidorOTP.proveedor = staticmethod(resolver_proveedor_otp())
    servidor = HTTPServer(("127.0.0.1", 0), ServidorOTP)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{servidor.server_port}{ServidorOTP.ruta}"


# ── Ejecución ────────────────────────────────────────────────────────────────────────────────

def dispositivo(pedido: str | None) -> str:
    salida = subprocess.run(["adb", "devices"], capture_output=True, text=True).stdout
    ids = re.findall(r"^(\S+)\s+device$", salida, re.M)
    if pedido and pedido in ids:
        return pedido
    if pedido or len(ids) != 1:
        sys.exit(f"Dispositivo no resuelto (pedido: {pedido}, conectados: {ids}). Usa --dispositivo ID.")
    return ids[0]


def modelo(serie: str) -> str:
    leer = lambda p: subprocess.run(["adb", "-s", serie, "shell", "getprop", p], capture_output=True, text=True).stdout.strip()
    return f"{leer('ro.product.manufacturer')} {leer('ro.product.model')} · Android {leer('ro.build.version.release')}"


def guardar_informe(resultados: list[dict], serie: str) -> None:
    salida = RAIZ / "reporte.html"
    salida.write_text(informe.construir(resultados, WEB, modelo(serie)), encoding="utf-8")
    print(f"📄 {salida} ({salida.stat().st_size / 1e6:.1f} MB)")


def asegurar_driver(serie: str) -> None:
    """Instala el driver de Maestro solo si falta. Maestro lo reinstala en cada corrida y, en Xiaomi, cada
    instalación exige aceptar «Instalar vía USB»; por eso se instala una vez y se usa --no-reinstall-driver."""
    adb = ["adb", "-s", serie]
    paquetes = subprocess.run([*adb, "shell", "pm", "list", "packages", "dev.mobile.maestro"],
                              capture_output=True, text=True).stdout.split()
    jar = Path(shutil.which("maestro.bat") or shutil.which("maestro")).resolve().parent.parent / "lib" / "maestro-client.jar"
    for paquete, apk in (("dev.mobile.maestro", "maestro-app.apk"), ("dev.mobile.maestro.test", "maestro-server.apk")):
        if f"package:{paquete}" in paquetes:
            continue
        print(f"⚠ Instalando {apk}: acepta «Instalar vía USB» en el teléfono.", flush=True)
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(jar) as z:
            r = subprocess.run([*adb, "install", "-r", "-t", z.extract(apk, tmp)], capture_output=True, text=True)
        if "Success" not in r.stdout:
            sys.exit(f"No se pudo instalar el driver: {r.stdout}{r.stderr}")


class Grabacion:
    """Graba la pantalla del teléfono mientras corre un flujo. Si falla, avisa y el flujo sigue."""

    def __init__(self, serie: str, destino: Path | None):
        self.adb, self.destino, self.proceso = ["adb", "-s", serie], destino, None
        self.remoto = f"/data/local/tmp/hw_{secrets.token_hex(4)}.mp4"

    def __enter__(self):
        if self.destino:  # el shell imprime su PID y exec lo conserva: así se detiene solo esta grabación
            self.proceso = subprocess.Popen(
                [*self.adb, "shell", f"echo $$; exec screenrecord --time-limit 0 --size 540x1200 --bit-rate 600000 {self.remoto}"],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            self.pid = self.proceso.stdout.readline().strip()
        return self

    def __exit__(self, *_):
        if not self.proceso:
            return
        try:
            subprocess.run([*self.adb, "shell", "kill", "-2", self.pid], capture_output=True, timeout=15)
            salida = self.proceso.communicate(timeout=30)[0]  # al terminar, el .mp4 queda cerrado
            r = subprocess.run([*self.adb, "pull", self.remoto, str(self.destino)], capture_output=True, text=True, timeout=120)
            if r.returncode:
                print(f"  ⚠ Sin video: {salida.strip()} {r.stderr.strip()}", flush=True)
            subprocess.run([*self.adb, "shell", "rm", "-f", self.remoto], capture_output=True, timeout=15)
        except (OSError, subprocess.TimeoutExpired) as e:
            self.proceso.kill()
            print(f"  ⚠ Sin video: {e}", flush=True)


def ajustar_emulador(serie: str) -> None:
    """En el emulador, Gboard abre la barra flotante de escritura a mano en vez del teclado: tapa casillas y
    «Atrás» no la cierra, cierra la pantalla. Se desactiva solo en emuladores."""
    if serie.startswith("emulator-"):
        subprocess.run(["adb", "-s", serie, "shell", "settings", "put", "secure", "stylus_handwriting_enabled", "0"],
                       capture_output=True)


def correr(flujo: Path, serie: str, url_otp: str, con_video: bool = True) -> dict:
    codigo = flujo.name[:3]
    carpeta = RAIZ / "evidencias" / f"{flujo.stem}_{datetime.now():%Y%m%d_%H%M%S}"
    carpeta.mkdir(parents=True)
    print(f"\n▶ {flujo.stem}", flush=True)
    inicio, ServidorOTP.pedido = time.time(), ""
    entorno = os.environ | variables(codigo) | {
        "MAESTRO_HW_URL_OTP": url_otp, "MAESTRO_DISABLE_UPDATE_CHECK": "true",
        "MAESTRO_CLI_NO_ANALYTICS": "1", "JAVA_TOOL_OPTIONS": "-Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8",
    }
    with Grabacion(serie, carpeta / "video.mp4" if con_video else None):
        r = subprocess.run(
            [shutil.which("maestro.bat") or "maestro", "--device", serie, "test", "--no-ansi", "--no-reinstall-driver",
             "--debug-output", str(carpeta / "debug"), "--flatten-debug-output", str(flujo)],
            cwd=carpeta, env=entorno, capture_output=True, encoding="utf-8", errors="replace")
    (carpeta / "maestro.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    res = {"flujo": flujo.stem, "ok": r.returncode == 0, "segundos": round(time.time() - inicio),
           "pedido": ServidorOTP.pedido, "carpeta": str(carpeta)}
    if not res["ok"]:
        malas = [x.strip() for x in r.stdout.splitlines() if "FAILED" in x or "Assertion" in x or "not found" in x]
        res["error"] = " | ".join(malas[-3:]) or (r.stdout + r.stderr)[-400:]
    print(f"  {'✅' if res['ok'] else '❌'} {res['segundos']}s {res['pedido']} {res.get('error', '')}", flush=True)
    (carpeta / "reporte.html").write_text(informe.construir([res], WEB, modelo(serie), todas=True), encoding="utf-8")
    return res


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Flujos de El Hornero App (Maestro)")
    p.add_argument("codigos", nargs="*", help="p. ej. 14A 17A (vacío = todos)")
    p.add_argument("--dispositivo")
    p.add_argument("--listar", action="store_true")
    p.add_argument("--informe", action="store_true", help="solo rehacer reporte.html")
    p.add_argument("--sin-video", action="store_true")
    a = p.parse_args()
    flujos = sorted((RAIZ / "flujos").glob("*.yaml"))
    sueltos = [Path(c).resolve() for c in a.codigos if c.endswith(".yaml")]  # un archivo suelto, para depurar
    if sueltos:
        flujos = sueltos
    elif a.codigos:
        pedidos = [c.upper() for c in a.codigos]
        flujos = [f for f in flujos if f.name[:3] in pedidos]
        if len(flujos) != len(set(pedidos)):
            sys.exit(f"No existe alguno de: {pedidos}")
    if a.listar:
        print("\n".join(f.stem for f in flujos))
        return
    serie = dispositivo(a.dispositivo)
    if a.informe:
        guardar_informe(informe.ultimos_resultados(), serie)
        return
    url_otp = iniciar_otp(serie)
    asegurar_driver(serie)
    ajustar_emulador(serie)
    resultados: list[dict] = []
    try:
        for f in flujos:
            resultados.append(correr(f, serie, url_otp, not a.sin_video))
    finally:  # si se interrumpe con Ctrl+C, queda el informe de lo ya corrido
        if resultados:
            print(f"\n{sum(r['ok'] for r in resultados)}/{len(resultados)} aprobados")
            (RAIZ / "evidencias" / f"resumen_{datetime.now():%Y%m%d_%H%M%S}.json").write_text(
                json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
            guardar_informe(resultados, serie)
    sys.exit(0 if all(r["ok"] for r in resultados) else 1)


if __name__ == "__main__":
    main()
