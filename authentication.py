import hashlib
import hmac
import os
import re

from config import ADMIN_EMAIL, ADMIN_PASSWORD
from database import query, transaction

USER_SQL = ("INSERT INTO users (full_name, email, phone, password_hash, role) "
            "VALUES (%s, %s, %s, %s, %s)")


def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000)
    return salt.hex() + ":" + digest.hex()


def check_password(password, stored):
    salt = bytes.fromhex(stored.split(":")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


def validate_person(name, phone):
    if not name:
        raise ValueError("Name is required.")
    if not re.fullmatch(r"[0-9]{10}", phone):
        raise ValueError("Phone number must be exactly 10 digits.")


def register(data, role):
    validate_person(data["name"], data["phone"])
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):
        raise ValueError("Enter a valid email address.")
    if len(data["password"]) < 8:
        raise ValueError("Password must have at least 8 characters.")
    if data["password"] != data["confirm"]:
        raise ValueError("Passwords do not match.")
    if role == "driver" and not all([data["license"], data["registration"],
                                     data["model"], data["type"]]):
        raise ValueError("Fill in all license and vehicle details.")

    def save(cursor):
        cursor.execute(USER_SQL, (data["name"], data["email"].lower(), data["phone"],
                                  hash_password(data["password"]), role))
        user_id = cursor.lastrowid
        if role == "driver":
            cursor.execute("INSERT INTO drivers VALUES (%s, %s)",
                           (user_id, data["license"].upper()))
            cursor.execute(
                "INSERT INTO vehicles (driver_id, registration_number, model, vehicle_type) "
                "VALUES (%s, %s, %s, %s)",
                (user_id, data["registration"].upper(), data["model"], data["type"]))

    transaction(save)


def login(email, password, admin):
    rows = query("SELECT * FROM users WHERE email = %s", (email.strip().lower(),))
    if not rows:
        raise ValueError("No account exists with this email.")
    user = rows[0]
    if not check_password(password, user["password_hash"]):
        raise ValueError("Incorrect password.")
    if not user["is_active"]:
        raise ValueError("This account has been deactivated.")
    if (user["role"] == "admin") != admin:
        raise ValueError("Please use the correct login page (user or admin).")
    return user


def create_admin():
    if not query("SELECT user_id FROM users WHERE role = 'admin'"):
        query(USER_SQL, ("Administrator", ADMIN_EMAIL, "0000000000",
                         hash_password(ADMIN_PASSWORD), "admin"))
