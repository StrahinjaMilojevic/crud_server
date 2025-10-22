from http.server import BaseHTTPRequestHandler, HTTPServer
import json

DATA_FILE = "data.json"

# Funkcije za čitanje i pisanje fajla
def read_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def write_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

class SimpleRequestHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    # ----- GET -----
    def do_GET(self):
        if self.path.rstrip("/") == "/users":
            data = read_data()
            self.send_json(data)
        else:
            self.send_json({"error": "Not found"}, status=404)

    # ----- POST -----
    def do_POST(self):
        if self.path.rstrip("/") == "/users":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            try:
                new_user = json.loads(post_data)
                data = read_data()
                new_id = max([u["id"] for u in data], default=0) + 1
                new_user["id"] = new_id
                data.append(new_user)
                write_data(data)
                self.send_json(new_user, status=201)
            except json.JSONDecodeError:
                self.send_json({"error": "Invalid JSON"}, status=400)
        else:
            self.send_json({"error": "Not found"}, status=404)

    # ----- PUT -----
    def do_PUT(self):
        if self.path.startswith("/users/"):
            user_id = self.path.split("/")[-1]
            try:
                user_id = int(user_id)
            except ValueError:
                self.send_json({"error": "Invalid ID"}, status=400)
                return

            content_length = int(self.headers.get("Content-Length", 0))
            put_data = self.rfile.read(content_length)
            try:
                update_user = json.loads(put_data)
                data = read_data()
                for user in data:
                    if user["id"] == user_id:
                        user.update(update_user)
                        write_data(data)
                        self.send_json(user)
                        return
                self.send_json({"error": "User not found"}, status=404)
            except json.JSONDecodeError:
                self.send_json({"error": "Invalid JSON"}, status=400)
        else:
            self.send_json({"error": "Not found"}, status=404)

    # ----- DELETE -----
    def do_DELETE(self):
        if self.path.startswith("/users/"):
            user_id = self.path.split("/")[-1]
            try:
                user_id = int(user_id)
            except ValueError:
                self.send_json({"error": "Invalid ID"}, status=400)
                return

            data = read_data()
            new_data = [u for u in data if u["id"] != user_id]
            if len(new_data) == len(data):
                self.send_json({"error": "User not found"}, status=404)
                return
            write_data(new_data)
            self.send_json({"message": f"User {user_id} deleted"})
        else:
            self.send_json({"error": "Not found"}, status=404)


def run(server_class=HTTPServer, handler_class=SimpleRequestHandler, port=8000):
    server_address = ("127.0.0.1", port)
    httpd = server_class(server_address, handler_class)
    print(f"✅ Server pokrenut na http://127.0.0.1:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
