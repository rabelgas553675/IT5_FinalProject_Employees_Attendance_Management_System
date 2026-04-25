"""
views/employee/my_leaves_view.py
Employee self-service leave management — file new requests, view history.
Uses the same CTk / MVC architecture as the rest of AttendPro.
"""

import tkinter as tk
import customtkinter as ctk
from datetime import date
from utils.theme import *
from utils.widgets import (
    make_card, make_btn, make_outline_btn, ScrollableFrame,
)
from controllers.schedule_leave_controller import LeaveController
from models.database import get_connection

LEAVE_TYPES = [
    "Vacation Leave", "Sick Leave", "Personal Leave",
    "Emergency Leave", "Maternity Leave", "Paternity Leave",
]

STATUS_PILL = {
    "Pending":  ("#FEF3C7", ORANGE),
    "Approved": ("#D1FAE5", GREEN),
    "Rejected": ("#FEE2E2", RED),
}


def _get_employee(user):
    """Return the employees row for the logged-in user."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM employees WHERE email = ?", (user["email"],)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


class MyLeavesView(ctk.CTkFrame):
    """Shown to employees — file & track their own leave requests."""

    def __init__(self, parent, user, toast):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user     = user
        self.toast    = toast
        self.employee = _get_employee(user)
        self._build()

    # ── Build layout ──────────────────────────────────────────
    def _build(self):
        # ── TOPBAR ──────────────────────────────────────────────
        topbar = ctk.CTkFrame(self, fg_color="transparent")
        topbar.pack(fill="x", padx=32, pady=(24, 0))

        left = ctk.CTkFrame(topbar, fg_color="transparent")
        left.pack(side="left")
        ctk.CTkLabel(left,
                     text=f"Hello, {self.user['name'].split()[0]} 👋",
                     font=FONT_SMALL, text_color=TEAL).pack(anchor="w")
        ctk.CTkLabel(left, text="My Leaves", font=FONT_TITLE,
                     text_color=TEXT_DARK).pack(anchor="w")

        # User badge (top-right)
        right = ctk.CTkFrame(topbar, fg_color="transparent")
        right.pack(side="right")
        badge = ctk.CTkFrame(right, fg_color=BG_CARD, corner_radius=22,
                              border_width=1, border_color="#DDE8EE", height=38)
        badge.pack(side="right")
        badge.pack_propagate(False)
        av = ctk.CTkFrame(badge, width=28, height=28,
                           fg_color=TEAL, corner_radius=14)
        av.pack(side="left", padx=(5, 0), pady=5)
        av.pack_propagate(False)
        initials = "".join(p[0].upper() for p in self.user["name"].split()[:2])
        ctk.CTkLabel(av, text=initials, font=(FONT_FAMILY, 9, "bold"),
                     text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")
        ctk.CTkLabel(badge, text=self.user["name"].split()[0],
                     font=FONT_SMALL, text_color=TEXT_DARK).pack(
            side="left", padx=(6, 14), pady=5)

        if not self.employee:
            msg = make_card(self)
            msg.pack(pady=60, padx=80)
            ctk.CTkLabel(msg,
                         text="Employee profile not found.\nContact your administrator.",
                         font=FONT_H3, text_color=TEXT_MID,
                         justify="center").pack(padx=40, pady=40)
            return

        # ── STAT CARDS ────────────────────────────────────────
        self._stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self._stats_frame.pack(fill="x", padx=32, pady=(20, 0))
        self._refresh_stats()

        # ── File Request button ───────────────────────────────
        btn_bar = ctk.CTkFrame(self, fg_color="transparent")
        btn_bar.pack(fill="x", padx=32, pady=(14, 0))
        make_btn(btn_bar, "+ File Leave Request",
                 command=self._open_dialog, width=170, height=36).pack(side="right")

        # ── Leave history card ────────────────────────────────
        hist_card = make_card(self)
        hist_card.pack(fill="both", expand=True, padx=32, pady=(14, 24))

        hist_hdr = ctk.CTkFrame(hist_card, fg_color="transparent")
        hist_hdr.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(hist_hdr, text="Leave History", font=FONT_H2,
                     text_color=TEXT_DARK).pack(side="left")
        make_outline_btn(hist_hdr, "⟳  Refresh",
                         command=self._refresh, width=100, height=30).pack(side="right")

        # Column headers
        col_hdr = ctk.CTkFrame(hist_card, fg_color="transparent")
        col_hdr.pack(fill="x", padx=24, pady=(0, 4))
        for txt, w in [("Leave Type", 160), ("Start", 110), ("End", 110),
                       ("Duration", 90), ("Reason", 210), ("Status", 90), ("Filed", 110)]:
            ctk.CTkLabel(col_hdr, text=txt, font=FONT_LABEL,
                         text_color=TEXT_MUTED, width=w, anchor="w").pack(side="left")

        ctk.CTkFrame(hist_card, height=1, fg_color="#E8EEF2").pack(fill="x", padx=16)

        self.hist_scroll = ScrollableFrame(hist_card)
        self.hist_scroll.pack(fill="both", expand=True, padx=4, pady=(0, 8))

        self._refresh()

    # ── Data helpers ──────────────────────────────────────────
    def _get_my_leaves(self):
        if not self.employee:
            return []
        conn = get_connection()
        rows = conn.execute(
            "SELECT * FROM leave_requests WHERE employee_id=? ORDER BY created_at DESC",
            (self.employee["id"],)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def _refresh_stats(self):
        for w in self._stats_frame.winfo_children():
            w.destroy()
        leaves = self._get_my_leaves()
        counts = {"Total": len(leaves), "Pending": 0, "Approved": 0, "Rejected": 0}
        for lv in leaves:
            s = lv.get("status", "")
            if s in counts:
                counts[s] += 1
        for label, val, color in [
            ("Total Requests", counts["Total"],    TEAL),
            ("Pending",        counts["Pending"],   ORANGE),
            ("Approved",       counts["Approved"],  GREEN),
            ("Rejected",       counts["Rejected"],  RED),
        ]:
            card = make_card(self._stats_frame, width=175)
            card.pack_propagate(False)
            card.pack(side="left", padx=(0, 12))
            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=18, pady=16)
            ctk.CTkLabel(inner, text=label, font=FONT_SMALL,
                         text_color=TEXT_MUTED, anchor="w").pack(anchor="w")
            ctk.CTkLabel(inner, text=str(val), font=FONT_STAT,
                         text_color=color, anchor="w").pack(anchor="w", pady=(4, 0))

    # ── Refresh history table ─────────────────────────────────
    def _refresh(self):
        if hasattr(self, "_stats_frame"):
            self._refresh_stats()
        if not hasattr(self, "hist_scroll"):
            return
        for w in self.hist_scroll.winfo_children():
            w.destroy()

        leaves = self._get_my_leaves()
        if not leaves:
            ctk.CTkLabel(self.hist_scroll,
                         text="No leave requests yet. Click '+ File Leave Request' to get started.",
                         font=FONT_BODY, text_color=TEXT_MUTED).pack(pady=36)
            return

        for i, lv in enumerate(leaves):
            self._make_row(i, lv)

    def _make_row(self, index, lv):
        bg = BG_CARD if index % 2 == 0 else BG_ROW_ALT
        row = ctk.CTkFrame(self.hist_scroll, fg_color=bg, corner_radius=0, height=44)
        row.pack(fill="x", padx=8)
        row.pack_propagate(False)

        inner = ctk.CTkFrame(row, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16)

        def cell(text, width, color=TEXT_DARK, bold=False):
            fnt = (FONT_FAMILY, 11, "bold") if bold else FONT_BODY
            ctk.CTkLabel(inner, text=str(text), font=fnt,
                         text_color=color, width=width, anchor="w").pack(side="left")

        try:
            dur = LeaveController.get_duration(lv["start_date"], lv["end_date"])
            dur_txt = f"{dur} day{'s' if dur != 1 else ''}"
        except Exception:
            dur_txt = "—"

        raw_reason = lv.get("reason") or "—"
        reason = raw_reason[:28] + "…" if len(raw_reason) > 28 else raw_reason

        cell(lv.get("leave_type", "—"), 160, TEXT_DARK, bold=True)
        cell(lv.get("start_date",  "—"), 110)
        cell(lv.get("end_date",    "—"), 110)
        cell(dur_txt,                     90)
        cell(reason,                     210, TEXT_MID)

        # Status pill
        status = lv.get("status", "Pending")
        pill_bg, pill_fg = STATUS_PILL.get(status, ("#F0F0F0", TEXT_MUTED))
        pill = ctk.CTkFrame(inner, fg_color=pill_bg, corner_radius=10, width=72, height=24)
        pill.pack(side="left", padx=(0, 10))
        pill.pack_propagate(False)
        ctk.CTkLabel(pill, text=status, font=FONT_BADGE,
                     text_color=pill_fg).place(relx=.5, rely=.5, anchor="center")

        cell(str(lv.get("created_at", "—"))[:10], 110, TEXT_MUTED)

    # ── Open dialog ───────────────────────────────────────────
    def _open_dialog(self):
        FilLeaveDialog(self, employee=self.employee, on_save=self._on_save)

    def _on_save(self, msg):
        self.toast(msg, "success")
        self._refresh()


# ── Leave filing dialog ───────────────────────────────────────
class FilLeaveDialog(ctk.CTkToplevel):
    """Modal dialog for submitting a new leave request."""

    def __init__(self, parent, employee, on_save=None):
        super().__init__(parent)
        self.employee = employee
        self.on_save  = on_save
        self.title("File Leave Request")
        self.geometry("460x440")
        self.resizable(False, False)
        self.grab_set()
        self.configure(fg_color=BG_WHITE)
        self._build()

    def _build(self):
        pad = ctk.CTkFrame(self, fg_color="transparent")
        pad.pack(fill="both", expand=True, padx=28, pady=24)

        ctk.CTkLabel(pad, text="File Leave Request",
                     font=FONT_H2, text_color=TEXT_DARK).pack(anchor="w", pady=(0, 16))

        def lbl(t):
            ctk.CTkLabel(pad, text=t, font=FONT_LABEL,
                         text_color=TEXT_MID, anchor="w").pack(fill="x")

        lbl("Leave Type")
        self.type_var = tk.StringVar(value=LEAVE_TYPES[0])
        ctk.CTkOptionMenu(pad, values=LEAVE_TYPES, variable=self.type_var,
                          height=32, fg_color=BG_INPUT, button_color=TEAL,
                          button_hover_color=TEAL_DARK,
                          font=FONT_BODY, corner_radius=8).pack(fill="x", pady=(3, 12))

        # Date row
        date_row = ctk.CTkFrame(pad, fg_color="transparent")
        date_row.pack(fill="x", pady=(0, 4))
        today_str = str(date.today())
        for side, lt, attr, default in [
            ("left",  "Start Date (YYYY-MM-DD)", "start_var", today_str),
            ("right", "End Date (YYYY-MM-DD)",   "end_var",   today_str),
        ]:
            f = ctk.CTkFrame(date_row, fg_color="transparent")
            f.pack(side=side, fill="x", expand=True,
                   padx=(0, 6) if side == "left" else (6, 0))
            ctk.CTkLabel(f, text=lt, font=FONT_LABEL, text_color=TEXT_MID).pack(anchor="w")
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            entry = ctk.CTkEntry(f, textvariable=var, fg_color=BG_INPUT,
                                  border_color=BORDER, border_width=1,
                                  text_color=TEXT_DARK, font=FONT_BODY, corner_radius=8)
            entry.pack(fill="x", pady=(3, 0))
            entry.bind("<KeyRelease>", self._update_duration)

        # Live duration
        self.dur_lbl = ctk.CTkLabel(pad, text="Duration: —",
                                     font=FONT_SMALL, text_color=TEAL)
        self.dur_lbl.pack(anchor="w", pady=(6, 4))

        lbl("Reason (optional)")
        self.reason_box = ctk.CTkTextbox(pad, height=72, fg_color=BG_INPUT,
                                          font=FONT_BODY, corner_radius=8,
                                          border_width=1, border_color=BORDER)
        self.reason_box.pack(fill="x", pady=(3, 12))

        ctk.CTkLabel(pad, text="ℹ  Your request will be reviewed by an administrator.",
                     font=FONT_TINY, text_color=TEXT_MUTED, anchor="w").pack(anchor="w", pady=(0, 14))

        btn_row = ctk.CTkFrame(pad, fg_color="transparent")
        btn_row.pack(fill="x")
        make_outline_btn(btn_row, "Cancel", command=self.destroy).pack(side="left")
        make_btn(btn_row, "Submit Request", command=self._submit).pack(side="right")

    def _update_duration(self, _=None):
        try:
            s = date.fromisoformat(self.start_var.get().strip())
            e = date.fromisoformat(self.end_var.get().strip())
            days = (e - s).days + 1
            if days < 1:
                self.dur_lbl.configure(
                    text="⚠ End date must be on or after start date", text_color=RED)
            else:
                self.dur_lbl.configure(
                    text=f"Duration: {days} day{'s' if days != 1 else ''}", text_color=TEAL)
        except ValueError:
            self.dur_lbl.configure(text="Duration: — (use YYYY-MM-DD)", text_color=TEXT_MUTED)

    def _submit(self):
        start_str = self.start_var.get().strip()
        end_str   = self.end_var.get().strip()
        reason    = self.reason_box.get("1.0", "end").strip()

        try:
            s = date.fromisoformat(start_str)
            e = date.fromisoformat(end_str)
        except ValueError:
            tk.messagebox.showerror(
                "Invalid Date", "Enter dates as YYYY-MM-DD (e.g. 2026-06-10)", parent=self)
            return

        if e < s:
            tk.messagebox.showerror(
                "Invalid Range", "End date must be on or after the start date.", parent=self)
            return

        ok, msg = LeaveController.create(
            self.employee["id"], self.type_var.get(), start_str, end_str, reason
        )
        if ok:
            if self.on_save:
                self.on_save(msg)
            self.destroy()
        else:
            tk.messagebox.showerror("Error", msg, parent=self)
