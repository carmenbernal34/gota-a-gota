import html
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs


PRECIOS_CATALOGO = {
    "45000": 45000,
    "15000": 15000,
    "30000": 30000,
}


def formatear_moneda(valor):
    entero = round(valor)
    return f"$ {entero:,}".replace(",", ".")


def calcular_ganancia(precio_venta, costo_producto):
    if precio_venta < 0 or costo_producto < 0:
        raise ValueError("Los valores no pueden ser negativos.")

    return precio_venta - costo_producto


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.enviar_respuesta(
            "<h1>Calculadora Gota a Gota</h1>"
            "<p>Selecciona un producto y envía el formulario para calcular la ganancia.</p>"
        )

    def do_POST(self):
        try:
            longitud = int(self.headers.get("Content-Length", 0))
            datos = self.rfile.read(longitud).decode("utf-8")
            formulario = parse_qs(datos)

            producto = formulario.get("producto", [""])[0]
            texto_precio = formulario.get("precio", [""])[0]
            texto_costo = formulario.get("costo", [""])[0]

            if producto not in PRECIOS_CATALOGO:
                raise ValueError("Selecciona un producto válido.")

            if not texto_precio or not texto_costo:
                raise ValueError("Ingresa el precio de venta y el costo.")

            precio = float(texto_precio)
            costo = float(texto_costo)

            ganancia = calcular_ganancia(precio, costo)

            nombre_producto = {
                "45000": "Kit básico",
                "15000": "Filtro",
                "30000": "Instalación"
            }[producto]

            contenido = f"""
            <h1>Resultado de tu cálculo</h1>

            <p><strong>Producto:</strong> {html.escape(nombre_producto)}</p>

            <p><strong>Precio de venta:</strong>
            {formatear_moneda(precio)}</p>

            <p><strong>Costo del producto:</strong>
            {formatear_moneda(costo)}</p>

            <h2>Ganancia: {formatear_moneda(ganancia)}</h2>

            <a href="/">Volver a Gota a Gota</a>
            """

            self.enviar_respuesta(contenido)

        except (ValueError, TypeError):
            self.enviar_respuesta(
                "<h1>No se pudo realizar el cálculo</h1>"
                "<p>Verifica los datos ingresados.</p>"
                '<a href="/">Volver</a>',
                estado=400
            )

    def enviar_respuesta(self, contenido, estado=200):
        pagina = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>Resultado | Gota a Gota</title>
        </head>
        <body>
            {contenido}
        </body>
        </html>
        """

        respuesta = pagina.encode("utf-8")

        self.send_response(estado)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(respuesta)))
        self.end_headers()
        self.wfile.write(respuesta)