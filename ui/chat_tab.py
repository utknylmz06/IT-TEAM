"""IT TEAM AI - Sohbet (balonlar, gece/gunduz)"""
from __future__ import annotations
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox, simpledialog
from core.conversations import ConversationStore

THEMES = {
    "gece": dict(bg="#0f172a", side="#0b1220", panel="#1e293b", text="#e5e7eb",
                 muted="#94a3b8", accent="#38bdf8", user="#2563eb", ai="#1e293b"),
    "gunduz": dict(bg="#f8fafc", side="#e2e8f0", panel="#ffffff", text="#0f172a",
                   muted="#64748b", accent="#0284c7", user="#0284c7", ai="#e2e8f0"),
}
THEME_FILE = Path.home() / ".itteam" / "theme.txt"
FONT = ("Segoe UI", 11)


class Bubble(tk.Canvas):
    def __init__(self, parent, text, color, fg, bg, wrap, user):
        super().__init__(parent, bg=bg, highlightthickness=0)
        self.color, self.fg, self.wrap, self.user = color, fg, wrap, user
        self.set_text(text)

    def set_text(self, text):
        self.delete("all")
        t = self.create_text(24, 14, text=text, anchor="nw", width=self.wrap,
                             font=FONT, fill=self.fg)
        _, _, x2, y2 = self.bbox(t)
        l, top, r, b, k = 8, 2, x2 + 16, y2 + 12, 18
        points = [l+k, top, l+k, top, r-k, top, r-k, top, r, top, r, top+k, r, top+k,
                  r, b-k, r, b-k, r, b, r-k, b, r-k, b, l+k, b, l+k, b,
                  l, b, l, b-k, l, b-k, l, top+k, l, top+k, l, top]
        self.create_polygon(points, smooth=True, fill=self.color)
        if self.user:
            self.create_polygon(r-18, b-2, r+7, b+9, r-3, b-16, fill=self.color)
        else:
            self.create_polygon(l+18, b-2, l-7, b+9, l+3, b-16, fill=self.color)
        self.tag_raise(t)
        self.config(width=r + 8, height=b + 10)


