"""
views/schedules_view.py
Work schedule management — consistent topbar, card list.
"""

import tkinter as tk
import customtkinter as ctk
from utils.theme import *
from utils.widgets import (make_card, make_stat_card, make_btn, make_danger_btn,
                            make_outline_btn, make_entry, ScrollableFrame)
from views.main_window import build_topbar
from controllers.schedule_leave_controller import ScheduleController
from controllers.employee_controller import EmployeeController

DAYS   = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SHIFTS = ["Morning Shift", "Evening Shift", "Night Shift", "Flexible"]

AVATAR_COLORS = [TEAL, BLUE, PURPLE, ORANGE, "#22C55E", "#EC4899"]
def _avatar_color(name: str) -> str:
    return AVATAR_COLORS[sum(ord(c) for c in name) % len(AVATAR_COLORS)]


class SchedulesView(ctk.CTkFrame):

    def __init__(self, parent, user, toast):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user = user
        self.toast = toast
        self._schedules = []
        self._build()
        self._load()

    def _build(self):
        build_topbar(self, "Manage Shifts 🗓️", "Schedules")

        # Stats
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=28, pady=(16, 0))
        s = ScheduleController.get_stats()
        make_stat_card(stats, "Total Schedules", s["total"],        TEAL,   185).pack(side="left", padx=(0, 12))
        make_stat_card(stats, "Active Today",    s["active_today"], TEAL,   185).pack(side="left", padx=(0, 12))
        make_stat_card(stats, "Shift Types",     s["shifts"],       ORANGE, 185).pack(side="left")

        # Add button
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=28, pady=(14, 0))
        make_btn(btn_row, "+ Add Schedule", command=self._open_add,
                 width=145, height=36).pack(side="right")

        self.scroll = ScrollableFrame(self, fg_color=BG_MAIN)
        self.scroll.pack(fill="both", expand=True, padx=28, pady=(12, 20))

    def _load(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        self._schedules = ScheduleController.get_all()
        for s in self._schedules:
            self._make_sched_card(self.scroll, s)
        if not self._schedules:
            ctk.CTkLabel(self.scroll, text="No schedules found. Add one to get started.",
                         font=FONT_BODY, text_color=TEXT_MUTED).pack(pady=40)

    def _make_sched_card(self, parent, s):
        card = make_card(parent)
        card.pack(fill="x", pady=(0, 12))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=16)

        # Header
        hdr = ctk.CTkFrame(inner, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 14))

        col = _avatar_color(s.get("emp_name", ""))
        av = ctk.CTkFrame(hdr, width=40, height=40,
                          fg_color=col, corner_radius=10)
        av.pack(side="left")
        av.pack_propagate(False)
        ctk.CTkLabel(av, text="🗓", font=(FONT_FAMILY, 16),
                     text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")

        info = ctk.CTkFrame(hdr, fg_color="transparent")
        info.pack(side="left", padx=(10, 0))
        ctk.CTkLabel(info, text=s.get("emp_name", "—"), font=FONT_H3,
                     text_color=TEXT_DARK).pack(anchor="w")
        ctk.CTkLabel(info, text=s.get("department", "—"), font=FONT_SMALL,
                     text_color=TEXT_MID).pack(anchor="w")

        # Edit / Delete icons
        acts = ctk.CTkFrame(hdr, fg_color="transparent")
        acts.pack(side="right")
        ctk.CTkButton(acts, text="✏", width=30, height=30,
                      font=(FONT_FAMILY, 13), fg_color="transparent",
                      hover_color=BG_INPUT, text_color=TEXT_MID, corner_radius=7,
                      command=lambda sid=s["id"]: self._open_edit(sid)).pack(side="left", padx=(0, 6))
        ctk.CTkButton(acts, text="🗑", width=30, height=30,
                      font=(FONT_FAMILY, 13), fg_color="transparent",
                      hover_color=RED_LIGHT, text_color=RED, corner_radius=7,
                      command=lambda sid=s["id"]: self._delete(sid)).pack(side="left")

        # Details row
        det = ctk.CTkFrame(inner, fg_color="transparent")
        det.pack(fill="x")

        # Shift type chip
        shift_f = ctk.CTkFrame(det, fg_color="transparent")
        shift_f.pack(side="left", padx=(0, 32))
        ctk.CTkLabel(shift_f, text="Shift Type", font=FONT_TINY,
                     text_color=TEXT_MUTED).pack(anchor="w")
        ctk.CTkLabel(shift_f, text=s.get("shift_type", "—"),
                     font=FONT_SMALL,
                     fg_color=BG_INPUT, text_color=TEXT_DARK,
                     corner_radius=8, padx=10, pady=4).pack(anchor="w", pady=(4, 0))

        # Time
        time_f = ctk.CTkFrame(det, fg_color="transparent")
        time_f.pack(side="left", padx=(0, 32))
        ctk.CTkLabel(time_f, text="Time", font=FONT_TINY,
                     text_color=TEXT_MUTED).pack(anchor="w")
        ctk.CTkLabel(time_f,
                     text=f"🕐 {s.get('start_time','—')} - {s.get('end_time','—')}",
                     font=(FONT_FAMILY, 11, "bold"),
                     text_color=TEXT_DARK).pack(anchor="w", pady=(4, 0))

        # Day tags
        days_f = ctk.CTkFrame(det, fg_color="transparent")
        days_f.pack(side="left")
        ctk.CTkLabel(days_f, text="Working Days", font=FONT_TINY,
                     text_color=TEXT_MUTED).pack(anchor="w")
        tags_row = ctk.CTkFrame(days_f, fg_color="transparent")
        tags_row.pack(anchor="w", pady=(4, 0))
        for day in [d.strip() for d in s.get("working_days", "").split(",")]:
            ctk.CTkLabel(tags_row, text=day, font=FONT_TINY,
                         fg_color=TEAL_LIGHT, text_color=TEAL,
                         corner_radius=6, width=36, height=22).pack(side="left", padx=(0, 4))

    def _open_add(self):
        ScheduleDialog(self, employees=EmployeeController.get_all(),
                       on_save=self._on_save)

    def _open_edit(self, sched_id):
        sched = next((s for s in self._schedules if s["id"] == sched_id), None)
        if sched:
            ScheduleDialog(self, sched=sched, on_save=self._on_save)

    def _delete(self, sched_id):
        if tk.messagebox.askyesno("Confirm", "Delete this schedule?"):
            ok, msg = ScheduleController.delete(sched_id)
            self.toast(msg, "success" if ok else "error")
            self._load()

    def _on_save(self, msg):
        self.toast(msg, "success")
        self._load()


class ScheduleDialog(ctk.CTkToplevel):

    def __init__(self, parent, employees=None, sched=None, on_save=None):
        super().__init__(parent)
        self.employees = employees or []
        self.sched     = sched
        self.on_save   = on_save
        self.title("Edit Schedule" if sched else "Add Schedule")
        self.geometry("430x420")
        self.resizable(False, False)
        self.grab_set()
        self.configure(fg_color=BG_WHITE)
        self._build()
        if sched:
            self._populate()

    def _build(self):
        pad = ctk.CTkFrame(self, fg_color="transparent")
        pad.pack(fill="both", expand=True, padx=24, pady=20)

        ctk.CTkLabel(pad, text="Edit Schedule" if self.sched else "Add Schedule",
                     font=FONT_H2, text_color=TEXT_DARK).pack(anchor="w", pady=(0, 14))

        def lbl(t):
            ctk.CTkLabel(pad, text=t, font=FONT_LABEL,
                         text_color=TEXT_MID, anchor="w").pack(fill="x")

        if not self.sched:
            lbl("Employee")
            emp_names = [f"{e['name']} – {e['department']}" for e in self.employees]
            self.emp_var = tk.StringVar(value=emp_names[0] if emp_names else "")
            ctk.CTkOptionMenu(pad, values=emp_names or ["(none)"],
                              variable=self.emp_var, height=32,
                              fg_color=BG_INPUT, button_color=TEAL,
                              font=FONT_BODY, corner_radius=8).pack(fill="x", pady=(3, 10))

        lbl("Shift Type")
        self.shift_var = tk.StringVar(value=SHIFTS[0])
        ctk.CTkOptionMenu(pad, values=SHIFTS, variable=self.shift_var,
                          height=32, fg_color=BG_INPUT, button_color=TEAL,
                          font=FONT_BODY, corner_radius=8).pack(fill="x", pady=(3, 10))

        time_row = ctk.CTkFrame(pad, fg_color="transparent")
        time_row.pack(fill="x", pady=(0, 10))
        for side, lt, attr, default in [
            ("left",  "Start Time", "start_var", "08:00"),
            ("right", "End Time",   "end_var",   "17:00"),
        ]:
            f = ctk.CTkFrame(time_row, fg_color="transparent")
            f.pack(side=side, fill="x", expand=True,
                   padx=(0, 6) if side == "left" else (6, 0))
            ctk.CTkLabel(f, text=lt, font=FONT_LABEL,
                         text_color=TEXT_MID).pack(anchor="w")
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            make_entry(f, textvariable=var).pack(fill="x", pady=(3, 0))

        lbl("Working Days")
        days_frame = ctk.CTkFrame(pad, fg_color="transparent")
        days_frame.pack(fill="x", pady=(3, 14))
        self.day_vars = {}
        for day in DAYS:
            v = tk.BooleanVar(value=(day in ["Mon", "Tue", "Wed", "Thu", "Fri"]))
            self.day_vars[day] = v
            ctk.CTkCheckBox(days_frame, text=day, variable=v,
                            checkbox_width=16, checkbox_height=16,
                            fg_color=TEAL, hover_color=TEAL_DARK,
                            font=FONT_SMALL, text_color=TEXT_DARK).pack(side="left", padx=(0, 8))

        btn_row = ctk.CTkFrame(pad, fg_color="transparent")
        btn_row.pack(fill="x")
        make_outline_btn(btn_row, "Cancel", command=self.destroy).pack(side="left")
        make_btn(btn_row, "Save", command=self._save).pack(side="right")

    def _populate(self):
        self.shift_var.set(self.sched["shift_type"])
        self.start_var.set(self.sched["start_time"])
        self.end_var.set(self.sched["end_time"])
        active = [d.strip() for d in self.sched["working_days"].split(",")]
        for day, var in self.day_vars.items():
            var.set(day in active)

    def _save(self):
        days = [d for d, v in self.day_vars.items() if v.get()]
        if not days:
            tk.messagebox.showerror("Error", "Select at least one working day.", parent=self)
            return
        if self.sched:
            ok, msg = ScheduleController.update(
                self.sched["id"], self.shift_var.get(),
                self.start_var.get(), self.end_var.get(), days)
        else:
            names = [f"{e['name']} – {e['department']}" for e in self.employees]
            try:
                idx = names.index(self.emp_var.get())
            except ValueError:
                tk.messagebox.showerror("Error", "Select an employee.", parent=self)
                return
            emp_id = self.employees[idx]["id"]
            ok, msg = ScheduleController.create(
                emp_id, self.shift_var.get(),
                self.start_var.get(), self.end_var.get(), days)
        if ok:
            if self.on_save:
                self.on_save(msg)
            self.destroy()
        else:
            tk.messagebox.showerror("Error", msg, parent=self)