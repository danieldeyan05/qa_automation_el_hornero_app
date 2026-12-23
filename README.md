# EL HORNERO APP · flujos de Maestro

Los mismos 19 flujos de `EL HORNERO WEB` (01R–19A), con los mismos datos, sobre la app Android
`com.hornero.ec.spark` (build de staging).

## Uso

En la terminal de Visual Studio Code, con esta carpeta abierta y el teléfono conectado por USB y desbloqueado:

```powershell
python correr_app.py --listar      # ver los flujos
python correr_app.py 14A           # uno
python correr_app.py 05R 06R 12R   # varios, en serie
python correr_app.py               # los 19
python correr_app.py --informe     # rehacer reporte.html sin correr nada
```

Lánzalos con `correr_app.py`, no con `maestro test` directamente: es quien entrega los datos de prueba y el OTP.

**Cada compra crea un pedido real en staging.** No hay reintentos automáticos para no duplicarlos.

## Requisitos

- Maestro 2.13, `adb` y Python con `python-dotenv`.
- Un `.env` en esta carpeta con los datos de prueba: copia `.env.example` y completa los valores vacíos.
  Es independiente del `.env` de la web. Los cupones están ahí, etiquetados por tipo.
- La carpeta `EL HORNERO WEB` al lado de esta (o su ruta en `HW_WEB_DIR`). De ella solo se usa código: el lector
  del OTP de Gmail y el estilo del informe.
- La app de staging instalada en un teléfono Android o en un emulador. Con varios conectados: `--dispositivo ID`.
- Xiaomi: la primera vez hay que aceptar «Instalar vía USB» para el driver de Maestro.
- Emulador: el ejecutor desactiva la escritura a mano del teclado (`stylus_handwriting_enabled`), que tapa casillas.
- Una sola corrida a la vez por dispositivo.

## Estructura

| Ruta | Qué es |
|---|---|
| `flujos/` | Un `.yaml` por flujo; solo encadena bloques |
| `bloques/` | Pasos reutilizables: sesión, dirección, producto, cupón, pago, validación |
| `scripts/` | `otp.js` pide el código de Gmail; `pedido.js` informa el código del pedido; `monto.js` calcula el efectivo; `teclado.js` cierra el teclado |
| `correr_app.py` | Ejecutor. Lo que cambia por flujo (cupón, producto, monto) está en `POR_FLUJO` |
| `informe.py` | Genera los informes HTML |
| `evidencias/` | Por corrida: capturas, `video.mp4`, `reporte.html` y logs. Los logs contienen los datos de prueba: no compartirlos |
| `reporte.html` | Informe de la última corrida en un solo archivo, con videos |

## Reglas de los flujos

- Tarjeta: siempre «Nueva tarjeta» con la de prueba del `.env`; nunca una guardada, y nunca se guarda.
- 03R y 04R borran solo los registros que ellos mismos crean (llevan la hora en el nombre).
- Efectivo con cambio: el pago siempre supera el total; si el monto del `.env` no alcanza, se sube.
- El carrito se vacía al empezar cada compra.
- 01R crea una cuenta nueva en staging en cada corrida (alias `+reg` del mismo Gmail) y la deja abierta.

## Defecto conocido de la app

**07R · cupón `ENVIOGRATIS`**: la app lo acepta («Código aplicado con éxito») y descuenta el envío, pero «Ir a pagar»
responde «El monto de la recompensa no coincide. Quítala y vuelve a aplicarla.». Quitarlo y volver a aplicarlo no lo
arregla. El flujo falla a propósito hasta que se corrija.
