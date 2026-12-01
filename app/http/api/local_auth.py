import os
import secrets
import hashlib
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, g
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from werkzeug.security import generate_password_hash, check_password_hash

db = MongoClient(os.environ["MONGO_URL"]).kudos

def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()

def new_token(email):
    token = secrets.token_urlsafe(32)
    db.sessions.insert_one({
        "_id": token_hash(token),
        "email": email,
        "expires": datetime.utcnow() + timedelta(hours=8)
    })
    return jsonify(token=token)

def register():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    if "@" not in email or len(password) < 8:
        return jsonify(error="Correo valido y clave de 8 caracteres requeridos"), 400
    try:
        db.users.insert_one({
            "_id": email,
            "password": generate_password_hash(
                password, method="pbkdf2:sha256:260000")
        })
    except DuplicateKeyError:
        return jsonify(error="Usuario existente"), 409
    return new_token(email)

def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    user = db.users.find_one({"_id": email})
    if not user or not check_password_hash(
            user["password"], str(data.get("password", ""))):
        return jsonify(error="Credenciales incorrectas"), 401
    return new_token(email)

def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify(error="Inicia sesion"), 401
        session = db.sessions.find_one({
            "_id": token_hash(header[7:]),
            "expires": {"$gt": datetime.utcnow()}
        })
        if not session:
            return jsonify(error="Sesion invalida"), 401
        g.oidc_token_info = {"sub": session["email"]}
        return fn(*args, **kwargs)
    return wrapper

@require_auth
def logout():
    db.sessions.delete_one({
        "_id": token_hash(request.headers["Authorization"][7:])
    })
    return jsonify(ok=True)
