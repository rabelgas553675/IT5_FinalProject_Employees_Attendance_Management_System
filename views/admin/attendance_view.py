"""
Views - Attendance
Employee self-service page redesigned to match AttendPro screenshots:
- Large live clock card
- Time-in / Time-out status display matching the web version
- History table styled consistently
"""

import tkinter as tk
import customtkinter as ctk
from datetime import date, datetime
from utils.theme import *
from utils.widgets import make_card, make_btn, make_danger_btn, ScrollableFrame
from controllers.attendance_controller import AttendanceController
from models.database import get_connection


class AttendanceView(ctk.CTkFrame):

    def __init__(self, parent, user, toast):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user     = user
        self.toast    = toast
        self.employee = self._get_employee()
        self._clock_running = True
        self._build()
        if self.employee:
            self._load_today()
            self._load_history()
            self._tick_clock()

    # ─────────────────────────────────────────────────────────────
    def _get_employee(self):
        conn = get_connection()
        emp  = conn.execute(
            "SELECT * FROM employees WHERE email=?", (self.user['email'],)
        ).fetchone()
        conn.close()
        return dict(emp) if emp else None

    # ─────────────────────────────────────────────────────────────
    def _build(self):
        # ── TOPBAR ──────────────────────────────────────────────
        topbar = ctk.CTkFrame(self, fg_color="transparent")
        topbar.pack(fill="x", padx=32, pady=(24, 0))

        left = ctk.CTkFrame(topbar, fg_color="transparent")
        left.pack(side="left")
        h = datetime.now().hour
        greet = "Good morning" if h < 12 else "Good afternoon" if h < 17 else "Good evening"
        ctk.CTkLabel(left,
                     text=f"{greet}, {self.user['name'].split()[0]} 👋",
                     font=FONT_SMALL, text_color=TEAL).pack(anchor="w")
        ctk.CTkLabel(left, text="My Attendance", font=FONT_TITLE,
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
        initials = ''.join(p[0].upper() for p in self.user['name'].split()[:2])
        ctk.CTkLabel(av, text=initials, font=(FONT_FAMILY, 9, "bold"),
                     text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")
        ctk.CTkLabel(badge, text=self.user['name'].split()[0],
                     font=FONT_SMALL, text_color=TEXT_DARK).pack(
            side="left", padx=(6, 14), pady=5)

        if not self.employee:
            msg_card = make_card(self)
            msg_card.pack(pady=60, padx=80)
            ctk.CTkLabel(msg_card,
                         text="👤  Employee profile not found.\nContact your administrator.",
                         font=FONT_H3, text_color=TEXT_MID,
                         justify="center").pack(padx=40, pady=40)
            return

        # ── TOP ROW: Clock card + Summary card ──────────────────
        top_row = ctk.CTkFrame(self, fg_color="transparent")
        top_row.pack(fill="x", padx=32, pady=(22, 0))

        # Clock card
        clock_card = make_card(top_row, width=400, height=280)
        clock_card.pack(side="left", padx=(0, 18))
        clock_card.pack_propagate(False)
        self._build_clock_card(clock_card)

        # Summary card
        summary_card = make_card(top_row)
        summary_card.pack(side="left", fill="both", expand=True)
        self._build_summary_card(summary_card)

        # ── HISTORY TABLE ────────────────────────────────────────
        hist_card = make_card(self)
        hist_card.pack(fill="both", expand=True, padx=32, pady=(18, 24))

        # Header
        hist_hdr = ctk.CTkFrame(hist_card, fg_color="transparent")
        hist_hdr.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(hist_hdr, text="Attendance History", font=FONT_H2,
                     text_color=TEXT_DARK).pack(side="left")

        # Column headers
        col_hdr = ctk.CTkFrame(hist_card, fg_color="transparent")
        col_hdr.pack(fill="x", padx=24, pady=(0, 4))
        for txt, w in [("Date",130),("Time In",120),("Time Out",120),("Hours",90),("Status",120)]:
            ctk.CTkLabel(col_hdr, text=txt, font=FONT_LABEL,
                         text_color=TEXT_MUTED, width=w, anchor="w").pack(side="left")

        ctk.CTkFrame(hist_card, height=1, fg_color="#E8EEF2").pack(fill="x", padx=16)

        self.hist_scroll = ScrollableFrame(hist_card)
        self.hist_scroll.pack(fill="both", expand=True, padx=4, pady=(0, 8))

    # ─────────────────────────────────────────────────────────────
    def _build_clock_card(self, parent):
        """Clock display centered inside the card."""
        inner = ctk.CTkFrame(parent, fg_color="transparent")
        inner.place(relx=.5, rely=.5, anchor="center")

        ctk.CTkLabel(inner, text="Current Time", font=FONT_SMALL,
                     text_color=TEXT_MID).pack()

        self.clock_lbl = ctk.CTkLabel(inner, text="--:--:--",
                                       font=(FONT_FAMILY, 46, "bold"),
                                       text_color=TEXT_DARK)
        self.clock_lbl.pack(pady=(6, 2))

        self.date_lbl = ctk.CTkLabel(inner, text="",
                                      font=FONT_SMALL, text_color=TEXT_MUTED)
        self.date_lbl.pack(pady=(0, 18))

        # TIME IN / TIME OUT / STATUS mini-display
        status_row = ctk.CTkFrame(inner, fg_color="transparent")
        status_row.pack(pady=(0, 18))

        self.lbl_in     = self._mini_display(status_row, "TIME IN",  "—")
        self.lbl_out    = self._mini_display(status_row, "TIME OUT", "—")
        self.lbl_status = self._mini_display(status_row, "STATUS",   "—")

        # Buttons
        btn_row = ctk.CTkFrame(inner, fg_color="transparent")
        btn_row.pack()

        self.btn_in = make_btn(btn_row, "→  Time In",
                                command=self._do_time_in,
                                width=148, height=42,
                                font=(FONT_FAMILY, 12, "bold"))
        self.btn_in.pack(side="left", padx=(0, 10))

        self.btn_out = ctk.CTkButton(btn_row, text="←  Time Out",
                                      command=self._do_time_out,
                                      fg_color=RED, hover_color="#DC2626",
                                      text_color=TEXT_WHITE,
                                      font=(FONT_FAMILY, 12, "bold"),
                                      width=148, height=42, corner_radius=8)
        self.btn_out.pack(side="left")

    def _mini_display(self, parent, label, value):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(side="left", padx=14)
        ctk.CTkLabel(f, text=label, font=FONT_TINY,
                     text_color=TEXT_MUTED).pack()
        lbl = ctk.CTkLabel(f, text=value,
                            font=(FONT_FAMILY, 13, "bold"), text_color=TEAL)
        lbl.pack(pady=(2, 0))
        return lbl

    # ─────────────────────────────────────────────────────────────
    def _build_summary_card(self, parent):
        """Employee info + today's summary."""
        ctk.CTkLabel(parent, text="Today's Summary", font=FONT_H2,
                     text_color=TEXT_DARK).pack(anchor="w", padx=22, pady=(18, 14))

        self.summary_frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.summary_frame.pack(fill="both", expand=True, padx=22, pady=(0, 18))

    def _refresh_summary(self):
        """Rebuild the summary rows inside the summary card."""
        for w in self.summary_frame.winfo_children():
            w.destroy()

        rec = getattr(self, 'today_record', None)
        hours = rec['hours_worked'] if rec and rec.get('hours_worked') else None
        status = rec['status'] if rec else "—"

        items = [
            ("Employee",    self.employee['name'],       TEXT_DARK),
            ("Department",  self.employee['department'], TEXT_MID),
            ("Position",    self.employee['position'],   TEXT_MID),
            ("Date",        str(date.today()),            TEXT_MID),
            ("Status",      status,                       {"Present": GREEN,
                                                           "Late": ORANGE,
                                                           "Absent": RED}.get(status, TEXT_MID)),
            ("Hours Worked",f"{hours:.1f}h" if hours else "—", TEAL),
        ]
        for lbl, val, col in items:
            row = ctk.CTkFrame(self.summary_frame, fg_color="transparent")
            row.pack(fill="x", pady=5)

            ctk.CTkLabel(row, text=lbl + ":", font=FONT_SMALL,
                         text_color=TEXT_MUTED, width=120,
                         anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=val, font=(FONT_FAMILY, 11, "bold"),
                         text_color=col, anchor="w").pack(side="left")

    # ─────────────────────────────────────────────────────────────
    def _load_today(self):
        conn = get_connection()
        rec = conn.execute(
            "SELECT * FROM attendance WHERE employee_id=? AND date=?",
            (self.employee['id'], str(date.today()))
        ).fetchone()
        conn.close()
        self.today_record = dict(rec) if rec else None

        t_in   = self.today_record['time_in']  if self.today_record else None
        t_out  = self.today_record['time_out'] if self.today_record else None
        status = self.today_record['status']   if self.today_record else "—"

        self.lbl_in.configure(text=t_in or "—")
        self.lbl_out.configure(text=t_out or "—")

        s_col = {"Present": GREEN, "Late": ORANGE, "Absent": RED}.get(status, TEXT_MID)
        self.lbl_status.configure(text=status, text_color=s_col)

        # Button states
        can_in  = not (t_in and not t_out)
        can_out = bool(t_in and not t_out)
        self.btn_in.configure(
            state="normal" if can_in else "disabled",
            fg_color=TEAL if can_in else "#B0C4C4"
        )
        self.btn_out.configure(
            state="normal" if can_out else "disabled",
            fg_color=RED if can_out else "#C4AAAA"
        )
        self._refresh_summary()

    # ─────────────────────────────────────────────────────────────
    def _load_history(self):
        records = AttendanceController.get_employee_history(self.employee['id'])

        for w in self.hist_scroll.winfo_children():
            w.destroy()

        if not records:
            ctk.CTkLabel(self.hist_scroll, text="No history yet.",
                         font=FONT_BODY, text_color=TEXT_MUTED).pack(pady=24)
            return

        for i, r in enumerate(records):
            bg = BG_CARD if i % 2 == 0 else BG_ROW_ALT
            row = ctk.CTkFrame(self.hist_scroll, fg_color=bg,
                                corner_radius=0, height=40)
            row.pack(fill="x", padx=8)
            row.pack_propagate(False)

            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=16, pady=0)

            def cell(t, w, col=TEXT_DARK):
                ctk.CTkLabel(inner, text=t, font=FONT_BODY,
                             text_color=col, width=w, anchor="w").pack(side="left")

            cell(r['date'],              130)
            cell(r['time_in']  or "—",  120)
            cell(r['time_out'] or "—",  120)
            hrs = f"{r['hours_worked']:.1f}h" if r['hours_worked'] else "—"
            cell(hrs, 90)

            # Status pill
            status = r['status']
            pill_bg = {"Present":"#D1FAE5","Late":"#FEF3C7","Absent":"#FEE2E2"}.get(status,"#F0F0F0")
            pill_fg = {"Present": GREEN, "Late": ORANGE, "Absent": RED}.get(status, TEXT_MUTED)
            pill = ctk.CTkFrame(inner, fg_color=pill_bg, corner_radius=10,
                                 width=66, height=22)
            pill.pack(side="left")
            pill.pack_propagate(False)
            ctk.CTkLabel(pill, text=status, font=FONT_BADGE,
                         text_color=pill_fg).place(relx=.5, rely=.5, anchor="center")

    # ─────────────────────────────────────────────────────────────
    def _do_time_in(self):
        ok, msg = AttendanceController.time_in(self.employee['id'])
        self.toast(msg, "success" if ok else "error")
        self._load_today()
        self._load_history()

    def _do_time_out(self):
        ok, msg = AttendanceController.time_out(self.employee['id'])
        self.toast(msg, "success" if ok else "error")
        self._load_today()
        self._load_history()

    # ─────────────────────────────────────────────────────────────
    def _tick_clock(self):
        if not self._clock_running:
            return
        try:
            now = datetime.now()
            self.clock_lbl.configure(text=now.strftime("%H:%M:%S"))
            self.date_lbl.configure(text=now.strftime("%A, %B %d, %Y"))
            self.after(1000, self._tick_clock)
        except Exception:
            pass

    def destroy(self):
        self._clock_running = False
        super().destroy()