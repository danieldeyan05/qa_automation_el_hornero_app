# El Hornero App – Automatización E2E

## 📚 Índice

- [💬 Descripción](#-descripción)
- [📦 Requisitos previos](#-requisitos-previos)
- [📥 Clonar el proyecto](#-clonar-el-proyecto)
- [📱 Preparar el dispositivo](#-preparar-el-dispositivo)
- [🔐 Variables de entorno](#-variables-de-entorno)
- [🧪 Flujos automatizados](#-flujos-automatizados)
- [🚀 Ejecutar la suite completa](#-ejecutar-la-suite-completa)
- [🎯 Ejecutar un flujo](#-ejecutar-un-flujo)
- [🛒 Producto, cupones y efectivo](#-producto-cupones-y-efectivo)
- [🔁 Reintentos](#-reintentos)
- [📸 Evidencias y reportes](#-evidencias-y-reportes)
- [📁 Estructura del proyecto](#-estructura-del-proyecto)
- [👥 Nuevo integrante](#-nuevo-integrante)
- [📏 Reglas del proyecto](#-reglas-del-proyecto)
- [❓ FAQ](#-faq)

## 💬 Descripción

Pruebas end-to-end de la app Android de **El Hornero (Ecuador)**, `com.hornero.ec.spark`: pedidos a domicilio y para
recoger en el local, como usuario registrado y como usuario anónimo, con pago en efectivo (valor exacto o con cambio) y
con tarjeta (desafío 3DS, en sandbox). También cubre registro, login con OTP y la gestión de datos de facturación y
direcciones en el perfil.

Son los mismos 19 flujos del proyecto web
([qa_automation_el_hornero_web](https://github.com/danieldeyan05/-qa_automation_el_hornero_web)), con los mismos
números y datos.

> ⚠️ **Necesitas tener instalado [Maestro](https://maestro.dev)**: es la herramienta que controla la app y ejecuta los
> flujos. Sin él no corre ninguno. Ver [📦 Requisitos previos](#-requisitos-previos).

Hecho con **Maestro + Python**. Cada flujo es un `.yaml` que se puede correr solo o como parte de la suite, y deja
evidencias (capturas, video, logs y reporte HTML) de cada ejecución.

## 📦 Requisitos previos

Instala:

- **Python 3.10 o superior** desde [python.org](https://www.python.org/downloads/) y **Git**.
- **Maestro** (obligatorio): pasos más abajo.
- **Java 17 o superior**, que Maestro necesita para funcionar.
- **Android platform-tools** (`adb`) desde
  [developer.android.com](https://developer.android.com/tools/releases/platform-tools).

### Instalar Maestro

1. Descarga [maestro.zip](https://github.com/mobile-dev-inc/maestro/releases/download/cli-2.13.0/maestro.zip) (2.13.0, la
   versión con la que se probó la suite).
2. Descomprímelo en `C:\`, de modo que quede `C:\maestro\bin`.
3. Añade esa carpeta al `PATH` de tu usuario y abre una terminal nueva:

   ```powershell
   [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";C:\maestro\bin", "User")
   ```

Para otros sistemas, sigue la [guía oficial](https://docs.maestro.dev/). No hace falta Maestro Studio ni una cuenta de
Maestro Cloud.

### Comprobar la instalación

`maestro` y `adb` deben estar en el `PATH`. Verifica las versiones:

```powershell
python --version
git --version
maestro --version
adb version
```

Versiones con las que se ejecutó la suite: Python 3.15, Maestro 2.13.0 y la app 3.0.0.

## 📥 Clonar el proyecto

La app reutiliza código del proyecto web (el lector del OTP de Gmail y el estilo del informe), así que se clonan los
dos, uno al lado del otro. El de la web debe quedar en una carpeta llamada `EL HORNERO WEB`:

```powershell
git clone https://github.com/danieldeyan05/qa_automation_el_hornero_app.git "EL HORNERO APP"
git clone https://github.com/danieldeyan05/-qa_automation_el_hornero_web.git "EL HORNERO WEB"
```

Si prefieres otra ubicación, indícala en el `.env` con `HW_WEB_DIR=ruta`.

Ve al directorio del proyecto:

```powershell
cd ".\EL HORNERO APP"
```

Crea y activa el entorno virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instala las dependencias:

```powershell
pip install -r requirements.txt
```

## 📱 Preparar el dispositivo

Sirve un teléfono Android o un emulador, con la app de **staging** instalada.

**Teléfono**

1. Activa las opciones de desarrollador y la **depuración USB**, conéctalo y déjalo desbloqueado.
2. Xiaomi: activa también «Instalar vía USB». La primera ejecución instala el driver de Maestro y el teléfono pide
   aceptarlo; después ya no.

**Emulador**

1. Enciéndelo e instala el APK de staging arrastrándolo a la ventana.
2. Abre la app una vez y acepta los permisos que pida.

El ejecutor desactiva en los emuladores la escritura a mano del teclado (`stylus_handwriting_enabled`): abre una barra
flotante que tapa casillas y no deja cerrar el teclado.

Comprueba que se detecta (debe decir `device`):

```powershell
adb devices
```

## 🔐 Variables de entorno

El repositorio trae el archivo **`.env.example`**: es una plantilla con todas las variables. Para usarla:

1. **Copia `.env.example` y ponle de nombre `.env`** (en la misma carpeta, la raíz del proyecto):

   ```powershell
   copy .env.example .env
   ```

2. **Abre el `.env` y completa los valores** después de cada `=`, según las tablas de abajo.

3. Guarda el archivo. El `.env.example` no se toca: queda como plantilla para el siguiente integrante.

> ⚠️ El `.env` **nunca** se sube al repositorio (está en `.gitignore`): ahí van tus credenciales. Por eso el
> repositorio solo trae la plantilla `.env.example` y cada persona crea su propio `.env`.

Es **independiente** del `.env` de la web: cambiar uno no afecta al otro. Una variable presente pero **vacía** cuenta
como no definida.

### Obligatorias: datos de las cuentas y servicios de prueba

| Variable | Qué va |
|---|---|
| `HW_USUARIO_CORREO` | Correo de la cuenta **registrada** de pruebas en El Hornero |
| `HW_GMAIL_CUENTA` | Buzón de Gmail donde llegan los códigos OTP. 01R crea sus cuentas con alias de este buzón |
| `HW_GMAIL_APP_PASSWORD` | **Contraseña de aplicación** de Google de ese buzón (no la contraseña normal) |
| `HW_DOC_NUMERO` | Cédula del comprador (checkout y facturación) |
| `HW_FACTURA_NOMBRE_LEGAL` | Nombre de los datos de facturación guardados en la cuenta (06R, 08R, 09R, 11R, 12R, 13R) |
| `HW_TARJETA_TITULAR` · `HW_TARJETA_NUMERO` · `HW_TARJETA_VENCE` · `HW_TARJETA_CVV` | Tarjeta de **pruebas** del sandbox (06R, 08R, 09R, 11R, 13R, 15A, 16A, 18A, 19A). Nunca una tarjeta real |

### Datos ficticios: los completas tú

| Variable | Qué va |
|---|---|
| `HW_REG_NOMBRE` · `HW_REG_APELLIDO` | Nombre y apellido para el registro (01R). El correo y el celular se generan solos |
| `HW_INVITADO_*` | Comprador anónimo (14A–19A) |
| `HW_FACTURA_NOMBRE_EDITADO`, `HW_DOC_NUMERO_13A` | Nombre y RUC con los que 03R edita el registro que crea |

### Con valor por defecto: se pueden dejar como vienen

| Variable | Valor en la plantilla |
|---|---|
| `HW_MODO_OTP` | `gmail`: la suite corre sin intervención |
| `HW_PUNTO_ENTREGA`, `HW_BUSQUEDA_TIENDA_APP` | Tienda de pruebas `EL HORNERO REPUBLICA DEL SALVADOR` y cómo se busca en la app |
| `HW_DIRECCION_ETIQUETA` | `Casa`: la dirección guardada que se usa a domicilio. Si no existe, el flujo la crea en el mapa |
| `HW_DIRECCION_BUSQUEDA_14A` | `La Carolina, Quito`: lo que se busca en el mapa |
| `HW_PRODUCTO*`, `HW_OPCIONES_PRODUCTO*`, `HW_CUPON_*`, `HW_MONTO_EFECTIVO*` | Ver [🛒 Producto, cupones y efectivo](#-producto-cupones-y-efectivo) |

## 🧪 Flujos automatizados

`R` = usuario registrado · `A` = usuario anónimo

| # | Flujo | Descripción |
|---|--------|-------------|
| | **👤 Registrado: Cuenta** | |
| 1 | `01R_login_no_registrado_app` | 🆕 Registro de una cuenta nueva con OTP, usando un alias único de Gmail en cada ejecución |
| 2 | `02R_login_auth_flow_app` | 🔑 Inicio de sesión con OTP y validación del perfil |
| 3 | `03R_registrado_gestion_datos_facturacion_crear_editar_eliminar_app` | 🧾 Perfil › Datos de facturación: crear, editar y eliminar |
| 4 | `04R_registrado_gestionar_direcciones_crear_editar_eliminar_app` | 📍 Perfil › Dirección de entrega: crear, editar y eliminar |
| | **🛵 Registrado: Compra a domicilio** | |
| 5 | `05R_compra_registrado_delivery_pago_efectivo_cc_app` | Dirección guardada · 💵 efectivo con cambio |
| 6 | `06R_compra_registrado_delivery_pago_tarjeta_app` | Dirección guardada · factura · 💳 tarjeta + 3DS |
| 7 | `07R_compra_registrado_delivery_pago_efectivo_monto_exacto_cupon_free_delivery_app` | CHIVITOS · cupón `ENVIOGRATIS` · 💵 efectivo exacto · ⚠️ [falla por un defecto de la app](#3--07r-falla-siempre) |
| 8 | `08R_compra_registrado_delivery_pago_tarjeta_cupon_descuento_porcentual_app` | PESTO · cupón `DOMICILIO15` · factura · 💳 tarjeta + 3DS |
| 9 | `09R_compra_registrado_delivery_pago_tarjeta_cupon_descuento_monto_fijo_app` | CHIVITOS · cupón `DOMICILIO5` · factura · 💳 tarjeta + 3DS |
| 10 | `10R_compra_registrado_delivery_pago_efectivo_con_cambio_cupon_descuento_producto_app` | PESTO · cupón `PRODUCTO20` · 💵 efectivo con cambio |
| 11 | `11R_compra_registrado_delivery_pago_tarjeta_cupon_producto_gratis_app` | CHIVITOS · cupón `REGALO` · factura · 💳 tarjeta + 3DS |
| | **🏪 Registrado: Compra para recoger en el local** | |
| 12 | `12R_compra_registrado_pickup_pago_efectivo_me_app` | Factura · 💵 efectivo con el valor exacto |
| 13 | `13R_compra_registrado_pickup_pago_tarjeta_app` | Factura · 💳 tarjeta + 3DS |
| | **🕶️ Anónimo: Compra a domicilio** | |
| 14 | `14A_compra_anonimo_delivery_pago_efectivo_me_app` | 💵 efectivo con el valor exacto |
| 15 | `15A_compra_anonimo_delivery_pago_tarjeta_app` | 💳 tarjeta + 3DS |
| | **🕶️ Anónimo: Compra para recoger en el local** | |
| 16 | `17A_compra_anonimo_pickup_pago_efectivo_cc_app` | 💵 efectivo con cambio |
| 17 | `18A_compra_anonimo_pickup_pago_tarjeta_app` | 💳 tarjeta + 3DS |
| | **🔀 Anónimo: Cambio de modo con productos en el carrito** | |
| 18 | `16A_compra_anonimo_pickup_a_delivery_pago_tarjeta_app` | Empieza en pickup, cambia a domicilio («Crear nuevo carrito») · 💳 tarjeta |
| 19 | `19A_compra_anonimo_delivery_a_pickup_pago_tarjeta_app` | Empieza a domicilio, cambia a pickup («Crear nuevo carrito») · 💳 tarjeta |

## 🚀 Ejecutar la suite completa

Corre los 19 flujos uno tras otro en el dispositivo conectado:

```powershell
python correr_app.py
```

Opciones:

```powershell
python correr_app.py 05R 12R 14A                    # solo esos flujos
python correr_app.py --dispositivo emulator-5554    # elegir dispositivo si hay varios conectados
python correr_app.py --sin-video                    # sin grabar la pantalla
python correr_app.py --informe                      # rehacer reporte.html sin correr nada
python correr_app.py --listar                       # muestra los flujos
```

En un teléfono tarda alrededor de 1 h 40 min; en un emulador puede tardar el doble. Al terminar muestra cuántos
aprobaron y deja `reporte.html` y `evidencias/resumen_<fecha>.json` (estado, tiempo y código de pedido de cada flujo).

> ⚠️ Cada compra crea un **pedido en staging**. Usa una sola corrida a la vez por dispositivo y no lo toques mientras.

## 🎯 Ejecutar un flujo

```powershell
python correr_app.py 14A
```

No se lanzan con `maestro test` directamente: `correr_app.py` es quien les entrega los datos del `.env` y el código OTP.

## 🛒 Producto, cupones y efectivo

Todo se cambia en el `.env`.

**Producto.** Casi todos los flujos compran CHIVITOS con COMPLETO, Ají pizza y 1/2 Ensalada; 06R usa la opción
MOZZARELLA, y 08R y 10R compran PESTO TRES QUESOS. `HW_PRODUCTO*` es el nombre que se busca y `HW_OPCIONES_PRODUCTO*` el
inicio de cada opción, separadas por `|` (3 o 4). El producto debe existir en el menú con esas opciones.

**Cupones.** Una variable por tipo:

| Variable | Tipo de cupón | Flujo |
|---|---|---|
| `HW_CUPON_ENVIO_GRATIS` | Envío gratis | 07R |
| `HW_CUPON_PORCENTAJE` | Descuento en porcentaje | 08R |
| `HW_CUPON_MONTO_FIJO` | Descuento de monto fijo | 09R |
| `HW_CUPON_DESCUENTO_PRODUCTO` | Descuento en un producto | 10R |
| `HW_CUPON_PRODUCTO_GRATIS` | Producto gratis | 11R |

En todos se comprueba que el cupón quede aplicado y que el descuento no sea $0,00.

**Efectivo con cambio** (05R, 10R, 17A). Se paga con `HW_MONTO_EFECTIVO` (17A: `HW_MONTO_EFECTIVO_17A`). El pago siempre
supera el total: si el monto no alcanza, se sube al siguiente múltiplo de 5. También se comprueba que el cambio que
muestra la app sea correcto.

## 🔁 Reintentos

No hay reintentos automáticos: repetir un flujo que ya pulsó «Pagar ahora» crearía un pedido duplicado. Si uno falla,
revisa su reporte y vuelve a lanzarlo por su código.

## 📸 Evidencias y reportes

Cada ejecución crea la carpeta `evidencias/<flujo>_<fecha>/` con:

- `reporte.html` autocontenido: pasos con su duración, capturas y video
- `video.mp4`: la grabación de la pantalla
- `maestro.log` y `debug/`: logs de Maestro y del dispositivo, y las capturas originales

Cada corrida deja además UN solo informe en la raíz del proyecto: `reporte.html`, en HTML estático y con el mismo estilo
que el de la web. Trae la metadata de la ejecución (Proyecto, Ambiente, Plataforma, Dispositivo), la tabla de pruebas con
el código de pedido y, por cada flujo, el análisis, los pasos, las capturas y el video. En los aprobados solo se
incrustan las 2 últimas capturas; en los fallidos, todas. Lo arma `informe.py`.

Si corriste los flujos por separado, `--informe` junta el último resultado de cada uno:

```powershell
python correr_app.py --informe
```

> ⚠️ Los logs de `evidencias/` contienen los datos de prueba del `.env`, y los videos muestran la pantalla completa. Para
> compartir resultados usa `reporte.html`, después de revisarlo.

## 📁 Estructura del proyecto

```
├── correr_app.py               Ejecutor: datos, OTP, grabación, evidencias y resumen
├── informe.py                  Reporte HTML por flujo y de la corrida
├── flujos/                     01R a 19A: un .yaml por flujo (solo encadena bloques)
├── bloques/                    Pasos compartidos
│   ├── abrir_app · iniciar_sesion · pedir_otp · cerrar_sesion · validar_perfil
│   ├── registrar_cuenta · formulario_registro          Cuenta nueva (01R)
│   ├── gestion_facturacion · eliminar_factura          Facturación (03R)
│   ├── gestion_direcciones · eliminar_direccion        Direcciones (04R)
│   ├── elegir_direccion · direccion_en_mapa · elegir_tienda
│   ├── cambiar_a_domicilio · cambiar_a_pickup · volver_a_modo
│   ├── agregar_producto · opcion · cupon · vaciar_carrito · ir_a_checkout
│   ├── datos_registrado · datos_anonimo · facturacion · aceptar_terminos
│   ├── ver_metodos_de_pago · efectivo_exacto · efectivo_cambio · pagar_efectivo
│   ├── pagar_tarjeta · datos_tarjeta · desafio_3ds
│   ├── validar_pedido · validar_retiro
│   └── escribir · llenar · cerrar_teclado · abrir_acciones
├── scripts/                    JavaScript que usan los flujos
│   ├── otp.js                  Pide el código OTP al ejecutor
│   ├── monto.js                Calcula el pago en efectivo y el cambio esperado
│   ├── pedido.js               Informa el código del pedido creado
│   └── teclado.js              Cierra el teclado solo si está abierto
├── requirements.txt
└── .env.example                Plantilla de variables de entorno
```

## 👥 Nuevo integrante

Después de seguir [📥 Clonar el proyecto](#-clonar-el-proyecto), ten en cuenta lo que **no** viene en el repositorio:

| No viene | Por qué | Qué hacer |
|---|---|---|
| `.env` | Tiene credenciales | Créalo copiando `.env.example` y complétalo según [🔐 Variables de entorno](#-variables-de-entorno) |
| Contraseña de aplicación de Gmail | Es personal de quien la generó | Usa la del buzón de pruebas |
| Maestro | Es un programa aparte | Instálalo según [📦 Requisitos previos](#-requisitos-previos) |
| APK de staging | No se versiona | Pídelo al equipo e instálalo en el dispositivo |
| Proyecto web | Es otro repositorio | Clónalo al lado |
| `evidencias/`, `reporte.html` | Se generan al ejecutar | Nada |

Antes de la primera ejecución, verifica:

- **Que nadie más esté usando la misma cuenta de pruebas al mismo tiempo**, tampoco con la suite web. Los logins reciben
  el OTP en el mismo buzón y los flujos registrados vacían el carrito.
- **Que la cuenta tenga datos de facturación** con el nombre de `HW_FACTURA_NOMBRE_LEGAL` y la cédula `HW_DOC_NUMERO`.
- **Que el `.env` tenga la tarjeta de sandbox** (`HW_TARJETA_*`) si vas a correr los flujos con tarjeta.

Primera prueba recomendada: un flujo corto que no compra nada, para ver que todo está bien configurado.

```powershell
python correr_app.py 02R
```

## 📏 Reglas del proyecto

- Los elementos se buscan por su texto visible o su etiqueta de accesibilidad. Coordenadas solo para desplazarse o si no
  hay alternativa.
- Después de cada acción se verifica que la pantalla cambió. En las casillas se comprueba que quedaron marcadas, no solo
  que se tocaron.
- Si un paso falla, el flujo se detiene y no se repite solo.
- Tarjeta: siempre «Nueva tarjeta» con la de pruebas del `.env`; nunca se elige una guardada ni se guarda la usada.
- 03R y 04R eliminan solo los registros que ellos mismos crean.
- Nunca se finalizan pagos reales: solo sandbox.
- No se usa `hideKeyboard` de Maestro: en Android 15 puede cerrar la pantalla. Usa `bloques/cerrar_teclado.yaml`.

## ❓ FAQ

### 1.- «Dispositivo no resuelto»

No hay ningún dispositivo conectado, o hay más de uno. Revisa `adb devices` y, si hay varios, elige uno:

```powershell
python correr_app.py 14A --dispositivo emulator-5554
```

### 2.- PowerShell no deja activar el entorno virtual

Si `Activate.ps1` da error de "ejecución de scripts deshabilitada", habilítalo solo para tu usuario:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3.- 07R falla siempre

Es un defecto de la app, no del flujo. El cupón `ENVIOGRATIS` se acepta y descuenta el envío, pero «Ir a pagar» responde
«El monto de la recompensa no coincide. Quítala y vuelve a aplicarla.», y volver a aplicarlo no lo arregla. El flujo
seguirá fallando hasta que se corrija.

### 4.- El OTP no llega

`HW_GMAIL_APP_PASSWORD` debe ser una **contraseña de aplicación** de Google, no la contraseña normal. Comprueba también
que nadie esté iniciando sesión a la vez con la misma cuenta.

### 5.- No se puede instalar el driver de Maestro (Xiaomi)

Si aparece `INSTALL_FAILED_USER_RESTRICTED`, activa «Instalar vía USB» en las opciones de desarrollador y acepta el aviso
del teléfono. Solo hace falta la primera vez.

### 6.- 01R crea una cuenta en cada ejecución

Es intencional: usa un alias único de Gmail para no tener que borrar cuentas. Si no quieres crearla, lanza los demás
flujos por su código.

### 7.- ¿Cómo hago un commit correctamente?

Antes de confirmar, revisa que no se cuelen credenciales ni artefactos:

```powershell
git add .
git status   # NO deben aparecer .env, evidencias/ ni reporte.html
git commit -m "fix(05r): descripción corta del cambio"
git push
```
