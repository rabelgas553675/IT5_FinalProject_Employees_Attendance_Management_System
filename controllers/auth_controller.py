"""
Controllers - Auth
Authentication and user management business logic
"""

from werkzeug.security import generate_password_hash, check_password_hash
from models.database import get_connection


class AuthController:
    """Handles login, registration, and user approval."""

    current_user = None  # Global session holder

    @staticmethod
    def login(email: str, password: str):
        """
        Authenticate user.
        Returns (success, user_dict, message)
        """
        email = email.strip().lower()
        if not email or not password:
            return False, None, "Email and password are required."

        conn = get_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if not user:
            return False, None, "Invalid email or password."
        if not check_password_hash(user['password_hash'], password):
            return False, None, "Invalid email or password."
        if user['status'] == 'pending':
            return False, None, "Your account is pending admin approval."
        if user['status'] == 'rejected':
            return False, None, "Your account has been rejected. Contact admin."

        user_dict = dict(user)
        AuthController.current_user = user_dict
        return True, user_dict, f"Welcome back, {user['name']}!"

    @staticmethod
    def logout():
        """Clear session."""
        AuthController.current_user = None

    @staticmethod
    def register(name, email, password, confirm, department, position):
        """Register a new user (pending approval)."""
        if not all([name, email, password, confirm]):
            return False, "All fields are required."
        if password != confirm:
            return False, "Passwords do not match."
        if len(password) < 6:
            return False, "Password must be at least 6 characters."

        email = email.strip().lower()
        conn = get_connection()
        existing = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
        if existing:
            conn.close()
            return False, "An account with this email already exists."

        try:
            conn.execute(
                """INSERT INTO users (name, email, password_hash, role, status, department, position)
                   VALUES (?, ?, ?, 'employee', 'pending', ?, ?)""",
                (name.strip(), email, generate_password_hash(password), department, position)
            )
            conn.commit()
            conn.close()
            return True, "Registration successful! Awaiting admin approval."
        except Exception as e:
            conn.close()
            return False, f"Registration failed: {e}"

    @staticmethod
    def get_pending_users():
        """Return all pending user accounts."""
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM users WHERE status='pending' ORDER BY created_at DESC"
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def approve_user(user_id):
        """Approve a pending user and create their employee profile."""
        conn = get_connection()
        user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        if not user:
            conn.close()
            return False, "User not found."

        conn.execute("UPDATE users SET status='active' WHERE id=?", (user_id,))

        # Create employee profile if doesn't exist
        existing = conn.execute(
            "SELECT id FROM employees WHERE email=?", (user['email'],)
        ).fetchone()
        if not existing:
            conn.execute(
                """INSERT INTO employees (user_id, name, email, department, position)
                   VALUES (?, ?, ?, ?, ?)""",
                (user_id, user['name'], user['email'],
                 user['department'] or 'General', user['position'] or 'Employee')
            )
        conn.commit()
        conn.close()
        return True, f"{user['name']} approved."

    @staticmethod
    def reject_user(user_id):
        """Reject a pending user."""
        conn = get_connection()
        user = conn.execute("SELECT name FROM users WHERE id=?", (user_id,)).fetchone()
        conn.execute("UPDATE users SET status='rejected' WHERE id=?", (user_id,))
        conn.commit()
        conn.close()
        return True, f"{user['name'] if user else 'User'} rejected."
