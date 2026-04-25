"""
views/main_window.py
Application shell — wide sidebar + content area with consistent topbar.
"""

import tkinter as tk
import customtkinter as ctk
from utils.theme import *
from utils.widgets import NavButton, Toaster


class MainWindow(ctk.CTkFrame):

    ADMIN_PAGES = [
        ("dashboard",  "⊞",  "Dashboard"),
        ("employees",  "👥", "Employees"),
        ("reports",    "📊", "Reports"),
        ("schedules",  "🕐", "Schedules"),
        ("leaves",     "🌴", "Leaves"),
        ("pending",    "👤", "Pending"),
    ]
    EMP_PAGES = [
        ("attendance", "⊞", "My Attendance"),
        ("my_leaves",  "🌴", "My Leaves"),
    ]

    def __init__(self, parent, user, on_logout):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user = user
        self.on_logout = on_logout
        self.toaster = Toaster(parent)
        self._nav_buttons: dict[str, NavButton] = {}
        self._current_page = None
        self._build()

    # ── Shell layout ──────────────────────────────────────────
    def _build(self):
        # SIDEBAR (width: 240 px)
        self.sidebar = ctk.CTkFrame(self, fg_color=BG_SIDEBAR,
                                    corner_radius=0, width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=25, pady=(35, 30))
        ctk.CTkLabel(logo_frame, text="AttendPro",
                     font=FONT_LOGO, text_color=TEXT_DARK).pack(side="left")

        # Nav items
        nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        nav_frame.pack(fill="x", padx=15)

        pages = self.ADMIN_PAGES if self.user.get("role") == "admin" else self.EMP_PAGES
        for page_id, icon, label in pages:
            btn = NavButton(nav_frame, text=label, icon=icon,
                            command=lambda pid=page_id: self.show_page(pid))
            btn.pack(fill="x", pady=3)
            self._nav_buttons[page_id] = btn

        # Sign Out at Bottom
        signout_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        signout_frame.pack(side="bottom", fill="x", padx=15, pady=25)
        
        # Divider line
        ctk.CTkFrame(signout_frame, height=1, fg_color=BORDER).pack(fill="x", pady=(0, 8))
        
        signout = NavButton(signout_frame, text="Sign Out", icon="↳", 
                            command=self._do_logout)
        # Apply red tint to sign out text
        if hasattr(signout, "_text_lbl"):
            signout._text_lbl.configure(text_color="#C0392B")
        signout.pack(fill="x")

        # CONTENT AREA
        self.content = ctk.CTkFrame(self, fg_color=BG_MAIN, corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)

        default = "dashboard" if self.user.get("role") == "admin" else "attendance"
        self.show_page(default)

    # ── Page switching ─────────────────────────────────────────
    def show_page(self, page_id: str):
        for pid, btn in self._nav_buttons.items():
            btn.set_active(pid == page_id)

        if self._current_page:
            self._current_page.destroy()

        # Helper to create and pack the view instance
        self._current_page = self._create_page(page_id)
        self._current_page.pack(fill="both", expand=True)

    def _create_page(self, page_id: str):
        parent = self.content
        
        # Internal imports to prevent circular dependencies
        try:
            if page_id == "dashboard":
                from views.admin.dashboard_view import DashboardView
                return DashboardView(parent, self.user, self.toast)

            elif page_id == "employees":
                from views.employee.employees_view import EmployeesView
                return EmployeesView(parent, self.user, self.toast)

            elif page_id == "reports":
                from views.admin.reports_view import ReportsView
                return ReportsView(parent, self.user, self.toast)

            elif page_id == "schedules":
                from views.admin.schedules_view import SchedulesView
                return SchedulesView(parent, self.user, self.toast)

            elif page_id == "leaves":
                from views.admin.leaves_view import LeavesView
                return LeavesView(parent, self.user, self.toast)

            elif page_id == "pending":
                from views.admin.pending_view import PendingView
                return PendingView(parent, self.user, self.toast)

            elif page_id == "attendance":
                from views.admin.attendance_view import AttendanceView
                return AttendanceView(parent, self.user, self.toast)

            elif page_id == "my_leaves":
                from views.employee.my_leaves_view import MyLeavesView
                return MyLeavesView(parent, self.user, self.toast)

        except ImportError as e:
            import traceback
            traceback.print_exc()  # print for debugging

        # Default placeholder frame
        f = ctk.CTkFrame(parent, fg_color=BG_MAIN)
        ctk.CTkLabel(f, text=f"Page: {page_id.title()}", font=FONT_H2).pack(pady=40)
        return f

    # ── Toast & logout ─────────────────────────────────────────
    def toast(self, message, kind="success"):
        self.toaster.show(message, kind)

    def _do_logout(self):
        if self._current_page:
            self._current_page.destroy()
        self.on_logout()


# ── Shared topbar builder (imported by every view) ─────────────
def build_topbar(parent, subtitle, title, extra_widgets_fn=None):
    """
    Renders:
      left  → subtitle + title
      right → optional extra widgets + bell + avatar + role
    """
    bar = ctk.CTkFrame(parent, fg_color="transparent", height=64)
    bar.pack(fill="x", padx=28, pady=(20, 0))
    bar.pack_propagate(False)

    # Left: page title block
    left = ctk.CTkFrame(bar, fg_color="transparent")
    left.pack(side="left", fill="y", pady=4)
    ctk.CTkLabel(left, text=subtitle, font=FONT_SMALL,
                 text_color=TEAL).pack(anchor="w")
    ctk.CTkLabel(left, text=title, font=FONT_TITLE,
                 text_color=TEXT_DARK).pack(anchor="w")

    # Right: extra widgets + bell + avatar
    right = ctk.CTkFrame(bar, fg_color="transparent")
    right.pack(side="right", fill="y", pady=8)

    if extra_widgets_fn:
        extra_widgets_fn(right)

    # Bell with orange dot indicator
    bell_frame = ctk.CTkFrame(right, width=36, height=36,
                               fg_color=BG_CARD, corner_radius=18,
                               border_width=1, border_color=BORDER)
    bell_frame.pack(side="left", padx=(0, 8))
    bell_frame.pack_propagate(False)
    ctk.CTkLabel(bell_frame, text="🔔", font=(FONT_FAMILY, 13),
                 text_color=TEXT_MID).place(relx=.4, rely=.5, anchor="center")
    
    # Orange dot
    dot = ctk.CTkFrame(bell_frame, width=9, height=9,
                       fg_color=ORANGE, corner_radius=5)
    dot.place(relx=0.65, rely=0.18)

    # Avatar circle
    av = ctk.CTkFrame(right, width=36, height=36,
                      fg_color=TEAL, corner_radius=18)
    av.pack(side="left", padx=(0, 6))
    av.pack_propagate(False)
    ctk.CTkLabel(av, text="A", font=(FONT_FAMILY, 13, "bold"),
                 text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")

    ctk.CTkLabel(right, text="Admin", font=(FONT_FAMILY, 13, "bold"),
                 text_color=TEXT_DARK).pack(side="left")

    return bar