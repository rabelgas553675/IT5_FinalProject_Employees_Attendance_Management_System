"""
utils/widgets.py
Reusable widget factories for the AttendPro UI.
"""

import tkinter as tk
import customtkinter as ctk
from utils.theme import *
# Note: BORDER is already defined in theme.py as "#D0DDE8" — do not redefine here.

# ── Scrollable frame ─────────────────────────────────────────
class ScrollableFrame(ctk.CTkScrollableFrame):
    def __init__(self, parent, **kw):
        kw.setdefault("fg_color", BG_MAIN)
        kw.setdefault("corner_radius", 0)
        kw.setdefault("scrollbar_button_color", BORDER)
        kw.setdefault("scrollbar_button_hover_color", TEAL)
        super().__init__(parent, **kw)


# ── Cards ─────────────────────────────────────────────────────
def make_card(parent, **kw):
    kw.setdefault("fg_color", BG_CARD)
    kw.setdefault("corner_radius", 14)
    kw.setdefault("border_width", 1)
    kw.setdefault("border_color", BORDER)
    return ctk.CTkFrame(parent, **kw)


def make_stat_card(parent, label, value, color, width=170):
    """Stat card: label on top, big coloured number below."""
    card = make_card(parent, width=width)
    card.pack_propagate(False)
    inner = ctk.CTkFrame(card, fg_color="transparent")
    inner.pack(fill="both", expand=True, padx=18, pady=16)
    ctk.CTkLabel(inner, text=label, font=FONT_SMALL,
                 text_color=TEXT_MUTED, anchor="w").pack(anchor="w")
    ctk.CTkLabel(inner, text=str(value), font=FONT_STAT,
                 text_color=color, anchor="w").pack(anchor="w", pady=(4, 0))
    return card


def make_icon_stat_card(parent, label, value, icon, badge_text, badge_fg,
                         icon_bg, width=170):
    """Stat card with icon circle + badge (Reports page)."""
    card = make_card(parent, width=width)
    card.pack_propagate(False)
    inner = ctk.CTkFrame(card, fg_color="transparent")
    inner.pack(fill="both", expand=True, padx=16, pady=14)

    # top row: icon + badge
    top = ctk.CTkFrame(inner, fg_color="transparent")
    top.pack(fill="x", pady=(0, 8))
    ico_wrap = ctk.CTkFrame(top, width=38, height=38,
                            fg_color=icon_bg, corner_radius=10)
    ico_wrap.pack(side="left")
    ico_wrap.pack_propagate(False)
    ctk.CTkLabel(ico_wrap, text=icon, font=(FONT_FAMILY, 16),
                 text_color=TEAL).place(relx=.5, rely=.5, anchor="center")
    ctk.CTkLabel(top, text=badge_text, font=FONT_BADGE,
                 fg_color=badge_fg, text_color=TEXT_WHITE,
                 corner_radius=10, width=46, height=20).pack(side="right", anchor="n")

    ctk.CTkLabel(inner, text=label, font=FONT_SMALL,
                 text_color=TEXT_MUTED, anchor="w").pack(anchor="w")
    ctk.CTkLabel(inner, text=str(value), font=(FONT_FAMILY, 20, "bold"),
                 text_color=TEXT_DARK, anchor="w").pack(anchor="w", pady=(4, 0))
    return card


# ── Buttons ──────────────────────────────────────────────────
def make_btn(parent, text, command=None, width=120, height=36,
             font=None, color=None, hover=None, text_color=None):
    return ctk.CTkButton(
        parent, text=text, command=command,
        width=width, height=height,
        font=font or FONT_SMALL,
        fg_color=color or TEAL,
        hover_color=hover or TEAL_DARK,
        text_color=text_color or TEXT_WHITE,
        corner_radius=10,
    )


def make_danger_btn(parent, text, command=None, width=120, height=36):
    return ctk.CTkButton(
        parent, text=text, command=command,
        width=width, height=height,
        font=FONT_SMALL,
        fg_color=RED, hover_color="#DC2626",
        text_color=TEXT_WHITE, corner_radius=10,
    )


def make_outline_btn(parent, text, command=None, width=100, height=36):
    return ctk.CTkButton(
        parent, text=text, command=command,
        width=width, height=height,
        font=FONT_SMALL,
        fg_color="transparent",
        hover_color=BG_INPUT,
        text_color=TEXT_MID,
        border_width=1, border_color=BORDER,
        corner_radius=10,
    )


