"""
Views - Dashboard
Admin dashboard redesigned to match AttendPro screenshots:
- Stat cards with colored dot indicators + progress bars
- Per-row "Mark Present" / "Check Out" buttons (no selection needed)
- Clean topbar with search, bell notification dot, user badge
"""

import tkinter as tk
import customtkinter as ctk
from datetime import date, datetime
from utils.theme import *
from utils.widgets import make_card, make_btn, make_outline_btn, ScrollableFrame
from controllers.attendance_controller import AttendanceController


class StatCard(ctk.CTkFrame):
    """
    Matches screenshot stat card:
    - Label + colored dot in top area
    - Large bold number in accent color
    - Thin progress bar at bottom
    """
    def __init__(self, parent, label, accent, width=280, **kw):
        super().__init__(parent, fg_color=BG_CARD, corner_radius=16,
                         border_width=1, border_color="#DDE8EE",
                         width=width, height=116, **kw)
        self.pack_propagate(False)
        self._accent = accent

        dot_bg = {TEAL: "#D8F4F4", ORANGE: "#FEF3C7", RED: "#FEE2E2"}.get(accent, "#E8F4F8")

        # Top: label (left) + dot (right)
        ctk.CTkLabel(self, text=label, font=FONT_SMALL,
                     text_color=TEXT_MID).place(x=20, y=18)

        dot_ring = ctk.CTkFrame(self, width=42, height=42,
                                 fg_color=dot_bg, corner_radius=21)
        dot_ring.place(relx=1.0, x=-16, y=14, anchor="ne")
        dot_ring.pack_propagate(False)
        inner_dot = ctk.CTkFrame(dot_ring, width=14, height=14,
                                  fg_color=accent, corner_radius=7)
        inner_dot.place(relx=.5, rely=.5, anchor="center")

        # Big number
        self.val_lbl = ctk.CTkLabel(self, text="—", font=FONT_STAT,
                                     text_color=accent)
        self.val_lbl.place(x=20, y=44)

        # Progress bar canvas (bottom)
        self.bar_canvas = tk.Canvas(self, height=5, bg=BG_CARD,
                                     highlightthickness=0)
        self.bar_canvas.place(x=18, rely=1.0, y=-16, relwidth=1.0,
                               anchor="sw", width=-36)

    def set_value(self, value, pct=0.0):
        """Update the number and redraw the progress bar."""
        self.val_lbl.configure(text=str(value))
        self.after(10, lambda: self._draw_bar(pct))

    def _draw_bar(self, pct):
        self.bar_canvas.delete("all")
        self.update_idletasks()
        W = self.bar_canvas.winfo_width()
        if W < 2:
            W = 220
        # Track
        self.bar_canvas.create_rectangle(0, 0, W, 5,
                                          fill="#E8EEF2", outline="")
        # Fill
        filled = max(int(W * min(pct, 1.0)), 0)
        if filled > 0:
            self.bar_canvas.create_rectangle(0, 0, filled, 5,
                                              fill=self._accent, outline="")


