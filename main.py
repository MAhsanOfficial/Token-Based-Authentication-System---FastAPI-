
from fastapi import FastAPI, HTTPException, Header, Form
from pydantic import BaseModel
from typing import Optional
import json, os, uuid

app = FastAPI(title="FastAPI CRUD + Login + Token System (Employees Version)")



USERS_FILE = "users.json"
EMPLOYEES_FILE = "employees.json"


def load_json(filename):
    if os.path.exists(filename):
        with open(filename, "r") as f:
            return json.load(f)
    return {}

def save_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)



@app.post("/register")
def register(username: str = Form(...), password: str = Form(...)):
    users = load_json(USERS_FILE)
    if username in users:
        raise HTTPException(status_code=400, detail="Username already exists")
    users[username] = {"password": password, "token": ""}
    save_json(USERS_FILE, users)
    return {"message": "User registered successfully"}



@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    users = load_json(USERS_FILE)
    if username not in users or users[username]["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    
    token = str(uuid.uuid4())
    users[username]["token"] = token
    save_json(USERS_FILE, users)
    return {"message": "Login successful", "token": token}

def verify_token(token: Optional[str]):
    users = load_json(USERS_FILE)
    for user, info in users.items():
        if info["token"] == token:
            return True
    raise HTTPException(status_code=401, detail="Invalid or missing token")






class Employee(BaseModel):
    name: str
    role: str
    age: int

@app.get("/employees")
def get_employees(token: Optional[str] = Header(None)):
    verify_token(token)
    data = load_json(EMPLOYEES_FILE)
    return data


@app.post("/employees")
def add_employee(employee: Employee, token: Optional[str] = Header(None)):
    verify_token(token)
    data = load_json(EMPLOYEES_FILE)
    new_id = str(max(map(int, data.keys())) + 1 if data else 1)
    data[new_id] = employee.dict()
    save_json(EMPLOYEES_FILE, data)
    return {"message": "Employee added successfully", "id": new_id}



@app.put("/employees/{employee_id}")
def update_employee(employee_id: str, employee: Employee, token: Optional[str] = Header(None)):
    verify_token(token)
    data = load_json(EMPLOYEES_FILE)
    if employee_id not in data:
        raise HTTPException(status_code=404, detail="Employee not found")
    data[employee_id] = employee.dict()
    save_json(EMPLOYEES_FILE, data)
    return {"message": "Employee updated", "employee": data[employee_id]}


@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: str, token: Optional[str] = Header(None)):
    verify_token(token)
    data = load_json(EMPLOYEES_FILE)
    if employee_id not in data:
        raise HTTPException(status_code=404, detail="Employee not found")
    del data[employee_id]
    save_json(EMPLOYEES_FILE, data)
    return {"message": "Employee deleted successfully"}




