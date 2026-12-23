// Efectivo con cambio: el pago debe superar el total («Pagar ahora $17,10»). Usa MONTO si alcanza; si no, el
// siguiente múltiplo de 5 por encima del total. Deja también el cambio esperado, con el formato de la app.
var encontrado = /\$\s*([\d.,]+)/.exec(maestro.copiedText || '')
if (!encontrado) throw new Error('No se pudo leer el total en: ' + maestro.copiedText)
var total = Math.round(parseFloat(encontrado[1].replace(/\./g, '').replace(',', '.')) * 100)
var monto = Math.round(parseFloat(String(MONTO).replace(',', '.')) * 100)
if (!(monto > total)) monto = (Math.floor(total / 500) + 1) * 500
var cambio = monto - total
output.monto = monto % 100 ? (monto / 100).toFixed(2) : String(monto / 100)
output.cambio = Math.floor(cambio / 100) + ',' + ('0' + (cambio % 100)).slice(-2)
