"""
AttendPro Desktop
Main application entry point - MVC architecture using CustomTkinter
"""

import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from models.database import init_db
from controllers.auth_controller import AuthController
from views.login_view import LoginView
from views.register_view import RegisterView
from views.main_window import MainWindow
from utils.theme import *


class AttendProApp(ctk.CTk):
    """Root application window and top-level view controller."""

    def __init__(self):
        super().__init__()
        self.title("AttendPro — Employee Attendance Management")
        self.geometry("1200x760")
        self.minsize(1000, 680)
        self.configure(fg_color=BG_MAIN)

        # Center on screen
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 1200) // 2
        y  = (sh - 760)  // 2
        self.geometry(f"1200x760+{x}+{y}")

        # Set CustomTkinter appearance
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        # Init database
        init_db()

        # Current full-screen frame
        self._current_frame = None

        # Show login screen
        self.show_login()

    # ── NAVIGATION ────────────────────────────────────────────

    def show_login(self):
        self._switch(LoginView(
            self,
            on_login=self._handle_login,
            on_register=self.show_register
        ))

    def show_register(self):
        self._switch(RegisterView(
            self,
            on_register=self._handle_register,
            on_back=self.show_login
        ))

    def show_main(self, user):
        self._switch(MainWindow(
            self,
            user=user,
            on_logout=self._handle_logout
        ))

    # ── HANDLERS ──────────────────────────────────────────────

    def _handle_login(self, email, password):
        success, user, message = AuthController.login(email, password)
        if success:
            self.show_main(user)
        else:
            # Show error on the current login view
            if hasattr(self._current_frame, 'show_error'):
                self._current_frame.show_error(message)

    def _handle_register(self, name, email, password, confirm, department, position):
        success, message = AuthController.register(
            name, email, password, confirm, department, position
        )
        if success:
            self._show_toast(message, kind='success')
            self.show_login()
        else:
            if hasattr(self._current_frame, 'show_error'):
                self._current_frame.show_error(message)

    def _handle_logout(self):
        AuthController.logout()
        self.show_login()

    # ── HELPERS ───────────────────────────────────────────────

    def _switch(self, new_frame):
        """Replace the current full-screen frame."""
        if self._current_frame:
            self._current_frame.destroy()
        self._current_frame = new_frame
        new_frame.pack(fill="both", expand=True)

    def _show_toast(self, message, kind='info'):
        """Temporary top-of-screen notification."""
        colors = {'success': GREEN, 'error': RED, 'info': TEAL}
        bg = colors.get(kind, TEAL)
        banner = ctk.CTkLabel(self, text=message,
                              fg_color=bg, text_color=TEXT_WHITE,
                              font=FONT_BODY, corner_radius=0,
                              height=36)
        banner.place(relx=0, rely=0, relwidth=1)
        self.after(3000, banner.destroy)


def main():
    app = AttendProApp()
    app.mainloop()


if __name__ == "__main__":
    main()