# ── Entry ────────────────────────────────────────────────────
def make_entry(parent, width=300, placeholder="", textvariable=None, show=""):
    return ctk.CTkEntry(
        parent, width=width,
        fg_color=BG_INPUT,
        border_color=BORDER, border_width=1,
        text_color=TEXT_DARK,
        placeholder_text=placeholder,
        placeholder_text_color=TEXT_MUTED,
        font=FONT_BODY,
        corner_radius=8,
        textvariable=textvariable,
        show=show
    )


# ── Label ────────────────────────────────────────────────────
def make_label(parent, text, font=None, color=None, anchor="w", **kw):
    return ctk.CTkLabel(
        parent, 
        text=text, 
        font=font or FONT_BODY, 
        text_color=color or TEXT_DARK,
        anchor=anchor,
        **kw
    )


# ── Avatar circle / square ────────────────────────────────────
def make_avatar(parent, initials, size=44, color=None, radius=None):
    color = color or TEAL
    radius = radius if radius is not None else size // 2
    av = ctk.CTkFrame(parent, width=size, height=size,
                      fg_color=color, corner_radius=radius)
    av.pack_propagate(False)
    font_size = max(10, size // 3)
    ctk.CTkLabel(av, text=initials,
                 font=(FONT_FAMILY, font_size, "bold"),
                 text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")
    return av


# ── Badge label ───────────────────────────────────────────────
def make_badge(parent, text):
    fg, tc = STATUS_COLORS.get(text, (TEXT_MUTED, TEXT_WHITE))
    return ctk.CTkLabel(parent, text=text, font=FONT_BADGE,
                        fg_color=fg, text_color=tc,
                        corner_radius=10, width=70, height=22)


# ── Sidebar nav button ─────────────────────────────────────────
class NavButton(ctk.CTkFrame):
    """Icon + text nav item that highlights when active."""
    def __init__(self, parent, text, icon, command=None, **kw):
        super().__init__(parent, fg_color="transparent", corner_radius=20, cursor="hand2")
        self._active = False
        self._cmd = command
        self._text = text
        self._icon = icon
        self._build()

    def _build(self):
        # Icon label
        self._icon_lbl = ctk.CTkLabel(self, text=self._icon, font=(FONT_FAMILY, 15), width=35)
        self._icon_lbl.pack(side="left", padx=(15, 10), pady=10)

        # Text label
        self._text_lbl = ctk.CTkLabel(self, text=self._text, font=(FONT_FAMILY, 12, "bold"), anchor="w")
        self._text_lbl.pack(side="left", padx=(0, 15), pady=10, fill="x", expand=True)

        # Bind click and hover to all components
        for w in (self, self._icon_lbl, self._text_lbl):
            w.bind("<Button-1>", self._click)
            w.bind("<Enter>", self._enter)
            w.bind("<Leave>", self._leave)
        
        self.set_active(False)

    def _click(self, _=None):
        if self._cmd: 
            self._cmd()

    def _enter(self, _=None):
        if not self._active:
            # Subtle hover blue/grey
            self.configure(fg_color="#BDD2DD") 

    def _leave(self, _=None):
        if not self._active:
            self.configure(fg_color="transparent")

    def set_active(self, val: bool):
        self._active = val
        if val:
            self.configure(fg_color=TEAL)
            self._icon_lbl.configure(text_color=TEXT_WHITE)
            self._text_lbl.configure(text_color=TEXT_WHITE)
        else:
            self.configure(fg_color="transparent")
            self._icon_lbl.configure(text_color=TEXT_MID)
            self._text_lbl.configure(text_color=TEXT_MID)


# ── Toast notification ─────────────────────────────────────────
class Toaster:
    def __init__(self, parent):
        self._parent = parent
        self._lbl = None

    def show(self, message, kind="success"):
        if self._lbl:
            try: self._lbl.destroy()
            except: pass
            
        colors = {"success": TEAL, "error": RED, "info": BLUE}
        fg = colors.get(kind, TEAL)
        
        self._lbl = ctk.CTkLabel(
            self._parent, text=f"  {message}  ",
            font=FONT_BODY, fg_color=fg,
            text_color=TEXT_WHITE, corner_radius=10)
        self._lbl.place(relx=0.5, rely=0.96, anchor="center")
        self._parent.after(3000, self._hide)

    def _hide(self):
        if self._lbl:
            try: self._lbl.destroy()
            except: pass
            self._lbl = None


# ── Detail row helper (label + value stacked) ─────────────────
def detail_col(parent, label, value):
    f = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(f, text=label, font=FONT_TINY,
                 text_color=TEXT_MUTED, anchor="w").pack(anchor="w")
    ctk.CTkLabel(f, text=str(value), font=(FONT_FAMILY, 11, "bold"),
                 text_color=TEXT_DARK, anchor="w").pack(anchor="w", pady=(2, 0))
    return f