class ChatTab(tk.Frame):
    def __init__(self, parent, engine, cfg):
        super().__init__(parent)
        self.engine, self.cfg = engine, cfg
        self.store = ConversationStore(owner=cfg.get("_role", "child"))
        self.mode = tk.StringVar(value="child")
        self.busy = False
        self.pending = None
        try:
            self.theme = THEME_FILE.read_text().strip()
        except OSError:
            self.theme = "gece"
        if self.theme not in THEMES:
            self.theme = "gece"
        self.engine.set_mode("child")
        self._draw()

    def _button(self, parent, text, command, bg=None, fg=None):
        c = self.c
        b = tk.Label(parent, text=text, bg=bg or c["panel"], fg=fg or c["text"],
                     font=("Segoe UI", 10, "bold"), padx=12, pady=7, cursor="hand2")
        b.bind("<Button-1>", lambda e: command())
        normal = b["bg"]
        b.bind("<Enter>", lambda e: b.config(bg=c["accent"], fg="white"))
        b.bind("<Leave>", lambda e: b.config(bg=normal, fg=fg or c["text"]))
        return b

    def _draw(self):
        for w in self.winfo_children():
            w.destroy()
        c = self.c = THEMES[self.theme]
        self.config(bg=c["bg"])

        side = tk.Frame(self, bg=c["side"], width=240)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self._button(side, "+ Yeni sohbet", self._new_chat).pack(fill="x", padx=10, pady=12)
        self._button(side, "Sil", self._delete_selected).pack(side="bottom", fill="x", padx=10, pady=10)
        self.chat_list = tk.Listbox(side, bg=c["side"], fg=c["text"], font=("Segoe UI", 10),
                                    selectbackground=c["panel"], selectforeground=c["accent"],
                                    borderwidth=0, highlightthickness=0, activestyle="none")
        self.chat_list.pack(fill="both", expand=True, padx=8)
        self.chat_list.bind("<<ListboxSelect>>", self._on_select)
        self.chat_list.bind("<Button-3>", self._menu)
        if self.tk.call("tk", "windowingsystem") == "aqua":
            self.chat_list.bind("<Button-2>", self._menu)

        right = tk.Frame(self, bg=c["bg"])
        right.pack(side="left", fill="both", expand=True)
        top = tk.Frame(right, bg=c["bg"])
        top.pack(fill="x", padx=20, pady=10)
        self.title_lbl = tk.Label(top, bg=c["bg"], fg=c["text"], font=("Segoe UI", 13, "bold"))
        self.title_lbl.pack(side="left")
        other = "\u2600 G\u00fcnd\u00fcz" if self.theme == "gece" else "\u263e Gece"
        self._button(top, other, self._toggle_theme).pack(side="right", padx=(12, 0))
        for label, value in (("Sohbet", "elder"), ("\u00d6dev", "child")):
            on = self.mode.get() == value
            self._button(top, label, lambda v=value: self._set_mode(v),
                         bg=c["accent"] if on else c["panel"],
                         fg="white" if on else c["text"]).pack(side="right", padx=2)

        bottom = tk.Frame(right, bg=c["panel"])
        bottom.pack(side="bottom", fill="x", padx=20, pady=14)
        self._button(bottom, "G\u00f6nder", self._send, bg=c["accent"], fg="white").pack(side="right", padx=8)
        self.entry = tk.Text(bottom, height=2, bg=c["panel"], fg=c["text"], font=FONT,
                             wrap="word", insertbackground=c["text"], relief="flat",
                             highlightthickness=0, padx=12, pady=10)
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<Return>", self._on_enter)

        self.canvas = tk.Canvas(right, bg=c["bg"], highlightthickness=0)
        bar = ttk.Scrollbar(right, command=self.canvas.yview)
        bar.pack(side="right", fill="y")
        self.canvas.pack(fill="both", expand=True, padx=(20, 0))
        self.canvas.config(yscrollcommand=bar.set)
        self.msgs = tk.Frame(self.canvas, bg=c["bg"])
        win = self.canvas.create_window((0, 0), window=self.msgs, anchor="nw")
        self.msgs.bind("<Configure>", lambda e: self.canvas.config(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(win, width=e.width))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(-1 if e.delta > 0 else 1, "units"))
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

        self._load(self.store.active()["id"])
        self._refresh()

    def _toggle_theme(self):
        if self.busy:
            return
        self.theme = "gunduz" if self.theme == "gece" else "gece"
        THEME_FILE.parent.mkdir(exist_ok=True)
        THEME_FILE.write_text(self.theme)
        self._draw()

    def _set_mode(self, mode):
        if self.busy or mode == self.mode.get():
            return
        self.mode.set(mode)
        self.engine.set_mode(mode)
        self._new_chat()
        self._draw()

    def _bubble(self, role, text):
        user = role == "user"
        row = tk.Frame(self.msgs, bg=self.c["bg"])
        row.pack(fill="x", pady=2)
        width = self.canvas.winfo_width()
        wrap = min(560, width - 100) if width > 300 else 560
        b = Bubble(row, text, self.c["user" if user else "ai"],
                   "white" if user else self.c["text"], self.c["bg"], wrap, user)
        b.pack(side="right" if user else "left", padx=8)
        return b

    def _slide(self, b, step=30):
        if b.winfo_exists():
            b.pack_configure(padx=8 + step)
            if step > 0:
                self.after(18, self._slide, b, step - 5)

    def _bottom(self):
        self.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def _load(self, cid):
        conv = self.store.get(cid)
        if not conv or conv.get("owner", "child") != self.store.owner:
            return
        self.store.set_active(cid)
        self.pending = None
        self.title_lbl.config(text=conv["title"])
        for w in self.msgs.winfo_children():
            w.destroy()
        self.engine.history = []
        for m in conv["messages"]:
            self._bubble(m["role"], m["content"])
            self.engine.history.append({"role": m["role"], "content": m["content"]})
        if not conv["messages"]:
            self._bubble("assistant", "Merhaba! Ben IT TEAM AI. Hangi derste yard\u0131m edeyim?"
                         if self.mode.get() == "child" else "Merhaba, bug\u00fcn nas\u0131ls\u0131n?")
        self.after(50, self._bottom)

    def _refresh(self):
        self.chat_list.delete(0, "end")
        self.ids = []
        active = self.store.active()["id"]
        for conv in self.store.list_for(self.store.owner):
            self.ids.append(conv["id"])
            self.chat_list.insert("end", ("\u2022 " if conv["id"] == active else "  ") + conv["title"])

    def _selected(self):
        sel = self.chat_list.curselection()
        return self.ids[sel[0]] if sel else None

    def _on_select(self, e):
        cid = self._selected()
        if cid and cid != self.store.active()["id"]:
            self._load(cid)

    def _menu(self, e):
        i = self.chat_list.nearest(e.y)
        if i < 0:
            return
        cid = self.ids[i]
        m = tk.Menu(self, tearoff=0)
        m.add_command(label="Yeniden adland\u0131r", command=lambda: self._rename(cid))
        m.add_command(label="Sil", command=lambda: self._delete(cid))
        m.tk_popup(e.x_root, e.y_root)

    def _rename(self, cid):
        conv = self.store.get(cid)
        new = simpledialog.askstring("Adland\u0131r", "Yeni ba\u015fl\u0131k:", initialvalue=conv["title"])
        if new and new.strip():
            self.store.rename(cid, new.strip()[:50])
            self._load(self.store.active()["id"])
            self._refresh()

    def _new_chat(self):
        self.store.create()
        self._load(self.store.active()["id"])
        self._refresh()

    def _delete_selected(self):
        if self._selected():
            self._delete(self._selected())

    def _delete(self, cid):
        conv = self.store.get(cid)
        if conv and messagebox.askyesno("Sil", "'" + conv["title"] + "' silinsin mi?"):
            self.store.delete(cid)
            self._load(self.store.active()["id"])
            self._refresh()

    def _on_enter(self, e):
        if e.state & 0x0001:
            return None
        self._send()
        return "break"

    def _send(self):
        text = self.entry.get("1.0", "end").strip()
        if not text or self.busy:
            return
        self.entry.delete("1.0", "end")
        cid = self.store.active()["id"]
        self.store.add_message(cid, "user", text)
        self._slide(self._bubble("user", text))
        self.pending = self._bubble("assistant", "\u2022")
        self.busy = True
        self.buffer = ""
        self._dots(1)
        self._bottom()
        threading.Thread(target=self._work, args=(text, cid), daemon=True).start()

    def _dots(self, n):
        if self.busy and not self.buffer and self.pending:
            self.pending.set_text("\u2022 " * (n % 3 + 1))
            self.after(400, self._dots, n + 1)

    def _work(self, text, cid):
        try:
            answer = self.engine.reply(text, stream=True,
                                       on_token=lambda t: self.after(0, self._token, t))
        except Exception as e:
            answer = "Hata: " + str(e)
        self.after(0, self._finish, answer, cid)

    def _token(self, token):
        self.buffer += token
        if self.pending:
            self.pending.set_text(self.buffer)
            self._bottom()

    def _finish(self, answer, cid):
        self.busy = False
        self.store.add_message(cid, "assistant", answer)
        if self.pending:
            self.pending.set_text(answer)
            self.pending = None
            self._bottom()
