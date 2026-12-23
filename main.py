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
    "YandexWave": {
        "title": "🎵 Моя волна (живая)", "desc": "Стиль Яндекс Музыки с неоновой волной",
        "bg": "#080D11", "card": "#121C24", "input": "#0B1218",
        "border": "#1F3644", "accent": "#FFCC00", "text": "#FFFFFF", "muted": "#8FA6B5", "live": "wave"
    },
    "NewYear": {
        "title": "❄️ Новогодняя (живая)", "desc": "Зимняя ночь с падающим снегом",
        "bg": "#0B1628", "card": "#13233C", "input": "#08101E",
        "border": "#38BDF8", "accent": "#EF4444", "text": "#F0F9FF", "muted": "#93C5FD", "live": "snow"
    },
    "Mono": {
        "title": "⚪ Чёрно-белая (живая)", "desc": "Монохром с пульсацией контура",
        "bg": "#09090B", "card": "#141417", "input": "#050507",
        "border": "#52525B", "accent": "#FFFFFF", "text": "#FAFAFA", "muted": "#A1A1AA", "live": "pulse"
    },
    "Sakura": {
        "title": "🌸 Сакура", "desc": "Тёмно-сливовый с розовым акцентом",
        "bg": "#161018", "card": "#231926", "input": "#120D14",
        "border": "#3B2840", "accent": "#E87A90", "text": "#F7EDF0", "muted": "#A8929B", "live": None
    }
}

DEFAULT_CONFIG = {
    "user_name": "proIIIka", "theme": "YandexWave", "custom_accent": "",
    "trail_enabled": True, "snow_particles": True, "trail_length": 35, "trail_width": 6,
    "trail_color": "#38BDF8", "rainbow_mode": False, "click_enabled": True, "click_color": "#FFFFFF"
}

def draw_round_rect(canvas, x1, y1, x2, y2, r=20, **kwargs):
    pts = [
        x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2,
        x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)

