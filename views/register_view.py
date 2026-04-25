"""
Views - Register
Registration screen UI
"""

import tkinter as tk
import customtkinter as ctk
from utils.theme import *
from utils.widgets import make_entry, make_btn


DEPARTMENTS = ["Engineering", "HR", "Marketing", "Sales", "Finance", "Operations"]


class RegisterView(ctk.CTkFrame):

    def __init__(self, parent, on_register, on_back):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.on_register = on_register
        self.on_back = on_back
        self._build()

    def _build(self):
        card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=24,
                            border_width=1, border_color="#D8E8F0",
                            width=460, height=560)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(expand=True, fill="both", padx=40, pady=30)

        ctk.CTkLabel(inner, text="Create Account", font=FONT_TITLE,
                     text_color=TEXT_DARK).pack()
        ctk.CTkLabel(inner, text="Request access to AttendPro",
                     font=FONT_SMALL, text_color=TEXT_MID).pack(pady=(2, 18))

        def field(lbl, var, placeholder='', show=''):
            ctk.CTkLabel(inner, text=lbl, font=FONT_LABEL,
                         text_color=TEXT_DARK, anchor="w").pack(fill="x")
            e = make_entry(inner, placeholder=placeholder, width=380,
                           textvariable=var, show=show)
            e.pack(pady=(3, 10), fill="x")
            return e

        self.name_var   = tk.StringVar()
        self.email_var  = tk.StringVar()
        self.pos_var    = tk.StringVar()
        self.pw_var     = tk.StringVar()
        self.cpw_var    = tk.StringVar()

        field("Full Name",    self.name_var,  "Juan Dela Cruz")
        field("Email",        self.email_var, "you@company.com")
        field("Position",     self.pos_var,   "e.g. Developer")

        # Department dropdown
        ctk.CTkLabel(inner, text="Department", font=FONT_LABEL,
                     text_color=TEXT_DARK, anchor="w").pack(fill="x")
        self.dept_var = tk.StringVar(value=DEPARTMENTS[0])
        ctk.CTkOptionMenu(inner, values=DEPARTMENTS, variable=self.dept_var,
                          fg_color=BG_INPUT, button_color=TEAL,
                          button_hover_color=TEAL_DARK, text_color=TEXT_DARK,
                          font=FONT_BODY, corner_radius=8,
                          width=380, height=34).pack(pady=(3, 10), fill="x")

        field("Password",         self.pw_var,  "Min. 6 characters", show="•")
        field("Confirm Password",  self.cpw_var, "Repeat password",   show="•")

        self.error_var = tk.StringVar()
        ctk.CTkLabel(inner, textvariable=self.error_var, font=FONT_SMALL,
                     text_color=RED).pack(pady=(0, 4))

        make_btn(inner, "Create Account", command=self._do_register,
                 width=380, height=40).pack(fill="x")

        hint = ctk.CTkFrame(inner, fg_color="transparent")
        hint.pack(pady=(8, 0))
        ctk.CTkLabel(hint, text="Already have an account? ", font=FONT_SMALL,
                     text_color=TEXT_MUTED).pack(side="left")
        ctk.CTkButton(hint, text="Sign in", font=FONT_SMALL,
                      fg_color="transparent", hover_color=TEAL_LIGHT,
                      text_color=TEAL, command=self.on_back,
                      width=50, height=20, corner_radius=4).pack(side="left")

    def _do_register(self):
        self.on_register(
            self.name_var.get(), self.email_var.get(),
            self.pw_var.get(), self.cpw_var.get(),
            self.dept_var.get(), self.pos_var.get()
        )

    def show_error(self, msg):
        self.error_var.set(msg)
