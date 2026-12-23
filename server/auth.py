import hashlib
import bcrypt
from server.db import get_connection


def hash_password(password: str) -> str:
    digest = hashlib.sha256(password.encode("utf-8")).digest()
    return bcrypt.hashpw(digest, bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, stored_hash: str) -> bool:
    digest = hashlib.sha256(password.encode("utf-8")).digest()
    return bcrypt.checkpw(digest, stored_hash.encode("utf-8"))


def auth_or_create_user(username: str, password: str) -> tuple[int, bool]:
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, password_hash FROM users WHERE username = %s", (username,))
        row = cur.fetchone()

        if row:
            if not verify_password(password, row["password_hash"]):
                raise ValueError("INVALID_PASSWORD")
            return row["id"], False

        pw_hash = hash_password(password)
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (username, pw_hash),
        )
        conn.commit()
        return cur.lastrowid, True
    finally:
        conn.close()