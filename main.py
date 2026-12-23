import tkinter as tk
from tkinter import colorchooser
import ctypes
from ctypes import wintypes
import math
import json
import os
import sys
import winreg

user32 = ctypes.windll.user32
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
VK_LBUTTON = 0x01
VK_RBUTTON = 0x02

APP_NAME = "proIIIkaUtilites"
CONFIG_FILE = "proIIIka_config.json"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"

THEMES = {
    "Claude": {
        "bg": "#21201C", "card": "#2B2A26", "input": "#191815",
        "border": "#3D3B35", "accent": "#D97757", "text": "#ECEBE4", "muted": "#9C9A92"
    },
    "Cyberpunk": {
        "bg": "#121218", "card": "#1A1A24", "input": "#0E0E14",
        "border": "#00F3FF", "accent": "#BD00FF", "text": "#FFFFFF", "muted": "#8A8A9E"
    },
    "Midnight": {
        "bg": "#0F172A", "card": "#1E293B", "input": "#0B1120",
        "border": "#334155", "accent": "#38BDF8", "text": "#F8FAFC", "muted": "#94A3B8"
    },
    "Emerald": {
        "bg": "#111A16", "card": "#192620", "input": "#0B120F",
        "border": "#283D33", "accent": "#10B981", "text": "#ECFDF5", "muted": "#86EFAC"
    }
}

DEFAULT_CONFIG = {
    "user_name": "proIIIka",
    "theme": "Claude",
    "custom_accent": "#D97757",
    "trail_enabled": True,
    "trail_length": 25,
    "trail_width": 6,
    "trail_color": "#D97757",
    "rainbow_mode": False,
    "click_enabled": True,
    "click_radius": 45,
    "click_color": "#D97757"
}

