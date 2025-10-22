from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import json

DATA_FILE = "data.json"

app = FastAPI(title="CRUD API", version="1.0")

# ----- Pydantic model -----
class User(BaseModel):
    name: str
    email: str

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
@app.get("/users", response_model=List[dict])
def get_users():
    return read_data()

# ----- POST /users -----
@app.post("/users", response_model=dict, status_code=201)
def create_user(user: User):
    data = read_data()
    new_id = max([u["id"] for u in data], default=0) + 1
    new_user = user.dict()
    new_user["id"] = new_id
    data.append(new_user)
    write_data(data)
    return new_user

# ----- PUT /users/{user_id} -----
@app.put("/users/{user_id}", response_model=dict)
def update_user(user_id: int, user: User):
    data = read_data()
    for u in data:
        if u["id"] == user_id:
            u.update(user.dict())
            write_data(data)
            return u
    raise HTTPException(status_code=404, detail="User not found")

# ----- DELETE /users/{user_id} -----
@app.delete("/users/{user_id}", response_model=dict)
def delete_user(user_id: int):
    data = read_data()
    new_data = [u for u in data if u["id"] != user_id]
    if len(new_data) == len(data):
        raise HTTPException(status_code=404, detail="User not found")
    write_data(new_data)
    return {"message": f"User {user_id} deleted"}
