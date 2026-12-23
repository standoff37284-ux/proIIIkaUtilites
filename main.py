import tkinter as tk
from tkinter import colorchooser
import ctypes
from ctypes import wintypes
import math
import json
import os
import sys
import winreg
import random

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
    "NewYear": {
        "title": "❄️ Новогодняя (живая)",
        "desc": "Зимняя ночь с падающим снегом внутри окна",
        "bg": "#0B1628", "card": "#13233C", "input": "#08101E",
        "border": "#38BDF8", "accent": "#EF4444", "text": "#F0F9FF", "muted": "#93C5FD",
        "live": "snow"
    },
    "Mono": {
        "title": "⚪ Чёрно-белая (живая)",
        "desc": "Строгий монохром с живой пульсацией контура",
        "bg": "#09090B", "card": "#141417", "input": "#050507",
        "border": "#52525B", "accent": "#FFFFFF", "text": "#FAFAFA", "muted": "#A1A1AA",
        "live": "pulse"
    },
    "Sakura": {
        "title": "🌸 Сакура",
        "desc": "Тёмно-сливовый стиль с мягким розовым акцентом",
        "bg": "#161018", "card": "#231926", "input": "#120D14",
        "border": "#3B2840", "accent": "#E87A90", "text": "#F7EDF0", "muted": "#A8929B",
        "live": None
    },
    "Claude": {
        "title": "✳ Claude",
        "desc": "Тёплый графит и терракотовый минимализм",
        "bg": "#21201C", "card": "#2B2A26", "input": "#191815",
        "border": "#3D3B35", "accent": "#D97757", "text": "#ECEBE4", "muted": "#9C9A92",
        "live": None
    },
    "Cyberpunk": {
        "title": "⚡ Cyberpunk",
        "desc": "Глубокий тёмный фон с неоновым фиолетовым",
        "bg": "#121218", "card": "#1A1A24", "input": "#0E0E14",
        "border": "#00F3FF", "accent": "#BD00FF", "text": "#FFFFFF", "muted": "#8A8A9E",
        "live": None
    }
}

DEFAULT_CONFIG = {
    "user_name": "proIIIka",
    "theme": "NewYear",
    "custom_accent": "",
    "trail_enabled": True,
    "trail_length": 25,
    "trail_width": 6,
    "trail_color": "#38BDF8",
    "rainbow_mode": False,
    "click_enabled": True,
    "click_radius": 45,
    "click_color": "#EF4444"
}

def draw_round_rect(canvas, x1, y1, x2, y2, r=20, **kwargs):
    points = [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
        x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
        x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
        x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)

