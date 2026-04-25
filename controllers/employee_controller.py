"""
Controllers - Employee
CRUD operations for employee management
"""

from models.database import get_connection
from datetime import datetime


class EmployeeController:

    @staticmethod
    def get_all(search=''):
        conn = get_connection()
        if search:
            like = f'%{search}%'
            rows = conn.execute(
                """SELECT * FROM employees
                   WHERE name LIKE ? OR email LIKE ? OR department LIKE ?
                   ORDER BY name""", (like, like, like)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM employees ORDER BY name").fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(emp_id):
        conn = get_connection()
        row = conn.execute("SELECT * FROM employees WHERE id=?", (emp_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    @staticmethod
    def create(name, email, phone, department, position):
        if not all([name, email, department, position]):
            return False, "Name, email, department and position are required."
        email = email.strip().lower()
        conn = get_connection()
        if conn.execute("SELECT id FROM employees WHERE email=?", (email,)).fetchone():
            conn.close()
            return False, "Employee with this email already exists."
        try:
            conn.execute(
                "INSERT INTO employees (name, email, phone, department, position) VALUES (?,?,?,?,?)",
                (name.strip(), email, phone, department, position)
            )
            conn.commit()
            conn.close()
            return True, f"{name} added successfully."
        except Exception as e:
            conn.close()
            return False, str(e)

    @staticmethod
    def update(emp_id, name, email, phone, department, position, status):
        email = email.strip().lower()
        conn = get_connection()
        conflict = conn.execute(
            "SELECT id FROM employees WHERE email=? AND id!=?", (email, emp_id)
        ).fetchone()
        if conflict:
            conn.close()
            return False, "Another employee uses this email."
        try:
            conn.execute(
                """UPDATE employees SET name=?, email=?, phone=?,
                   department=?, position=?, status=? WHERE id=?""",
                (name.strip(), email, phone, department, position, status, emp_id)
            )
            conn.commit()
            conn.close()
            return True, f"{name} updated."
        except Exception as e:
            conn.close()
            return False, str(e)

    @staticmethod
    def delete(emp_id):
        conn = get_connection()
        emp = conn.execute("SELECT name FROM employees WHERE id=?", (emp_id,)).fetchone()
        try:
            conn.execute("DELETE FROM employees WHERE id=?", (emp_id,))
            conn.commit()
            conn.close()
            return True, f"{emp['name'] if emp else 'Employee'} deleted."
        except Exception as e:
            conn.close()
            return False, str(e)

    @staticmethod
    def get_stats():
        conn = get_connection()
        total   = conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        active  = conn.execute("SELECT COUNT(*) FROM employees WHERE status='Active'").fetchone()[0]
        depts   = conn.execute("SELECT COUNT(DISTINCT department) FROM employees").fetchone()[0]
        now     = datetime.now()
        new_mo  = conn.execute(
            "SELECT COUNT(*) FROM employees WHERE strftime('%Y-%m', created_at)=?",
            (f"{now.year}-{now.month:02d}",)
        ).fetchone()[0]
        conn.close()
        return {'total': total, 'active': active, 'departments': depts, 'new_this_month': new_mo}

    @staticmethod
    def get_initials(name):
        parts = name.split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return name[:2].upper() if len(name) >= 2 else name.upper()
