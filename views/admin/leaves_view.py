"""
views/leaves_view.py
Leave requests — full-width Approve/Reject, status badge pinned top-right.
"""

import tkinter as tk
import customtkinter as ctk
from utils.theme import *
from utils.widgets import (
    make_card, make_stat_card, make_btn, make_danger_btn,
    make_outline_btn, make_entry, ScrollableFrame,
)
from views.main_window import build_topbar
from controllers.schedule_leave_controller import LeaveController
from controllers.employee_controller import EmployeeController

LEAVE_TYPES = [
    "Vacation Leave", "Sick Leave", "Personal Leave",
    "Emergency Leave", "Maternity Leave", "Paternity Leave",
]

STATUS_CFG = {
    "Pending":  (ORANGE, TEXT_WHITE),
    "Approved": (TEAL,   TEXT_WHITE),
    "Rejected": (RED,    TEXT_WHITE),
}

AVATAR_COLORS = [TEAL, BLUE, PURPLE, ORANGE, "#22C55E", "#EC4899"]

def _avatar_color(name: str) -> str:
    return AVATAR_COLORS[sum(ord(c) for c in name) % len(AVATAR_COLORS)]


class LeavesView(ctk.CTkFrame):

    def __init__(self, parent, user, toast):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user = user
        self.toast = toast
        self._leaves = []
        self._build()
        self._load()

    def _build(self):
        build_topbar(self, "Manage Requests 🌴", "Leave Requests")

        # Stats
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=28, pady=(16, 0))
        s = LeaveController.get_stats()
        self.st_pending  = make_stat_card(stats, "Pending",  s["Pending"],  ORANGE, 190)
        self.st_approved = make_stat_card(stats, "Approved", s["Approved"], TEAL,   190)
        self.st_rejected = make_stat_card(stats, "Rejected", s["Rejected"], RED,    190)
        for c in (self.st_pending, self.st_approved, self.st_rejected):
            c.pack(side="left", padx=(0, 12))

        # Add button row
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=28, pady=(14, 0))
        make_btn(btn_row, "+ Add Leave Request",
                 command=self._open_add, width=165, height=36).pack(side="right")

        self.scroll = ScrollableFrame(self, fg_color=BG_MAIN)
        self.scroll.pack(fill="both", expand=True, padx=28, pady=(12, 20))

    def _load(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        self._leaves = LeaveController.get_all()
        if not self._leaves:
            ctk.CTkLabel(self.scroll, text="No leave requests found.",
                         font=FONT_BODY, text_color=TEXT_MUTED).pack(pady=40)
            return
        for lv in self._leaves:
            self._make_leave_card(self.scroll, lv)
        self._refresh_stats()

    def _make_leave_card(self, parent, lv):
        card = make_card(parent)
        card.pack(fill="x", pady=(0, 12))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)

        # ── Header: avatar + name/dept + status badge top-right ──
        hdr = ctk.CTkFrame(inner, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 14))

        col = _avatar_color(lv.get("emp_name", ""))
        av = ctk.CTkFrame(hdr, width=40, height=40,
                          fg_color=col, corner_radius=10)
        av.pack(side="left")
        av.pack_propagate(False)
        ctk.CTkLabel(av, text="🗓", font=(FONT_FAMILY, 15),
                     text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")

        name_block = ctk.CTkFrame(hdr, fg_color="transparent")
        name_block.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(name_block, text=lv.get("emp_name", "—"), font=FONT_H3,
                     text_color=TEXT_DARK).pack(anchor="w")
        ctk.CTkLabel(name_block, text=lv.get("department", "—"), font=FONT_SMALL,
                     text_color=TEXT_MID).pack(anchor="w")

        # Status badge — pinned to top-right
        status = lv.get("status", "Pending")
        fg, tc = STATUS_CFG.get(status, (TEXT_MUTED, TEXT_WHITE))
        ctk.CTkLabel(hdr, text=status, font=FONT_BADGE,
                     fg_color=fg, text_color=tc,
                     corner_radius=10, width=72, height=24).pack(
                         side="right", anchor="n")

        # ── Meta row ──
        meta = ctk.CTkFrame(inner, fg_color="transparent")
        meta.pack(fill="x", pady=(0, 10))

        try:
            dur = LeaveController.get_duration(lv["start_date"], lv["end_date"])
            dur_txt = f"{dur} day{'s' if dur != 1 else ''}"
        except Exception:
            dur_txt = "—"

        for lbl, val in [
            ("Leave Type", lv.get("leave_type", "—")),
            ("Start Date", lv.get("start_date", "—")),
            ("End Date",   lv.get("end_date",   "—")),
            ("Duration",   dur_txt),
        ]:
            f = ctk.CTkFrame(meta, fg_color="transparent")
            f.pack(side="left", padx=(0, 30))
            ctk.CTkLabel(f, text=lbl, font=FONT_TINY,
                         text_color=TEXT_MUTED).pack(anchor="w")
            ctk.CTkLabel(f, text=str(val), font=(FONT_FAMILY, 11, "bold"),
                         text_color=TEXT_DARK).pack(anchor="w", pady=(2, 0))

        # ── Reason box ──
        if lv.get("reason"):
            rbox = ctk.CTkFrame(inner, fg_color=BG_INPUT, corner_radius=10)
            rbox.pack(fill="x", pady=(0, 12))
            ctk.CTkLabel(rbox, text="Reason", font=FONT_TINY,
                         text_color=TEXT_MUTED, anchor="w").pack(
                             anchor="w", padx=12, pady=(8, 0))
            ctk.CTkLabel(rbox, text=lv["reason"], font=FONT_BODY,
                         text_color=TEXT_DARK, anchor="w",
                         wraplength=660).pack(anchor="w", padx=12, pady=(2, 8))

        # ── Full-width Approve / Reject (only for Pending) ──
        if status == "Pending":
            acts = ctk.CTkFrame(inner, fg_color="transparent")
            acts.pack(fill="x")
            make_btn(acts, "✓  Approve",
                     command=lambda lid=lv["id"]: self._approve(lid),
                     height=40).pack(side="left", fill="x", expand=True, padx=(0, 10))
            make_danger_btn(acts, "✕  Reject",
                            command=lambda lid=lv["id"]: self._reject(lid),
                            height=40).pack(side="left", fill="x", expand=True)

    def _approve(self, leave_id):
        ok, msg = LeaveController.approve(leave_id)
        self.toast(msg, "success" if ok else "error")
        self._load()

    def _reject(self, leave_id):
        ok, msg = LeaveController.reject(leave_id)
        self.toast(msg, "success" if ok else "error")
        self._load()

    def _open_add(self):
        employees = EmployeeController.get_all()
        LeaveDialog(self, employees=employees, on_save=self._on_save)

    def _on_save(self, msg):
        self.toast(msg, "success")
        self._load()

    def _refresh_stats(self):
        s = LeaveController.get_stats()
        _update_stat(self.st_pending,  s["Pending"])
        _update_stat(self.st_approved, s["Approved"])
        _update_stat(self.st_rejected, s["Rejected"])


# ── Add-leave dialog ──────────────────────────────────────────
class LeaveDialog(ctk.CTkToplevel):

    def __init__(self, parent, employees=None, on_save=None):
        super().__init__(parent)
        self.employees = employees or []
        self.on_save = on_save
        self.title("New Leave Request")
        self.geometry("420x380")
        self.resizable(False, False)
        self.grab_set()
        self.configure(fg_color=BG_WHITE)
        self._build()

    def _build(self):
        pad = ctk.CTkFrame(self, fg_color="transparent")
        pad.pack(fill="both", expand=True, padx=24, pady=20)

        ctk.CTkLabel(pad, text="New Leave Request",
                     font=FONT_H2, text_color=TEXT_DARK).pack(anchor="w", pady=(0, 14))

        def lbl(t):
            ctk.CTkLabel(pad, text=t, font=FONT_LABEL,
                         text_color=TEXT_MID, anchor="w").pack(fill="x")

        lbl("Employee")
        emp_names = [f"{e['name']} – {e['department']}" for e in self.employees]
        self.emp_var = tk.StringVar(value=emp_names[0] if emp_names else "")
        ctk.CTkOptionMenu(pad, values=emp_names or ["(none)"],
                          variable=self.emp_var, height=32,
                          fg_color=BG_INPUT, button_color=TEAL,
                          font=FONT_BODY, corner_radius=8).pack(fill="x", pady=(3, 10))

        lbl("Leave Type")
        self.type_var = tk.StringVar(value=LEAVE_TYPES[0])
        ctk.CTkOptionMenu(pad, values=LEAVE_TYPES, variable=self.type_var,
                          height=32, fg_color=BG_INPUT, button_color=TEAL,
                          font=FONT_BODY, corner_radius=8).pack(fill="x", pady=(3, 10))

        date_row = ctk.CTkFrame(pad, fg_color="transparent")
        date_row.pack(fill="x", pady=(0, 10))
        for side, lt, attr, default in [
            ("left",  "Start Date", "start_var", "2026-05-01"),
            ("right", "End Date",   "end_var",   "2026-05-05"),
        ]:
            f = ctk.CTkFrame(date_row, fg_color="transparent")
            f.pack(side=side, fill="x", expand=True,
                   padx=(0, 6) if side == "left" else (6, 0))
            ctk.CTkLabel(f, text=lt, font=FONT_LABEL,
                         text_color=TEXT_MID).pack(anchor="w")
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            make_entry(f, textvariable=var, placeholder="YYYY-MM-DD").pack(
                fill="x", pady=(3, 0))

        lbl("Reason (optional)")
        self.reason_text = ctk.CTkTextbox(pad, height=60, fg_color=BG_INPUT,
                                          font=FONT_BODY, corner_radius=8,
                                          border_width=1, border_color=BORDER)
        self.reason_text.pack(fill="x", pady=(3, 14))

        btn_row = ctk.CTkFrame(pad, fg_color="transparent")
        btn_row.pack(fill="x")
        make_outline_btn(btn_row, "Cancel", command=self.destroy).pack(side="left")
        make_btn(btn_row, "Submit", command=self._save).pack(side="right")

    def _save(self):
        names = [f"{e['name']} – {e['department']}" for e in self.employees]
        try:
            idx = names.index(self.emp_var.get())
        except ValueError:
            tk.messagebox.showerror("Error", "Select an employee.", parent=self)
            return
        emp_id = self.employees[idx]["id"]
        reason = self.reason_text.get("1.0", "end").strip()
        ok, msg = LeaveController.create(
            emp_id, self.type_var.get(),
            self.start_var.get(), self.end_var.get(), reason)
        if ok:
            if self.on_save:
                self.on_save(msg)
            self.destroy()
        else:
            tk.messagebox.showerror("Error", msg, parent=self)


def _update_stat(card, value):
    for w in card.winfo_children():
        for ww in w.winfo_children():
            if isinstance(ww, ctk.CTkLabel) and ww.cget("font") == FONT_STAT:
                ww.configure(text=str(value))
                return