class DashboardView(ctk.CTkFrame):

    def __init__(self, parent, user, toast):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user   = user
        self.toast  = toast
        self.selected_date = str(date.today())
        self._record_data  = []
        self._build()
        self._load_data()

    # ─────────────────────────────────────────────────────────────
    def _build(self):

        # ── TOPBAR ──────────────────────────────────────────────
        topbar = ctk.CTkFrame(self, fg_color="transparent")
        topbar.pack(fill="x", padx=32, pady=(24, 0))

        left = ctk.CTkFrame(topbar, fg_color="transparent")
        left.pack(side="left")
        h = datetime.now().hour
        greet = "Good morning" if h < 12 else "Good afternoon" if h < 17 else "Good evening"
        ctk.CTkLabel(left, text=f"{greet}, {self.user['name'].split()[0]} 👋",
                     font=FONT_SMALL, text_color=TEAL).pack(anchor="w")
        ctk.CTkLabel(left, text="Dashboard", font=FONT_TITLE,
                     text_color=TEXT_DARK).pack(anchor="w")

        right = ctk.CTkFrame(topbar, fg_color="transparent")
        right.pack(side="right")
        self._make_topbar_right(right)

        # ── STAT CARDS ──────────────────────────────────────────
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=32, pady=(20, 0))

        self.card_present = StatCard(stats, "Present", TEAL)
        self.card_late    = StatCard(stats, "Late",    ORANGE)
        self.card_absent  = StatCard(stats, "Absent",  RED)
        for c in (self.card_present, self.card_late, self.card_absent):
            c.pack(side="left", padx=(0, 16), fill="x", expand=True)

        # ── LOG CARD ────────────────────────────────────────────
        log_card = make_card(self)
        log_card.pack(fill="both", expand=True, padx=32, pady=(20, 24))

        # Header
        hdr = ctk.CTkFrame(log_card, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(18, 10))

        ctk.CTkLabel(hdr, text="Attendance Log", font=FONT_H2,
                     text_color=TEXT_DARK).pack(side="left")

        ctrl = ctk.CTkFrame(hdr, fg_color="transparent")
        ctrl.pack(side="right")

        # Date field
        self.date_var = tk.StringVar(value=self.selected_date)
        date_e = ctk.CTkEntry(ctrl, textvariable=self.date_var,
                               width=128, height=32, fg_color=BG_INPUT,
                               border_color="#C8DCE8", border_width=1,
                               font=FONT_SMALL, corner_radius=8,
                               text_color=TEXT_DARK)
        date_e.pack(side="left", padx=(0, 8))
        date_e.bind("<Return>", lambda e: self._load_data())

        # Filter
        self.filter_var = tk.StringVar(value="All")
        ctk.CTkOptionMenu(ctrl, values=["All","Present","Late","Absent"],
                          variable=self.filter_var,
                          width=100, height=32,
                          fg_color=BG_INPUT, button_color=TEAL,
                          button_hover_color=TEAL_DARK,
                          text_color=TEXT_DARK, font=FONT_SMALL,
                          corner_radius=8,
                          command=lambda _: self._load_data()
                          ).pack(side="left", padx=(0, 8))

        make_outline_btn(ctrl, "⟳  Refresh", command=self._load_data,
                         width=92, height=32).pack(side="left", padx=(0, 8))
        make_btn(ctrl, "↓  Export", command=self._export,
                 width=88, height=32, font=FONT_SMALL).pack(side="left")

        # ── COLUMN HEADERS ──────────────────────────────────────
        col_hdr = ctk.CTkFrame(log_card, fg_color="transparent")
        col_hdr.pack(fill="x", padx=24, pady=(4, 4))

        cols = [("Employee",180),("Department",140),("Check In",100),
                ("Check Out",100),("Hours",80),("Status",200)]
        for txt, w in cols:
            ctk.CTkLabel(col_hdr, text=txt, font=FONT_LABEL,
                         text_color=TEXT_MUTED, width=w,
                         anchor="w").pack(side="left")

        ctk.CTkFrame(log_card, height=1, fg_color="#E8EEF2").pack(fill="x", padx=16)

        # ── ROWS (scrollable) ───────────────────────────────────
        self.rows_scroll = ScrollableFrame(log_card)
        self.rows_scroll.pack(fill="both", expand=True, padx=4, pady=(0, 8))

    # ─────────────────────────────────────────────────────────────
    def _make_topbar_right(self, parent):
        """Search + Bell (with red dot) + User badge."""

        # Search button
        sb = ctk.CTkFrame(parent, width=38, height=38, fg_color=BG_CARD,
                           corner_radius=19, border_width=1, border_color="#DDE8EE")
        sb.pack(side="left", padx=(0, 8))
        sb.pack_propagate(False)
        ctk.CTkLabel(sb, text="🔍", font=(FONT_FAMILY, 13)).place(
            relx=.5, rely=.5, anchor="center")

        # Bell + red notification dot
        bb = ctk.CTkFrame(parent, width=38, height=38, fg_color=BG_CARD,
                           corner_radius=19, border_width=1, border_color="#DDE8EE")
        bb.pack(side="left", padx=(0, 12))
        bb.pack_propagate(False)
        ctk.CTkLabel(bb, text="🔔", font=(FONT_FAMILY, 12)).place(
            relx=.5, rely=.5, anchor="center")
        red_dot = ctk.CTkFrame(bb, width=9, height=9,
                                fg_color=RED, corner_radius=5)
        red_dot.place(relx=0.62, rely=0.1)

        # User badge pill
        badge = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=22,
                              border_width=1, border_color="#DDE8EE", height=38)
        badge.pack(side="left")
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

    # ─────────────────────────────────────────────────────────────
    def _load_data(self):
        d = self.date_var.get().strip()
        if d:
            self.selected_date = d

        flt     = self.filter_var.get()
        summary = AttendanceController.get_summary(self.selected_date)
        present = summary.get('Present', 0)
        late    = summary.get('Late',    0)
        absent  = summary.get('Absent',  0)
        total   = max(present + late + absent, 1)

        self.card_present.set_value(present, present / total)
        self.card_late.set_value(late,    late    / total)
        self.card_absent.set_value(absent,  absent  / total)

        # Clear old rows
        for w in self.rows_scroll.winfo_children():
            w.destroy()

        records = AttendanceController.get_records(self.selected_date, flt)
        self._record_data = records

        if not records:
            ctk.CTkLabel(self.rows_scroll,
                         text="No records found for this date.",
                         font=FONT_BODY, text_color=TEXT_MUTED).pack(pady=36)
            return

        for i, rec in enumerate(records):
            self._make_row(i, rec)

    # ─────────────────────────────────────────────────────────────
    def _make_row(self, index, rec):
        """One table row with inline Mark Present / Check Out button."""
        bg = BG_CARD if index % 2 == 0 else BG_ROW_ALT

        row = ctk.CTkFrame(self.rows_scroll, fg_color=bg,
                            corner_radius=0, height=44)
        row.pack(fill="x", padx=8, pady=0)
        row.pack_propagate(False)

        # Separator line between rows
        if index > 0:
            ctk.CTkFrame(self.rows_scroll, height=1,
                          fg_color="#EEF3F6").pack(fill="x", padx=16)

        inner = ctk.CTkFrame(row, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=0)

        def cell(text, width, color=TEXT_DARK, bold=False):
            fnt = (FONT_FAMILY, 11, "bold") if bold else FONT_BODY
            ctk.CTkLabel(inner, text=text, font=fnt,
                         text_color=color, width=width,
                         anchor="w").pack(side="left")

        cell(rec['emp_name'],      180, TEXT_DARK, bold=True)
        cell(rec['department'],    140, TEXT_MID)
        cell(rec['time_in']  or "—", 100)
        cell(rec['time_out'] or "—", 100)

        hrs = f"{rec['hours_worked']:.1f}h" if rec['hours_worked'] else "—"
        cell(hrs, 80)

        # Status + action area
        sa = ctk.CTkFrame(inner, fg_color="transparent")
        sa.pack(side="left", fill="x", expand=True)

        status = rec['status']
        pill_bg  = {"Present": "#D1FAE5", "Late": "#FEF3C7", "Absent": "#FEE2E2"}.get(status, "#F0F0F0")
        pill_fg  = {"Present": GREEN,     "Late": ORANGE,    "Absent": RED        }.get(status, TEXT_MUTED)

        # Status pill
        pill = ctk.CTkFrame(sa, fg_color=pill_bg, corner_radius=10,
                             width=68, height=24)
        pill.pack(side="left", padx=(0, 10))
        pill.pack_propagate(False)
        ctk.CTkLabel(pill, text=status, font=FONT_BADGE,
                     text_color=pill_fg).place(relx=.5, rely=.5, anchor="center")

        # Action button
        if status == 'Absent':
            ctk.CTkButton(
                sa, text="Mark Present",
                font=FONT_BADGE,
                fg_color=TEAL_LIGHT, hover_color="#B8E8E8",
                text_color=TEAL, corner_radius=10,
                width=100, height=24, border_width=0,
                command=lambda rid=rec['id']: self._mark_present(rid)
            ).pack(side="left")

        elif status in ('Present', 'Late') and rec.get('time_in') and not rec.get('time_out'):
            ctk.CTkButton(
                sa, text="Check Out",
                font=FONT_BADGE,
                fg_color="#FEE2E2", hover_color="#FECACA",
                text_color=RED, corner_radius=10,
                width=84, height=24, border_width=0,
                command=lambda eid=rec['employee_id']: self._checkout(eid)
            ).pack(side="left")

        # Hover highlight
        row.bind("<Enter>", lambda e, r=row: r.configure(fg_color="#EAF4FA"))
        row.bind("<Leave>", lambda e, r=row, b=bg: r.configure(fg_color=b))

    # ─────────────────────────────────────────────────────────────
    def _mark_present(self, attendance_id):
        ok, msg = AttendanceController.mark_present(attendance_id)
        self.toast(msg, "success" if ok else "error")
        self._load_data()

    def _checkout(self, employee_id):
        ok, msg = AttendanceController.time_out(employee_id)
        self.toast(msg, "success" if ok else "error")
        self._load_data()

    def _export(self):
        import tkinter.filedialog as fd
        path = fd.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile=f"attendance_{self.selected_date}.csv"
        )
        if path:
            data = AttendanceController.export_csv(self.selected_date)
            with open(path, "w") as f:
                f.write(data)
            self.toast("Exported successfully.", "success")