class ProIIIkaUtilites:
    def __init__(self):
        self.config = self.load_config()
        self.points = []
        self.ripples = []
        self.hue = 0.0
        self.lmb_down = False
        self.rmb_down = False

        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("410x675")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.overlay = tk.Toplevel(self.root)
        self.overlay.overrideredirect(True)
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.overlay.geometry(f"{screen_w}x{screen_h}+0+0")
        self.overlay.attributes("-topmost", True)
        self.transparent_bg = "#010101"
        self.overlay.attributes("-transparentcolor", self.transparent_bg)
        self.overlay.configure(bg=self.transparent_bg)

        self.canvas = tk.Canvas(
            self.overlay, width=screen_w, height=screen_h,
            bg=self.transparent_bg, highlightthickness=0
        )
        self.canvas.pack()

        self.overlay.update_idletasks()
        self.make_click_through(self.overlay)

        self.build_ui()
        self.animate()

    def make_click_through(self, window):
        try:
            hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
            if hwnd == 0:
                hwnd = window.winfo_id()
            style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(
                hwnd, GWL_EXSTYLE,
                style | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW
            )
        except Exception:
            pass

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    return {**DEFAULT_CONFIG, **json.load(f)}
            except Exception:
                pass
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def is_autostart_enabled(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ) as key:
                winreg.QueryValueEx(key, APP_NAME)
                return True
        except Exception:
            return False

    def toggle_autostart(self):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
                if self.is_autostart_enabled():
                    winreg.DeleteValue(key, APP_NAME)
                else:
                    exe_path = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
                    winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, f'"{exe_path}"')
        except Exception:
            pass
        self.update_autostart_btn()

    def update_autostart_btn(self):
        p = self.get_palette()
        if self.is_autostart_enabled():
            self.autostart_btn.config(text="✓ В автозапуске Windows (отключить)", bg=p["accent"], fg="#FFFFFF")
        else:
            self.autostart_btn.config(text="+ Добавить в автозапуск Windows", bg=p["card"], fg=p["text"])

    def get_palette(self):
        t = THEMES.get(self.config.get("theme", "Claude"), THEMES["Claude"]).copy()
        if self.config.get("custom_accent"):
            t["accent"] = self.config["custom_accent"]
        return t

    def build_ui(self):
        for w in self.root.winfo_children():
            if w != self.overlay:
                w.destroy()

        p = self.get_palette()
        self.root.configure(bg=p["bg"])

        header = tk.Frame(self.root, bg=p["bg"])
        header.pack(fill="x", padx=22, pady=(16, 4))
        tk.Label(
            header, text="✳ proIIIkaUtilites", font=("Georgia", 16),
            fg=p["text"], bg=p["bg"]
        ).pack(side="left")

        theme_bar = tk.Frame(self.root, bg=p["bg"])
        theme_bar.pack(fill="x", padx=22, pady=(2, 6))
        for t_name in THEMES:
            is_active = (self.config.get("theme") == t_name)
            tk.Button(
                theme_bar, text=t_name, font=("Segoe UI", 8, "bold"),
                bg=p["accent"] if is_active else p["card"],
                fg="#FFFFFF" if is_active else p["muted"],
                relief="flat", cursor="hand2",
                command=lambda n=t_name: self.set_theme(n)
            ).pack(side="left", padx=(0, 5), ipadx=6, ipady=2)

        tk.Button(
            theme_bar, text="🎨 Свой цвет", font=("Segoe UI", 8, "bold"),
            bg=p["card"], fg=p["text"], relief="flat", cursor="hand2",
            command=self.pick_custom_accent
        ).pack(side="right", ipadx=6, ipady=2)

        banner_border = tk.Frame(self.root, bg=p["border"], padx=1, pady=1)
        banner_border.pack(fill="x", padx=22, pady=8)
        banner_inner = tk.Frame(banner_border, bg=p["card"], padx=16, pady=12)
        banner_inner.pack(fill="both")

        tk.Label(
            banner_inner, text="PERSONAL WORKSPACE", font=("Segoe UI", 8, "bold"),
            fg=p["accent"], bg=p["card"]
        ).pack()

        self.name_label = tk.Label(
            banner_inner, text=self.config["user_name"], font=("Georgia", 22),
            fg=p["text"], bg=p["card"]
        )
        self.name_label.pack(pady=(2, 8))

        name_edit_frame = tk.Frame(banner_inner, bg=p["card"])
        name_edit_frame.pack()
        self.name_entry = tk.Entry(
            name_edit_frame, font=("Segoe UI", 9), bg=p["input"], fg=p["text"],
            insertbackground=p["accent"], relief="flat", width=18, justify="center",
            highlightthickness=1, highlightbackground=p["border"], highlightcolor=p["accent"]
        )
        self.name_entry.insert(0, self.config["user_name"])
        self.name_entry.pack(side="left", padx=6, ipady=4)

        tk.Button(
            name_edit_frame, text="Обновить", font=("Segoe UI", 9, "bold"),
            bg=p["accent"], fg="#FFFFFF", relief="flat", cursor="hand2",
            command=self.update_name
        ).pack(side="left", ipady=2, ipadx=10)

        card1_border = tk.Frame(self.root, bg=p["border"], padx=1, pady=1)
        card1_border.pack(fill="x", padx=22, pady=7)
        card1 = tk.Frame(card1_border, bg=p["card"], padx=16, pady=10)
        card1.pack(fill="both")

        self.trail_var = tk.BooleanVar(value=self.config["trail_enabled"])
        tk.Checkbutton(
            card1, text="Включить шлейф курсора", variable=self.trail_var,
            font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"],
            selectcolor=p["input"], activebackground=p["card"], activeforeground=p["accent"],
            command=self.sync_settings
        ).pack(anchor="w")

        self.rainbow_var = tk.BooleanVar(value=self.config["rainbow_mode"])
        tk.Checkbutton(
            card1, text="RGB Радужный перелив", variable=self.rainbow_var,
            font=("Segoe UI", 9), fg=p["muted"], bg=p["card"],
            selectcolor=p["input"], activebackground=p["card"], activeforeground=p["accent"],
            command=self.sync_settings
        ).pack(anchor="w", pady=(2, 6))

        tk.Label(card1, text="Длина шлейфа:", font=("Segoe UI", 9), fg=p["muted"], bg=p["card"]).pack(anchor="w")
        self.len_scale = tk.Scale(
            card1, from_=5, to=60, orient="horizontal", bg=p["card"], fg=p["text"],
            troughcolor=p["input"], highlightthickness=0, activebackground=p["accent"],
            command=lambda _: self.sync_settings()
        )
        self.len_scale.set(self.config["trail_length"])
        self.len_scale.pack(fill="x")

        tk.Label(card1, text="Толщина линии:", font=("Segoe UI", 9), fg=p["muted"], bg=p["card"]).pack(anchor="w", pady=(4, 0))
        self.width_scale = tk.Scale(
            card1, from_=2, to=16, orient="horizontal", bg=p["card"], fg=p["text"],
            troughcolor=p["input"], highlightthickness=0, activebackground=p["accent"],
            command=lambda _: self.sync_settings()
        )
        self.width_scale.set(self.config["trail_width"])
        self.width_scale.pack(fill="x")

        self.trail_color_btn = tk.Button(
            card1, text="Цвет шлейфа", font=("Segoe UI", 9, "bold"),
            bg=self.config["trail_color"], fg="#FFFFFF", relief="flat", cursor="hand2",
            command=self.pick_trail_color
        )
        self.trail_color_btn.pack(fill="x", pady=(8, 0), ipady=3)

        card2_border = tk.Frame(self.root, bg=p["border"], padx=1, pady=1)
        card2_border.pack(fill="x", padx=22, pady=7)
        card2 = tk.Frame(card2_border, bg=p["card"], padx=16, pady=10)
        card2.pack(fill="both")

        self.click_var = tk.BooleanVar(value=self.config["click_enabled"])
        tk.Checkbutton(
            card2, text="Эффект кругов при клике", variable=self.click_var,
            font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"],
            selectcolor=p["input"], activebackground=p["card"], activeforeground=p["accent"],
            command=self.sync_settings
        ).pack(anchor="w")

        self.click_color_btn = tk.Button(
            card2, text="Цвет кругов при клике", font=("Segoe UI", 9, "bold"),
            bg=self.config["click_color"], fg="#FFFFFF", relief="flat", cursor="hand2",
            command=self.pick_click_color
        )
        self.click_color_btn.pack(fill="x", pady=(8, 0), ipady=3)

        btn_frame = tk.Frame(self.root, bg=p["bg"])
        btn_frame.pack(fill="x", padx=22, pady=8)

        self.autostart_btn = tk.Button(
            btn_frame, text="", font=("Segoe UI", 9, "bold"),
            relief="flat", cursor="hand2",
            highlightthickness=1, highlightbackground=p["border"],
            command=self.toggle_autostart
        )
        self.autostart_btn.pack(fill="x", ipady=5, pady=(0, 6))
        self.update_autostart_btn()

        tk.Button(
            btn_frame, text="Свернуть окно (эффекты останутся)", font=("Segoe UI", 9, "bold"),
            bg=p["card"], fg=p["text"], relief="flat", cursor="hand2",
            highlightthickness=1, highlightbackground=p["border"],
            command=self.root.iconify
        ).pack(fill="x", ipady=5)

    def set_theme(self, theme_name):
        self.config["theme"] = theme_name
        self.config["custom_accent"] = THEMES[theme_name]["accent"]
        self.save_config()
        self.build_ui()

    def pick_custom_accent(self):
        color = colorchooser.askcolor(title="Свой цвет акцента интерфейса")[1]
        if color:
            self.config["custom_accent"] = color
            self.save_config()
            self.build_ui()

    def update_name(self):
        new_name = self.name_entry.get().strip()
        if new_name:
            self.config["user_name"] = new_name
            self.name_label.config(text=new_name)
            self.save_config()

    def pick_trail_color(self):
        color = colorchooser.askcolor(title="Выбор цвета шлейфа")[1]
        if color:
            self.config["trail_color"] = color
            self.trail_color_btn.config(bg=color)
            self.save_config()

    def pick_click_color(self):
        color = colorchooser.askcolor(title="Выбор цвета кликов")[1]
        if color:
            self.config["click_color"] = color
            self.click_color_btn.config(bg=color)
            self.save_config()

    def sync_settings(self):
        self.config["trail_enabled"] = self.trail_var.get()
        self.config["rainbow_mode"] = self.rainbow_var.get()
        self.config["trail_length"] = self.len_scale.get()
        self.config["trail_width"] = self.width_scale.get()
        self.config["click_enabled"] = self.click_var.get()
        self.save_config()

    def hsv_to_hex(self, h):
        r = int((math.sin(h) * 0.5 + 0.5) * 255)
        g = int((math.sin(h + 2.094) * 0.5 + 0.5) * 255)
        b = int((math.sin(h + 4.188) * 0.5 + 0.5) * 255)
        return f"#{r:02x}{g:02x}{b:02x}"

    def draw_trail(self, x, y):
        if not self.config["trail_enabled"]:
            self.points.clear()
            return
        self.points.append((x, y))
        max_len = self.config["trail_length"]
        if len(self.points) > max_len:
            self.points = self.points[-max_len:]
        if len(self.points) > 1:
            self.hue += 0.12
            base_width = self.config["trail_width"]
            for i in range(1, len(self.points)):
                ratio = i / len(self.points)
                w = max(1, int(base_width * ratio))
                col = self.hsv_to_hex(self.hue - (len(self.points) - i) * 0.15) if self.config["rainbow_mode"] else self.config["trail_color"]
                self.canvas.create_line(self.points[i - 1][0], self.points[i - 1][1], self.points[i][0], self.points[i][1], fill=col, width=w, capstyle=tk.ROUND)

    def draw_ripples(self):
        active_ripples = []
        for rp in self.ripples:
            rp["r"] += 3.5
            if rp["r"] < rp["max_r"]:
                r = rp["r"]
                w = max(1, int(3 * (1 - r / rp["max_r"])))
                self.canvas.create_oval(rp["x"] - r, rp["y"] - r, rp["x"] + r, rp["y"] + r, outline=self.config["click_color"], width=w)
                active_ripples.append(rp)
        self.ripples = active_ripples

    def animate(self):
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        x, y = pt.x, pt.y
        lmb_now = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000)
        rmb_now = bool(user32.GetAsyncKeyState(VK_RBUTTON) & 0x8000)
        if self.config["click_enabled"] and ((lmb_now and not self.lmb_down) or (rmb_now and not self.rmb_down)):
            self.ripples.append({"x": x, "y": y, "r": 5, "max_r": self.config["click_radius"]})
        self.lmb_down = lmb_now
        self.rmb_down = rmb_now
        self.canvas.delete("all")
        self.draw_trail(x, y)
        self.draw_ripples()
        self.root.after(16, self.animate)

    def on_close(self):
        self.save_config()
        self.overlay.destroy()
        self.root.destroy()

if __name__ == "__main__":
    app = ProIIIkaUtilites()
    app.root.mainloop()
