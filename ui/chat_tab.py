"""IT TEAM AI - Sohbet sekmesi (streaming + sade + basma animasyonu)"""
from __future__ import annotations
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from core.conversations import ConversationStore

BG = "#0f172a"
PANEL = "#111827"
SIDEBAR = "#0b1220"
BORDER = "#1f2937"
TEXT = "#e5e7eb"
MUTED = "#94a3b8"
ACCENT = "#38bdf8"
USER_BG = "#1e40af"
AI_BG = "#1e293b"


class ChatTab(tk.Frame):
    def __init__(self, parent, engine, cfg):
        super().__init__(parent, bg=BG)
        self.engine = engine
        self.cfg = cfg
        self.store = ConversationStore(owner=cfg.get("_role", "child"))
        self.mode = tk.StringVar(value="child")
        self._stream_label = None
        self._stream_buffer = ""
        self._stream_active = False
        self._dots_idx = 0

        self._build_ui()
        self._load_conversation(self.store.active()["id"])
        self._apply_mode("child", silent=True)
        self._refresh_list()

    def _build_ui(self):
        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True)

        # Sidebar
        self.sidebar = tk.Frame(container, bg=SIDEBAR, width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        nb = tk.Button(self.sidebar, text="+ Yeni sohbet", command=self._new_chat,
                       bg=PANEL, fg=TEXT, font=("Segoe UI", 10, "bold"),
                       relief="flat", activebackground="#1f2937",
                       activeforeground=TEXT, cursor="hand2", pady=10)
        nb.pack(fill="x", padx=10, pady=(14, 8))
        self._press_fx(nb, PANEL, "#0b1220")

        tk.Label(self.sidebar, text="Gecmis", bg=SIDEBAR, fg=MUTED,
                 font=("Segoe UI", 9), anchor="w").pack(fill="x", padx=14, pady=(4, 4))

        lw = tk.Frame(self.sidebar, bg=SIDEBAR)
        lw.pack(fill="both", expand=True, padx=6, pady=4)

        self.chat_list = tk.Listbox(lw, bg=SIDEBAR, fg=TEXT,
                                     font=("Segoe UI", 10),
                                     selectbackground="#1f2937",
                                     selectforeground=ACCENT,
                                     borderwidth=0, highlightthickness=0,
                                     activestyle="none", cursor="hand2")
        self.chat_list.pack(side="left", fill="both", expand=True)
        self.chat_list.bind("<<ListboxSelect>>", self._on_select)
        self.chat_list.bind("<Button-3>", self._on_right_click)

        sb = ttk.Scrollbar(lw, command=self.chat_list.yview)
        sb.pack(side="right", fill="y")
        self.chat_list.config(yscrollcommand=sb.set)

        bot = tk.Frame(self.sidebar, bg=SIDEBAR)
        bot.pack(fill="x", padx=10, pady=10)
        sil_btn = tk.Button(bot, text="Sil", command=self._delete_chat, bg=SIDEBAR,
                            fg=MUTED, font=("Segoe UI", 9), relief="flat",
                            activebackground="#1f2937", cursor="hand2")
        sil_btn.pack(fill="x")
        self._press_fx(sil_btn, SIDEBAR, "#1f2937")

        # Sağ taraf
        right = tk.Frame(container, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        top = tk.Frame(right, bg=BG, pady=10)
        top.pack(fill="x", padx=20)
        self.title_lbl = tk.Label(top, text="Yeni sohbet", bg=BG, fg=TEXT,
                                   font=("Segoe UI", 13, "bold"))
        self.title_lbl.pack(side="left")

        mf = tk.Frame(top, bg=BG)
        mf.pack(side="right")
        for lbl, val in [("Odev", "child"), ("Sohbet", "elder")]:
            tk.Radiobutton(mf, text=lbl, value=val, variable=self.mode,
                           bg=BG, fg=MUTED, selectcolor=BG,
                           activebackground=BG, activeforeground=TEXT,
                           font=("Segoe UI", 9), highlightthickness=0,
                           borderwidth=0,
                           command=lambda v=val: self._apply_mode(v)
                           ).pack(side="left", padx=4)

        mw = tk.Frame(right, bg=BG)
        mw.pack(fill="both", expand=True, padx=20)

        self.canvas = tk.Canvas(mw, bg=BG, highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        sb2 = ttk.Scrollbar(mw, command=self.canvas.yview)
        sb2.pack(side="right", fill="y")
        self.canvas.config(yscrollcommand=sb2.set)

        self.msg_frame = tk.Frame(self.canvas, bg=BG)
        self._win = self.canvas.create_window((0, 0), window=self.msg_frame, anchor="nw")
        self.msg_frame.bind("<Configure>",
                            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
                         lambda e: self.canvas.itemconfig(self._win, width=e.width))
        self.canvas.bind_all("<MouseWheel>",
                             lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

        iw = tk.Frame(right, bg=BG)
        iw.pack(fill="x", padx=20, pady=14)

        box = tk.Frame(iw, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        box.pack(fill="x")

        self.entry = tk.Text(box, height=2, bg=PANEL, fg=TEXT,
                             font=("Segoe UI", 11), wrap="word",
                             insertbackground=TEXT, relief="flat",
                             borderwidth=0, padx=12, pady=10)
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<Return>", self._on_enter)

        btns = tk.Frame(box, bg=PANEL)
        btns.pack(side="right", padx=6, pady=6)

        self.send_btn = tk.Button(btns, text="Gonder", command=self._send,
                                   bg=ACCENT, fg="#0f172a",
                                   font=("Segoe UI", 10, "bold"), relief="flat",
                                   cursor="hand2", padx=10)
        self.send_btn.pack(side="left", padx=2)
        self._press_fx(self.send_btn, ACCENT, "#0ea5e9")

    def _press_fx(self, btn, normal_bg, press_bg=None):
        if press_bg is None:
            press_bg = "#0b1220"
        def on_press(e=None):
            try:
                btn.config(bg=press_bg, relief="sunken")
            except Exception:
                pass
        def on_release(e=None):
            try:
                btn.config(bg=normal_bg, relief="flat")
            except Exception:
                pass
        btn.bind("<ButtonPress-1>", on_press)
        btn.bind("<ButtonRelease-1>", on_release)
        btn.bind("<Leave>", on_release)

    # Sidebar
    def _refresh_list(self):
        self.chat_list.delete(0, "end")
        self._ids = []
        active = self.store.active()["id"]
        for c in self.store.list_for(self.store.owner):
            self._ids.append(c["id"])
            prefix = "* " if c["id"] == active else "  "
            self.chat_list.insert("end", prefix + c["title"])

    def _on_select(self, e):
        sel = self.chat_list.curselection()
        if not sel:
            return
        cid = self._ids[sel[0]]
        if cid != self.store.active()["id"]:
            self._load_conversation(cid)

    def _on_right_click(self, e):
        sel = self.chat_list.curselection()
        if not sel:
            return
        cid = self._ids[sel[0]]
        m = tk.Menu(self, tearoff=0, bg=PANEL, fg=TEXT,
                    activebackground=ACCENT, activeforeground="#0f172a")
        m.add_command(label="Yeniden adlandir", command=lambda: self._rename_chat(cid))
        m.add_command(label="Sil", command=lambda: self._delete_by_id(cid))
        m.tk_popup(e.x_root, e.y_root)

    def _rename_chat(self, cid):
        from tkinter import simpledialog
        c = self.store.get(cid)
        if not c:
            return
        new = simpledialog.askstring("Adlandir", "Yeni baslik:", initialvalue=c["title"])
        if new and new.strip():
            self.store.rename(cid, new.strip()[:50])
            self._refresh_list()
            if cid == self.store.active()["id"]:
                self.title_lbl.config(text=new.strip()[:50])

    def _new_chat(self):
        self.store.create()
        self._load_conversation(self.store.active()["id"])
        self._refresh_list()

    def _delete_chat(self):
        sel = self.chat_list.curselection()
        if not sel:
            return
        self._delete_by_id(self._ids[sel[0]])

    def _delete_by_id(self, cid):
        c = self.store.get(cid)
        if not c:
            return
        if not messagebox.askyesno("Sil", "'" + c["title"] + "' silinsin mi?"):
            return
        self.store.delete(cid)
        self._load_conversation(self.store.active()["id"])
        self._refresh_list()

    def _load_conversation(self, cid):
        c = self.store.get(cid)
        if not c:
            return
        if c.get("owner", "child") != self.store.owner:
            return
        self.store.set_active(cid)
        self.engine.history = []
        self.title_lbl.config(text=c["title"])
        for w in self.msg_frame.winfo_children():
            w.destroy()
        for m in c["messages"]:
            self._render_bubble(m["role"], m["content"])
            self.engine.history.append({"role": m["role"], "content": m["content"]})
        if not c["messages"]:
            g = ("Merhaba! Ben IT TEAM AI. Odevinde adim adim yardim ederim. Hangi ders?"
                 if self.mode.get() == "child"
                 else "Merhaba, ben IT TEAM AI. Bugun nasilsin? Seni dinliyorum.")
            self._append("assistant", g)

    def _render_bubble(self, role, text):
        outer = tk.Frame(self.msg_frame, bg=BG)
        outer.pack(fill="x", pady=6, padx=4)
        is_user = (role == "user")
        bub_bg = USER_BG if is_user else AI_BG
        fg = "#f8fafc" if is_user else TEXT
        holder = tk.Frame(outer, bg=BG)
        holder.pack(side="right" if is_user else "left", padx=6)
        tk.Label(holder, text="Sen" if is_user else "IT TEAM AI",
                 bg=BG, fg=MUTED, font=("Segoe UI", 8, "bold"),
                 anchor="e" if is_user else "w").pack(
                     side="top", anchor="e" if is_user else "w", padx=4)
        b = tk.Label(holder, text=text, bg=bub_bg, fg=fg,
                     font=("Segoe UI", 11), wraplength=560,
                     justify="left", padx=12, pady=8)
        b.pack(anchor="e" if is_user else "w")
        return b

    def _append(self, role, text):
        if not (role == "assistant" and text.startswith("Merhaba")):
            self.store.add_message(self.store.active()["id"], role, text)
        self._render_bubble(role, text)
        self.after(50, lambda: self.canvas.yview_moveto(1.0))

    def _apply_mode(self, mode, silent=False):
        self.engine.set_mode(mode)
        if not silent:
            self.engine.history = []
            for w in self.msg_frame.winfo_children():
                w.destroy()
            g = ("Merhaba! Ben IT TEAM AI. Odevinde adim adim yardim ederim. Hangi ders?"
                 if mode == "child" else "Merhaba, ben IT TEAM AI. Bugun nasilsin?")
            self._render_bubble("assistant", g)

    def _on_enter(self, e):
        if e.state & 0x0001:
            return None
        self._send()
        return "break"

    def _send(self):
        text = self.entry.get("1.0", "end").strip()
        if not text:
            return
        self.entry.delete("1.0", "end")
        self._append("user", text)

        self._stream_buffer = ""
        self._stream_active = True
        self._stream_label = self._render_bubble("assistant", "…")
        self._dots_idx = 0
        self._animate_dots()
        threading.Thread(target=self._get_reply_stream, args=(text,), daemon=True).start()

    def _animate_dots(self):
        if not self._stream_active:
            return
        if self._stream_buffer == "":
            frames = ["·", "··", "···", "··"]
            dots = frames[self._dots_idx % len(frames)]
            try:
                self._stream_label.config(text=dots, fg="#64748b")
            except Exception:
                return
            self._dots_idx += 1
        self.after(420, self._animate_dots)

    def _get_reply_stream(self, text):
        def on_token(tok):
            self.after(0, lambda t=tok: self._append_token(t))
        try:
            answer = self.engine.reply(text, stream=True, on_token=on_token)
            self.after(0, lambda a=answer: self._stream_finalize(a))
        except Exception as e:
            self.after(0, lambda: self._stream_error(str(e)))

    def _append_token(self, tok):
        self._stream_buffer += tok
        try:
            self._stream_label.config(text=self._stream_buffer)
            self.canvas.yview_moveto(1.0)
        except Exception:
            pass

    def _stream_finalize(self, final_answer):
        self._stream_active = False
        try:
            self._stream_label.config(text=final_answer)
            self.store.add_message(self.store.active()["id"], "assistant", final_answer)
            self.canvas.yview_moveto(1.0)
        except Exception:
            pass

    def _stream_error(self, msg):
        self._stream_active = False
        try:
            self._stream_label.config(text="Hata: " + msg)
        except Exception:
            pass
