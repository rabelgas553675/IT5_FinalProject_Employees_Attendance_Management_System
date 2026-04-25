"""
views/reports_view.py
Analytics dashboard — 4 icon-stat cards, bar chart, donut chart, line chart.
"""

import tkinter as tk
import customtkinter as ctk
import math
from utils.theme import *
from utils.widgets import make_card, make_icon_stat_card, make_btn, ScrollableFrame
from views.main_window import build_topbar
from controllers.attendance_controller import AttendanceController
from controllers.employee_controller import EmployeeController


class ReportsView(ctk.CTkFrame):

    def __init__(self, parent, user, toast):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user = user
        self.toast = toast
        self._build()

    def _build(self):
        # Topbar — add filter icon on the right
        def extra(right):
            filter_btn = ctk.CTkFrame(right, width=34, height=34,
                                      fg_color=BG_CARD, corner_radius=17,
                                      border_width=1, border_color=BORDER)
            filter_btn.pack(side="left", padx=(0, 8))
            filter_btn.pack_propagate(False)
            ctk.CTkLabel(filter_btn, text="⚙", font=(FONT_FAMILY, 13),
                         text_color=TEXT_MID).place(relx=.5, rely=.5, anchor="center")

        build_topbar(self, "Analytics Dashboard 📊", "Reports", extra)

        scroll = ScrollableFrame(self, fg_color=BG_MAIN)
        scroll.pack(fill="both", expand=True, padx=28, pady=(14, 20))

        # ── 4 Icon stat cards ──────────────────────────────────
        emp_s   = EmployeeController.get_stats()
        today_s = AttendanceController.get_summary()

        stats_row = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_row.pack(fill="x", pady=(0, 16))

        cards_cfg = [
            ("Avg Attendance", "88.5%",  "↗",  "+5.2%", GREEN,  TEAL_LIGHT),
            ("Total Employees", str(emp_s["total"]), "👥", "+2", BLUE, "#DBEAFE"),
            ("Avg Hours/Day",  "8.2h",   "🕐",  "−1.5%", RED,   "#FFF7ED"),
            ("Absent Today",   str(today_s.get("Absent", 0)), "📅", "+3", ORANGE, RED_LIGHT),
        ]
        for label, value, icon, badge, badge_fg, icon_bg in cards_cfg:
            c = make_icon_stat_card(
                stats_row, label, value, icon, badge, badge_fg, icon_bg)
            c.pack(side="left", padx=(0, 12), fill="y")

        # ── Charts row ─────────────────────────────────────────
        charts_row = ctk.CTkFrame(scroll, fg_color="transparent")
        charts_row.pack(fill="x", pady=(0, 14))

        # Bar chart card (left, wider)
        bar_card = make_card(charts_row)
        bar_card.pack(side="left", padx=(0, 14), fill="both", expand=True)

        bar_top = ctk.CTkFrame(bar_card, fg_color="transparent")
        bar_top.pack(fill="x", padx=18, pady=(16, 0))
        ctk.CTkLabel(bar_top, text="Monthly Attendance", font=FONT_H3,
                     text_color=TEXT_DARK).pack(side="left")
        # Period selector
        period_var = tk.StringVar(value="Monthly")
        ctk.CTkOptionMenu(bar_top, values=["Monthly", "Weekly", "Daily"],
                          variable=period_var, width=100, height=28,
                          fg_color=BG_INPUT, button_color=BORDER,
                          font=FONT_SMALL, text_color=TEXT_MID,
                          corner_radius=8).pack(side="right")

        self._draw_bar_chart(bar_card)

        # Donut chart card (right)
        donut_card = make_card(charts_row, width=280)
        donut_card.pack(side="left", fill="y")
        donut_card.pack_propagate(False)
        ctk.CTkLabel(donut_card, text="Department Distribution", font=FONT_H3,
                     text_color=TEXT_DARK).pack(anchor="w", padx=18, pady=(16, 0))
        self._draw_donut_chart(donut_card)

        # ── Weekly trend card ──────────────────────────────────
        trend_card = make_card(scroll)
        trend_card.pack(fill="x", pady=(0, 14))

        trend_hdr = ctk.CTkFrame(trend_card, fg_color="transparent")
        trend_hdr.pack(fill="x", padx=18, pady=(16, 0))
        ctk.CTkLabel(trend_hdr, text="Weekly Attendance Trend", font=FONT_H3,
                     text_color=TEXT_DARK).pack(side="left")
        make_btn(trend_hdr, "↓ Export Report",
                 command=self._export,
                 width=135, height=30,
                 font=FONT_SMALL).pack(side="right")

        self._draw_line_chart(trend_card)

    # ── BAR CHART ──────────────────────────────────────────────
    def _draw_bar_chart(self, parent):
        monthly = AttendanceController.get_monthly_stats()
        canvas = tk.Canvas(parent, bg=BG_CARD, highlightthickness=0, height=220)
        canvas.pack(fill="x", padx=14, pady=(8, 0))
        canvas.update_idletasks()
        W = canvas.winfo_width() or 480
        H = 220
        pl, pr, pt, pb = 36, 12, 10, 44
        cw = W - pl - pr
        ch = H - pt - pb

        max_v = max(
            (m.get("Present", 0) + m.get("Late", 0) + m.get("Absent", 0))
            for m in monthly
        ) if monthly else 1
        max_v = max(max_v, 10)

        group_w = cw / max(len(monthly), 1)
        bar_w = group_w * 0.22
        colors = [TEAL, ORANGE, RED]
        keys   = ["Present", "Late", "Absent"]

        for i, m in enumerate(monthly):
            x_base = pl + i * group_w + group_w * 0.1
            for j, (key, col) in enumerate(zip(keys, colors)):
                val = m.get(key, 0)
                bh  = (val / max_v) * ch
                x0  = x_base + j * (bar_w + 2)
                y0  = pt + ch - bh
                x1  = x0 + bar_w
                y1  = pt + ch
                canvas.create_rectangle(x0, y0, x1, y1, fill=col, outline="",
                                        tags=f"bar_{i}")
            canvas.create_text(
                pl + i * group_w + group_w / 2,
                H - pb + 10, text=m.get("month", ""),
                font=(FONT_FAMILY, 8), fill=TEXT_MID)

        for pct in [0.25, 0.5, 0.75, 1.0]:
            y = pt + ch - pct * ch
            canvas.create_line(pl, y, W - pr, y, fill="#E8EEF2", dash=(3, 3))
            canvas.create_text(pl - 4, y, text=str(int(pct * max_v)),
                               font=(FONT_FAMILY, 8), fill=TEXT_MID, anchor="e")

        # Legend
        leg_items = list(zip(["Present", "Late", "Absent"], colors))
        leg_start = 60
        for j, (lbl, col) in enumerate(leg_items):
            lx = leg_start + j * 100
            ly = H - 10
            canvas.create_oval(lx - 5, ly - 5, lx + 5, ly + 5, fill=col, outline="")
            canvas.create_text(lx + 10, ly, text=lbl, anchor="w",
                               font=(FONT_FAMILY, 8), fill=TEXT_MID)

    # ── DONUT CHART ────────────────────────────────────────────
    def _draw_donut_chart(self, parent):
        dept_data = AttendanceController.get_dept_distribution()
        canvas = tk.Canvas(parent, bg=BG_CARD, highlightthickness=0,
                           width=260, height=200)
        canvas.pack(padx=10, pady=8)

        colors = [TEAL, ORANGE, RED, PURPLE, GREEN, BLUE]
        cx, cy, r_out, r_in = 100, 100, 78, 46

        total = sum(dept_data.values()) or 1
        start = 0.0
        items = list(dept_data.items())

        for i, (dept, cnt) in enumerate(items):
            extent = (cnt / total) * 360
            col    = colors[i % len(colors)]
            canvas.create_arc(
                cx - r_out, cy - r_out, cx + r_out, cy + r_out,
                start=start, extent=extent,
                fill=col, outline=BG_CARD, width=2, style="pieslice")
            # Tooltip on hover
            canvas.tag_bind(
                canvas.create_arc(
                    cx - r_out, cy - r_out, cx + r_out, cy + r_out,
                    start=start, extent=extent,
                    fill=col, outline=BG_CARD, width=2, style="pieslice"),
                "<Enter>",
                lambda e, d=dept, c=cnt: self._show_donut_tip(canvas, cx, cy, d, c))
            start += extent

        # Donut hole
        canvas.create_oval(cx - r_in, cy - r_in, cx + r_in, cy + r_in,
                           fill=BG_CARD, outline="")

        # Legend (right side)
        lx, ly = 188, 30
        for i, (dept, cnt) in enumerate(items[:6]):
            col = colors[i % len(colors)]
            canvas.create_oval(lx, ly + i * 26 - 5,
                               lx + 10, ly + i * 26 + 5,
                               fill=col, outline="")
            canvas.create_text(lx + 14, ly + i * 26, text=dept,
                               anchor="w", font=(FONT_FAMILY, 9), fill=TEXT_MID)

    def _show_donut_tip(self, canvas, cx, cy, dept, cnt):
        canvas.delete("tip")
        canvas.create_rectangle(cx - 50, cy - 16, cx + 50, cy + 16,
                                 fill=BG_CARD, outline=BORDER,
                                 width=1, tags="tip")
        canvas.create_text(cx, cy, text=f"{dept} : {cnt}",
                           font=(FONT_FAMILY, 9, "bold"),
                           fill=TEXT_DARK, tags="tip")
        canvas.after(2000, lambda: canvas.delete("tip"))

    # ── LINE CHART ─────────────────────────────────────────────
    def _draw_line_chart(self, parent):
        days = ["Mon", "Tue", "Wed", "Thu", "Fri"]
        vals = [100, 92, 88, 90, 85]

        canvas = tk.Canvas(parent, bg=BG_CARD, highlightthickness=0, height=170)
        canvas.pack(fill="x", padx=14, pady=(0, 16))
        canvas.update_idletasks()
        W  = canvas.winfo_width() or 560
        H  = 170
        pl, pr, pt, pb = 40, 20, 16, 36
        cw = W - pl - pr
        ch = H - pt - pb
        n  = len(days)
        mx = 105

        def px(i): return pl + i * (cw / (n - 1))
        def py(v): return pt + ch - (v / mx) * ch

        # Grid lines
        for pct in [0.25, 0.5, 0.75, 1.0]:
            y = pt + ch - pct * ch
            canvas.create_line(pl, y, W - pr, y, fill="#E8EEF2", dash=(3, 3))
            canvas.create_text(pl - 4, y, text=str(int(pct * mx)),
                               font=(FONT_FAMILY, 8), fill=TEXT_MID, anchor="e")

        # Fill area
        pts = [pl, pt + ch]
        for i, v in enumerate(vals):
            pts += [px(i), py(v)]
        pts += [W - pr, pt + ch]
        canvas.create_polygon(pts, fill="#D0F0EC", outline="")

        # Line
        for i in range(len(vals) - 1):
            canvas.create_line(px(i), py(vals[i]),
                               px(i + 1), py(vals[i + 1]),
                               fill=TEAL, width=2.5)

        # Dots + labels
        for i, (d, v) in enumerate(zip(days, vals)):
            canvas.create_oval(px(i) - 5, py(v) - 5,
                               px(i) + 5, py(v) + 5,
                               fill=TEAL, outline=BG_CARD, width=2)
            canvas.create_text(px(i), H - pb + 12, text=d,
                               font=(FONT_FAMILY, 9), fill=TEXT_MID)

    # ── Export ─────────────────────────────────────────────────
    def _export(self):
        import tkinter.filedialog as fd
        path = fd.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="attendance_report.csv")
        if path:
            csv_data = AttendanceController.export_csv()
            with open(path, "w") as f:
                f.write(csv_data)
            self.toast("Report exported.", "success")