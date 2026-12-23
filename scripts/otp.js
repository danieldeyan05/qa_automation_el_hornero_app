// Pide a correr_app.py el código que llegó por correo después de output.desde.
var r = http.get(MAESTRO_HW_URL_OTP + '?correo=' + encodeURIComponent(CORREO_OTP) + '&desde=' + output.desde)
if (!r.ok) throw new Error('OTP: ' + r.body)
output.otp = r.body
