// Informa a correr_app.py el código del pedido creado (queda en el resumen de la corrida).
http.get(MAESTRO_HW_URL_OTP + '?pedido=' + encodeURIComponent(maestro.copiedText.replace(/^.*: */, '')))
