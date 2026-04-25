"""
Controllers - Attendance
Time-in/out logic, records management, reporting data
"""

from models.database import get_connection
from datetime import datetime, date, timedelta


LATE_THRESHOLD = "09:00"


class AttendanceController:

    @staticmethod
    def ensure_today_records():
        """Create Absent records for all active employees missing today's entry."""
        today = str(date.today())
        conn = get_connection()
        employees = conn.execute(
            "SELECT id FROM employees WHERE status='Active'"
        ).fetchall()
        for emp in employees:
            conn.execute(
                """INSERT OR IGNORE INTO attendance (employee_id, date, status)
                   VALUES (?, ?, 'Absent')""",
                (emp[0], today)
            )
        conn.commit()
        conn.close()

    @staticmethod
    def get_records(target_date=None, filter_status='All'):
        """Return attendance records joined with employee info."""
        AttendanceController.ensure_today_records()
        target = target_date or str(date.today())
        conn = get_connection()
        query = """
            SELECT a.*, e.name as emp_name, e.department
            FROM attendance a
            JOIN employees e ON a.employee_id = e.id
            WHERE a.date = ?
        """
        params = [target]
        if filter_status and filter_status != 'All':
            query += " AND a.status = ?"
            params.append(filter_status)
        query += " ORDER BY e.name"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_summary(target_date=None):
        target = target_date or str(date.today())
        conn = get_connection()
        rows = conn.execute(
            "SELECT status, COUNT(*) as cnt FROM attendance WHERE date=? GROUP BY status",
            (target,)
        ).fetchall()
        conn.close()
        summary = {'Present': 0, 'Late': 0, 'Absent': 0}
        for r in rows:
            summary[r['status']] = r['cnt']
        return summary

    @staticmethod
    def mark_present(attendance_id):
        """Mark an absent record as present with current time."""
        now_time = datetime.now().strftime("%H:%M")
        status = 'Late' if now_time > LATE_THRESHOLD else 'Present'
        conn = get_connection()
        conn.execute(
            "UPDATE attendance SET time_in=?, status=? WHERE id=?",
            (now_time, status, attendance_id)
        )
        conn.commit()
        conn.close()
        return True, "Marked as present."

    @staticmethod
    def time_in(employee_id):
        """Record time-in. Prevents duplicate if already timed in without time-out."""
        today = str(date.today())
        conn = get_connection()
        existing = conn.execute(
            "SELECT * FROM attendance WHERE employee_id=? AND date=?",
            (employee_id, today)
        ).fetchone()

        if existing and existing['time_in']:
            if not existing['time_out']:
                conn.close()
                return False, "Already timed in. Please time out first."

        now_time = datetime.now().strftime("%H:%M")
        status = 'Late' if now_time > LATE_THRESHOLD else 'Present'

        if existing:
            conn.execute(
                "UPDATE attendance SET time_in=?, time_out=NULL, status=?, hours_worked=NULL WHERE id=?",
                (now_time, status, existing['id'])
            )
        else:
            conn.execute(
                "INSERT INTO attendance (employee_id, date, time_in, status) VALUES (?,?,?,?)",
                (employee_id, today, now_time, status)
            )
        conn.commit()
        conn.close()
        return True, f"Timed in at {now_time}."

    @staticmethod
    def time_out(employee_id):
        """Record time-out and calculate hours."""
        today = str(date.today())
        conn = get_connection()
        record = conn.execute(
            "SELECT * FROM attendance WHERE employee_id=? AND date=?",
            (employee_id, today)
        ).fetchone()

        if not record or not record['time_in']:
            conn.close()
            return False, "No time-in record for today."
        if record['time_out']:
            conn.close()
            return False, "Already timed out today."

        now_time = datetime.now().strftime("%H:%M")
        # Calculate hours
        fmt = "%H:%M"
        dt_in  = datetime.strptime(record['time_in'], fmt)
        dt_out = datetime.strptime(now_time, fmt)
        hours = round((dt_out - dt_in).total_seconds() / 3600, 2)

        conn.execute(
            "UPDATE attendance SET time_out=?, hours_worked=? WHERE id=?",
            (now_time, hours, record['id'])
        )
        conn.commit()
        conn.close()
        return True, f"Timed out. Hours: {hours:.1f}h"

    @staticmethod
    def get_employee_history(employee_id, limit=30):
        conn = get_connection()
        rows = conn.execute(
            """SELECT * FROM attendance WHERE employee_id=?
               ORDER BY date DESC LIMIT ?""",
            (employee_id, limit)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get_monthly_stats():
        """Monthly present/late/absent counts for the current year."""
        conn = get_connection()
        year = datetime.now().year
        months = ['Jan','Feb','Mar','Apr','May','Jun',
                  'Jul','Aug','Sep','Oct','Nov','Dec']
        stats = []
        for i, mon in enumerate(months, 1):
            mo_str = f"{year}-{i:02d}"
            rows = conn.execute(
                """SELECT status, COUNT(*) as cnt FROM attendance
                   WHERE strftime('%Y-%m', date)=? GROUP BY status""",
                (mo_str,)
            ).fetchall()
            d = {'month': mon, 'Present': 0, 'Late': 0, 'Absent': 0}
            for r in rows:
                d[r['status']] = r['cnt']
            stats.append(d)
        conn.close()
        return stats

    @staticmethod
    def get_dept_distribution():
        conn = get_connection()
        rows = conn.execute(
            "SELECT department, COUNT(*) as cnt FROM employees GROUP BY department"
        ).fetchall()
        conn.close()
        return {r['department']: r['cnt'] for r in rows}

    @staticmethod
    def export_csv(target_date=None):
        """Return CSV string of attendance for a given date."""
        import csv, io
        target = target_date or str(date.today())
        records = AttendanceController.get_records(target)
        out = io.StringIO()
        w = csv.writer(out)
        w.writerow(['Employee','Department','Date','Time In','Time Out','Hours','Status'])
        for r in records:
            w.writerow([
                r['emp_name'], r['department'], r['date'],
                r['time_in'] or '—', r['time_out'] or '—',
                f"{r['hours_worked']:.1f}h" if r['hours_worked'] else '—',
                r['status']
            ])
        return out.getvalue()
