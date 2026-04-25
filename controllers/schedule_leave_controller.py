"""
Controllers - Schedule & Leave
Work schedule and leave request management
"""

from models.database import get_connection
from datetime import datetime


class ScheduleController:

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute(
            """SELECT s.*, e.name as emp_name, e.department
               FROM schedules s JOIN employees e ON s.employee_id = e.id
               ORDER BY e.name"""
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def create(employee_id, shift_type, start_time, end_time, working_days):
        if not all([employee_id, shift_type, start_time, end_time, working_days]):
            return False, "All fields are required."
        days_str = ','.join(working_days) if isinstance(working_days, list) else working_days
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO schedules (employee_id, shift_type, start_time, end_time, working_days) VALUES (?,?,?,?,?)",
                (employee_id, shift_type, start_time, end_time, days_str)
            )
            conn.commit()
            conn.close()
            return True, "Schedule created."
        except Exception as e:
            conn.close()
            return False, str(e)

    @staticmethod
    def update(sched_id, shift_type, start_time, end_time, working_days):
        days_str = ','.join(working_days) if isinstance(working_days, list) else working_days
        conn = get_connection()
        try:
            conn.execute(
                "UPDATE schedules SET shift_type=?, start_time=?, end_time=?, working_days=? WHERE id=?",
                (shift_type, start_time, end_time, days_str, sched_id)
            )
            conn.commit()
            conn.close()
            return True, "Schedule updated."
        except Exception as e:
            conn.close()
            return False, str(e)

    @staticmethod
    def delete(sched_id):
        conn = get_connection()
        conn.execute("DELETE FROM schedules WHERE id=?", (sched_id,))
        conn.commit()
        conn.close()
        return True, "Schedule deleted."

    @staticmethod
    def get_stats():
        conn = get_connection()
        total = conn.execute("SELECT COUNT(*) FROM schedules").fetchone()[0]
        shifts = conn.execute("SELECT COUNT(DISTINCT shift_type) FROM schedules").fetchone()[0]
        conn.close()
        return {'total': total, 'active_today': total, 'shifts': shifts}


class LeaveController:

    @staticmethod
    def get_all():
        conn = get_connection()
        rows = conn.execute(
            """SELECT l.*, e.name as emp_name, e.department
               FROM leave_requests l JOIN employees e ON l.employee_id = e.id
               ORDER BY l.created_at DESC"""
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def create(employee_id, leave_type, start_date, end_date, reason):
        if not all([employee_id, leave_type, start_date, end_date]):
            return False, "Required fields missing."
        if end_date < start_date:
            return False, "End date cannot be before start date."
        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO leave_requests (employee_id, leave_type, start_date, end_date, reason) VALUES (?,?,?,?,?)",
                (employee_id, leave_type, start_date, end_date, reason)
            )
            conn.commit()
            conn.close()
            return True, "Leave request submitted."
        except Exception as e:
            conn.close()
            return False, str(e)

    @staticmethod
    def approve(leave_id):
        conn = get_connection()
        conn.execute("UPDATE leave_requests SET status='Approved' WHERE id=?", (leave_id,))
        conn.commit()
        conn.close()
        return True, "Leave approved."

    @staticmethod
    def reject(leave_id):
        conn = get_connection()
        conn.execute("UPDATE leave_requests SET status='Rejected' WHERE id=?", (leave_id,))
        conn.commit()
        conn.close()
        return True, "Leave rejected."

    @staticmethod
    def get_stats():
        conn = get_connection()
        rows = conn.execute(
            "SELECT status, COUNT(*) as cnt FROM leave_requests GROUP BY status"
        ).fetchall()
        conn.close()
        d = {'Pending': 0, 'Approved': 0, 'Rejected': 0}
        for r in rows:
            d[r['status']] = r['cnt']
        return d

    @staticmethod
    def get_duration(start_date, end_date):
        from datetime import datetime
        fmt = "%Y-%m-%d"
        try:
            d1 = datetime.strptime(start_date, fmt).date()
            d2 = datetime.strptime(end_date, fmt).date()
            return (d2 - d1).days + 1
        except Exception:
            return 1
