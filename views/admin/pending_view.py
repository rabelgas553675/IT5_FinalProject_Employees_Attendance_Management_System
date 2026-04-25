"""
views/pending_view.py
Pending user approvals — 2-column card grid, full-width action buttons.
"""

import tkinter as tk
import customtkinter as ctk
from utils.theme import *
from utils.widgets import make_card, make_stat_card, make_btn, make_danger_btn, ScrollableFrame
from views.main_window import build_topbar
from controllers.auth_controller import AuthController


def _initials(name: str) -> str:
    parts = name.strip().split()
    return "".join(p[0].upper() for p in parts[:2]) if parts else "?"


AVATAR_COLORS = [TEAL, BLUE, PURPLE, ORANGE, "#22C55E", "#EC4899"]

def _avatar_color(name: str) -> str:
    return AVATAR_COLORS[sum(ord(c) for c in name) % len(AVATAR_COLORS)]


class PendingView(ctk.CTkFrame):

    def __init__(self, parent, user, toast):
        super().__init__(parent, fg_color=BG_MAIN, corner_radius=0)
        self.user = user
        self.toast = toast
        self._pending = []
        self._build()
        self._load()

    def _build(self):
        build_topbar(self, "User Applications 👥", "Pending Users")

        # Stats
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=28, pady=(16, 0))
        self.st_pending  = make_stat_card(stats, "Pending Review", 0, ORANGE, 200)
        self.st_approved = make_stat_card(stats, "Approved",       0, TEAL,   200)
        self.st_rejected = make_stat_card(stats, "Rejected",       0, RED,    200)
        for c in (self.st_pending, self.st_approved, self.st_rejected):
            c.pack(side="left", padx=(0, 12))

        self.scroll = ScrollableFrame(self, fg_color=BG_MAIN)
        self.scroll.pack(fill="both", expand=True, padx=28, pady=(16, 20))

    def _load(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        self._pending = AuthController.get_pending_users()

        _update_stat(self.st_pending,  len(self._pending))
        _update_stat(self.st_approved, 0)
        _update_stat(self.st_rejected, 0)

        if not self._pending:
            empty = ctk.CTkFrame(self.scroll, fg_color="transparent")
            empty.pack(expand=True, fill="both", pady=60)
            ctk.CTkLabel(empty, text="👥", font=(FONT_FAMILY, 40)).pack()
            ctk.CTkLabel(empty, text="No pending applications",
                         font=FONT_H3, text_color=TEXT_MID).pack(pady=(8, 0))
            ctk.CTkLabel(empty, text="All user applications have been reviewed.",
                         font=FONT_SMALL, text_color=TEXT_MUTED).pack(pady=(4, 0))
            return

        # 2-column grid
        for i in range(0, len(self._pending), 2):
            row = ctk.CTkFrame(self.scroll, fg_color="transparent")
            row.pack(fill="x", pady=(0, 14))
            self._make_card(row, self._pending[i])
            if i + 1 < len(self._pending):
                self._make_card(row, self._pending[i + 1])

    def _make_card(self, parent, u):
        card = make_card(parent)
        card.pack(side="left", padx=(0, 14), fill="both", expand=True)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=16)

        # ── Header: avatar + info + Pending badge ──
        hdr = ctk.CTkFrame(inner, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 12))

        col = _avatar_color(u["name"])
        av = ctk.CTkFrame(hdr, width=44, height=44,
                          fg_color=col, corner_radius=12)
        av.pack(side="left")
        av.pack_propagate(False)
        ctk.CTkLabel(av, text=_initials(u["name"]),
                     font=(FONT_FAMILY, 14, "bold"),
                     text_color=TEXT_WHITE).place(relx=.5, rely=.5, anchor="center")

        info = ctk.CTkFrame(hdr, fg_color="transparent")
        info.pack(side="left", padx=(10, 0), fill="x", expand=True)
        ctk.CTkLabel(info, text=u["name"], font=FONT_H3,
                     text_color=TEXT_DARK, anchor="w").pack(anchor="w")
        ctk.CTkLabel(info, text="✉ " + u.get("email", ""),
                     font=FONT_TINY, text_color=TEXT_MID, anchor="w").pack(anchor="w")
        if u.get("position"):
            ctk.CTkLabel(info, text="💼 " + u["position"],
                         font=FONT_TINY, text_color=TEXT_MUTED, anchor="w").pack(anchor="w")

        # Pending badge top-right
        ctk.CTkLabel(hdr, text="Pending", font=FONT_BADGE,
                     fg_color=ORANGE, text_color=TEXT_WHITE,
                     corner_radius=10, width=60, height=22).pack(
                         side="right", anchor="n")

        # ── Detail box ──
        dbox = ctk.CTkFrame(inner, fg_color=BG_INPUT, corner_radius=10)
        dbox.pack(fill="x", pady=(0, 14))
        din = ctk.CTkFrame(dbox, fg_color="transparent")
        din.pack(fill="x", padx=12, pady=10)

        def det(lbl, val):
            f = ctk.CTkFrame(din, fg_color="transparent")
            f.pack(side="left", padx=(0, 24))
            ctk.CTkLabel(f, text=lbl, font=FONT_TINY,
                         text_color=TEXT_MUTED).pack(anchor="w")
            ctk.CTkLabel(f, text=str(val or "—"),
                         font=(FONT_FAMILY, 11, "bold"),
                         text_color=TEXT_DARK).pack(anchor="w", pady=(2, 0))

        det("Department", u.get("department"))
        det("Applied", str(u.get("created_at", ""))[:10])

        # ── Full-width action buttons ──
        acts = ctk.CTkFrame(inner, fg_color="transparent")
        acts.pack(fill="x")

        make_btn(acts, "✓  Approve",
                 command=lambda uid=u["id"]: self._approve(uid),
                 height=38).pack(side="left", fill="x", expand=True, padx=(0, 8))
        make_danger_btn(acts, "✕  Reject",
                        command=lambda uid=u["id"]: self._reject(uid),
                        height=38).pack(side="left", fill="x", expand=True)

    def _approve(self, user_id):
        ok, msg = AuthController.approve_user(user_id)
        self.toast(msg, "success" if ok else "error")
        self._load()

    def _reject(self, user_id):
        ok, msg = AuthController.reject_user(user_id)
        self.toast(msg, "success" if ok else "error")
        self._load()


def _update_stat(card, value):
    for w in card.winfo_children():
        for ww in w.winfo_children():
            if isinstance(ww, ctk.CTkLabel) and ww.cget("font") == FONT_STAT:
                ww.configure(text=str(value))
                return