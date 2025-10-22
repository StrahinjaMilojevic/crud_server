from flask import Flask, request, jsonify
import json

DATA_FILE = "data.json"

app = Flask(__name__)

# ---- Funkcije za čitanje i pisanje fajla ----
def read_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def write_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ----- GET /users -----
@app.route("/users", methods=["GET"])
def get_users():
    data = read_data()
    return jsonify(data)

# ----- POST /users -----
@app.route("/users", methods=["POST"])
def create_user():
    try:
        new_user = request.get_json()
        data = read_data()
        new_id = max([u["id"] for u in data], default=0) + 1
        new_user["id"] = new_id
        data.append(new_user)
        write_data(data)
        return jsonify(new_user), 201
    except:
        return jsonify({"error": "Invalid JSON"}), 400

# ----- PUT /users/<id> -----
@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    try:
        update_data = request.get_json()
        data = read_data()
        for user in data:
            if user["id"] == user_id:
                user.update(update_data)
                write_data(data)
                return jsonify(user)
        return jsonify({"error": "User not found"}), 404
    except:
        return jsonify({"error": "Invalid JSON"}), 400

# ----- DELETE /users/<id> -----
@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    data = read_data()
    new_data = [u for u in data if u["id"] != user_id]
    if len(new_data) == len(data):
        return jsonify({"error": "User not found"}), 404
    write_data(new_data)
    return jsonify({"message": f"User {user_id} deleted"})

# ----- Pokretanje servera -----
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
