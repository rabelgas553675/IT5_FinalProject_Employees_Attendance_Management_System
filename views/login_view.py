"""
Views - Login
Login screen UI
"""

import tkinter as tk
import customtkinter as ctk
from utils.theme import *
from utils.widgets import make_entry, make_btn, make_label


class LoginView(ctk.CTkFrame):
    """Full-screen login card."""

    def __init__(self, parent, on_login, on_register):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.on_login = on_login
        self.on_register = on_register
        self._build()

    def _build(self):
        # Centered card
        card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=24,
                            border_width=1, border_color="#D8E8F0",
                            width=400, height=480)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(expand=True, fill="both", padx=40, pady=36)

        # Logo circle
        logo_frame = ctk.CTkFrame(inner, width=60, height=60,
                                  fg_color=TEAL, corner_radius=16)
        logo_frame.pack(pady=(0, 14))
        logo_frame.pack_propagate(False)
        ctk.CTkLabel(logo_frame, text="●", font=(FONT_FAMILY, 20),
                     text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")

        ctk.CTkLabel(inner, text="AttendPro", font=FONT_TITLE,
                     text_color=TEXT_DARK).pack()
        ctk.CTkLabel(inner, text="Sign in to continue to your dashboard",
                     font=FONT_SMALL, text_color=TEXT_MID).pack(pady=(2, 20))

        # Email
        ctk.CTkLabel(inner, text="Email Address", font=FONT_LABEL,
                     text_color=TEXT_DARK, anchor="w").pack(fill="x")
        self.email_var = tk.StringVar(value="admin@attendpro.com")
        self.email_entry = make_entry(inner, placeholder="admin@attendpro.com",
                                     width=320, textvariable=self.email_var)
        self.email_entry.pack(pady=(4, 12), fill="x")

        # Password
        ctk.CTkLabel(inner, text="Password", font=FONT_LABEL,
                     text_color=TEXT_DARK, anchor="w").pack(fill="x")
        self.pw_var = tk.StringVar(value="admin123")
        self.pw_entry = make_entry(inner, placeholder="••••••••",
                                   width=320, show="•", textvariable=self.pw_var)
        self.pw_entry.pack(pady=(4, 18), fill="x")

        # Error label
        self.error_var = tk.StringVar()
        ctk.CTkLabel(inner, textvariable=self.error_var, font=FONT_SMALL,
                     text_color=RED).pack(pady=(0, 6))

        # Sign in button
        make_btn(inner, "Sign In", command=self._do_login,
                 width=320, height=42, font=FONT_BTN).pack(fill="x")

        # Hint
        ctk.CTkLabel(inner, text="Demo: admin@attendpro.com / admin123",
                     font=FONT_TINY, text_color=TEXT_MUTED).pack(pady=(10, 0))

        hint_frame = ctk.CTkFrame(inner, fg_color="transparent")
        hint_frame.pack(pady=(6, 0))
        ctk.CTkLabel(hint_frame, text="No account? ", font=FONT_SMALL,
                     text_color=TEXT_MUTED).pack(side="left")
        ctk.CTkButton(hint_frame, text="Register", font=FONT_SMALL,
                      fg_color="transparent", hover_color=TEAL_LIGHT,
                      text_color=TEAL, command=self.on_register,
                      width=60, height=20, corner_radius=4).pack(side="left")

        # Bind Enter key
        self.email_entry.bind("<Return>", lambda e: self.pw_entry.focus())
        self.pw_entry.bind("<Return>", lambda e: self._do_login())

    def _do_login(self):
        self.on_login(self.email_var.get(), self.pw_var.get())

    def show_error(self, msg):
        self.error_var.set(msg)
