import hashlib
import hmac
import secrets
import sqlite3
import re

from database import get_connection


# ==========================================
# 1. PASSWORD SECURITY
# ==========================================

ITERATIONS = 600_000


def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return (
        f"{ITERATIONS}$"
        f"{salt.hex()}$"
        f"{password_hash.hex()}"
    )


def verify_password(password, stored_password):

    try:

        iterations, salt, stored_hash = (
            stored_password.split("$")
        )

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            int(iterations)
        )

        return hmac.compare_digest(
            calculated_hash.hex(),
            stored_hash
        )

    except (ValueError, TypeError):

        return False


# ==========================================
# 2. EMAIL VALIDATION
# ==========================================

def normalize_email(email):

    return email.strip().lower()


def is_valid_email(email):

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return bool(re.fullmatch(pattern, email))


# ==========================================
# 3. USER REGISTRATION
# ==========================================

def register_user(email, password):

    email = normalize_email(email)

    if not is_valid_email(email):

        return False, "Please enter a valid email address."

    if len(password) < 8:

        return False, (
            "Password must contain at least 8 characters."
        )

    if len(password) > 128:

        return False, "Password is too long."

    password_hash = hash_password(password)

    connection = get_connection()

    try:

        connection.execute(
            """
            INSERT INTO accounts (
                email,
                password_hash
            )
            VALUES (?, ?)
            """,
            (email, password_hash)
        )

        connection.commit()

        return True, "Account created successfully."

    except sqlite3.IntegrityError:

        connection.rollback()

        return False, (
            "An account with this email already exists."
        )

    finally:

        connection.close()


# ==========================================
# 4. USER LOGIN
# ==========================================

def login_user(email, password):

    email = normalize_email(email)

    if not email or not password or len(password) > 128:

        return None

    connection = get_connection()

    try:

        account = connection.execute(
            """
            SELECT
                account_id,
                email,
                password_hash
            FROM accounts
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        if account is None:

            return None

        if not verify_password(
            password,
            account["password_hash"]
        ):

            return None

        return {
            "account_id": account["account_id"],
            "email": account["email"]
        }

    finally:

        connection.close()