def lerp_hex(c1, c2, t):
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}"
class RoundButton(tk.Canvas):
    def __init__(self, parent, text, bg_parent, fill, text_color, command, width=160, height=34, radius=16, font=("Segoe UI", 9, "bold"), outline=""):
        super().__init__(parent, width=width, height=height, bg=bg_parent, highlightthickness=0, cursor="hand2")
        self.command, self.fill, self.text, self.text_color = command, fill, text, text_color
        self.radius, self.font, self.outline, self.w, self.h = radius, font, outline, width, height
        self.draw()
        self.bind("<Button-1>", lambda e: self.command())

    def draw(self):
        self.delete("all")
        draw_round_rect(self, 1, 1, self.w - 1, self.h - 1, r=self.radius, fill=self.fill, outline=self.outline)
        self.create_text(self.w // 2, self.h // 2, text=self.text, fill=self.text_color, font=self.font)

    def update_style(self, text=None, fill=None, text_color=None):
        if text is not None: self.text = text
        if fill is not None: self.fill = fill
        if text_color is not None: self.text_color = text_color
        self.draw()

class ProIIIkaUtilites:
    def __init__(self):
        self.config = self.load_config()
        self.points, self.particles, self.hue, self.pulse_phase = [], [], 0.0, 0.0
        self.lmb_down, self.rmb_down, self.active_tab = False, False, "main"
        self.last_pos = None
        self.banner_canvas, self.banner_poly = None, None

        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("420x705")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.bg_canvas = tk.Canvas(self.root, width=420, height=705, highlightthickness=0)
        self.bg_canvas.place(x=0, y=0)
        self.snowflakes = [
            {"x": random.randint(0, 420), "y": random.randint(0, 705), "r": random.randint(1, 3), "s": random.uniform(0.8, 2.2), "dx": random.uniform(-0.4, 0.4)}
            for _ in range(42)
        ]

        self.overlay = tk.Toplevel(self.root)
        self.overlay.overrideredirect(True)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.overlay.geometry(f"{sw}x{sh}+0+0")
        self.overlay.attributes("-topmost", True)
        self.transparent_bg = "#010101"
        self.overlay.attributes("-transparentcolor", self.transparent_bg)
        self.overlay.configure(bg=self.transparent_bg)

        self.canvas = tk.Canvas(self.overlay, width=sw, height=sh, bg=self.transparent_bg, highlightthickness=0)
        self.canvas.pack()
        self.overlay.update_idletasks()
        self.make_click_through(self.overlay)

        self.build_ui()
        self.animate()

    def make_click_through(self, window):
        try:
            hwnd = ctypes.windll.user32.GetParent(window.winfo_id()) or window.winfo_id()
            style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW)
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

    def get_btn_fg(self, hex_col):
        c = hex_col.lstrip("#")
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        return "#080D11" if (r * 0.299 + g * 0.587 + b * 0.114) > 160 else "#FFFFFF"

    def update_autostart_btn(self):
        p = self.get_palette()
        if self.is_autostart_enabled():
            self.autostart_btn.update_style(text="✓ В автозапуске Windows", fill=p["accent"], text_color=self.get_btn_fg(p["accent"]))
        else:
            self.autostart_btn.update_style(text="+ Добавить в автозапуск", fill=p["card"], text_color=p["text"])

    def get_palette(self):
        t = THEMES.get(self.config.get("theme", "YandexWave"), THEMES["YandexWave"]).copy()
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
            self.banner_canvas, self.banner_poly = holder, poly
        inner = tk.Frame(holder, bg=p["card"])
        holder.create_window(width // 2, height // 2, window=inner, width=width - 28, height=height - 18)
        return inner

    def build_ui(self):
        for w in self.root.winfo_children():
            if w not in (self.overlay, self.bg_canvas):
                w.destroy()
        self.banner_canvas, self.banner_poly = None, None
        p = self.get_palette()
        self.root.configure(bg=p["bg"])
        self.bg_canvas.configure(bg=p["bg"])
        self.bg_canvas.delete("all")
        btn_fg = self.get_btn_fg(p["accent"])

        header = tk.Frame(self.root, bg=p["bg"])
        header.pack(fill="x", padx=24, pady=(16, 8))
        tk.Label(header, text="✳ proIIIkaUtilites", font=("Segoe UI", 16, "bold"), fg=p["text"], bg=p["bg"]).pack(side="left")
        tk.Label(header, text="2026", font=("Segoe UI", 9, "bold"), fg="#080D11", bg="#FFCC00", padx=6, pady=1).pack(side="right", pady=4)

        tabs = tk.Frame(self.root, bg=p["bg"])
        tabs.pack(fill="x", padx=24, pady=(0, 6))
        RoundButton(tabs, text="⚙ Настройки", bg_parent=p["bg"], fill=p["accent"] if self.active_tab == "main" else p["card"], text_color=btn_fg if self.active_tab == "main" else p["muted"], command=lambda: self.switch_tab("main"), width=180, height=34, radius=17).pack(side="left")
        RoundButton(tabs, text="🎨 Темы", bg_parent=p["bg"], fill=p["accent"] if self.active_tab == "themes" else p["card"], text_color=btn_fg if self.active_tab == "themes" else p["muted"], command=lambda: self.switch_tab("themes"), width=180, height=34, radius=17).pack(side="right")

        if self.active_tab == "themes":
            for key, info in THEMES.items():
                card = self.create_rounded_card(self.root, 372, 86, p)
                left = tk.Frame(card, bg=p["card"])
                left.pack(side="left", fill="both", expand=True, padx=(4, 0), pady=4)
                tk.Label(left, text=info["title"], font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"]).pack(anchor="w")
                tk.Label(left, text=info["desc"], font=("Segoe UI", 8), fg=p["muted"], bg=p["card"]).pack(anchor="w", pady=(2, 0))
                is_cur = (self.config.get("theme") == key and not self.config.get("custom_accent"))
                RoundButton(card, text="Выбрана" if is_cur else "Выбрать", bg_parent=p["card"], fill=p["accent"] if is_cur else p["input"], text_color=btn_fg if is_cur else p["text"], command=lambda k=key: self.set_theme(k), width=86, height=30, radius=15).pack(side="right", padx=(6, 2))
            RoundButton(self.root, text="🎨 Свой акцентный цвет", bg_parent=p["bg"], fill=p["card"], text_color=p["text"], command=self.pick_custom_accent, width=372, height=36, radius=18, outline=p["border"]).pack(pady=(12, 0))
            return

        banner_inner = self.create_rounded_card(self.root, 372, 132, p, is_banner=True)
        tk.Label(banner_inner, text="МОЯ ВОЛНА • EDITION", font=("Segoe UI", 8, "bold"), fg=p["accent"], bg=p["card"]).pack(pady=(2, 0))
        self.name_label = tk.Label(banner_inner, text=self.config["user_name"], font=("Segoe UI", 21, "bold"), fg=p["text"], bg=p["card"])
        self.name_label.pack(pady=(2, 8))

        nef = tk.Frame(banner_inner, bg=p["card"])
        nef.pack()
        self.name_entry = tk.Entry(nef, font=("Segoe UI", 9), bg=p["input"], fg=p["text"], insertbackground=p["accent"], relief="flat", width=18, justify="center", highlightthickness=1, highlightbackground=p["border"], highlightcolor=p["accent"])
        self.name_entry.insert(0, self.config["user_name"])
        self.name_entry.pack(side="left", padx=6, ipady=4)
        RoundButton(nef, text="Обновить", bg_parent=p["card"], fill=p["accent"], text_color=btn_fg, command=self.update_name, width=88, height=28, radius=14).pack(side="left")
        card1 = self.create_rounded_card(self.root, 372, 236, p)
        self.trail_var = tk.BooleanVar(value=self.config["trail_enabled"])
        tk.Checkbutton(card1, text="Включить эффекты за курсором", variable=self.trail_var, font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"], selectcolor=p["input"], activebackground=p["card"], activeforeground=p["accent"], command=self.sync_settings).pack(anchor="w")

        self.snow_part_var = tk.BooleanVar(value=self.config.get("snow_particles", True))
        tk.Checkbutton(card1, text="❄️ Физика снежинок (вместо линии)", variable=self.snow_part_var, font=("Segoe UI", 9), fg=p["accent"], bg=p["card"], selectcolor=p["input"], activebackground=p["card"], activeforeground=p["accent"], command=self.sync_settings).pack(anchor="w")

        self.rainbow_var = tk.BooleanVar(value=self.config["rainbow_mode"])
        tk.Checkbutton(card1, text="RGB Радужный перелив", variable=self.rainbow_var, font=("Segoe UI", 9), fg=p["muted"], bg=p["card"], selectcolor=p["input"], activebackground=p["card"], activeforeground=p["accent"], command=self.sync_settings).pack(anchor="w")

        tk.Label(card1, text="Количество / длина следа:", font=("Segoe UI", 9), fg=p["muted"], bg=p["card"]).pack(anchor="w")
        self.len_scale = tk.Scale(card1, from_=10, to=80, orient="horizontal", bg=p["card"], fg=p["text"], troughcolor=p["input"], highlightthickness=0, activebackground=p["accent"], command=lambda _: self.sync_settings())
        self.len_scale.set(self.config["trail_length"])
        self.len_scale.pack(fill="x")

        self.trail_color_btn = RoundButton(card1, text="Цвет снежинок / шлейфа", bg_parent=p["card"], fill=self.config["trail_color"], text_color=self.get_btn_fg(self.config["trail_color"]), command=self.pick_trail_color, width=336, height=30, radius=15)
        self.trail_color_btn.pack(pady=(6, 0))

        card2 = self.create_rounded_card(self.root, 372, 94, p)
        self.click_var = tk.BooleanVar(value=self.config["click_enabled"])
        tk.Checkbutton(card2, text="💥 Взрыв снежинок при клике", variable=self.click_var, font=("Segoe UI", 10, "bold"), fg=p["text"], bg=p["card"], selectcolor=p["input"], activebackground=p["card"], activeforeground=p["accent"], command=self.sync_settings).pack(anchor="w")
        self.click_color_btn = RoundButton(card2, text="Цвет взрыва при клике", bg_parent=p["card"], fill=self.config["click_color"], text_color=self.get_btn_fg(self.config["click_color"]), command=self.pick_click_color, width=336, height=30, radius=15)
        self.click_color_btn.pack(pady=(6, 0))

        bf = tk.Frame(self.root, bg=p["bg"])
        bf.pack(fill="x", padx=24, pady=6)
        self.autostart_btn = RoundButton(bf, text="", bg_parent=p["bg"], fill=p["card"], text_color=p["text"], command=self.toggle_autostart, width=372, height=34, radius=17)
        self.autostart_btn.pack(pady=(0, 6))
        self.update_autostart_btn()
        RoundButton(bf, text="Свернуть окно (эффекты останутся)", bg_parent=p["bg"], fill=p["card"], text_color=p["muted"], command=self.root.iconify, width=372, height=34, radius=17).pack()

    def set_theme(self, theme_name):
        self.config["theme"], self.config["custom_accent"] = theme_name, ""
        self.save_config()
        self.build_ui()

    def pick_custom_accent(self):
        color = colorchooser.askcolor(title="Свой цвет акцента")[1]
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
        color = colorchooser.askcolor(title="Цвет снежинок")[1]
        if color:
            self.config["trail_color"] = color
            self.trail_color_btn.update_style(fill=color, text_color=self.get_btn_fg(color))
            self.save_config()

    def pick_click_color(self):
        color = colorchooser.askcolor(title="Цвет взрыва при клике")[1]
        if color:
            self.config["click_color"] = color
            self.click_color_btn.update_style(fill=color, text_color=self.get_btn_fg(color))
            self.save_config()

    def sync_settings(self):
        self.config["trail_enabled"] = self.trail_var.get()
        self.config["snow_particles"] = self.snow_part_var.get()
        self.config["rainbow_mode"] = self.rainbow_var.get()
        self.config["trail_length"] = self.len_scale.get()
        self.config["click_enabled"] = self.click_var.get()
        self.save_config()

    def hsv_to_hex(self, h):
        r, g, b = int((math.sin(h)*0.5+0.5)*255), int((math.sin(h+2.094)*0.5+0.5)*255), int((math.sin(h+4.188)*0.5+0.5)*255)
        return f"#{r:02x}{g:02x}{b:02x}"

    def spawn_snow_burst(self, x, y, count, speed_min, speed_max, color, life_max):
        for _ in range(count):
            ang = random.uniform(0, math.pi * 2)
            spd = random.uniform(speed_min, speed_max)
            self.particles.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "r": random.uniform(2.0, 4.5), "life": life_max, "max_life": life_max, "col": color
            })

    def update_live_theme(self):
        p = self.get_palette()
        live = p.get("live")
        self.bg_canvas.delete("fx")
        if live == "wave":
            self.pulse_phase += 0.045
            cx = 210 + math.sin(self.pulse_phase) * 75
            cy = 240 + math.cos(self.pulse_phase * 0.7) * 55
            c_glow = "#0E4D5E" if math.sin(self.pulse_phase * 0.5) > 0 else "#2D1E52"
            for i in range(6, 0, -1):
                rad = i * 38
                col = lerp_hex(p["bg"], c_glow, (7 - i) / 7)
                self.bg_canvas.create_oval(cx - rad, cy - rad, cx + rad, cy + rad, fill=col, outline="", tags="fx")
        elif live == "snow":
            for s in self.snowflakes:
                s["y"], s["x"] = s["y"] + s["s"], s["x"] + s["dx"]
                if s["y"] > 705: s["y"], s["x"] = -5, random.randint(0, 420)
                self.bg_canvas.create_oval(s["x"]-s["r"], s["y"]-s["r"], s["x"]+s["r"], s["y"]+s["r"], fill="#E0F2FE", outline="", tags="fx")
        elif live == "pulse" and self.banner_canvas and self.banner_poly:
            self.pulse_phase += 0.08
            v = int(90 + (math.sin(self.pulse_phase)*0.5+0.5)*165)
            self.banner_canvas.itemconfig(self.banner_poly, outline=f"#{v:02x}{v:02x}{v:02x}", width=2)

    def draw_cursor_fx(self, x, y):
        if self.config["trail_enabled"]:
            self.hue += 0.12
            col = self.hsv_to_hex(self.hue) if self.config["rainbow_mode"] else self.config["trail_color"]
            if self.config.get("snow_particles", True):
                if self.last_pos and math.hypot(x - self.last_pos[0], y - self.last_pos[1]) > 2:
                    cnt = max(1, self.config["trail_length"] // 22)
                    self.spawn_snow_burst(x, y, cnt, 0.4, 2.2, col, random.randint(22, 38))
            else:
                self.points.append((x, y))
                self.points = self.points[-self.config["trail_length"]:]
                for i in range(1, len(self.points)):
                    w = max(1, int(6 * (i / len(self.points))))
                    c_seg = self.hsv_to_hex(self.hue - (len(self.points) - i) * 0.15) if self.config["rainbow_mode"] else col
                    self.canvas.create_line(self.points[i-1][0], self.points[i-1][1], self.points[i][0], self.points[i][1], fill=c_seg, width=w, capstyle=tk.ROUND)
        else:
            self.points.clear()
        self.last_pos = (x, y)

        alive = []
        for pt in self.particles:
            pt["x"] += pt["vx"]
            pt["y"] += pt["vy"]
            pt["vy"] += 0.07
            pt["vx"] *= 0.96
            pt["life"] -= 1
            if pt["life"] > 0:
                r = pt["r"] * (pt["life"] / pt["max_life"])
                if r >= 0.6:
                    px, py = pt["x"], pt["y"]
                    self.canvas.create_oval(px - r, py - r, px + r, py + r, fill=pt["col"], outline="")
                    if r > 2.2:
                        self.canvas.create_line(px - r*1.4, py, px + r*1.4, py, fill="#FFFFFF", width=1)
                        self.canvas.create_line(px, py - r*1.4, px, py + r*1.4, fill="#FFFFFF", width=1)
                alive.append(pt)
        self.particles = alive[-250:]

    def animate(self):
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        lmb, rmb = bool(user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000), bool(user32.GetAsyncKeyState(VK_RBUTTON) & 0x8000)
        if self.config["click_enabled"] and ((lmb and not self.lmb_down) or (rmb and not self.rmb_down)):
            c_burst = self.hsv_to_hex(self.hue) if self.config["rainbow_mode"] else self.config["click_color"]
            self.spawn_snow_burst(pt.x, pt.y, 22, 1.8, 6.2, c_burst, random.randint(25, 42))
        self.lmb_down, self.rmb_down = lmb, rmb
        self.canvas.delete("all")
        self.draw_cursor_fx(pt.x, pt.y)
        self.update_live_theme()
        self.root.after(16, self.animate)

    def on_close(self):
        self.save_config()
        self.overlay.destroy()
        self.root.destroy()

if __name__ == "__main__":
    app = ProIIIkaUtilites()
    app.root.mainloop()
