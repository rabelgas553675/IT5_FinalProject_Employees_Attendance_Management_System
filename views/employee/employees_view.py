"""
views/employee/employees_view.py  (Admin – Employees page)
Card-grid layout with redesigned split-panel Edit/Add dialog.

Changes vs original
────────────────────
• EmployeeDialog is now a two-panel modal
    LEFT  – live-preview card (avatar, name, position, status badge +
            contact/dept/join-date info tiles)
    RIGHT – form with leading icons, Join Date field, "Update / Add Employee"
            primary button + Cancel
• join_date column is stored in employees table;
  if the column doesn't exist it is added automatically (ALTER TABLE).
• Initials avatar now shows up to 3 initials (J D C → JDC) to match screenshot.
• All other behaviour (search, stats, edit, delete, toast) unchanged.
"""

import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from utils.theme import *
from utils.widgets import (
    make_card, make_stat_card, make_btn,
    make_outline_btn, make_entry, ScrollableFrame,
)
from views.main_window import build_topbar
from controllers.employee_controller import EmployeeController
from models.database import get_connection   # for join_date migration

DEPARTMENTS = ["Engineering", "HR", "Marketing", "Sales", "Finance", "Operations"]
AVATAR_COLORS = [TEAL, BLUE, PURPLE, ORANGE, "#22C55E", "#EC4899"]

# ── ensure join_date column exists ────────────────────────────
def _ensure_join_date_column():
    conn = get_connection()
    cols = [r[1] for r in conn.execute("PRAGMA table_info(employees)").fetchall()]
    if "join_date" not in cols:
        conn.execute("ALTER TABLE employees ADD COLUMN join_date TEXT DEFAULT ''")
        conn.commit()
    conn.close()

_ensure_join_date_column()


# ── helpers ───────────────────────────────────────────────────
def _initials(name: str) -> str:
    parts = name.strip().split()
    return "".join(p[0].upper() for p in parts[:3]) if parts else "?"


def _avatar_color(name: str) -> str:
    return AVATAR_COLORS[sum(ord(c) for c in name) % len(AVATAR_COLORS)]


def _icon_btn(parent, icon, color, cmd):
    return ctk.CTkButton(
        parent, text=icon, width=28, height=28,
        font=(FONT_FAMILY, 14), fg_color="transparent",
        hover_color=BG_INPUT, text_color=color,
        corner_radius=7, command=cmd)


def _info_row(parent, icon, text):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    f.pack(fill="x", pady=2)
    ctk.CTkLabel(f, text=icon, font=(FONT_FAMILY, 11),
                 text_color=TEXT_MUTED, width=18).pack(side="left")
    ctk.CTkLabel(f, text=text or "—", font=FONT_TINY,
                 text_color=TEXT_MID, anchor="w").pack(side="left", padx=(4, 0))


def _update_stat_card(card, value):
    for w in card.winfo_children():
        for ww in w.winfo_children():
            if isinstance(ww, ctk.CTkLabel) and ww.cget("font") == FONT_STAT:
                ww.configure(text=str(value))
                return


