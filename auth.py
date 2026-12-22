
import hashlib
import secrets
import sqlite3

from database import get_connection


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()


def create_account(username, password, role="user"):
    username = (username or "").strip()

    if not username or not password:
        return False, "Username and password are required."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    if role != "user":
        return False, "Invalid account role."

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (?, ?, ?, 'user')
        """, (username, password_hash, salt))

        conn.commit()
        return True, "Account created successfully."

    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Username already exists."

    except sqlite3.Error as error:
        conn.rollback()
        return False, str(error)

    finally:
        conn.close()


def authenticate(username, password):
    username = (username or "").strip()

    if not username or not password:
        return None

    conn = get_connection()

    try:
        user = conn.execute("""
            SELECT id, username, password_hash, salt, role
            FROM users
            WHERE username = ?
        """, (username,)).fetchone()

        if user is None:
            return None

        entered_hash = hash_password(password, user["salt"])

        if secrets.compare_digest(
            entered_hash,
            user["password_hash"]
        ):
            return {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"]
            }

        return None

    finally:
        conn.close()


def admin_exists():
    conn = get_connection()

    try:
        result = conn.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE role = 'admin'
        """).fetchone()

        return result[0] > 0

    finally:
        conn.close()


def create_first_admin(username, password):
    username = (username or "").strip()

    if not username or not password:
        return False, "Username and password are required."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        count = conn.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE role = 'admin'
        """).fetchone()[0]

        if count > 0:
            conn.rollback()
            return False, "Admin account already exists."

        conn.execute("""
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (?, ?, ?, 'admin')
        """, (username, password_hash, salt))

        conn.commit()
        return True, "Admin account created successfully."

    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Username already exists."

    except sqlite3.Error as error:
        conn.rollback()
        return False, str(error)

    finally:
        conn.close()
