import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import winsound
import os

import scanner
import quarantine
import realtime

LOG_FILE = os.path.join(os.path.dirname(__file__), "logs.txt")

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Culori tema glass/glow
BG        = "#0d0d1a"
PANEL     = "#12122a"
CARD      = "#1a1a35"
ACCENT    = "#7c3aed"
ACCENT2   = "#06b6d4"
GLOW_RED  = "#ef4444"
GLOW_GRN  = "#22c55e"
GLOW_YLW  = "#eab308"
TEXT      = "#e2e8f0"
SUBTEXT   = "#64748b"


class SpikeAVApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SpikeAV Mini")
        self.root.geometry("900x580")
        self.root.configure(fg_color=BG)
        self.root.state("zoomed")

        self.realtime_running = False
        self.rt_folder = None

        self._build_ui()

    def _build_ui(self):
        # ── Sidebar ────────────────────────────────────────────
        sidebar = ctk.CTkFrame(self.root, width=200, fg_color=PANEL, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="⚡ SpikeAV", font=ctk.CTkFont("Segoe UI", 20, "bold"),
                     text_color=ACCENT2).pack(pady=(28, 4))
        ctk.CTkLabel(sidebar, text="Mini Edition",
                     font=ctk.CTkFont("Segoe UI", 10), text_color=SUBTEXT).pack(pady=(0, 20))

        ctk.CTkButton(sidebar, text="🔄  Refresh", anchor="w",
                      font=ctk.CTkFont("Segoe UI", 12),
                      fg_color=ACCENT, hover_color="#6d28d9",
                      corner_radius=8, height=36,
                      command=self._refresh_all).pack(fill="x", padx=12, pady=(0, 14))

        self.nav_buttons = {}
        nav_items = [
            ("🛡  Dashboard", "dashboard"),
            ("☣  Carantina",  "quarantine"),
            ("📋  Loguri",     "logs"),
            ("🔍  Real-Time",  "realtime"),
        ]
        for label, key in nav_items:
            btn = ctk.CTkButton(sidebar, text=label, anchor="w",
                                font=ctk.CTkFont("Segoe UI", 13),
                                fg_color="transparent", hover_color=CARD,
                                text_color=TEXT, corner_radius=8,
                                command=lambda k=key: self._show_tab(k))
            btn.pack(fill="x", padx=12, pady=4)
            self.nav_buttons[key] = btn

        # ── Content area ───────────────────────────────────────
        self.content = ctk.CTkFrame(self.root, fg_color=BG, corner_radius=0)
        self.content.pack(side="left", fill="both", expand=True)

        self.tabs = {}
        self.tabs["dashboard"]  = self._make_dashboard()
        self.tabs["quarantine"] = self._make_quarantine()
        self.tabs["logs"]       = self._make_logs()
        self.tabs["realtime"]   = self._make_realtime()

        self._show_tab("dashboard")

    def _show_tab(self, key):
        for k, frame in self.tabs.items():
            frame.pack_forget()
        self.tabs[key].pack(fill="both", expand=True, padx=24, pady=20)
        for k, btn in self.nav_buttons.items():
            btn.configure(fg_color=ACCENT if k == key else "transparent")

    def _refresh_all(self):
        self._refresh_quarantine()
        self._refresh_logs()

    # ── DASHBOARD ──────────────────────────────────────────────
    def _make_dashboard(self):
        f = ctk.CTkFrame(self.content, fg_color="transparent")

        ctk.CTkLabel(f, text="Dashboard", font=ctk.CTkFont("Segoe UI", 22, "bold"),
                     text_color=TEXT).pack(anchor="w", pady=(0, 16))

        # Status card
        card = ctk.CTkFrame(f, fg_color=CARD, corner_radius=16)
        card.pack(fill="x", pady=(0, 14))

        self.status_label = ctk.CTkLabel(card, text="🟢  Status: Inactiv",
                                         font=ctk.CTkFont("Segoe UI", 15, "bold"),
                                         text_color=GLOW_GRN)
        self.status_label.pack(pady=(18, 4))

        self.scan_result = ctk.CTkLabel(card, text="Niciun scan efectuat.",
                                        font=ctk.CTkFont("Segoe UI", 10),
                                        text_color=SUBTEXT)
        self.scan_result.pack(pady=(0, 18))

        self.scan_btn = ctk.CTkButton(f, text="  Alege folder și scanează",
                                      font=ctk.CTkFont("Segoe UI", 13, "bold"),
                                      fg_color=ACCENT, hover_color="#6d28d9",
                                      corner_radius=12, height=44,
                                      command=self._start_scan)
        self.scan_btn.pack(pady=8, ipadx=10)

        self.progress = ctk.CTkProgressBar(f, width=500, progress_color=ACCENT2,
                                           fg_color=CARD)
        self.progress.set(0)
        self.progress.pack(pady=(10, 2))

        self.progress_pct = ctk.CTkLabel(f, text="", font=ctk.CTkFont("Consolas", 10),
                                         text_color=SUBTEXT)
        self.progress_pct.pack()

        return f

    def _play_sound(self, kind):
        try:
            if kind == "scan_start":
                winsound.Beep(800, 150)
            elif kind == "clean":
                winsound.Beep(1000, 100)
                winsound.Beep(1200, 150)
            elif kind == "threat":
                winsound.Beep(400, 200)
                winsound.Beep(300, 300)
            elif kind == "threat_rt":
                winsound.Beep(350, 400)
        except Exception:
            pass

    def _start_scan(self):
        folder = filedialog.askdirectory(title="Selecteaza folderul de scanat")
        if not folder:
            return
        self.status_label.configure(text="🟡  Status: Scanare in curs...", text_color=GLOW_YLW)
        self.scan_result.configure(text="")
        self.progress_pct.configure(text="0%")
        self.scan_btn.configure(state="disabled")
        self.progress.set(0)
        threading.Thread(target=self._run_scan, args=(folder,), daemon=True).start()
        threading.Thread(target=self._play_sound, args=("scan_start",), daemon=True).start()

    def _update_progress(self, current, total):
        if total == 0:
            return
        pct = current / total
        self.progress.set(pct)
        self.progress_pct.configure(text=f"{int(pct * 100)}%  ({current}/{total} fisiere)")

    def _run_scan(self, folder):
        threats = scanner.scan_folder(folder, progress_callback=self._update_progress)
        self.progress.set(1)
        self.progress_pct.configure(text="100%")
        self.scan_btn.configure(state="normal")
        if threats:
            for path in threats:
                quarantine.move_to_quarantine(path)
            msg = f"⚠  {len(threats)} amenintare(i) gasite și mutate în carantina."
            self.status_label.configure(text="🔴  Status: Amenintari gasite!", text_color=GLOW_RED)
            threading.Thread(target=self._play_sound, args=("threat",), daemon=True).start()
        else:
            msg = "✔  Nicio amenintare gasita. Sistemul este curat."
            self.status_label.configure(text="🟢  Status: Curat", text_color=GLOW_GRN)
            threading.Thread(target=self._play_sound, args=("clean",), daemon=True).start()
        self.scan_result.configure(text=msg, text_color=TEXT)
        self._refresh_quarantine()
        self._refresh_logs()

    # ── CARANTINA ──────────────────────────────────────────────
    def _make_quarantine(self):
        f = ctk.CTkFrame(self.content, fg_color="transparent")

        ctk.CTkLabel(f, text="Carantina", font=ctk.CTkFont("Segoe UI", 22, "bold"),
                     text_color=TEXT).pack(anchor="w", pady=(0, 16))

        self.quarantine_box = ctk.CTkTextbox(f, fg_color=CARD, text_color=ACCENT2,
                                             font=ctk.CTkFont("Consolas", 11),
                                             corner_radius=12, state="disabled")
        self.quarantine_box.pack(fill="both", expand=True, pady=(0, 12))

        ctk.CTkButton(f, text="🗑  Sterge fisierul selectat",
                      fg_color=GLOW_RED, hover_color="#b91c1c",
                      corner_radius=10, height=38,
                      command=self._delete_quarantine_item).pack(pady=4)

        self._refresh_quarantine()
        return f

    def _refresh_quarantine(self):
        items = quarantine.list_quarantine()
        self.quarantine_box.configure(state="normal")
        self.quarantine_box.delete("1.0", "end")
        if items:
            for item in items:
                self.quarantine_box.insert("end", f"  ☣  {item}\n")
        else:
            self.quarantine_box.insert("end", "  Carantina este goala.")
        self.quarantine_box.configure(state="disabled")

    def _delete_quarantine_item(self):
        try:
            line = self.quarantine_box.get("insert linestart", "insert lineend").strip()
            name = line.replace("☣", "").strip()
            if name and name != "Carantina este goala.":
                quarantine.delete_from_quarantine(name)
                self._refresh_quarantine()
        except Exception:
            messagebox.showinfo("Info", "Click pe un fisier din lista, apoi apasa Sterge.")

    # ── LOGURI ─────────────────────────────────────────────────
    def _make_logs(self):
        f = ctk.CTkFrame(self.content, fg_color="transparent")

        ctk.CTkLabel(f, text="Loguri", font=ctk.CTkFont("Segoe UI", 22, "bold"),
                     text_color=TEXT).pack(anchor="w", pady=(0, 16))

        self.log_box = ctk.CTkTextbox(f, fg_color=CARD, text_color=GLOW_GRN,
                                      font=ctk.CTkFont("Consolas", 11),
                                      corner_radius=12, state="disabled")
        self.log_box.pack(fill="both", expand=True, pady=(0, 12))

        ctk.CTkButton(f, text="🧹  Curata loguri",
                      fg_color=CARD, hover_color=ACCENT,
                      corner_radius=10, height=38,
                      command=self._clear_logs).pack(pady=4)

        self._refresh_logs()
        return f

    def _refresh_logs(self):
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r", encoding="utf-8") as lf:
                content = lf.read()
        else:
            content = "Niciun log disponibil."
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.insert("end", content)
        self.log_box.configure(state="disabled")
        self.log_box.see("end")

    def _clear_logs(self):
        open(LOG_FILE, "w").close()
        self._refresh_logs()

    # ── REAL-TIME ──────────────────────────────────────────────
    def _make_realtime(self):
        f = ctk.CTkFrame(self.content, fg_color="transparent")

        ctk.CTkLabel(f, text="Real-Time Monitor", font=ctk.CTkFont("Segoe UI", 22, "bold"),
                     text_color=TEXT).pack(anchor="w", pady=(0, 6))
        ctk.CTkLabel(f, text="Orice fisier nou in folderul ales este verificat automat.",
                     font=ctk.CTkFont("Segoe UI", 10), text_color=SUBTEXT).pack(anchor="w", pady=(0, 18))

        card = ctk.CTkFrame(f, fg_color=CARD, corner_radius=16)
        card.pack(fill="x", pady=(0, 16))

        self.rt_folder_label = ctk.CTkLabel(card, text="📁  Niciun folder selectat",
                                            font=ctk.CTkFont("Consolas", 10),
                                            text_color=ACCENT2)
        self.rt_folder_label.pack(pady=(16, 4))

        self.rt_status = ctk.CTkLabel(card, text="⚪  Inactiv",
                                      font=ctk.CTkFont("Segoe UI", 12, "bold"),
                                      text_color=SUBTEXT)
        self.rt_status.pack(pady=(0, 16))

        btn_row = ctk.CTkFrame(f, fg_color="transparent")
        btn_row.pack()

        ctk.CTkButton(btn_row, text="📂  Selecteaza folder",
                      fg_color=CARD, hover_color=ACCENT,
                      corner_radius=10, height=40, width=180,
                      command=self._choose_rt_folder).pack(side="left", padx=8)

        self.rt_btn = ctk.CTkButton(btn_row, text="▶  Porneste",
                                    fg_color=GLOW_GRN, hover_color="#16a34a",
                                    text_color="#000", corner_radius=10, height=40, width=160,
                                    font=ctk.CTkFont("Segoe UI", 13, "bold"),
                                    command=self._toggle_realtime)
        self.rt_btn.pack(side="left", padx=8)

        return f

    def _choose_rt_folder(self):
        folder = filedialog.askdirectory(title="Folder de monitorizat")
        if folder:
            self.rt_folder = folder
            self.rt_folder_label.configure(text=f"📁  {folder}")

    def _toggle_realtime(self):
        if not self.realtime_running:
            if not self.rt_folder:
                messagebox.showwarning("Atentie", "Selecteaza mai intai un folder.")
                return
            self.realtime_running = True
            self.rt_btn.configure(text="⏹  Opreste", fg_color=GLOW_RED, hover_color="#b91c1c",
                                  text_color=TEXT)
            self.rt_status.configure(text="🟢  Monitorizare activa...", text_color=GLOW_GRN)
            threading.Thread(
                target=realtime.watch_folder,
                args=(self.rt_folder, lambda: self.realtime_running, self._on_threat_found),
                daemon=True
            ).start()
        else:
            self.realtime_running = False
            self.rt_btn.configure(text="▶  Porneste", fg_color=GLOW_GRN, hover_color="#16a34a",
                                  text_color="#000")
            self.rt_status.configure(text="⚪  Inactiv", text_color=SUBTEXT)

    def _on_threat_found(self, path):
        self.rt_status.configure(
            text=f"🔴  Amenintare: {os.path.basename(path)}", text_color=GLOW_RED)
        threading.Thread(target=self._play_sound, args=("threat_rt",), daemon=True).start()
        self._refresh_quarantine()
        self._refresh_logs()


if __name__ == "__main__":
    root = ctk.CTk()
    app = SpikeAVApp(root)
    root.mainloop()
