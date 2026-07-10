import json
import re
from http.server import HTTPServer, BaseHTTPRequestHandler
import sys

# Clientes en memoria (simulando base de datos central de la televisora)
CLIENTES_DB = {}

# Cargar algunos datos semilla
CLIENTES_DB["seed-1"] = {
    "id": "seed-1",
    "nombre": "Mariana Gómez",
    "empresa": "Alimentos del Valle",
    "email": "mariana@valle.com",
    "telefono": "+502 5555-0199",
    "servicio": "Publicidad Primetime",
    "presupuesto": 15000.00,
    "notas": "Campaña de verano. Spot de 30 segundos en noticiero estelar.",
    "estado": "Aprobado",
    "fecha_registro": "2026-07-09 10:15:30"
}
CLIENTES_DB["seed-2"] = {
    "id": "seed-2",
    "nombre": "Carlos Mendoza",
    "empresa": "Tech Solutions",
    "email": "c.mendoza@tech.com",
    "telefono": "+502 4444-0122",
    "servicio": "Patrocinio de Noticiero",
    "presupuesto": 32000.00,
    "notas": "Patrocinio exclusivo del segmento del clima por 3 meses.",
    "estado": "Bajo Revisión",
    "fecha_registro": "2026-07-09 14:45:00"
}

class MockApiRequestHandler(BaseHTTPRequestHandler):
    def _send_response(self, status_code, data=None):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        if data is not None:
            self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_GET(self):
        # GET /clientes
        if self.path == "/clientes":
            clientes = list(CLIENTES_DB.values())
            self._send_response(200, clientes)
            return

        # GET /clientes/<id>
        match = re.match(r"^/clientes/([\w-]+)$", self.path)
        if match:
            cliente_id = match.group(1)
            if cliente_id in CLIENTES_DB:
                self._send_response(200, CLIENTES_DB[cliente_id])
            else:
                self._send_response(404, {"error": f"Cliente con ID {cliente_id} no encontrado."})
            return

        self._send_response(404, {"error": "Ruta no encontrada."})

    def do_POST(self):
        # POST /clientes
        if self.path == "/clientes":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            try:
                cliente_data = json.loads(post_data.decode("utf-8"))
                cliente_id = cliente_data.get("id")
                if not cliente_id:
                    self._send_response(400, {"error": "Falta el ID del cliente."})
                    return
                
                # Guardar o actualizar en la BD en memoria
                CLIENTES_DB[cliente_id] = cliente_data
                self._send_response(201, cliente_data)
            except Exception as e:
                self._send_response(400, {"error": f"JSON inválido: {str(e)}"})
            return

        self._send_response(404, {"error": "Ruta no encontrada."})

    def do_DELETE(self):
        # DELETE /clientes/<id>
        match = re.match(r"^/clientes/([\w-]+)$", self.path)
        if match:
            cliente_id = match.group(1)
            if cliente_id in CLIENTES_DB:
                del CLIENTES_DB[cliente_id]
                self._send_response(200, {"success": True, "message": f"Cliente {cliente_id} eliminado."})
            else:
                self._send_response(404, {"error": f"Cliente con ID {cliente_id} no encontrado."})
            return

        self._send_response(404, {"error": "Ruta no encontrada."})

def run(port=8000):
    server_address = ("", port)
    httpd = HTTPServer(server_address, MockApiRequestHandler)
    print(f"Servidor API Central Mock iniciado en http://localhost:{port}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando el servidor API...")
        sys.exit(0)

if __name__ == "__main__":
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
    run(port)
