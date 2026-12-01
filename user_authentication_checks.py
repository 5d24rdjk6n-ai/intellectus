from werkzeug.security import check_password_hash


def authenticate_user(password, password_hash):
    """Verify a plaintext password against its stored hash."""
    if not password or not password_hash:
        return False
    return check_password_hash(password_hash, password)