# ══════════════════════════════════════════════════════════════
class EmployeesView(ctk.CTkFrame):

    def __init__(self, parent, user, toast):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user  = user
        self.toast = toast
        self._employees = []
        self._build()
        self._load()

    # ── shell ─────────────────────────────────────────────────
    def _build(self):
        # Topbar with inline search
        def extra(right):
            sf = ctk.CTkFrame(right, fg_color=BG_CARD, corner_radius=20,
                              border_width=1, border_color=BORDER)
            sf.pack(side="left", padx=(0, 10))
            ctk.CTkLabel(sf, text="🔍", font=(FONT_FAMILY, 13),
                         text_color=TEXT_MUTED).pack(side="left", padx=(10, 0))
            self.search_var = tk.StringVar()
            self.search_var.trace_add("write", lambda *_: self._load())
            ctk.CTkEntry(sf, textvariable=self.search_var,
                         placeholder_text="Search employees…",
                         fg_color="transparent", border_width=0,
                         width=180, font=FONT_BODY,
                         text_color=TEXT_DARK,
                         placeholder_text_color=TEXT_MUTED).pack(
                             side="left", padx=6, pady=6)

        build_topbar(self, "Welcome back 👋", "Employees", extra)

        # Stat cards
        self._stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._stats_frame.pack(fill="x", padx=28, pady=(16, 0))
        s = EmployeeController.get_stats()
        self.st_total  = make_stat_card(self._stats_frame, "Total Employees",  s["total"],          TEAL,   175)
        self.st_active = make_stat_card(self._stats_frame, "Active",           s["active"],         TEAL,   175)
        self.st_dept   = make_stat_card(self._stats_frame, "Departments",      s["departments"],    ORANGE, 175)
        self.st_new    = make_stat_card(self._stats_frame, "New This Month",   s["new_this_month"], PINK,   175)
        for c in (self.st_total, self.st_active, self.st_dept, self.st_new):
            c.pack(side="left", padx=(0, 12))

        # Toolbar
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=28, pady=(16, 0))
        make_btn(toolbar, "+ Add Employee", command=self._open_add,
                 width=145, height=36).pack(side="right")

        # Scrollable card grid
        self.scroll = ScrollableFrame(self, fg_color=BG_MAIN)
        self.scroll.pack(fill="both", expand=True, padx=28, pady=(14, 20))

    # ── data ──────────────────────────────────────────────────
    def _load(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        q = self.search_var.get() if hasattr(self, "search_var") else ""
        self._employees = EmployeeController.get_all(q)

        if not self._employees:
            ctk.CTkLabel(self.scroll, text="No employees found.",
                         font=FONT_BODY, text_color=TEXT_MUTED).pack(pady=40)
            return

        COLS = 3
        for row_idx in range(0, len(self._employees), COLS):
            row_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
            row_frame.pack(fill="x", pady=(0, 14))
            for emp in self._employees[row_idx:row_idx + COLS]:
                self._make_emp_card(row_frame, emp)

    def _make_emp_card(self, parent, e):
        card = make_card(parent)
        card.pack(side="left", padx=(0, 14), fill="both", expand=True)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=16)

        # Header
        hdr = ctk.CTkFrame(inner, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 12))

        col = _avatar_color(e["name"])
        av  = ctk.CTkFrame(hdr, width=48, height=48, fg_color=col, corner_radius=14)
        av.pack(side="left")
        av.pack_propagate(False)
        ctk.CTkLabel(av, text=_initials(e["name"]),
                     font=(FONT_FAMILY, 14, "bold"),
                     text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")

        name_col = ctk.CTkFrame(hdr, fg_color="transparent")
        name_col.pack(side="left", padx=(10, 0), fill="x", expand=True)
        ctk.CTkLabel(name_col, text=e["name"], font=FONT_H3,
                     text_color=TEXT_DARK, anchor="w").pack(anchor="w")
        ctk.CTkLabel(name_col, text=e.get("position", "—"), font=FONT_TINY,
                     text_color=TEXT_MID, anchor="w").pack(anchor="w")

        acts = ctk.CTkFrame(hdr, fg_color="transparent")
        acts.pack(side="right", anchor="n")
        _icon_btn(acts, "✏", TEXT_MID,
                  lambda eid=e["id"]: self._edit(eid)).pack(side="left", padx=(0, 4))
        _icon_btn(acts, "🗑", RED,
                  lambda eid=e["id"]: self._delete(eid)).pack(side="left")

        _info_row(inner, "✉", e.get("email", "—"))
        _info_row(inner, "📞", e.get("phone") or "—")

        tags = ctk.CTkFrame(inner, fg_color="transparent")
        tags.pack(fill="x", pady=(10, 0))
        ctk.CTkLabel(tags, text=e.get("department", "—"), font=FONT_BADGE,
                     fg_color=TEAL_LIGHT, text_color=TEAL,
                     corner_radius=10, width=90, height=22).pack(side="left")
        status = e.get("status", "Active")
        fg = TEAL_LIGHT if status == "Active" else RED_LIGHT
        tc = TEAL       if status == "Active" else RED
        ctk.CTkLabel(tags, text=status, font=FONT_BADGE,
                     fg_color=fg, text_color=tc,
                     corner_radius=10, width=60, height=22).pack(side="right")

    # ── actions ───────────────────────────────────────────────
    def _open_add(self):
        EmployeeDialog(self, on_save=self._on_save)

    def _edit(self, emp_id):
        emp = next((e for e in self._employees if e["id"] == emp_id), None)
        if emp:
            EmployeeDialog(self, emp=emp, on_save=self._on_save)

    def _delete(self, emp_id):
        emp = next((e for e in self._employees if e["id"] == emp_id), None)
        if emp and messagebox.askyesno(
                "Confirm Delete", f"Delete {emp['name']}? This cannot be undone."):
            ok, msg = EmployeeController.delete(emp_id)
            self.toast(msg, "success" if ok else "error")
            self._load()
            self._refresh_stats()

    def _on_save(self, msg):
        self.toast(msg, "success")
        self._load()
        self._refresh_stats()

    def _refresh_stats(self):
        s = EmployeeController.get_stats()
        _update_stat_card(self.st_total,  s["total"])
        _update_stat_card(self.st_active, s["active"])
        _update_stat_card(self.st_dept,   s["departments"])
        _update_stat_card(self.st_new,    s["new_this_month"])


# ══════════════════════════════════════════════════════════════
#  REDESIGNED DIALOG  (split-panel matching the screenshots)
# ══════════════════════════════════════════════════════════════
class EmployeeDialog(ctk.CTkToplevel):
    """
    Two-panel modal:
      LEFT  – live avatar preview card with contact/dept/join-date tiles
      RIGHT – form fields with leading icons + action buttons
    """

    _TILE_BG    = "#EEF6FA"   # soft blue-tint tile background
    _TILE_ICONS = {           # per-field accent colours
        "email": "#2BAAD4",
        "phone": "#2BAAD4",
        "dept" : "#F59E0B",
        "date" : "#EC4899",
    }

    def __init__(self, parent, emp=None, on_save=None):
        super().__init__(parent)
        self.emp     = emp
        self.on_save = on_save
        is_edit      = emp is not None

        self.title("Edit Employee" if is_edit else "Add Employee")
        self.geometry("860x560")
        self.resizable(False, False)
        self.grab_set()
        self.configure(fg_color="#F0F4F8")

        # ── string vars ────────────────────────────────────────
        self.name_var   = tk.StringVar()
        self.email_var  = tk.StringVar()
        self.phone_var  = tk.StringVar()
        self.dept_var   = tk.StringVar(value=DEPARTMENTS[0])
        self.pos_var    = tk.StringVar()
        self.date_var   = tk.StringVar()   # YYYY-MM-DD or DD/MM/YYYY display
        self.status_var = tk.StringVar(value="Active")

        # trace to update preview as user types
        for v in (self.name_var, self.email_var, self.phone_var,
                  self.dept_var, self.pos_var, self.date_var, self.status_var):
            v.trace_add("write", lambda *_: self._refresh_preview())

        self._build()
        if emp:
            self._populate()
        else:
            self._refresh_preview()

    # ── layout ────────────────────────────────────────────────
    def _build(self):
        root = ctk.CTkFrame(self, fg_color="#F0F4F8", corner_radius=0)
        root.pack(fill="both", expand=True, padx=0, pady=0)

        # ── LEFT PANEL ────────────────────────────────────────
        self.left = ctk.CTkFrame(root, fg_color="white",
                                 corner_radius=16, width=280)
        self.left.pack(side="left", fill="y", padx=(20, 10), pady=20)
        self.left.pack_propagate(False)

        self._build_preview_panel()

        # ── RIGHT PANEL ───────────────────────────────────────
        right = ctk.CTkFrame(root, fg_color="white",
                             corner_radius=16)
        right.pack(side="right", fill="both", expand=True,
                   padx=(0, 20), pady=20)

        # close ×
        ctk.CTkButton(right, text="✕", width=28, height=28,
                      font=(FONT_FAMILY, 14), fg_color="transparent",
                      hover_color="#F1F1F1", text_color=TEXT_MID,
                      corner_radius=14,
                      command=self.destroy).place(relx=1, x=-12, y=12, anchor="ne")

        # scrollable form area
        form_scroll = ctk.CTkScrollableFrame(right, fg_color="transparent",
                                             scrollbar_button_color=BORDER,
                                             scrollbar_button_hover_color=TEXT_MUTED)
        form_scroll.pack(fill="both", expand=True, padx=24, pady=(20, 0))

        title_text = "Edit Employee" if self.emp else "Add New Employee"
        ctk.CTkLabel(form_scroll, text=title_text,
                     font=(FONT_FAMILY, 18, "bold"),
                     text_color=TEXT_DARK).pack(anchor="w", pady=(0, 18))

        self._field(form_scroll, "Full Name *",     self.name_var,  "👤", "e.g. Juan Dela Cruz")
        self._field(form_scroll, "Email Address *", self.email_var, "✉",  "name@company.com")
        self._field(form_scroll, "Phone Number *",  self.phone_var, "📞", "+63 917 123 4567")
        self._field(form_scroll, "Position *",      self.pos_var,   "💼", "e.g. Senior Developer")
        self._dropdown(form_scroll, "Department *", self.dept_var,  "🏢", DEPARTMENTS)
        self._date_field(form_scroll)
        self._dropdown(form_scroll, "Status",       self.status_var,"⚙", ["Active", "Inactive"])

        # ── buttons ───────────────────────────────────────────
        btn_bar = ctk.CTkFrame(right, fg_color="transparent", height=60)
        btn_bar.pack(fill="x", padx=24, pady=(8, 16))
        btn_bar.pack_propagate(False)

        # Cancel
        ctk.CTkButton(btn_bar, text="Cancel",
                      font=(FONT_FAMILY, 13),
                      fg_color="#F0F4F8", text_color=TEXT_MID,
                      hover_color="#E2E8F0",
                      corner_radius=20, height=38,
                      command=self.destroy).pack(side="left", padx=(0, 10))

        # Primary action
        action_label = "Update Employee" if self.emp else "Add Employee"
        ctk.CTkButton(btn_bar, text=action_label,
                      font=(FONT_FAMILY, 13, "bold"),
                      fg_color=TEAL, hover_color=TEAL_DARK,
                      text_color="white",
                      corner_radius=20, height=38,
                      command=self._save).pack(side="right")

    # ── LEFT PANEL: preview card ──────────────────────────────
    def _build_preview_panel(self):
        p = self.left

        # avatar circle
        av_frame = ctk.CTkFrame(p, fg_color="transparent")
        av_frame.pack(pady=(32, 0))

        self._av_circle = ctk.CTkFrame(av_frame, width=90, height=90,
                                       fg_color=TEAL, corner_radius=18)
        self._av_circle.pack()
        self._av_circle.pack_propagate(False)
        self._av_lbl = ctk.CTkLabel(self._av_circle, text="?",
                                    font=(FONT_FAMILY, 26, "bold"),
                                    text_color="white")
        self._av_lbl.place(relx=.5, rely=.5, anchor="center")

        # name + position + status badge
        info_frame = ctk.CTkFrame(p, fg_color="transparent")
        info_frame.pack(pady=(14, 0), padx=16, fill="x")

        self._prev_name = ctk.CTkLabel(info_frame, text="—",
                                       font=(FONT_FAMILY, 14, "bold"),
                                       text_color=TEXT_DARK)
        self._prev_name.pack()

        self._prev_pos = ctk.CTkLabel(info_frame, text="—",
                                      font=FONT_TINY, text_color=TEXT_MID)
        self._prev_pos.pack(pady=(2, 6))

        self._prev_status = ctk.CTkLabel(info_frame, text="Active",
                                         font=FONT_BADGE,
                                         fg_color=TEAL_LIGHT, text_color=TEAL,
                                         corner_radius=10, width=60, height=22)
        self._prev_status.pack()

        # divider
        ctk.CTkFrame(p, height=1, fg_color=BORDER).pack(
            fill="x", padx=16, pady=14)

        # info tiles
        tiles_frame = ctk.CTkFrame(p, fg_color="transparent")
        tiles_frame.pack(fill="x", padx=12)

        self._tile_email = self._make_tile(tiles_frame, "✉",  "Email",       "—")
        self._tile_phone = self._make_tile(tiles_frame, "📞", "Phone",       "—")
        self._tile_dept  = self._make_tile(tiles_frame, "🏢", "Department",  "—", "#F59E0B")
        self._tile_date  = self._make_tile(tiles_frame, "📅", "Join Date",   "—", "#EC4899")

    def _make_tile(self, parent, icon, label, value, icon_color="#2BAAD4"):
        tile = ctk.CTkFrame(parent, fg_color=self._TILE_BG, corner_radius=10)
        tile.pack(fill="x", pady=(0, 8))

        row = ctk.CTkFrame(tile, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=10)

        # icon circle
        ic = ctk.CTkFrame(row, width=32, height=32,
                          fg_color="#DCEEF6", corner_radius=8)
        ic.pack(side="left")
        ic.pack_propagate(False)
        ctk.CTkLabel(ic, text=icon, font=(FONT_FAMILY, 14),
                     text_color=icon_color).place(relx=.5, rely=.5, anchor="center")

        text_col = ctk.CTkFrame(row, fg_color="transparent")
        text_col.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(text_col, text=label, font=FONT_TINY,
                     text_color=TEXT_MUTED).pack(anchor="w")
        val_lbl = ctk.CTkLabel(text_col, text=value, font=FONT_BADGE,
                               text_color=TEXT_DARK, anchor="w", wraplength=155)
        val_lbl.pack(anchor="w")

        tile._val_lbl = val_lbl
        return tile

    def _refresh_preview(self):
        """Re-draw the left panel with current form values."""
        name   = self.name_var.get().strip()   or "—"
        pos    = self.pos_var.get().strip()    or "—"
        email  = self.email_var.get().strip()  or "—"
        phone  = self.phone_var.get().strip()  or "—"
        dept   = self.dept_var.get().strip()   or "—"
        date   = self.date_var.get().strip()   or "—"
        status = self.status_var.get()

        initials = _initials(name) if name != "—" else "?"
        col      = _avatar_color(name) if name != "—" else TEAL

        self._av_lbl.configure(text=initials)
        self._av_circle.configure(fg_color=col)
        self._prev_name.configure(text=name)
        self._prev_pos.configure(text=pos)

        if status == "Active":
            self._prev_status.configure(text="Active",
                                        fg_color=TEAL_LIGHT, text_color=TEAL)
        else:
            self._prev_status.configure(text="Inactive",
                                        fg_color=RED_LIGHT, text_color=RED)

        # truncate email for tile display
        disp_email = (email[:22] + "…") if len(email) > 24 else email
        self._tile_email._val_lbl.configure(text=disp_email)
        self._tile_phone._val_lbl.configure(text=phone)
        self._tile_dept._val_lbl.configure(text=dept)

        # format date nicely for display
        disp_date = self._fmt_date_display(date)
        self._tile_date._val_lbl.configure(text=disp_date)

    # ── form helpers ──────────────────────────────────────────
    def _field(self, parent, label, var, icon, placeholder=""):
        ctk.CTkLabel(parent, text=label, font=FONT_LABEL,
                     text_color=TEXT_MID, anchor="w").pack(fill="x", pady=(0, 3))
        wrap = ctk.CTkFrame(parent, fg_color=BG_INPUT, corner_radius=10,
                            border_width=1, border_color=BORDER)
        wrap.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(wrap, text=icon, font=(FONT_FAMILY, 13),
                     text_color=TEXT_MUTED, width=28).pack(side="left", padx=(10, 0))
        ctk.CTkEntry(wrap, textvariable=var,
                     placeholder_text=placeholder,
                     fg_color="transparent", border_width=0,
                     font=FONT_BODY, text_color=TEXT_DARK,
                     placeholder_text_color=TEXT_MUTED,
                     height=36).pack(side="left", fill="x", expand=True,
                                     padx=(4, 8), pady=4)

    def _dropdown(self, parent, label, var, icon, values):
        ctk.CTkLabel(parent, text=label, font=FONT_LABEL,
                     text_color=TEXT_MID, anchor="w").pack(fill="x", pady=(0, 3))
        wrap = ctk.CTkFrame(parent, fg_color=BG_INPUT, corner_radius=10,
                            border_width=1, border_color=BORDER)
        wrap.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(wrap, text=icon, font=(FONT_FAMILY, 13),
                     text_color=TEXT_MUTED, width=28).pack(side="left", padx=(10, 0))
        ctk.CTkOptionMenu(wrap, values=values, variable=var,
                          fg_color="transparent",
                          button_color=TEAL, button_hover_color=TEAL_DARK,
                          dropdown_fg_color=BG_WHITE,
                          dropdown_text_color=TEXT_DARK,
                          font=FONT_BODY, text_color=TEXT_DARK,
                          corner_radius=8,
                          dynamic_resizing=False,
                          width=340, height=36).pack(
                              side="left", fill="x", expand=True,
                              padx=(2, 6), pady=4)

    def _date_field(self, parent):
        """Join Date field: a plain entry accepting YYYY-MM-DD."""
        ctk.CTkLabel(parent, text="Join Date *", font=FONT_LABEL,
                     text_color=TEXT_MID, anchor="w").pack(fill="x", pady=(0, 3))
        wrap = ctk.CTkFrame(parent, fg_color=BG_INPUT, corner_radius=10,
                            border_width=1, border_color=BORDER)
        wrap.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(wrap, text="📅", font=(FONT_FAMILY, 13),
                     text_color=TEXT_MUTED, width=28).pack(side="left", padx=(10, 0))
        ctk.CTkEntry(wrap, textvariable=self.date_var,
                     placeholder_text="YYYY-MM-DD  (e.g. 2023-01-15)",
                     fg_color="transparent", border_width=0,
                     font=FONT_BODY, text_color=TEXT_DARK,
                     placeholder_text_color=TEXT_MUTED,
                     height=36).pack(side="left", fill="x", expand=True,
                                     padx=(4, 8), pady=4)

    # ── populate (edit mode) ──────────────────────────────────
    def _populate(self):
        e = self.emp
        self.name_var.set(e.get("name", ""))
        self.email_var.set(e.get("email", ""))
        self.phone_var.set(e.get("phone") or "")
        self.dept_var.set(e.get("department", DEPARTMENTS[0]))
        self.pos_var.set(e.get("position", ""))
        self.date_var.set(e.get("join_date") or "")
        self.status_var.set(e.get("status", "Active"))
        self._refresh_preview()

    # ── save ──────────────────────────────────────────────────
    def _save(self):
        name   = self.name_var.get().strip()
        email  = self.email_var.get().strip()
        phone  = self.phone_var.get().strip()
        dept   = self.dept_var.get()
        pos    = self.pos_var.get().strip()
        status = self.status_var.get()
        jdate  = self.date_var.get().strip()

        # Basic validation
        if not name or not email or not pos:
            messagebox.showerror("Validation Error",
                                 "Full Name, Email, and Position are required.",
                                 parent=self)
            return

        if self.emp:
            ok, msg = EmployeeController.update(
                self.emp["id"], name, email, phone, dept, pos, status)
            # Also update join_date
            if ok and jdate:
                try:
                    conn = get_connection()
                    conn.execute("UPDATE employees SET join_date=? WHERE id=?",
                                 (jdate, self.emp["id"]))
                    conn.commit()
                    conn.close()
                except Exception:
                    pass
        else:
            ok, msg = EmployeeController.create(name, email, phone, dept, pos)
            # Store join_date for new employee
            if ok and jdate:
                try:
                    conn = get_connection()
                    emp_row = conn.execute(
                        "SELECT id FROM employees WHERE email=?", (email,)
                    ).fetchone()
                    if emp_row:
                        conn.execute("UPDATE employees SET join_date=? WHERE id=?",
                                     (jdate, emp_row["id"]))
                        conn.commit()
                    conn.close()
                except Exception:
                    pass

        if ok:
            if self.on_save:
                self.on_save(msg)
            self.destroy()
        else:
            messagebox.showerror("Error", msg, parent=self)

    # ── date display helper ───────────────────────────────────
    @staticmethod
    def _fmt_date_display(raw: str) -> str:
        """Convert YYYY-MM-DD → Jan 15, 2023 for the preview tile."""
        import datetime
        raw = raw.strip()
        if not raw or raw == "—":
            return "—"
        try:
            d = datetime.datetime.strptime(raw, "%Y-%m-%d").date()
            return d.strftime("%b %d, %Y")
        except ValueError:
            return raw  # return as-is if format is unexpected