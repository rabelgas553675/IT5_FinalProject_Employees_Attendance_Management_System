# AttendPro Desktop
### Employee Attendance Management System — Desktop Edition
Built with Python · CustomTkinter · SQLite · MVC Architecture

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

On some Linux systems you may also need:
```bash
sudo apt-get install python3-tk
```

### 2. Run the app
```bash
python main.py
```

The database (`attendpro.db`) is created and seeded automatically on first run.

---

## 🔐 Demo Credentials

| Role     | Email                          | Password      |
|----------|--------------------------------|---------------|
| **Admin**    | `admin@attendpro.com`      | `admin123`    |
| **Employee** | `juan.delacruz@company.com`| `employee123` |

---

## 📁 Project Structure (MVC)

```
attendpro_desktop/
│
├── main.py                          ← App entry point & root controller
│
├── models/
│   └── database.py                  ← SQLite setup, all table creation, seed data
│
├── controllers/
│   ├── auth_controller.py           ← Login, register, approve/reject users
│   ├── employee_controller.py       ← Employee CRUD
│   ├── attendance_controller.py     ← Time-in/out, records, reporting data
│   └── schedule_leave_controller.py ← Schedule and leave management
│
├── views/
│   ├── login_view.py                ← Login screen
│   ├── register_view.py             ← Registration screen
│   ├── main_window.py               ← Sidebar shell + page router
│   ├── dashboard_view.py            ← Admin attendance log
│   ├── employees_view.py            ← Employee CRUD with table
│   ├── reports_view.py              ← Charts (bar, donut, line) drawn on Canvas
│   ├── schedules_view.py            ← Work shift management
│   ├── leaves_view.py               ← Leave requests approve/reject
│   ├── pending_view.py              ← Pending user approvals
│   └── attendance_view.py           ← Employee time-in/out + live clock
│
├── utils/
│   ├── theme.py                     ← Color palette, fonts, constants
│   └── widgets.py                   ← Reusable components (cards, tables, badges, etc.)
│
├── requirements.txt
└── README.md
```

---

## ✨ Features

### Authentication
- Secure login with hashed passwords (Werkzeug)
- Registration with admin approval workflow
- Role-based access: **Admin** vs **Employee**
- Session management

### Admin Pages
| Page | Description |
|------|-------------|
| **Dashboard** | Daily attendance log, filter by date/status, CSV export, mark present |
| **Employees** | Add/edit/delete employees, search, stats |
| **Reports** | Bar chart (monthly), donut chart (departments), line chart (weekly trend) |
| **Schedules** | Create/edit work shifts with day picker |
| **Leaves** | Approve/reject leave requests |
| **Pending** | Approve/reject new user registrations |

### Employee Page
| Page | Description |
|------|-------------|
| **My Attendance** | Live clock, time-in/time-out with validation, 30-day history |

---

## 🛡️ Security
- All passwords hashed with Werkzeug PBKDF2
- New registrations require admin approval before login
- Role-based access enforced at both controller and view level
- Duplicate time-in prevention (must time-out before time-in again)

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `customtkinter` | Modern themed tkinter widgets |
| `Werkzeug` | Secure password hashing |
| `Pillow` | Image support (optional, for icons) |
| `sqlite3` | Built-in Python — no install needed |
