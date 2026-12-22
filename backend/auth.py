from flask import Blueprint, app, request, jsonify
from db import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash

import os
import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from functools import wraps


load_dotenv()

JWT_SECRET = os.getenv("JWT_SECRET")

auth_bp = Blueprint("auth", __name__)


# ---------------- REGISTER API ----------------

@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({
            "message": "Name, email and password are required"
        }), 400

    name = name.strip()
    email = email.strip().lower()

    if not name or not email:
        return jsonify({
            "message": "Name and email cannot be empty"
        }), 400

    if len(password) < 8:
        return jsonify({
            "message": "Password must be at least 8 characters"
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT user_id FROM Users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({
                "message": "Email already registered"
            }), 409

        password_hash = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO Users (name, email, password_hash)
            VALUES (%s, %s, %s)
            """,
            (name, email, password_hash)
        )

        connection.commit()

        return jsonify({
            "message": "User registered successfully"
        }), 201

    except Exception:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Registration failed"
        }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ---------------- LOGIN API ----------------

@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({
            "message": "Email and password are required"
        }), 400

    email = email.strip().lower()

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT user_id, name, email, password_hash
            FROM Users
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        if not user:
            return jsonify({
                "message": "Invalid email or password"
            }), 401

        if not check_password_hash(user[3], password):
            return jsonify({
                "message": "Invalid email or password"
            }), 401

        if not JWT_SECRET:
            raise RuntimeError("JWT_SECRET is missing")

        token = jwt.encode(
            {
                "user_id": user[0],
                "exp": datetime.now(timezone.utc) + timedelta(hours=1)
            },
            JWT_SECRET,
            algorithm="HS256"
        )

        return jsonify({
            "message": "Login successful",
            "token": token,
            "user": {
                "user_id": user[0],
                "name": user[1],
                "email": user[2]
            }
        }), 200

    except Exception as e:
       print("LOGIN ERROR:", repr(e))
       return jsonify({
        "message": "Login failed"
    }), 500

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


def token_required(f):

    @wraps(f)
    def decorated(*args, **kwargs):

        token = None

        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]

            parts = auth_header.split()

            if len(parts) == 2 and parts[0] == "Bearer":
                token = parts[1]

        if not token:
            return jsonify({
                "message": "Token is missing"
            }), 401

        try:
            data = jwt.decode(
                token,
                JWT_SECRET,
                algorithms=["HS256"]
            )

            request.user_id = data["user_id"]

        except jwt.ExpiredSignatureError:
            return jsonify({
                "message": "Token has expired"
            }), 401

        except jwt.InvalidTokenError:
            return jsonify({
                "message": "Invalid token"
            }), 401

        return f(*args, **kwargs)

    return decorated

