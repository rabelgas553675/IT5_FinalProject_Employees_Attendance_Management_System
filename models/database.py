"""
Models - Database
SQLite database setup and connection management
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'attendpro.db')


def get_connection():
    """Return a SQLite connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'employee',
            status TEXT DEFAULT 'pending',
            department TEXT,
            position TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            department TEXT NOT NULL,
            position TEXT NOT NULL,
            status TEXT DEFAULT 'Active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            time_in TEXT,
            time_out TEXT,
            status TEXT DEFAULT 'Absent',
            hours_worked REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
            UNIQUE(employee_id, date)
        );

        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            shift_type TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            working_days TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS leave_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            leave_type TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    conn.close()
    seed_db()


def seed_db():
    """Seed demo data if database is empty."""
    conn = get_connection()
    cur = conn.cursor()

    if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
        conn.close()
        return

    from werkzeug.security import generate_password_hash
    import random

    # Admin user
    cur.execute("""INSERT INTO users (name, email, password_hash, role, status, department, position)
                   VALUES (?, ?, ?, 'admin', 'active', 'Management', 'System Administrator')""",
                ('Admin', 'admin@attendpro.com', generate_password_hash('admin123')))

    # Employee data
    emp_data = [
        ('Juan Dela Cruz',  'juan.delacruz@company.com',  '+63 917 123 4567', 'Engineering', 'Senior Developer'),
        ('Pedro Reyes',     'pedro.reyes@company.com',    '+63 917 234 5678', 'HR',          'HR Manager'),
        ('Maria Santos',    'maria.santos@company.com',   '+63 917 345 6789', 'Marketing',   'Marketing Lead'),
        ('richmon abelgas', 'richmon.abelgas@company.com','+63 917 456 7890', 'HR',          'HR Specialist'),
        ('Ana Garcia',      'ana.garcia@company.com',     '+63 917 567 8901', 'Engineering', 'Frontend Developer'),
        ('Ben Torres',      'ben.torres@company.com',     '+63 917 678 9012', 'Sales',       'Sales Rep'),
        ('Carla Reyes',     'carla.reyes@company.com',    '+63 917 789 0123', 'Finance',     'Finance Analyst'),
        ('Diego Lim',       'diego.lim@company.com',      '+63 917 890 1234', 'Engineering', 'Backend Developer'),
    ]

    for name, email, phone, dept, pos in emp_data:
        cur.execute("""INSERT INTO users (name, email, password_hash, role, status, department, position)
                       VALUES (?, ?, ?, 'employee', 'active', ?, ?)""",
                    (name, email, generate_password_hash('employee123'), dept, pos))
        uid = cur.lastrowid
        cur.execute("""INSERT INTO employees (user_id, name, email, phone, department, position)
                       VALUES (?, ?, ?, ?, ?, ?)""", (uid, name, email, phone, dept, pos))

    # Schedules for first 3 employees
    cur.execute("SELECT id FROM employees LIMIT 3")
    emp_ids = [r[0] for r in cur.fetchall()]
    sched_data = [
        (emp_ids[0], 'Morning Shift', '08:00', '17:00', 'Mon,Tue,Wed,Thu,Fri'),
        (emp_ids[1], 'Morning Shift', '09:00', '18:00', 'Mon,Tue,Wed,Thu,Fri'),
        (emp_ids[2], 'Flexible',      '10:00', '19:00', 'Mon,Tue,Wed,Thu,Fri'),
    ]
    for eid, st, s, e, days in sched_data:
        cur.execute("INSERT INTO schedules (employee_id, shift_type, start_time, end_time, working_days) VALUES (?,?,?,?,?)",
                    (eid, st, s, e, days))

    # Leave requests
    from datetime import date, timedelta
    today = date.today()
    cur.execute("SELECT id FROM employees LIMIT 3")
    eids = [r[0] for r in cur.fetchall()]
    leaves = [
        (eids[0], 'Vacation Leave', str(today + timedelta(7)),  str(today + timedelta(11)), 'Family vacation',      'Pending'),
        (eids[1], 'Sick Leave',     str(today + timedelta(1)),  str(today + timedelta(2)),  'Medical appointment',  'Approved'),
        (eids[2], 'Personal Leave', str(today + timedelta(16)), str(today + timedelta(16)), 'Personal matter',      'Pending'),
    ]
    for eid, lt, sd, ed, reason, status in leaves:
        cur.execute("INSERT INTO leave_requests (employee_id, leave_type, start_date, end_date, reason, status) VALUES (?,?,?,?,?,?)",
                    (eid, lt, sd, ed, reason, status))

    # Historical attendance (30 days)
    from datetime import date as dt_date, timedelta
    cur.execute("SELECT id FROM employees")
    all_emp_ids = [r[0] for r in cur.fetchall()]
    today_d = dt_date.today()
    for i in range(1, 31):
        past = today_d - timedelta(days=i)
        past_str = str(past)
        for eid in all_emp_ids[:6]:
            r = random.random()
            if r < 0.80:
                h = random.choice([8, 8, 8, 9, 9, 10])
                m = random.randint(0, 59)
                t_in = f"{h:02d}:{m:02d}"
                t_out = f"17:{random.randint(0,59):02d}"
                status = 'Late' if h >= 9 else 'Present'
                from datetime import datetime as ddt
                dt_in  = ddt.strptime(f"{past_str} {t_in}",  "%Y-%m-%d %H:%M")
                dt_out = ddt.strptime(f"{past_str} {t_out}", "%Y-%m-%d %H:%M")
                hours = round((dt_out - dt_in).total_seconds() / 3600, 2)
            else:
                t_in = t_out = None
                status = 'Absent'
                hours = None
            try:
                cur.execute("""INSERT OR IGNORE INTO attendance
                               (employee_id, date, time_in, time_out, status, hours_worked)
                               VALUES (?,?,?,?,?,?)""",
                            (eid, past_str, t_in, t_out, status, hours))
            except Exception:
                pass

    # Pending user applications
    pending = [
        ('Carlos Rodriguez', 'carlos.rodriguez@email.com', 'Engineering', 'Software Engineer'),
        ('Lisa Chen',        'lisa.chen@email.com',        'Marketing',   'Marketing Specialist'),
        ('Michael Brown',    'michael.brown@email.com',    'HR',          'HR Coordinator'),
    ]
    for name, email, dept, pos in pending:
        cur.execute("""INSERT INTO users (name, email, password_hash, role, status, department, position)
                       VALUES (?, ?, ?, 'employee', 'pending', ?, ?)""",
                    (name, email, generate_password_hash('pending123'), dept, pos))

    conn.commit()
    conn.close()
    print("Database seeded successfully.")