class RoundButton(tk.Canvas):
    def __init__(self, parent, text, bg_parent, fill, text_color, command, width=160, height=34, radius=16, font=("Segoe UI", 9, "bold"), outline=""):
        super().__init__(parent, width=width, height=height, bg=bg_parent, highlightthickness=0, cursor="hand2")
        self.command = command
        self.fill = fill
        self.text = text
        self.text_color = text_color
        self.radius = radius
        self.font = font
        self.outline = outline
        self.w = width
        self.h = height
        self.draw()
        self.bind("<Button-1>", lambda e: self.command())

    def draw(self):
        self.delete("all")
        draw_round_rect(self, 1, 1, self.w - 1, self.h - 1, r=self.radius, fill=self.fill, outline=self.outline)
        self.create_text(self.w // 2, self.h // 2, text=self.text, fill=self.text_color, font=self.font)

    def update_style(self, text=None, fill=None, text_color=None):
        if text is not None:
            self.text = text
        if fill is not None:
            self.fill = fill
        if text_color is not None:
            self.text_color = text_color
        self.draw()

class ProIIIkaUtilites:
    def __init__(self):
        self.config = self.load_config()
        self.points = []
        self.ripples = []
        self.hue = 0.0
        self.pulse_phase = 0.0
        self.lmb_down = False
        self.rmb_down = False
        self.active_tab = "main"
        self.banner_canvas = None
        self.banner_poly = None

        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("420x695")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.bg_canvas = tk.Canvas(self.root, width=420, height=695, highlightthickness=0)
        self.bg_canvas.place(x=0, y=0)

        self.snowflakes = [
            {"x": random.randint(0, 420), "y": random.randint(0, 695), "r": random.randint(1, 3), "s": random.uniform(0.8, 2.2), "dx": random.uniform(-0.4, 0.4)}
            for _ in range(42)
        ]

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
        btn_fg = "#09090B" if p["accent"].upper() == "#FFFFFF" else "#FFFFFF"
        if self.is_autostart_enabled():
            self.autostart_btn.update_style(text="✓ В автозапуске Windows", fill=p["accent"], text_color=btn_fg)
        else:
            self.autostart_btn.update_style(text="+ Добавить в автозапуск", fill=p["card"], text_color=p["text"])

    def get_palette(self):
        t = THEMES.get(self.config.get("theme", "NewYear"), THEMES["NewYear"]).copy()
        if self.config.get("custom_accent"):
            t["accent"] = self.config["custom_accent"]
        return t

    def switch_tab(self, tab_name):
        self.active_tab = tab_name
        self.build_ui()

    def create_rounded_card(self, parent, width, height, p, is_banner=False):
        holder = tk.Canvas(parent, width=width, height=height, bg=p["bg"], highlightthickness=0)
        holder.pack(pady=6)
        poly = draw_round_rect(holder, 2, 2, width - 2, height - 2, r=22, fill=p["card"], outline=p["border"], width=1)
        if is_banner:
            self.banner_canvas = holder
            self.banner_poly = poly
        inner = tk.Frame(holder, bg=p["card"])
        holder.create_window(width // 2, height // 2, window=inner, width=width - 28, height=height - 18)
        return inner
    def build_ui(self):
        for w in self.root.winfo_children():
            if w not in (self.overlay, self.bg_canvas):
                w.destroy()

        self.banner_canvas = None
        self.banner_poly = None
        p = self.get_palette()
        self.root.configure(bg=p["bg"])
        self.bg_canvas.configure(bg=p["bg"])
        self.bg_canvas.delete("all")

        btn_fg = "#09090B" if p["accent"].upper() == "#FFFFFF" else "#FFFFFF"

        header = tk.Frame(self.root, bg=p["bg"])
        header.pack(fill="x", padx=24, pady=(16, 8))
        tk.Label(
            header, text="proIIIkaUtilites", font=("Segoe UI", 16, "bold"),
            fg=p["text"], bg=p["bg"]
        ).pack(side="left")

        tabs = tk.Frame(self.root, bg=p["bg"])
        tabs.pack(fill="x", padx=24, pady=(0, 6))
        RoundButton(
            tabs, text="⚙ Настройки", bg_parent=p["bg"],
            fill=p["accent"] if self.active_tab == "main" else p["card"],
            text_color=btn_fg if self.active_tab == "main" else p["muted"],
            command=lambda: self.switch_tab("main"), width=180, height=34, radius=17
        ).pack(side="left")

        RoundButton(
            tabs, text="🎨 Темы", bg_parent=p["bg"],
            fill=p["accent"] if self.active_tab == "themes" else p["card"],
            text_color=btn_fg if self.active_tab == "themes" else p["muted"],
            command=lambda: self.switch_tab("themes"), width=180, height=34, radius=17
        ).pack(side="right")

        if self.active_tab == "themes":
            for key, info in THEMES.items():
                card = self.create_rounded_card(self.root, 372, 82, p)
                left = tk.Frame(card, bg=p["card"])
                left.pack(side="left", fill="both", expand=True, padx=(4, 0), pady=4)
                tk.Label(left, text=info["title"], font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"]).pack(anchor="w")
                tk.Label(left, text=info["desc"], font=("Segoe UI", 8), fg=p["muted"], bg=p["card"]).pack(anchor="w", pady=(2, 0))

                is_cur = (self.config.get("theme") == key and not self.config.get("custom_accent"))
                RoundButton(
                    card, text="Выбрана" if is_cur else "Выбрать", bg_parent=p["card"],
                    fill=p["accent"] if is_cur else p["input"],
                    text_color=btn_fg if is_cur else p["text"],
                    command=lambda k=key: self.set_theme(k), width=86, height=30, radius=15
                ).pack(side="right", padx=(6, 2))

            RoundButton(
                self.root, text="🎨 Свой акцентный цвет", bg_parent=p["bg"],
                fill=p["card"], text_color=p["text"],
                command=self.pick_custom_accent, width=372, height=36, radius=18, outline=p["border"]
            ).pack(pady=(10, 0))
            return

        banner_inner = self.create_rounded_card(self.root, 372, 132, p, is_banner=True)
        tk.Label(
            banner_inner, text="PERSONAL EDITION", font=("Segoe UI", 8, "bold"),
            fg=p["accent"], bg=p["card"]
        ).pack(pady=(2, 0))

        self.name_label = tk.Label(
            banner_inner, text=self.config["user_name"], font=("Segoe UI", 21, "bold"),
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

        RoundButton(
            name_edit_frame, text="Обновить", bg_parent=p["card"],
            fill=p["accent"], text_color=btn_fg,
            command=self.update_name, width=88, height=28, radius=14
        ).pack(side="left")

        card1 = self.create_rounded_card(self.root, 372, 232, p)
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
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(card1, text="Длина шлейфа:", font=("Segoe UI", 9), fg=p["muted"], bg=p["card"]).pack(anchor="w")
        self.len_scale = tk.Scale(
            card1, from_=5, to=60, orient="horizontal", bg=p["card"], fg=p["text"],
            troughcolor=p["input"], highlightthickness=0, activebackground=p["accent"],
            command=lambda _: self.sync_settings()
        )
        self.len_scale.set(self.config["trail_length"])
        self.len_scale.pack(fill="x")

        tk.Label(card1, text="Толщина линии:", font=("Segoe UI", 9), fg=p["muted"], bg=p["card"]).pack(anchor="w")
        self.width_scale = tk.Scale(
            card1, from_=2, to=16, orient="horizontal", bg=p["card"], fg=p["text"],
            troughcolor=p["input"], highlightthickness=0, activebackground=p["accent"],
            command=lambda _: self.sync_settings()
        )
        self.width_scale.set(self.config["trail_width"])
        self.width_scale.pack(fill="x")

        t_btn_fg = "#09090B" if self.config["trail_color"].upper() == "#FFFFFF" else "#FFFFFF"
        self.trail_color_btn = RoundButton(
            card1, text="Цвет шлейфа", bg_parent=p["card"],
            fill=self.config["trail_color"], text_color=t_btn_fg,
            command=self.pick_trail_color, width=336, height=30, radius=15
        )
        self.trail_color_btn.pack(pady=(6, 0))

        card2 = self.create_rounded_card(self.root, 372, 92, p)
        self.click_var = tk.BooleanVar(value=self.config["click_enabled"])
        tk.Checkbutton(
            card2, text="Эффект кругов при клике", variable=self.click_var,
            font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"],
            selectcolor=p["input"], activebackground=p["card"], activeforeground=p["accent"],
            command=self.sync_settings
        ).pack(anchor="w")

        c_btn_fg = "#09090B" if self.config["click_color"].upper() == "#FFFFFF" else "#FFFFFF"
        self.click_color_btn = RoundButton(
            card2, text="Цвет кругов при клике", bg_parent=p["card"],
            fill=self.config["click_color"], text_color=c_btn_fg,
            command=self.pick_click_color, width=336, height=30, radius=15
        )
        self.click_color_btn.pack(pady=(6, 0))

        btn_frame = tk.Frame(self.root, bg=p["bg"])
        btn_frame.pack(fill="x", padx=24, pady=6)

        self.autostart_btn = RoundButton(
            btn_frame, text="", bg_parent=p["bg"],
            fill=p["card"], text_color=p["text"],
            command=self.toggle_autostart, width=372, height=34, radius=17
        )
        self.autostart_btn.pack(pady=(0, 6))
        self.update_autostart_btn()

        RoundButton(
            btn_frame, text="Свернуть окно (эффекты останутся)", bg_parent=p["bg"],
            fill=p["card"], text_color=p["muted"],
            command=self.root.iconify, width=372, height=34, radius=17
        ).pack()

    def set_theme(self, theme_name):
        self.config["theme"] = theme_name
        self.config["custom_accent"] = ""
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
            fg = "#09090B" if color.upper() == "#FFFFFF" else "#FFFFFF"
            self.trail_color_btn.update_style(fill=color, text_color=fg)
            self.save_config()

    def pick_click_color(self):
        color = colorchooser.askcolor(title="Выбор цвета кликов")[1]
        if color:
            self.config["click_color"] = color
            fg = "#09090B" if color.upper() == "#FFFFFF" else "#FFFFFF"
            self.click_color_btn.update_style(fill=color, text_color=fg)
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

     exec("    def update_live_theme(self):\n        p = self.get_palette()\n        live = p.get('live')\n        self.bg_canvas.delete('snow')\n        if live == 'snow':\n            for s in self.snowflakes:\n                s['y'] += s['s']\n                s['x'] += s['dx']\n                if s['y'] > 695:\n                    s['y'] = -5\n                    s['x'] = random.randint(0, 420)\n                self.bg_canvas.create_oval(s['x'] - s['r'], s['y'] - s['r'], s['x'] + s['r'], s['y'] + s['r'], fill='#E0F2FE', outline='', tags='snow')\n        elif live == 'pulse' and self.banner_canvas and self.banner_poly:\n            self.pulse_phase += 0.08\n            v = int(90 + (math.sin(self.pulse_phase) * 0.5 + 0.5) * 165)\n            col = f'#{v:02x}{v:02x}{v:02x}'\n            self.banner_canvas.itemconfig(self.banner_poly, outline=col, width=2)\n\n    def draw_trail(self, x, y):\n        if not self.config['trail_enabled']:\n            self.points.clear()\n            return\n        self.points.append((x, y))\n        max_len = self.config['trail_length']\n        if len(self.points) > max_len:\n            self.points = self.points[-max_len:]\n        if len(self.points) > 1:\n            self.hue += 0.12\n            base_width = self.config['trail_width']\n            for i in range(1, len(self.points)):\n                ratio = i / len(self.points)\n                w = max(1, int(base_width * ratio))\n                col = self.hsv_to_hex(self.hue - (len(self.points) - i) * 0.15) if self.config['rainbow_mode'] else self.config['trail_color']\n                self.canvas.create_line(self.points[i - 1][0], self.points[i - 1][1], self.points[i][0], self.points[i][1], fill=col, width=w, capstyle=tk.ROUND)\n\n    def draw_ripples(self):\n        active_ripples = []\n        for rp in self.ripples:\n            rp['r'] += 3.5\n            if rp['r'] < rp['max_r']:\n                r = rp['r']\n                w = max(1, int(3 * (1 - r / rp['max_r'])))\n                self.canvas.create_oval(rp['x'] - r, rp['y'] - r, rp['x'] + r, rp['y'] + r, outline=self.config['click_color'], width=w)\n                active_ripples.append(rp)\n        self.ripples = active_ripples\n\n    def animate(self):\n        pt = wintypes.POINT()\n        user32.GetCursorPos(ctypes.byref(pt))\n        x, y = pt.x, pt.y\n        lmb_now = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000)\n        rmb_now = bool(user32.GetAsyncKeyState(VK_RBUTTON) & 0x8000)\n        if self.config['click_enabled'] and ((lmb_now and not self.lmb_down) or (rmb_now and not self.rmb_down)):\n            self.ripples.append({'x': x, 'y': y, 'r': 5, 'max_r': self.config['click_radius']})\n        self.lmb_down = lmb_now\n        self.rmb_down = rmb_now\n        self.canvas.delete('all')\n        self.draw_trail(x, y)\n        self.draw_ripples()\n        self.update_live_theme()\n        self.root.after(16, self.animate)\n\n    def on_close(self):\n        self.save_config()\n        self.overlay.destroy()\n        self.root.destroy()\n")

if __name__ == "__main__":
    app = ProIIIkaUtilites()
    app.root.mainloop()
